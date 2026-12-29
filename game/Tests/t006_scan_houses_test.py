# T006 QA dungeon test (brief T006-qa-dungeon-2, points 1 to 4), in play in DemoLevel, one editor run, under 40 s.
# Reading: profile Pawn only. Each trace is read through HitResult.to_tuple() (fallback GameplayStatics.break_hit_result).
#   The tuple layout is not assumed: the blocking flag is the first item, the impact point is the second Vector, the
#   hit actor is the first Actor. The first trace (straight down at the player's start) is written whole as a raw result;
#   if it gives no floor the script stops as a broken script.
# 1. Doors: the layout door ids against the door actors (ids compared without the "door_" prefix); each door: floor both
#    sides, walls both sides, opening clear, centre at floor height; 120 cm passage before and behind on three lines
#    across the opening (door actors ignored, i.e. open); other leaves and door_ models within 150 cm; door models on
#    actors that are not doors (strays).
# 2. Floor and ceiling on a 100 cm grid within 600 cm of every layout piece: holes listed.
# 3. Reachability from the town-side spawn over the walkable grid; door actors treated as open; each layout node is
#    reached or not; the blocking actors on the edges into unreached nodes are named.
# 4. Creatures (layout kind figure): on floor, out of solid, out of a doorway, at start and 30 s (game clock) later.
#    NOT RUN here: in its own room (the layout has no room extents).
# Torch holders (old point 5) are not in this script: done. Traces and teleports only; no pictures from this script.
# Deletes its old result first; writes the result after every line.
import collections
import json
import math
import os
import time
import traceback
from collections import deque

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_scan_houses_result.txt")
LAYOUT = os.path.normpath(os.path.join(HERE, "..", "Plugins", "DelveDeeperContent", "Content", "Data", "dungeon_layout.json"))
DUNGEON = "DemoLevel"
DUNGEON_ASSET = "/Game/Maps/TownLevel"
GUARD_WALL_S = 40.0                          # counted from the first tick in play; the wrapper holds the window 45 s
FLOOR_TOP_Z = 10.0
FLOOR_TOL = 15.0
WALL_EYE_Z = 150.0
FACE_OFFSET = 20.0
FLOOR_OFFSET = 47.5
PASS_CM = 120.0
JAMB_MIN = 40.0
JAMB_MAX = 110.0
LEAF_NEAR_CM = 150.0
EXPECT_DOORS = 82
SPAWN = (5600.0, 0.0)
DOORWAY = (5600.0, -350.0)
GRID = 100.0
REGION_R = 600.0
PAUSE_OPS = 400
CREATURE_GAP_S = 30.0
DOORWAY_CM = 90.0
PROFILE = ("profile", "Pawn")

lines = []
checks = []
S = {"gen": None, "cur": None, "elapsed": 0.0, "handle": None, "done": False, "t0_wall": 0.0, "game_t": 0.0,
     "world": None, "prof": PROFILE, "ign_base": [], "ign_pass": [], "ops": 0, "pawn": None,
     "creature_t0": None, "creature_t1": None, "creatures": [], "layout": None, "walk": set(),
     "door_actors": [], "door_xy": [], "doors": []}


def write_result():
    try:
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as ex:
        unreal.log("[T006QA] could not write %s: %s" % (OUT, ex))


def say(msg):
    lines.append(str(msg))
    unreal.log("[T006QA] " + str(msg))
    write_result()


def check(label_text, ok, detail=""):
    checks.append((label_text, bool(ok)))
    say("CHECK %s: %s %s" % (label_text, "PASS" if ok else "FAIL", detail))


def get_world():
    try:
        return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    except Exception:
        return unreal.EditorLevelLibrary.get_game_world()


def map_name(world):
    try:
        return str(world.get_name()) if world else ""
    except Exception:
        return ""


def get_pawn(world):
    if world is None:
        return None
    try:
        return unreal.GameplayStatics.get_player_pawn(world, 0)
    except Exception:
        return None


def class_name(a):
    try:
        return a.get_class().get_name()
    except Exception:
        return ""


def label(a):
    if a is None:
        return "none"
    try:
        return "%s (%s)" % (a.get_name(), class_name(a))
    except Exception:
        return "unknown"


def loc(a):
    p = a.get_actor_location()
    return (p.x, p.y, p.z)


def V(p):
    return unreal.Vector(float(p[0]), float(p[1]), float(p[2]))


def is_floor_door(a):
    return class_name(a).endswith("FloorDoor")


def is_door_actor(a):
    c = class_name(a)
    return c.endswith("FloorDoor") or c.endswith("SceneDoor")


def tag_text(a, prefix):
    try:
        for t in a.tags:
            s = str(t)
            if s.startswith(prefix):
                return s[len(prefix):]
    except Exception:
        pass
    return ""


def norm_id(s):
    s = str(s).strip()
    return s[5:] if s.startswith("door_") else s


def pause():
    S["ops"] += 1
    return S["ops"] % PAUSE_OPS == 0


# ---- traces: profile Pawn, read through the tuple -----------------------------------------------------------------
def hit_tuple(h):
    try:
        return tuple(h.to_tuple())
    except Exception:
        pass
    try:
        return tuple(unreal.GameplayStatics.break_hit_result(h))
    except Exception:
        return None


def raw_text(t):
    out = []
    for x in t:
        if isinstance(x, unreal.Actor):
            out.append("Actor " + label(x))
        else:
            out.append("%s %s" % (type(x).__name__, str(x)))
    return " | ".join(out)


def parse_hit(h):
    t = hit_tuple(h)
    if t is None:
        raise RuntimeError("HitResult cannot be read: no to_tuple and no break_hit_result")
    vecs = [x for x in t if isinstance(x, unreal.Vector)]
    acts = [x for x in t if isinstance(x, unreal.Actor)]
    impact = vecs[1] if len(vecs) >= 2 else (vecs[0] if vecs else None)
    if impact is None:
        raise RuntimeError("HitResult tuple has no impact point: " + raw_text(t))
    return {"block": bool(t[0]), "xyz": (float(impact.x), float(impact.y), float(impact.z)),
            "actor": acts[0] if acts else None, "raw": t}


def read_trace(res):
    if isinstance(res, tuple) and len(res) >= 2 and isinstance(res[0], bool):
        if not res[0]:
            return None
        res = res[1]
    if res is None:
        return None
    h = parse_hit(res)
    return h if h["block"] else None


def trace(a, b, ignore=None):
    ign = S["ign_base"] if ignore is None else ignore
    res = unreal.SystemLibrary.line_trace_single_by_profile(S["world"], V(a), V(b), PROFILE[1], False, ign,
                                                            unreal.DrawDebugTrace.NONE, True)
    return read_trace(res)


def hit_xyz(h):
    return h["xyz"]


def label_hit(h):
    return label(h["actor"]) if h["actor"] is not None else "unknown actor"


def floor_z(x, y, ign=None, z0=250.0):
    h = trace((x, y, z0), (x, y, -100.0), ign)
    return None if h is None else hit_xyz(h)[2]


def ceiling_z(x, y):
    h = trace((x, y, 60.0), (x, y, 900.0))
    return None if h is None else hit_xyz(h)[2]


def in_solid(x, y, z=100.0, ign=None):
    # Eight horizontal rays of 60 cm from the point: six or more hits inside 60 cm means the point is in a wall or furniture.
    n = 0
    for k in range(8):
        ang = k * math.pi / 4.0
        h = trace((x, y, z), (x + 60.0 * math.cos(ang), y + 60.0 * math.sin(ang), z), ign)
        if h is not None:
            p = hit_xyz(h)
            if math.hypot(p[0] - x, p[1] - y) <= 60.0:
                n += 1
    return n >= 6


def at(c, W, L, w, l, z):
    return (c[0] + W[0] * w + L[0] * l, c[1] + W[1] * w + L[1] * l, z)


def read_door(c, W, L, ign):
    r = {}
    for name, s in (("front", FLOOR_OFFSET), ("behind", -FLOOR_OFFSET)):
        # Start at 120 cm, below the lintel and frame, so the trace is not already inside geometry at its start.
        h = trace(at(c, W, L, s, 0.0, 120.0), at(c, W, L, s, 0.0, -100.0), ign)
        r["floor_" + name] = None if h is None else hit_xyz(h)[2]
        r["floor_" + name + "_hit"] = None if h is None else label_hit(h)
    for side, sg in (("left", -1.0), ("right", 1.0)):
        a = at(c, W, L, FACE_OFFSET, 0.0, WALL_EYE_Z)
        b = at(c, W, L, FACE_OFFSET, sg * 90.0, WALL_EYE_Z)
        h = trace(a, b, ign)
        r["wall_" + side] = None if h is None else math.hypot(hit_xyz(h)[0] - a[0], hit_xyz(h)[1] - a[1])
    for name, w in (("front", FACE_OFFSET), ("behind", -FACE_OFFSET)):
        a = at(c, W, L, w, -50.0, WALL_EYE_Z)
        b = at(c, W, L, w, 50.0, WALL_EYE_Z)
        h = trace(a, b, ign)
        r["gap_" + name] = None if h is None else math.hypot(hit_xyz(h)[0] - a[0], hit_xyz(h)[1] - a[1])
    return r


def jambs_ok(r):
    for s in ("left", "right"):
        d = r["wall_" + s]
        if d is None or not (JAMB_MIN <= d <= JAMB_MAX):
            return False
    return True


def floors_ok(r):
    for s in ("front", "behind"):
        z = r["floor_" + s]
        if z is None or abs(z - FLOOR_TOP_Z) > FLOOR_TOL:
            return False
    return True


def fmt(v):
    return "none" if v is None else "%.1f" % v


def first_trace(pawn):
    # Point 0 (brief): one raw trace straight down at the player's start; whole tuple written; item places taken from it.
    p = loc(pawn)
    a = (p[0], p[1], p[2] + 50.0)
    b = (p[0], p[1], p[2] - 2000.0)
    say("FIRST TRACE (profile Pawn) straight down from the player's start (%.1f, %.1f, %.1f) to z %.1f"
        % (p[0], p[1], p[2], b[2]))
    res = unreal.SystemLibrary.line_trace_single_by_profile(S["world"], V(a), V(b), PROFILE[1], False, S["ign_base"],
                                                            unreal.DrawDebugTrace.NONE, True)
    items = list(res) if isinstance(res, tuple) else [res]
    say("RAW return: %s, %d item(s)" % (type(res).__name__, len(items)))
    for i, it in enumerate(items):
        if it is None:
            say("RAW item %d: None" % i)
            continue
        t = hit_tuple(it)
        if t is None:
            say("RAW item %d (%s): %s" % (i, type(it).__name__, str(it)))
        else:
            say("RAW item %d (%s), whole tuple of %d: %s" % (i, type(it).__name__, len(t), raw_text(t)))
    h = read_trace(res)
    if h is None:
        say("BROKEN SCRIPT: the first trace gives no blocking hit, so no reading below is a result. Stopped; correct the reading and rerun.")
        return False
    z = hit_xyz(h)[2]
    if abs(z - FLOOR_TOP_Z) > FLOOR_TOL:
        say("BROKEN SCRIPT: the first trace hit at z %.1f, not the floor (top %.0f). Stopped; correct the reading and rerun."
            % (z, FLOOR_TOP_Z))
        return False
    say("FIRST TRACE item places from the tuple: impact point (%.1f, %.1f, %.1f); hit actor %s; floor found"
        % (hit_xyz(h)[0], hit_xyz(h)[1], z, label_hit(h)))
    return True


def edge_ok_pawn_loc(pawn):
    return pawn is not None


def creature_state_floor(x, y):
    return floor_z(x, y)


def fix_pawn_ignore(pawn):
    S["ign_base"] = [pawn] if pawn is not None else []


def fix_ign_pass():
    S["ign_pass"] = S["ign_base"] + S["door_actors"]


# ---- point 4: creatures -------------------------------------------------------------------------------------------
def creature_pool(all_actors):
    pool = []
    words = ("monster", "creature", "bandit", "wraith", "mon_", "figure", "enemy", "skeleton")
    for a in all_actors:
        if S["pawn"] is not None and a.get_name() == S["pawn"].get_name():
            continue
        nm = (class_name(a) + " " + a.get_name()).lower()
        has_skel = False
        try:
            has_skel = len(a.get_components_by_class(unreal.SkeletalMeshComponent)) > 0
        except Exception:
            pass
        if has_skel or any(w in nm for w in words):
            pool.append(a)
    return pool


def creature_state(a, home):
    q = loc(a)
    # The creature itself is ignored, so its own capsule does not answer for the floor or for solid.
    ign = list(S["ign_base"]) + [a]
    fz = floor_z(q[0], q[1], ign)
    on_floor = fz is not None and abs(fz - FLOOR_TOP_Z) <= FLOOR_TOL
    solid = in_solid(q[0], q[1], 100.0, ign)
    door_d = min([math.hypot(q[0] - d[0], q[1] - d[1]) for d in S["door_xy"]] or [1e9])
    return {"pos": q, "fz": fz, "on_floor": on_floor, "solid": solid, "door_d": door_d,
            "home_d": math.hypot(q[0] - home[0], q[1] - home[1])}


def creature_first():
    world = S["world"]
    all_actors = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor))
    pool = creature_pool(all_actors)
    pieces = [p for p in (S["layout"] or {}).get("pieces", []) if p.get("kind") == "figure"]
    say("CREATURE pool %d actors; layout figure pieces %d" % (len(pool), len(pieces)))
    used = set()
    for p in pieces:
        pos = p.get("pos", [0, 0, 0])
        home = (float(pos[0]), float(pos[1]))
        best, bd = None, 1e12
        for a in pool:
            if a.get_name() in used:
                continue
            q = loc(a)
            d = math.hypot(q[0] - home[0], q[1] - home[1])
            if d < bd:
                best, bd = a, d
        if best is None or bd > 400.0:
            S["creatures"].append({"id": p.get("id"), "model": p.get("model"), "actor": None, "home": home})
            say("CREATURE %s (%s): no actor found within 400 cm of its layout spot (nearest %.0f cm)"
                % (p.get("id"), p.get("model"), bd))
            continue
        used.add(best.get_name())
        st = creature_state(best, home)
        S["creatures"].append({"id": p.get("id"), "model": p.get("model"), "actor": best, "home": home,
                               "start": st, "start_label": label(best)})
        say("CREATURE %s (%s) start: %s at (%.0f, %.0f, %.0f), %.0f cm from its spot; floor %s, on floor %s, "
            "in solid %s, doorway %s (door %.0f cm)"
            % (p.get("id"), p.get("model"), label(best), st["pos"][0], st["pos"][1], st["pos"][2], bd,
               fmt(st["fz"]), st["on_floor"], st["solid"], st["door_d"] < DOORWAY_CM, st["door_d"]))
    S["creature_t0"] = S["game_t"]


def creature_second():
    S["creature_t1"] = S["game_t"]
    rows = [c for c in S["creatures"] if c.get("actor") is not None]
    if not rows:
        say("NOT RUN - creatures 30 s reading: no creature actors were found at the start")
        return
    n_floor = n_solid = n_door = n_moved = n_far = 0
    for c in rows:
        a = c["actor"]
        try:
            st = creature_state(a, c["home"])
        except Exception:
            say("CREATURE %s 30 s reading failed:\n%s" % (c["id"], traceback.format_exc()))
            continue
        s0 = c["start"]
        moved = math.hypot(st["pos"][0] - s0["pos"][0], st["pos"][1] - s0["pos"][1])
        if moved > 1.0:
            n_moved += 1
        if st["home_d"] > 600.0:
            n_far += 1
        n_floor += 0 if st["on_floor"] else 1
        n_solid += 1 if st["solid"] else 0
        n_door += 1 if st["door_d"] < DOORWAY_CM else 0
        say("CREATURE %s at 30 s (game clock %.1f s): %s at (%.0f, %.0f, %.0f), moved %.0f cm since start, %.0f cm from its spot; "
            "floor %s, on floor %s, in solid %s, doorway %s"
            % (c["id"], S["game_t"], label(a), st["pos"][0], st["pos"][1], st["pos"][2], moved, st["home_d"], fmt(st["fz"]),
               st["on_floor"], st["solid"], st["door_d"] < DOORWAY_CM))
    say("CREATURE SUMMARY at 30 s: %d creatures, %d moved, %d more than 600 cm from their spot, %d off the floor, "
        "%d in solid, %d in a doorway" % (len(rows), n_moved, n_far, n_floor, n_solid, n_door))
    bad = [c["id"] for c in rows if not (c["start"]["on_floor"] and not c["start"]["solid"]
                                         and c["start"]["door_d"] >= DOORWAY_CM)]
    check("creatures start on the floor, out of walls, furniture and doorways", not bad,
          "not so: %s" % (", ".join(bad) if bad else "none"))
    bad2 = []
    for c in rows:
        try:
            st = creature_state(c["actor"], c["home"])
        except Exception:
            bad2.append(c["id"] + " (reading failed)")
            continue
        if not st["on_floor"] or st["solid"] or st["door_d"] < DOORWAY_CM:
            bad2.append(c["id"])
    check("creatures at 30 s on the floor, out of walls, furniture and doorways", not bad2,
          "not so: %s" % (", ".join(bad2) if bad2 else "none"))
    check("creatures stay within 600 cm of their spots at 30 s", n_far == 0, "%d beyond 600 cm" % n_far)


# ---- point 1: doors -----------------------------------------------------------------------------------------------
def door_model_scan(all_actors):
    out = []
    for a in all_actors:
        try:
            comps = a.get_components_by_class(unreal.StaticMeshComponent)
        except Exception:
            continue
        for c in comps:
            try:
                mesh = c.static_mesh
            except Exception:
                mesh = None
            if mesh is None:
                continue
            mname = str(mesh.get_name())
            if "door" not in mname.lower():
                continue
            p = c.get_world_location()
            out.append({"mesh": mname, "owner": a, "owner_label": label(a), "is_door": is_door_actor(a),
                        "loc": (p.x, p.y, p.z)})
    return out


def reading_count(doors):
    n_jamb = n_floor = n_both = 0
    for d in doors:
        r = read_door(d["c"], d["W"], d["L"], S["ign_base"])
        n_jamb += 1 if jambs_ok(r) else 0
        n_floor += 1 if floors_ok(r) else 0
        n_both += 1 if (jambs_ok(r) and floors_ok(r)) else 0
        if pause():
            yield ("wait", 0.0)
    say("READING profile Pawn over %d door actors: jambs read on %d, floors on both sides on %d, both %d"
        % (len(doors), n_jamb, n_floor, n_both))


def door_checks(layout_ids, door_actors, models):
    ign = S["ign_pass"]
    layout_n = {norm_id(i): i for i in layout_ids}
    actor_ids = [tag_text(a, "DDId:") or "(no id)" for a in door_actors]
    actor_n = {norm_id(x): x for x in actor_ids}
    missing = sorted(layout_n[k] for k in set(layout_n) - set(actor_n))
    extra = sorted(actor_n[k] for k in set(actor_n) - set(layout_n))
    dupes = len(actor_ids) - len(actor_n)
    say("DOORS layout door ids %d, door actors %d, door_ models %d (on non-door actors: %d)"
        % (len(layout_ids), len(door_actors), len(models), len([m for m in models if not m["is_door"]])))
    check("the 82 layout doors each have one door actor", len(door_actors) == EXPECT_DOORS and not missing and not extra
          and dupes == 0, "actors %d; no actor for %s; actor with no layout id %s; duplicate ids %d"
          % (len(door_actors), ", ".join(missing) or "none", ", ".join(extra) or "none", dupes))
    strays = [m for m in models if not m["is_door"]]
    for m in strays:
        say("STRAY door model %s on %s at (%.0f, %.0f, %.0f)" % (m["mesh"], m["owner_label"], m["loc"][0], m["loc"][1], m["loc"][2]))
    check("no door model on an actor that is not a door", not strays, "%d stray" % len(strays))

    fails = []
    for d in S["doors"]:
        a = d["actor"]
        c, W, L = d["c"], d["W"], d["L"]
        r = read_door(c, W, L, S["ign_base"])
        why = []
        if not floors_ok(r):
            why.append("floor front %s (hit %s) behind %s (hit %s)" % (fmt(r["floor_front"]), r["floor_front_hit"] or "none",
                                                                       fmt(r["floor_behind"]), r["floor_behind_hit"] or "none"))
        if not jambs_ok(r):
            why.append("jamb left %s right %s" % (fmt(r["wall_left"]), fmt(r["wall_right"])))
        if r["gap_front"] is not None or r["gap_behind"] is not None:
            why.append("opening blocked (front %s, behind %s)" % (fmt(r["gap_front"]), fmt(r["gap_behind"])))
        if abs(c[2] - FLOOR_TOP_Z) > FLOOR_TOL:
            why.append("centre z %.1f" % c[2])
        # Passage: door actors ignored (open); lines across the opening at 120 cm before and behind.
        for z in (100.0, 180.0):
            for lat in (-40.0, 0.0, 40.0):
                h = trace(at(c, W, L, -PASS_CM, lat, z), at(c, W, L, PASS_CM, lat, z), ign)
                if h is not None:
                    p = hit_xyz(h)
                    why.append("passage z%.0f lat%.0f blocked by %s at %.0f cm"
                               % (z, lat, label_hit(h), math.hypot(p[0] - c[0], p[1] - c[1])))
        for w in (PASS_CM, -PASS_CM):
            fz = floor_z(c[0] + W[0] * w, c[1] + W[1] * w)
            if fz is None or abs(fz - FLOOR_TOP_Z) > FLOOR_TOL:
                why.append("no floor %.0f cm %s" % (abs(w), "before" if w > 0 else "behind"))
        # Other leaves and door models within 150 cm.
        others = []
        for o in S["door_actors"]:
            if o.get_name() != a.get_name() and math.dist(loc(o), c) < LEAF_NEAR_CM:
                others.append(label(o))
        for m in models:
            if m["owner"].get_name() != a.get_name() and math.dist(m["loc"], c) < LEAF_NEAR_CM:
                others.append("model %s on %s" % (m["mesh"], m["owner_label"]))
        if others:
            why.append("%d other leaf(s) within 150 cm: %s" % (len(others), "; ".join(others)))
        ok = not why
        say("DOOR %s [%s] at (%.0f, %.0f, %.0f) yaw %.0f: floor %s/%s, jamb %s/%s, gap %s/%s, %s"
            % (d["id"], d["kind"], c[0], c[1], c[2], d["yaw"], fmt(r["floor_front"]), fmt(r["floor_behind"]),
               fmt(r["wall_left"]), fmt(r["wall_right"]), fmt(r["gap_front"]), fmt(r["gap_behind"]),
               "OK" if ok else "FAILS: " + "; ".join(why)))
        if not ok:
            fails.append((d["id"], c, why))
        if pause():
            yield ("wait", 0.0)
    check("every layout door: floor, walls, clear opening, 120 cm passage, no double leaf", not fails,
          "%d of %d fail: %s" % (len(fails), len(S["doors"]), ", ".join("%s" % f[0] for f in fails) or "none"))


# ---- point 2: floor and ceiling grid -------------------------------------------------------------------------------
def build_region(anchors):
    cells = set()
    R = int(REGION_R // GRID)
    for (x, y) in anchors:
        ci, cj = int(round(x / GRID)), int(round(y / GRID))
        for di in range(-R, R + 1):
            for dj in range(-R, R + 1):
                i, j = ci + di, cj + dj
                if math.hypot(i * GRID - x, j * GRID - y) <= REGION_R:
                    cells.add((i, j))
    return cells


def grid_checks(anchors):
    cells = build_region(anchors)
    say("GRID %d cells of 100 cm within %.0f cm of %d points (layout pieces, spawn, doorway)" % (len(cells), REGION_R, len(anchors)))
    counts = collections.Counter()
    holes = []
    walk = set()
    for (i, j) in sorted(cells):
        x, y = i * GRID, j * GRID
        fz = floor_z(x, y)
        if fz is None:
            if in_solid(x, y):
                counts["no floor, in solid"] += 1
            else:
                counts["no floor (hole)"] += 1
                holes.append("(%d, %d) no floor" % (x, y))
        elif abs(fz - FLOOR_TOP_Z) > FLOOR_TOL:
            counts["top of an object or a step"] += 1
        elif in_solid(x, y):
            counts["floor under a wall or furniture"] += 1
        else:
            walk.add((i, j))
            cz = ceiling_z(x, y)
            if cz is None:
                counts["no ceiling (hole)"] += 1
                holes.append("(%d, %d) no ceiling" % (x, y))
            else:
                counts["floor and ceiling"] += 1
        if pause():
            yield ("wait", 0.0)
    say("GRID counts: " + ", ".join("%s %d" % (k, v) for k, v in sorted(counts.items())))
    say("GRID holes listed: %d (first 60: %s)" % (len(holes), "; ".join(holes[:60]) or "none"))
    check("grid: floor and ceiling over every walkable 100 cm cell", not holes, "%d holes" % len(holes))
    S["walk"] = walk


# ---- point 3: reachability -----------------------------------------------------------------------------------------
def edge_clear(c, n):
    ax, ay = c[0] * GRID, c[1] * GRID
    bx, by = n[0] * GRID, n[1] * GRID
    for off in (0.0, 40.0, -40.0):
        if ax == bx:
            pa, pb = (ax + off, ay, 100.0), (bx + off, by, 100.0)
        else:
            pa, pb = (ax, ay + off, 100.0), (bx, by + off, 100.0)
        h = trace(pa, pb, S["ign_pass"])
        if h is not None:
            return False, label_hit(h)
    return True, ""


def reach_checks(pieces):
    walk = S["walk"]
    start = (int(round(SPAWN[0] / GRID)), int(round(SPAWN[1] / GRID)))
    door_cell = (int(round(DOORWAY[0] / GRID)), int(round(DOORWAY[1] / GRID)))
    if start not in walk:
        say("REACH the spawn cell %s is not walkable; no flood from it" % (start,))
    seen = {start} if start in walk else set()
    q = deque(list(seen))
    blocked = []
    while q:
        c = q.popleft()
        for dl in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + dl[0], c[1] + dl[1])
            if n in seen or n not in walk:
                continue
            ok, name = edge_clear(c, n)
            if ok:
                seen.add(n)
                q.append(n)
            else:
                blocked.append((n, name))
            if pause():
                yield ("wait", 0.0)
    door_reached = any(c in seen for c in (door_cell, (door_cell[0], door_cell[1] + 1), (door_cell[0], door_cell[1] - 1)))
    say("REACH from the spawn (5600, 0): %d walkable cells reached of %d walkable in the grid; town doorway (5600, -350) %s"
        % (len(seen), len(walk), "reached" if door_reached else "NOT reached"))
    check("the town doorway can be reached from the spawn", door_reached, "")
    nodes = {}
    for p in pieces:
        nd = p.get("node")
        if nd:
            nodes.setdefault(nd, []).append((float(p["pos"][0]), float(p["pos"][1])))
    unreached = []
    for nd in sorted(nodes):
        pts = nodes[nd]
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        near = [c for c in walk if math.hypot(c[0] * GRID - cx, c[1] * GRID - cy) <= 300.0]
        near_set = set(near)
        if not near:
            say("REACH node %s (%.0f, %.0f): no walkable floor within 300 cm of its centre (not judged)" % (nd, cx, cy))
            continue
        if any(c in seen for c in near):
            say("REACH node %s (%.0f, %.0f): reached" % (nd, cx, cy))
            continue
        closers = collections.Counter(name for (n, name) in blocked if n in near_set and n not in seen)
        top = "; ".join("%s x%d" % (k, v) for k, v in closers.most_common(3)) or "no edge from a reached cell: closed by holes or solid around it"
        unreached.append(nd)
        say("REACH node %s (%.0f, %.0f): NOT reached; closed off by %s" % (nd, cx, cy, top))
    check("every layout room (node) can be reached from the spawn", not unreached,
          "%d not reached: %s" % (len(unreached), ", ".join(unreached) or "none"))


# ---- driver -------------------------------------------------------------------------------------------------------
def short(a):
    return "-" if a is None else (a.get_name() + ":" + class_name(a))


def body(x, y, ign, z=0.0):
    r = unreal.SystemLibrary.capsule_trace_single_by_profile(S["world"], V((x, y, 105.0 + z)), V((x, y, 101.0 + z)), 34.0, 88.0,
                                                             PROFILE[1], False, ign, unreal.DrawDebugTrace.NONE, True)
    return read_trace(r)


def comp_of(h):
    for x in h["raw"]:
        if isinstance(x, unreal.StaticMeshComponent):
            try:
                return str(x.static_mesh.get_name())
            except Exception:
                return x.get_name()
        if isinstance(x, unreal.PrimitiveComponent):
            return x.get_name()
    return short(h["actor"])


def script():
    # A fine scan round every building of the town for the Producer: raw numbers only, judged outside the editor.
    yield ("wait", 1.0)
    world = get_world()
    S["world"] = world
    say("START map %s" % map_name(world))
    pawn = get_pawn(world)
    S["pawn"] = pawn
    acts = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor))
    movers = [a for a in acts if "Creature" in class_name(a) or "Talker" in class_name(a)]
    for a in acts:
        if "SceneDoor" in class_name(a):
            say("DOOR %s %s at %s yaw %.0f" % (a.get_name(), class_name(a), tuple(round(v) for v in loc(a)), a.get_actor_rotation().yaw))
    ign = [pawn] + movers
    folder = os.path.join(os.path.dirname(OUT), "..", "Plugins", "DelveDeeperContent", "Content", "Data", "town_layout.json")
    with open(folder, encoding="utf-8-sig") as g:
        blds = [p for p in json.load(g)["pieces"] if p["kind"] == "building"]
    n = 0
    with open(OUT.replace("result.txt", "grid.csv"), "w", encoding="utf-8", newline="\n") as f:
        for p in blds:
            for ix in range(-28, 28):
                x = p["pos"][0] + ix * 25.0 + 12.5
                for iy in range(-28, 28):
                    y = p["pos"][1] + iy * 25.0 + 12.5
                    n += 1
                    low = trace((x, y, 170.0), (x, y, -300.0), ign)
                    if low is None:
                        continue
                    lz = low["xyz"][2]
                    b = read_trace(unreal.SystemLibrary.capsule_trace_single_by_profile(world, V((x, y, lz + 116.0)), V((x, y, lz + 112.0)), 34.0, 66.0,  # from 46 cm up: the player steps over anything lower
                                                                                        
                                                                                         PROFILE[1], False, ign, unreal.DrawDebugTrace.NONE, True))
                    up = trace((x, y, 170.0), (x, y, 2000.0), ign)
                    f.write("%s,%d,%d,%.0f,%s,%s,%s\n" % (p["id"], ix, iy, lz, "free" if b is None else (class_name(b["actor"]) if b["actor"] else "?"),
                                                       "-" if b is None else comp_of(b), "sky" if up is None else "roof"))
                    if n % 1200 == 0:
                        f.flush()
                        yield ("wait", 0.0)
    say("grid cells written: %d" % n)


def run_ready(cur):
    if cur is None:
        return True
    if cur[0] == "wait":
        return S["elapsed"] >= cur[1]
    if cur[0] == "until":
        try:
            ok = bool(cur[1]())
        except Exception:
            ok = False
        return ok or S["elapsed"] >= cur[2]
    return True


def finish(reason=""):
    if S["done"]:
        return
    S["done"] = True
    if reason:
        say(reason)
    if S["creature_t0"] is not None and S["creature_t1"] is None:
        say("NOT RUN - creatures 30 s reading did not happen before the wall-clock guard (game clock %.1f s)" % S["game_t"])
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
    except Exception as e:
        say("could not end play: %s" % e)
    if S["handle"] is not None:
        try:
            unreal.unregister_slate_post_tick_callback(S["handle"])
        except Exception as e:
            say("could not unregister the tick: %s" % e)
        S["handle"] = None
    say("END of the scan: numbers only; Tests/t006_scan_judge.py or the Producer judges them")
    write_result()


def tick(delta_seconds):
    if S["done"]:
        return
    try:
        if S["t0_wall"] == 0.0:
            S["t0_wall"] = time.monotonic()
        if time.monotonic() - S["t0_wall"] > GUARD_WALL_S:
            finish("GUARD: wall-clock limit reached (game clock %.2f s)" % S["game_t"])
            return
        dt = float(delta_seconds)
        S["game_t"] += dt
        if S["creature_t0"] is not None and S["creature_t1"] is None and S["game_t"] - S["creature_t0"] >= CREATURE_GAP_S:
            creature_second()
        if S["cur"] is not None:
            S["elapsed"] += dt
            if not run_ready(S["cur"]):
                return
            S["cur"] = None
        cur = next(S["gen"])
        S["cur"] = cur
        S["elapsed"] = 0.0
    except StopIteration:
        finish()
    except Exception:
        say("ERROR (game clock %.2f s):\n%s" % (S["game_t"], traceback.format_exc()))
        check("no script error", False)
        finish()


def main():
    try:
        if os.path.isfile(OUT):
            os.remove(OUT)
    except Exception as ex:
        unreal.log("[T006QA] could not remove the old result: %s" % ex)
    S["gen"] = script()
    S["t0_wall"] = 0.0                       # set in the first tick, when play runs
    try:
        loaded = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(DUNGEON_ASSET)
        say("load DemoLevel for play: %s" % ("ok" if loaded else "returned False"))
    except Exception:
        say("could not load DemoLevel:\n" + traceback.format_exc())
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
    except Exception:
        say("NOT RUN - editor_request_begin_play failed:\n" + traceback.format_exc())
        return
    S["handle"] = unreal.register_slate_post_tick_callback(tick)
    say("play requested; the QA dungeon checks run")


main()
