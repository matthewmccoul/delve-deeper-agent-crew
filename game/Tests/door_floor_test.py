# T004 door part A read-back test. Builds floor1_map_squares.json in the editor, then:
#  1. STATIC floor check: for every room and every hall, sample points and classify each as
#     "solid" (covered by a collidable floor piece with margin), "seam" (covered only where two pieces touch)
#     or "miss" (no collidable floor). Expected: no misses, no seams.
#  2. Line traces straight down at hall points (Pawn profile), gated by a positive control on a hall centre point.
#     If the positive control does not hit, the trace results are marked NOT VALID and are not counted.
#  3. Counts DDWallPart:lintel pieces and compares each with the opening it covers. Expected: one lintel per cut
#     opening per room side; the town entrance outer side (side 0) gets none.
# Read-back only: no test hooks in game code. Writes Tests/door_floor_result.txt.
import json
import os
import traceback
from collections import Counter

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "door_floor_result.txt")
MAP = "floor1_map_squares.json"
MAP_PATH = os.path.join(HERE, "..", "Plugins", "DelveDeeperContent", "Content", "Data", MAP)
PITCH = 800.0        # ddsquare_layout.h
ROOM = 700.0         # ddsquare_layout.h
THICK = 50.0         # WALL_THICKNESS (ddfloor_geom.h)
WALL_TOP = 410.0     # WALL_TOP_Z
SLAB_TOP = 10.0      # SLAB_TOP_Z
STRIP_TOP = 9.75     # T004 part C: hall strip top (Z scale 0.195 in DDFloorMapActor.cpp), 0.25 under the slab top
DOOR_HEIGHT = 200.0  # DOOR_HEIGHT (ddfloor_geom.h)
GROW = 2.0           # PieceGrow
TRACE_TOP = 200.0
TRACE_BOTTOM = -200.0
TRACE_HIT_Z = SLAB_TOP
lines = []


def log(msg):
    lines.append(str(msg))
    unreal.log("[DDDOOR] " + str(msg))


def fmt_box(b):
    return "X %.1f..%.1f Y %.1f..%.1f Z %.1f..%.1f" % b


def has_tag(p, name):
    return any(str(t) == name for t in p.tags)


def tag_value(p, prefix):
    for t in p.tags:
        s = str(t)
        if s.startswith(prefix):
            return s[len(prefix):]
    return None


def rect_of(p):
    o, e = p.get_actor_bounds(False)
    return (round(o.x - e.x, 1), round(o.x + e.x, 1), round(o.y - e.y, 1), round(o.y + e.y, 1),
            round(o.z - e.z, 1), round(o.z + e.z, 1))


def owned_pieces(actor):
    found = {}
    for p in actor.get_attached_actors():
        found[p.get_name()] = p
    try:
        for p in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
            try:
                owner = p.get_owner()
                if owner is not None and owner.get_name() == actor.get_name():
                    found[p.get_name()] = p
            except Exception:
                pass
    except Exception as ex:
        log("level actor walk failed: %s" % ex)
    return list(found.values())


# ---- map geometry (same rules as ddsquare_layout.h and the wall test) ----

def load_map():
    with open(MAP_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    nodes = {n["id"]: n for n in data.get("nodes", [])}
    return nodes, data.get("edges", [])


def span(n):
    return int(n.get("span_x", 1)), int(n.get("span_y", 1))


def host_of(nodes, n):
    if n.get("inside_room"):
        return nodes.get(n["inside_room"], n)
    return n


def room_rect(n):
    sx, sy = span(n)
    x, y = n["x"], n["y"]
    return {"x0": x * PITCH - ROOM / 2, "x1": (x + sx - 1) * PITCH + ROOM / 2,
            "y0": y * PITCH - ROOM / 2, "y1": (y + sy - 1) * PITCH + ROOM / 2}


def find_hall_cells(a, b):
    asx, asy = span(a)
    bsx, bsy = span(b)
    for ya in range(a["y"], a["y"] + asy):
        for xa in range(a["x"], a["x"] + asx):
            for yb in range(b["y"], b["y"] + bsy):
                for xb in range(b["x"], b["x"] + bsx):
                    if abs(xa - xb) + abs(ya - yb) == 1:
                        return (xa, ya), (xb, yb)
    return None


def hall_rect(ca, cb):
    cx = (ca[0] + cb[0]) * 0.5 * PITCH
    cy = (ca[1] + cb[1]) * 0.5 * PITCH
    if ca[1] == cb[1]:
        ext_x, ext_y = 100.0, 200.0
    else:
        ext_x, ext_y = 200.0, 100.0
    return {"x0": cx - ext_x / 2, "x1": cx + ext_x / 2, "y0": cy - ext_y / 2, "y1": cy + ext_y / 2}


def openings(nodes, edges):
    """Opening spans per room per side, as the walls spawner cuts them (DDFloorMapActor.cpp MakeGap)."""
    opens = {}
    for n in nodes.values():
        if not n.get("inside_room"):
            opens[n["id"]] = {0: [], 1: [], 2: [], 3: []}
    halls = []
    for e in edges:
        a = host_of(nodes, nodes[e["from"]])
        b = host_of(nodes, nodes[e["to"]])
        cells = find_hall_cells(a, b)
        if cells is None:
            log("NO HALL CELLS for edge %s" % e["id"])
            continue
        h = hall_rect(*cells)
        halls.append((e["id"], h))
        cx = (h["x0"] + h["x1"]) * 0.5
        cy = (h["y0"] + h["y1"]) * 0.5
        for host in (a, b):
            if host.get("inside_room") or host["id"] not in opens:
                continue
            r = room_rect(host)
            o = opens[host["id"]]
            if cy >= r["y1"]:
                o[1].append((h["x0"], h["x1"]))
            elif cy <= r["y0"]:
                o[0].append((h["x0"], h["x1"]))
            elif cx >= r["x1"]:
                o[3].append((h["y0"], h["y1"]))
            elif cx <= r["x0"]:
                o[2].append((h["y0"], h["y1"]))
    return opens, halls


def expected_lintels(nodes, opens, ox, oy, oz):
    """One expected lintel box per cut opening per room side (town entrance side 0 excluded), grown by GROW."""
    out = []
    for rid, o in opens.items():
        r = room_rect(nodes[rid])
        for side in range(4):
            if rid == "town_entrance" and side == 0:
                continue
            for lo, hi in sorted(o[side]):
                if side == 0:
                    b = (lo, hi, r["y0"] - THICK, r["y0"])
                elif side == 1:
                    b = (lo, hi, r["y1"], r["y1"] + THICK)
                elif side == 2:
                    b = (r["x0"] - THICK, r["x0"], lo, hi)
                else:
                    b = (r["x1"], r["x1"] + THICK, lo, hi)
                box = (b[0] - GROW + ox, b[1] + GROW + ox, b[2] - GROW + oy, b[3] + GROW + oy,
                       SLAB_TOP + DOOR_HEIGHT - GROW + oz, WALL_TOP + GROW + oz)
                out.append({"room": rid, "side": side, "box": tuple(round(v, 1) for v in box)})
    return out


def hall_points(h):
    """Sample points for one hall: travel axis is the short side (the cell-to-cell direction)."""
    x0, x1, y0, y1 = h["x0"], h["x1"], h["y0"], h["y1"]
    if (x1 - x0) < (y1 - y0):
        t0, t1, w0, w1 = x0, x1, y0, y1

        def xy(t, w):
            return (t, w)
    else:
        t0, t1, w0, w1 = y0, y1, x0, x1

        def xy(t, w):
            return (w, t)
    tm = (t0 + t1) * 0.5
    wm = (w0 + w1) * 0.5
    pts = []
    for label, t in (("seam_start", t0), ("near_start", t0 + 1), ("quarter", t0 + 25), ("mid", tm),
                     ("three_quarter", t1 - 25), ("near_end", t1 - 1), ("seam_end", t1)):
        pts.append(("centre " + label,) + xy(t, wm))
    for label, w in (("edge_low", w0 + 5), ("across_low", wm - 50), ("across_high", wm + 50), ("edge_high", w1 - 5)):
        pts.append(("across " + label,) + xy(tm, w))
    for label, t in (("seam_start", t0), ("seam_end", t1)):
        for wlabel, w in (("low", w0 + 5), ("high", w1 - 5)):
            pts.append(("corner %s %s" % (label, wlabel),) + xy(t, w))
    return pts


def room_points(r):
    """Sample points for one room: centre, edge midpoints and corners, inset 5 from the walls."""
    xm = (r["x0"] + r["x1"]) * 0.5
    ym = (r["y0"] + r["y1"]) * 0.5
    return [("centre", xm, ym), ("west mid", r["x0"] + 5, ym), ("east mid", r["x1"] - 5, ym),
            ("south mid", xm, r["y0"] + 5), ("north mid", xm, r["y1"] - 5),
            ("corner sw", r["x0"] + 5, r["y0"] + 5), ("corner se", r["x1"] - 5, r["y0"] + 5),
            ("corner nw", r["x0"] + 5, r["y1"] - 5), ("corner ne", r["x1"] - 5, r["y1"] - 5)]


# ---- editor trace ----

def editor_world():
    try:
        return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    except Exception:
        return unreal.EditorLevelLibrary.get_editor_world()


def trace_down(world, x, y):
    """Returns (status, z, who) for a straight-down Pawn-profile line trace at (x, y), complex off.
    status is NORESULT when the binding gives nothing, MISS when nothing blocks, HIT otherwise."""
    start = unreal.Vector(x, y, TRACE_TOP)
    end = unreal.Vector(x, y, TRACE_BOTTOM)
    res = unreal.SystemLibrary.line_trace_single_by_profile(world, start, end, "Pawn", False, [],
                                                            unreal.DrawDebugTrace.NONE, True)
    if not hasattr(trace_down, "logged"):
        trace_down.logged = True
        log("TRACE RAW RETURN type=%s repr=%s" % (type(res).__name__, repr(res)[:300]))
    if res is None:
        return "NORESULT", None, None
    if isinstance(res, tuple):
        flag = bool(res[0])
        hit = res[-1]
    else:
        hit = res
        try:
            flag = bool(hit.get_editor_property("blocking_hit"))
        except Exception:
            flag = bool(getattr(hit, "blocking_hit", False))
    if not flag:
        return "MISS", None, None
    z = None
    who = None
    for prop in ("impact_point", "location", "ImpactPoint", "Location"):
        try:
            z = getattr(hit, prop).z
            break
        except Exception:
            z = None
    try:
        owner = hit.get_editor_property("component").get_owner()
        who = owner.get_name()
    except Exception:
        who = None
    return "HIT", z, who


def piece_bounds(p):
    origin, extent = p.get_actor_bounds(False)
    return origin.x, origin.y, origin.z, extent.x, extent.y, extent.z


def collision_text(p):
    try:
        comp = p.get_component_by_class(unreal.StaticMeshComponent)
        return "%s/%s" % (comp.get_collision_profile_name(), comp.get_collision_enabled())
    except Exception as ex:
        return "unreadable (%s)" % str(ex)[:60]


def classify(floors, X, Y):
    """'solid': a collidable floor piece covers the point by at least 0.5 inside its edge.
    'seam': only pieces that touch at the point cover it (a trace can slip between them).
    'miss': no collidable floor piece covers the point at floor level."""
    loose = False
    strict = False
    for bx, by, bz, ex, ey, ez in floors:
        if abs(X - bx) <= ex + 0.5 and abs(Y - by) <= ey + 0.5 and bz + ez >= 9.0 and bz - ez <= 11.0:
            loose = True
            if abs(X - bx) <= ex - 0.5 and abs(Y - by) <= ey - 0.5:
                strict = True
    if strict:
        return "solid"
    if loose:
        return "seam"
    return "miss"


def static_floor_check(pieces, halls, nodes, ox, oy):
    floors_all = [p for p in pieces if has_tag(p, "DDType:floor") or has_tag(p, "DDSurface:floor")]
    col = Counter()
    floors = []
    for p in floors_all:
        c = collision_text(p)
        col[c] += 1
        if "NoCollision" not in c:
            floors.append(piece_bounds(p))
    rooms = [n for n in nodes.values() if not n.get("inside_room")]
    log("STATIC FLOOR PIECES: %d (expected %d = %d rooms + %d halls)"
        % (len(floors_all), len(rooms) + len(halls), len(rooms), len(halls)))
    for k, v in col.most_common(8):
        log("STATIC FLOOR PIECE collision %s: %d" % (k, v))
    result = {"hall_miss": [], "hall_seam": [], "room_miss": [], "room_seam": []}
    for hid, h in halls:
        for label, x, y in hall_points(h):
            c = classify(floors, x + ox, y + oy)
            if c == "miss":
                result["hall_miss"].append((hid, label))
                log("STATIC MISS hall %s %s at X %.1f Y %.1f" % (hid, label, x + ox, y + oy))
            elif c == "seam":
                result["hall_seam"].append((hid, label))
                log("STATIC SEAM hall %s %s at X %.1f Y %.1f (covered only at touching faces)"
                    % (hid, label, x + ox, y + oy))
    for n in rooms:
        r = room_rect(n)
        for label, x, y in room_points(r):
            c = classify(floors, x + ox, y + oy)
            if c == "miss":
                result["room_miss"].append((n["id"], label))
                log("STATIC MISS room %s %s at X %.1f Y %.1f" % (n["id"], label, x + ox, y + oy))
            elif c == "seam":
                result["room_seam"].append((n["id"], label))
                log("STATIC SEAM room %s %s at X %.1f Y %.1f" % (n["id"], label, x + ox, y + oy))
    log("STATIC FLOOR CHECK: hall points %d, misses %d, seams %d; room points %d, misses %d, seams %d"
        % (sum(len(hall_points(h)) for _, h in halls), len(result["hall_miss"]), len(result["hall_seam"]),
           sum(len(room_points(room_rect(n))) for n in rooms), len(result["room_miss"]), len(result["room_seam"])))
    return result


def run_traces(world, halls, ox, oy):
    """Returns (valid, miss list). Valid only when the positive control on a hall centre point hits the floor."""
    first_hid, first_h = halls[0]
    lab, fx, fy = [p for p in hall_points(first_h) if p[0] == "centre mid"][0]
    st, cz, cwho = trace_down(world, fx + ox, fy + oy)
    log("TRACE POSITIVE CONTROL hall %s %s at X %.1f Y %.1f: %s z=%s owner=%s (expected HIT near z %.0f)"
        % (first_hid, lab, fx + ox, fy + oy, st, cz, cwho, TRACE_HIT_Z))
    st2, _, _ = trace_down(world, 99999.0, 99999.0)
    log("TRACE CONTROL in empty space at X 99999 Y 99999: %s (expected MISS)" % st2)
    if st != "HIT" or st2 != "MISS":
        log("TRACE RESULTS NOT VALID: positive or negative control failed; no hall trace counted (NOT RUN)")
        return False, []
    miss_here = []
    total = 0
    off_level = 0
    owners = Counter()
    for hid, h in halls:
        for label, x, y in hall_points(h):
            total += 1
            st, z, who = trace_down(world, x + ox, y + oy)
            if st == "MISS":
                miss_here.append((hid, label, x, y))
                log("TRACE MISS hall %s %s at X %.1f Y %.1f (no floor below)" % (hid, label, x + ox, y + oy))
            elif st == "HIT":
                owners[str(who)] += 1
                # Hall points hit the strip top (9.75); points in the slab overlap hit the slab top (10).
                if z is not None and min(abs(z - SLAB_TOP), abs(z - STRIP_TOP)) > 0.3:
                    off_level += 1
                    log("TRACE OFF-LEVEL hall %s %s at X %.1f Y %.1f hit Z %.1f owner %s"
                        % (hid, label, x + ox, y + oy, z, who))
    log("TRACE POINTS: %d over %d halls; MISSES: %d (expected 0); off-level hits: %d"
        % (total, len(halls), len(miss_here), off_level))
    for k, v in owners.most_common(8):
        log("TRACE hit owner %s: %d" % (k, v))
    return True, miss_here


def main():
    nodes, edges = load_map()
    opens, halls = openings(nodes, edges)
    n_open = sum(len(o[s]) for rid, o in opens.items() for s in range(4)
                 if not (rid == "town_entrance" and s == 0))
    log("MAP %s: nodes=%d (rooms %d, inside-room nodes %d) edges=%d halls=%d; cut openings (town entrance outer side excluded)=%d"
        % (MAP, len(nodes), len(opens), len(nodes) - len(opens), len(edges), len(halls), n_open))

    log_path = None
    start = 0
    try:
        log_path = os.path.join(unreal.Paths.project_log_dir(), "DelveDeeperTest.log")
        start = os.path.getsize(log_path) if os.path.exists(log_path) else 0
    except Exception:
        log_path = None

    actor = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(
        unreal.DDFloorMapActor, unreal.Vector(0, 0, 0))
    actor.set_editor_property("map_file", MAP)
    actor.build_floor()
    org = actor.get_actor_location()
    ox, oy, oz = org.x, org.y, org.z
    log("actor origin X %.1f Y %.1f Z %.1f" % (ox, oy, oz))

    pieces = owned_pieces(actor)
    lintels = [p for p in pieces if has_tag(p, "DDWallPart:lintel")]
    log("owned pieces: %d; DDWallPart:lintel: %d (expected %d)" % (len(pieces), len(lintels), n_open))
    static = static_floor_check(pieces, halls, nodes, ox, oy)

    world = editor_world()
    trace_valid, trace_misses = run_traces(world, halls, ox, oy)

    expected = expected_lintels(nodes, opens, ox, oy, oz)
    exp_count = Counter(tuple(int(round(v)) for v in e["box"]) for e in expected)
    got = []
    for p in lintels:
        rc = rect_of(p)
        got.append(rc)
        log("LINTEL side %s room %s: %s" % (tag_value(p, "DDWallSide:"), tag_value(p, "DDWallRoom:"),
                                           fmt_box(rc)))
    got_count = Counter(tuple(int(round(v)) for v in rc) for rc in got)
    matched = sum((got_count & exp_count).values())
    extra = sum((got_count - exp_count).values())
    missing = sum((exp_count - got_count).values())
    log("LINTEL MATCH: %d of expected %d; not expected %d; expected but absent %d"
        % (matched, len(expected), extra, missing))
    for e in expected:
        if tuple(int(round(v)) for v in e["box"]) not in got_count:
            log("LINTEL ABSENT room %s side %d expected %s" % (e["room"], e["side"], fmt_box(e["box"])))

    problems = []
    if log_path and os.path.exists(log_path):
        with open(log_path, "rb") as f:
            f.seek(start)
            text = f.read().decode("utf-8", errors="replace")
        problems = [l.strip() for l in text.splitlines() if "Build Floor problem" in l]
    log("Build Floor problem lines since start: %d" % len(problems))
    for pr in problems[:10]:
        log("PROBLEM " + pr)

    actor.clear_floor()
    try:
        unreal.get_editor_subsystem(unreal.EditorActorSubsystem).destroy_actor(actor)
    except Exception as ex:
        log("destroy_actor: %s" % ex)

    floor_ok = (not static["hall_miss"] and not static["hall_seam"] and not static["room_miss"]
                and not static["room_seam"])
    trace_ok = (not trace_valid) or not trace_misses
    lintel_ok = len(lintels) == len(expected) and matched == len(expected) and extra == 0 and missing == 0
    verdict = floor_ok and trace_ok and lintel_ok and not problems
    log("DOOR FLOOR TEST: %s (floor %s; traces %s; lintels %s)"
        % ("PASS" if verdict else "DIFFERS", "ok" if floor_ok else "DIFFERS",
           ("ok" if trace_ok else "DIFFERS") if trace_valid else "NOT RUN",
           "ok" if lintel_ok else "DIFFERS"))


try:
    main()
except Exception:
    log("RAISED " + traceback.format_exc())
log("DONE")
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
