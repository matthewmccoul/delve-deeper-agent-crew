# T003 concealment checks (s7): read-only check of hidden and drawn shell pieces after a build.
# Task T003-qa-tests-s7 (author: development-qa-tester). Not a play test.
# Rules checked: ui-shell.md v0.3 sections 1a (hidden rooms), 1b (torch rules T1, T2),
# 2 (concealment), 2a (halls H1, H2); CD-94, CD-97, CD-98, CD-101, CD-102, CD-103, CD-105, CD-106.
# Reads only: builds the floor, reads tags and visibility, reads the map JSON, clears the floor in finally.
# Does not call RevealPieces (C8 NOT RUN, CD-104). Changes no piece, value or count.
# Visibility reads are tried in order (VIS_GAME, VIS_EDITOR). A read that is not available is logged
# and the check is NOT RUN, naming the call that was tried.
# Editor evidence: Saved/Logs/DelveDeeperTest.log, lines with [DDCONC]. Writes Tests/concealment_checks_result.txt.
# The last line is: DONE: <n> failure(s).
# Implementation notes (QA reading of the rules, not approved rules):
#  - A room floor is owned by the room whose footprint contains its centre; a hall floor by the edge hall rect.
#  - A wall is adjacent to the rooms whose side line it lies on, and to the halls whose rect it touches (5 units).
#    Hidden when every adjacent room and hall is hidden (walls next to a visible hall stay drawn).
#  - A torch is adjacent to the room side whose line it lies on (60 units). It is drawn when that room is visible
#    or when its nearest opening on that side leads to a visible hall (T1), otherwise hidden (T2).
import hashlib
import json
import os
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "concealment_checks_result.txt")
DATA = os.path.join(HERE, "..", "Plugins", "DelveDeeperContent", "Content", "Data")
MAP = "floor1_map.json"

TILE = 800.0
HALF_ROOM = 350.0
CENTRE_BAND = 30.0
TORCH_BAND = 60.0
ADJ = 5.0
TOL = 0.5
EXTRA_HIDDEN = ["new_room"]  # CD-103: new_room is hidden by id in code; the JSON has no hidden flag for it
BASELINE = {"floor": 32, "ceiling": 16, "wall": 96, "torch": 256, "torch_light": 128, "storeroom_door": 1}
SHELL_TYPES = ["floor", "ceiling", "wall", "torch", "torch_light", "storeroom_door"]
CAM = (1200.0, 2800.0, 6830.0)   # s6 overhead.png camera (log line: SHOT overhead.png camera=(1200, 2800, 6830))
PLANE_Z = 80.0                   # overhead_pose top plane (CEIL_TOP_Z)
PX_HALF_W = 960.0
PX_HALF_H = 540.0
HOLE_PX = (847.0, 1073.0, 428.0, 540.0)  # sky gap in overhead.png, read by eye from the picture (STATIC)

VIS_GAME = [
    ("get_editor_property('hidden')", lambda a: a.get_editor_property("hidden")),
    ("get_editor_property('b_hidden')", lambda a: a.get_editor_property("b_hidden")),
]
VIS_EDITOR = [
    ("is_temporarily_hidden_in_editor()", lambda a: a.is_temporarily_hidden_in_editor()),
    ("is_hidden_ed()", lambda a: a.is_hidden_ed()),
]

lines = []
fails = 0
nrun = 0
READ_OK = {"tag": True, "gh": False, "eh": False}
TRIED = {}
COUNT_ROWS = []


def log(msg):
    lines.append(str(msg))
    unreal.log("[DDCONC] " + str(msg))


def check(name, ok, detail=""):
    global fails
    if not ok:
        fails += 1
    log(("PASS " if ok else "FAIL ") + name + (("  | " + str(detail)) if detail != "" else ""))


def not_run(name, reason, supplier):
    global nrun
    nrun += 1
    log("NOT RUN " + name + "  | reason: " + reason + "  | supplier: " + supplier)


def section(name, fn):
    try:
        fn()
    except Exception:
        check(name + " raised", False, traceback.format_exc())


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def load_map():
    with open(os.path.join(DATA, MAP), "r", encoding="utf-8") as f:
        return json.load(f)


def tag_value(actor, prefix):
    for t in actor.tags:
        s = str(t)
        if s.startswith(prefix):
            return s[len(prefix):]
    return None


def dd_type(actor):
    return tag_value(actor, "DDType:")


def bounds_of(actor):
    try:
        o, e = actor.get_actor_bounds(False)
    except TypeError:
        o, e = actor.get_actor_bounds()
    return (o.x, o.y, o.z), (e.x, e.y, e.z)


def level_actors():
    try:
        sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        return list(sub.get_all_level_actors())
    except Exception as ex:
        log("INFO EditorActorSubsystem.get_all_level_actors failed (%s); using EditorLevelLibrary" % ex)
        return list(unreal.EditorLevelLibrary.get_all_level_actors())


def new_shell(before_names):
    cur = level_actors()
    out = dict((t, []) for t in SHELL_TYPES)
    for a in cur:
        t = dd_type(a)
        if t in out and a.get_name() not in before_names:
            out[t].append(a)
    return out, cur


def counts_text(d):
    return " ".join("%s=%d" % (t, len(d.get(t, []))) for t in SHELL_TYPES)


# ---------- geometry (copied from shell_checks_test.py; same constants) ----------

def node_rect(n):
    sx = n.get("span_x", 1)
    sy = n.get("span_y", 1)
    x0 = n["x"] * TILE - HALF_ROOM
    x1 = (n["x"] + sx - 1) * TILE + HALF_ROOM
    y0 = n["y"] * TILE - HALF_ROOM
    y1 = (n["y"] + sy - 1) * TILE + HALF_ROOM
    return (x0, x1, y0, y1)


def side_line(rect, side):
    x0, x1, y0, y1 = rect
    if side == 0:
        return "Y", y0, (x0, x1)
    if side == 1:
        return "Y", y1, (x0, x1)
    if side == 2:
        return "X", x0, (y0, y1)
    return "X", x1, (y0, y1)


def centre(rect):
    return ((rect[0] + rect[1]) / 2.0, (rect[2] + rect[3]) / 2.0)


def inside(x, y, r, tol):
    return r[0] - tol <= x <= r[1] + tol and r[2] - tol <= y <= r[3] + tol


def overlaps(a, b):
    return min(a[1], b[1]) - max(a[0], b[0]) > 0 and min(a[3], b[3]) - max(a[2], b[2]) > 0


def build_model(data):
    nodes = data["nodes"]
    hidden_ids = set(n["id"] for n in nodes if n.get("hidden")) | set(EXTRA_HIDDEN)
    rooms = []
    for n in nodes:
        if "inside_room" in n:
            continue  # puzzle sites share the host room footprint (shell_checks_test.py Fix A)
        r = node_rect(n)
        rooms.append({"id": n["id"], "rect": r, "hidden": n["id"] in hidden_ids})
    halls = []
    ops = {}
    for e in data["edges"]:
        g = e.get("gap")
        if not g:
            continue
        hr = (g["hall_x"][0], g["hall_x"][1], g["hall_y"][0], g["hall_y"][1])
        both = e["from"] in hidden_ids and e["to"] in hidden_ids
        halls.append({"id": e["id"], "rect": hr, "ends": (e["from"], e["to"]), "hidden": both,
                      "door": e.get("door")})
        for nid, side in ((e["from"], g["from_side"]), (e["to"], g["to_side"])):
            tan = g["hall_x"] if side in (0, 1) else g["hall_y"]
            ops.setdefault((nid, side), []).append((tan[0], tan[1], e["id"]))
    return rooms, halls, ops, hidden_ids


def owner_of(x, y, rooms, halls):
    for r in rooms:
        if inside(x, y, r["rect"], TOL):
            return ("room", r["id"])
    for h in halls:
        if inside(x, y, h["rect"], TOL):
            return ("hall", h["id"])
    return None


def wall_hits(box, rooms, halls):
    x0, x1, y0, y1 = box
    rh = set()
    hh = set()
    for r in rooms:
        for s in range(4):
            axis, L, (tmin, tmax) = side_line(r["rect"], s)
            if axis == "Y":
                c = (y0 + y1) / 2.0
                t0, t1 = x0, x1
            else:
                c = (x0 + x1) / 2.0
                t0, t1 = y0, y1
            if abs(c - L) <= CENTRE_BAND and t1 > tmin and t0 < tmax:
                rh.add(r["id"])
    for h in halls:
        hx0, hx1, hy0, hy1 = h["rect"]
        if x0 - ADJ < hx1 and x1 + ADJ > hx0 and y0 - ADJ < hy1 and y1 + ADJ > hy0:
            hh.add(h["id"])
    return rh, hh


def torch_hits(x, y, rooms, ops):
    rh = set()
    nb = set()
    for r in rooms:
        for s in range(4):
            axis, L, (tmin, tmax) = side_line(r["rect"], s)
            perp = y if axis == "Y" else x
            t = x if axis == "Y" else y
            if abs(perp - L) <= TORCH_BAND and tmin - 50 <= t <= tmax + 50:
                rh.add(r["id"])
                left = None
                right = None
                for (lo, hi, eid) in ops.get((r["id"], s), []):
                    if hi <= t and (left is None or hi > left[0]):
                        left = (hi, eid)
                    if lo >= t and (right is None or lo < right[0]):
                        right = (lo, eid)
                for cand in (left, right):
                    if cand is not None:
                        nb.add(cand[1])
    return rh, nb


# ---------- per-piece records and expectations ----------

def piece_record(a, kind):
    o, e = bounds_of(a)
    return {"a": a, "name": a.get_name(), "kind": kind,
            "ox": o[0], "oy": o[1], "oz": o[2], "ex": e[0], "ey": e[1], "ez": e[2],
            "tag_hidden": tag_value(a, "DDHidden:") is not None,
            "gh": None, "eh": None, "exp": None, "why": "", "owner": None,
            "rooms_adj": set(), "halls_adj": set()}


def expect(p, rooms, halls, ops, rooms_by, halls_by):
    k = p["kind"]
    if k == "storeroom_door":
        return False, "no concealment rule in ui-shell; code keeps it drawn (NAME_None)"
    if k in ("floor", "ceiling"):
        own = owner_of(p["ox"], p["oy"], rooms, halls)
        p["owner"] = own
        if own is None:
            return None, "no room or hall at centre"
        if k == "ceiling":
            return False, "ceiling drawn (CD-97) owner=%s" % (own,)
        if own[0] == "room":
            hv = rooms_by[own[1]]["hidden"]
            return hv, "room floor hidden iff room hidden (CD-94) room=%s hidden=%s" % (own[1], hv)
        hv = halls_by[own[1]]["hidden"]
        return hv, "hall floor hidden iff both ends hidden (H2, CD-101) hall=%s hidden=%s" % (own[1], hv)
    if k == "wall":
        box = (p["ox"] - p["ex"], p["ox"] + p["ex"], p["oy"] - p["ey"], p["oy"] + p["ey"])
        rh, hh = wall_hits(box, rooms, halls)
        p["rooms_adj"] = rh
        p["halls_adj"] = hh
        if not rh and not hh:
            return None, "no adjacent room or hall"
        hv = all(rooms_by[r]["hidden"] for r in rh) and all(halls_by[h]["hidden"] for h in hh)
        return hv, "wall rooms=%s hidden=%s halls=%s hidden=%s" % (
            sorted(rh), [rooms_by[r]["hidden"] for r in sorted(rh)],
            sorted(hh), [halls_by[h]["hidden"] for h in sorted(hh)])
    # torch and torch_light
    rh, nb = torch_hits(p["ox"], p["oy"], rooms, ops)
    p["rooms_adj"] = rh
    p["halls_adj"] = nb
    if not rh:
        return None, "torch not on any room side"
    hv = all(rooms_by[r]["hidden"] for r in rh) and all(halls_by[h]["hidden"] for h in nb)
    return hv, "torch rooms=%s hidden=%s neighbour openings=%s hidden=%s" % (
        sorted(rh), [rooms_by[r]["hidden"] for r in sorted(rh)],
        sorted(nb), [halls_by[h]["hidden"] for h in sorted(nb)])


def state_of(p, src):
    return p["tag_hidden"] if src == "tag" else p[src]


def pick_reader(label, cands, sample):
    for name, fn in cands:
        try:
            v = fn(sample)
            log("INFO visibility %s read via %s; sample %s = %s" % (label, name, sample.get_name(), v))
            return name, fn
        except Exception as ex:
            msg = str(ex).strip().splitlines()
            log("INFO visibility %s read via %s not available: %s" % (label, name, msg[0] if msg else repr(ex)))
    return None, None


def read_flags(pieces, fn, key):
    n_fail = 0
    first = ""
    for p in pieces:
        try:
            p[key] = bool(fn(p["a"]))
        except Exception as ex:
            p[key] = None
            n_fail += 1
            if not first:
                first = repr(ex)
    return n_fail, first


def judge(name, plist, src, label):
    if src != "tag" and not READ_OK.get(src):
        not_run("%s [%s]" % (name, label), "no visibility read available; tried: %s" % TRIED.get(src, "none"),
                "Software Engineer (build or read API)")
        return None
    if not plist:
        check("%s [%s]" % (name, label), False, "no pieces found")
        return (0, 0)
    unread = [p["name"] for p in plist if state_of(p, src) is None]
    if unread:
        not_run("%s [%s]" % (name, label), "read raised for %d piece(s), first: %s" % (len(unread), unread[:5]),
                "Software Engineer")
        return None
    bad = []
    hid = 0
    drw = 0
    for p in plist:
        s = bool(state_of(p, src))
        if s:
            hid += 1
        else:
            drw += 1
        if p["exp"] is None:
            bad.append("%s unmatched (%s)" % (p["name"], p["why"]))
        elif s != p["exp"]:
            bad.append("%s exp_hidden=%s got=%s (%s)" % (p["name"], p["exp"], s, p["why"]))
    check("%s [%s]" % (name, label), not bad,
          "n=%d hidden=%d drawn=%d bad=%d %s" % (len(plist), hid, drw, len(bad), bad[:12]))
    return (hid, drw)


def cls(cid, title, plist):
    for src, label in (("tag", "tag, build record"), ("gh", "runtime game-hidden"),
                       ("eh", "runtime editor-hidden")):
        r = judge("%s %s" % (cid, title), plist, src, label)
        if r is not None:
            COUNT_ROWS.append((cid, title, label, r[0], r[1]))


# ---------- overhead (C10) ----------

def overhead_check(pieces, rooms, halls):
    s = (CAM[2] - PLANE_Z) / PX_HALF_W  # world units per pixel (90-degree horizontal FOV, camera-to-plane distance)

    def proj(x, y):
        return (PX_HALF_W + (y - CAM[1]) / s, PX_HALF_H - (x - CAM[0]) / s)

    def unproj(px, py):
        return (CAM[0] + (PX_HALF_H - py) * s, CAM[1] + (px - PX_HALF_W) * s)

    x0 = CAM[0] + (PX_HALF_H - HOLE_PX[3]) * s
    x1 = CAM[0] + (PX_HALF_H - HOLE_PX[2]) * s
    y0 = CAM[1] + (HOLE_PX[0] - PX_HALF_W) * s
    y1 = CAM[1] + (HOLE_PX[1] - PX_HALF_W) * s
    hole = (x0, x1, y0, y1)
    spot_px = (HOLE_PX[0] + HOLE_PX[1]) / 2.0
    spot_py = (HOLE_PX[2] + HOLE_PX[3]) / 2.0
    spot = unproj(spot_px, spot_py)
    log("INFO C10 units per pixel %.4f; hole (from picture, by eye) px x %d..%d y %d..%d -> world X %.1f..%.1f Y %.1f..%.1f"
        % (s, HOLE_PX[0], HOLE_PX[1], HOLE_PX[2], HOLE_PX[3], x0, x1, y0, y1))
    log("INFO C10 spot centre px (%.0f, %.0f) -> world X=%.2f Y=%.2f" % (spot_px, spot_py, spot[0], spot[1]))
    own = owner_of(spot[0], spot[1], rooms, halls)
    log("INFO C10 room or hall whose rectangle contains the spot: %s" % (own if own else "none"))
    for r in rooms:
        c = centre(r["rect"])
        px, py = proj(c[0], c[1])
        log("INFO C10 projection %s centre X=%.0f Y=%.0f -> px (%.0f, %.0f); hidden=%s"
            % (r["id"], c[0], c[1], px, py, r["hidden"]))
    rooms_hit = [r["id"] for r in rooms if overlaps(r["rect"], hole)]
    halls_hit = [h["id"] for h in halls if overlaps(h["rect"], hole)]
    piece_hit = []
    for p in pieces:
        box = (p["ox"] - p["ex"], p["ox"] + p["ex"], p["oy"] - p["ey"], p["oy"] + p["ey"])
        if overlaps(box, hole):
            piece_hit.append("%s:%s" % (p["kind"], p["name"]))
    log("INFO C10 rooms overlapping the hole: %s; halls: %s; shell pieces: %d %s"
        % (rooms_hit, halls_hit, len(piece_hit), piece_hit[:10]))
    check("C10 overhead sky gap: no room, hall or shell piece overlaps the gap rectangle",
          not rooms_hit and not halls_hit and not piece_hit,
          "rooms=%s halls=%s pieces=%d" % (rooms_hit, halls_hit, len(piece_hit)))


# ---------- main checks ----------

def run_checks(actor, before_names):
    actor.build_floor()
    attached = list(actor.get_attached_actors())
    att = {}
    for p in attached:
        t = dd_type(p)
        if t is not None:
            att[t] = att.get(t, 0) + 1
    log("INFO C7 attached pieces=%d by DDType: %s" % (len(attached), " ".join(
        "%s=%d" % (t, att.get(t, 0)) for t in SHELL_TYPES)))
    new, cur = new_shell(before_names)
    log("INFO C7 world-iterated shell pieces: " + counts_text(new))
    for t in SHELL_TYPES:
        check("C7 %s count: world %d, attached %d, baseline %d" % (t, len(new[t]), att.get(t, 0), BASELINE[t]),
              len(new[t]) == BASELINE[t] and att.get(t, 0) == BASELINE[t])

    data = load_map()
    rooms, halls, ops, hidden_ids = build_model(data)
    rooms_by = dict((r["id"], r) for r in rooms)
    halls_by = dict((h["id"], h) for h in halls)
    log("INFO model hidden ids (JSON hidden flag plus CD-103): %s" % ", ".join(sorted(hidden_ids)))
    log("INFO model rooms=%d halls=%d" % (len(rooms), len(halls)))
    for h in halls:
        log("INFO model hall %s %s -> %s X %.0f..%.0f Y %.0f..%.0f hidden(H2)=%s door=%s" % (
            h["id"], h["ends"][0], h["ends"][1], h["rect"][0], h["rect"][1], h["rect"][2], h["rect"][3],
            h["hidden"], h["door"]))

    pieces = []
    for t in SHELL_TYPES:
        for a in new[t]:
            pieces.append(piece_record(a, t))
    if not pieces:
        check("C0 shell pieces present after build", False, "none")
        return
    for p in pieces:
        p["exp"], p["why"] = expect(p, rooms, halls, ops, rooms_by, halls_by)
    unmatched = [p["name"] for p in pieces if p["exp"] is None]
    log("INFO unmatched pieces (no room, hall or side owner): %d %s" % (len(unmatched), unmatched[:20]))
    log("INFO tag-hidden pieces in world: %d of %d" % (sum(1 for p in pieces if p["tag_hidden"]), len(pieces)))

    gh_name, gh_fn = pick_reader("game-hidden", VIS_GAME, pieces[0]["a"])
    eh_name, eh_fn = pick_reader("editor-hidden", VIS_EDITOR, pieces[0]["a"])
    names = [n for n in dir(pieces[0]["a"]) if "hidden" in n.lower()]
    log("INFO attribute names containing 'hidden' on %s: %s" % (pieces[0]["name"], ", ".join(names)))
    TRIED["gh"] = "; ".join(n for n, _ in VIS_GAME)
    TRIED["eh"] = "; ".join(n for n, _ in VIS_EDITOR)
    if gh_fn is not None:
        nf, first = read_flags(pieces, gh_fn, "gh")
        READ_OK["gh"] = nf == 0
        log("INFO game-hidden read via %s: failures %d %s" % (gh_name, nf, first))
    if eh_fn is not None:
        nf, first = read_flags(pieces, eh_fn, "eh")
        READ_OK["eh"] = nf == 0
        log("INFO editor-hidden read via %s: failures %d %s" % (eh_name, nf, first))

    if READ_OK["gh"]:
        dis = [p["name"] for p in pieces if p["gh"] != p["tag_hidden"]]
        check("C1-C3 build tag DDHidden agrees with runtime game-hidden on every shell piece",
              not dis, "disagree=%d %s" % (len(dis), dis[:10]))

    floor_rooms = [p for p in pieces if p["kind"] == "floor" and p["owner"] and p["owner"][0] == "room"]
    floor_halls = [p for p in pieces if p["kind"] == "floor" and p["owner"] and p["owner"][0] == "hall"]
    ceil_rooms = [p for p in pieces if p["kind"] == "ceiling" and p["owner"] and p["owner"][0] == "room"]
    ceil_halls = [p for p in pieces if p["kind"] == "ceiling" and p["owner"] and p["owner"][0] == "hall"]
    torches = [p for p in pieces if p["kind"] == "torch"]
    tlights = [p for p in pieces if p["kind"] == "torch_light"]
    walls = [p for p in pieces if p["kind"] == "wall"]
    doors = [p for p in pieces if p["kind"] == "storeroom_door"]

    # C1
    per_room = {}
    for p in floor_rooms:
        per_room[p["owner"][1]] = per_room.get(p["owner"][1], 0) + 1
    check("C1 one floor piece per room (16 room floors)", len(floor_rooms) == 16 and all(v == 1 for v in per_room.values()),
          "room_floors=%d per_room=%s" % (len(floor_rooms), sorted(per_room.items())[:20]))
    cls("C1", "room floors (new_room, hidden_cache hidden; other rooms drawn)", floor_rooms)

    # C2
    cls("C2", "torch brackets and glows (T1 drawn beside visible room or visible neighbour opening; T2 hidden)", torches)
    cls("C2", "torch lights (T1, T2)", tlights)
    t1_cases = [p for p in torches + tlights if p["rooms_adj"] and any(not rooms_by[r]["hidden"] for r in p["rooms_adj"])
                and any(rooms_by[r]["hidden"] for r in p["rooms_adj"])]
    log("INFO C2 torches adjacent to both a visible and a hidden room: %d" % len(t1_cases))
    nb_cases = [p for p in torches + tlights if p["rooms_adj"] and all(rooms_by[r]["hidden"] for r in p["rooms_adj"])
                and any(not halls_by[h]["hidden"] for h in p["halls_adj"])]
    log("INFO C2 torches on hidden room sides whose neighbour opening leads to a visible hall (T1 via opening): %d %s"
        % (len(nb_cases), [p["name"] for p in nb_cases][:12]))

    # C3
    cls("C3", "walls (hidden only when every adjacent room and hall is hidden)", walls)

    # C4
    cls("C4", "storeroom door (drawn; no concealment rule)", doors)
    e16_touch = [p for p in pieces if "e16" in p["halls_adj"]]
    cls("C4", "pieces at the e16 opening (walls and torches; hidden, both ends hidden)", e16_touch)
    for eid in ("e09", "e13", "e16"):
        touch = [p for p in pieces if eid in p["halls_adj"]]
        log("INFO C4 %s opening: %d touching walls and torches; kinds %s; tag-hidden %s; expected hidden %s"
            % (eid, len(touch), sorted(set(p["kind"] for p in touch)), [p["tag_hidden"] for p in touch][:12],
               [p["exp"] for p in touch][:12]))
    log("INFO C4 e09 secret door: the build has no door piece for e09 (only storeroom_door is a door type); the e09 opening"
        " is a hall floor plus flanking walls, see C5 and C3")

    # C5
    cls("C5", "hall floors (H2: e16 hidden; H1: e09 and e13 drawn; others drawn)", floor_halls)
    for h in halls:
        if h["id"] in ("e09", "e13", "e16"):
            log("INFO C5 hall %s ends %s -> %s hidden(H2)=%s: floor pieces %d" % (
                h["id"], h["ends"][0], h["ends"][1], h["hidden"],
                len([p for p in floor_halls if p["owner"][1] == h["id"]])))

    # C6
    check("C6 ceiling count over rooms: 16, one per room", len(ceil_rooms) == 16 and len(set(p["owner"][1] for p in ceil_rooms)) == 16,
          "room_ceilings=%d" % len(ceil_rooms))
    cls("C6", "ceilings over rooms (drawn, including over hidden rooms; CD-97)", ceil_rooms)
    log("INFO C6 hall ceiling pieces: %d (CD-100, CD-107: halls roofed by neighbours; not counted as missing)" % len(ceil_halls))

    # C9
    for p in ceil_rooms:
        if rooms_by[p["owner"][1]]["hidden"]:
            log("INFO C9 roof over hidden room %s: tag-hidden=%s runtime-hidden(game)=%s bottom=%.2f top=%.2f; "
                "walls of this room top +60 (known limit, CD-105)" % (
                    p["owner"][1], p["tag_hidden"], p["gh"], p["oz"] - p["ez"], p["oz"] + p["ez"]))

    # Editor-hidden (CD-102): every shell piece
    if READ_OK["eh"]:
        cls("CD-102", "all shell pieces: editor-hidden equals expectation", pieces)
    else:
        not_run("CD-102 all shell pieces: editor-hidden", "no editor visibility read available; tried: %s" % TRIED["eh"],
                "Software Engineer (build or read API)")

    # Count table note for the report
    for row in COUNT_ROWS:
        log("COUNT %s | %s | %s | hidden=%d drawn=%d" % (row[0], row[1], row[2], row[3], row[4]))

    # C10
    overhead_check(pieces, rooms, halls)


def test_concealment():
    before_list = level_actors()
    before_names = set(a.get_name() for a in before_list if dd_type(a) in SHELL_TYPES)
    pre, _ = new_shell(before_names)
    log("INFO world shell before build (should be 0): " + counts_text(pre))
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actor = sub.spawn_actor_from_class(unreal.DDFloorMapActor, unreal.Vector(0, 0, 0))
    check("Spawn DDFloorMapActor", actor is not None)
    if actor is None:
        return
    try:
        section("concealment checks C1 to C7, C9, C10", lambda: run_checks(actor, before_names))
    finally:
        actor.clear_floor()
        after, _ = new_shell(before_names)
        remaining = dict((t, len(after[t])) for t in SHELL_TYPES)
        check("Cleanup: ClearFloor removes shell pieces (all six tags back to 0)",
              all(v == 0 for v in remaining.values()), "remaining=%s" % remaining)


def main():
    section("concealment checks", test_concealment)
    not_run("C8 RevealPieces", "not called (CD-104: RevealPieces is not wired; the reveal key 'hidden_cache' is not connected)",
            "UI/UX Designer and Producer (CD-104)")
    log("NOT RUN count: %d" % nrun)
    log("DONE: %d failure(s)" % fails)


try:
    main()
finally:
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
