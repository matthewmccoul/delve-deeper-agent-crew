# T006 turn test (job T006, Software Engineer, standard work). One editor run:
#  1. Static: every floor door (class DDFloorDoor, tag DDType:door) is compared with its opening. The opening's join
#     axis comes from floor1_map_squares.json (same y -> joined along X). The door's walk axis is its forward vector
#     (|fwd.x| > |fwd.y| -> along X). Counted: matching doors, mismatched doors, doors with no edge.
#  2. Shots at eye height 160 above the floor (eye Z 170), pitch 0, into Saved/Screenshots/T006/:
#     dun_arrival.png (arrival room, looking into the mine), dun_room.png (corner of a torch-lit room),
#     dun_cross.png (from the corridor square, looking at a room door), dun_hall.png (standing 250 cm from a hall
#     door, looking at it; nearest torch distance reported, target 700 cm).
#  3. Door walks, three opened doors, the corridor doors first: pawn placed 250 cm before the door, toggle_door()
#     opens it, the pawn is driven along the door's walk axis and must pass 100 cm beyond the door centre. The map has
#     two corridor doors (e06, e07), both joined along Y; a corridor door along X is looked for and reported if absent,
#     and a plain room door on X is walked as a substitute (labelled as such).
#  4. Frame rate over 3 s wall clock at the end.
# Writes Tests/t006_turn_result.txt. Town is not changed by this test. Walls are treated as full height.
# Not checked: whether a person fits the open door (the picture is for that).
import json
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "t006_turn_result.txt")
JSON_PATH = os.path.join(PROJECT, "Plugins", "DelveDeeperContent", "Content", "Data", "floor1_map_squares.json")
SHOT_DIR = os.path.join(PROJECT, "Saved", "Screenshots", "T006")
DUNGEON = "DemoLevel"
GUARD_WALL_S = 300.0
SHOT_W = 1920
SHOT_H = 1080
EYE_Z = 170.0          # eye 160 cm above the floor top (Z 10)
PAWN_Z = 98.0          # capsule half-height 88 on floor top 10
FROM_DUNGEON_SPAWN = (0.0, 10300.0, 100.0)
FROM_TOWN_ARRIVAL = (5600.0, 0.0, 0.0)
ARRIVE_NEAR_CM = 300.0
ROOM_YAW = 45.0
ROOM_CORNER_CM = 250.0
TORCH_ROOM_CM = 450.0
CROSS_MIN_CM = 200.0
CROSS_MAX_CM = 1500.0
HALL_SIDE_CM = 250.0   # hall shot: stand this far from the hall door (in the room at its end)
HALL_LIGHT_TARGET_CM = 700.0
DOOR_BACK_CM = 250.0   # door walk: start this far before the door on its negative walk-axis side
PASS_PAST_CM = 100.0   # door walk: the pawn must be this far past the door centre
OPEN_WAIT_S = 0.9      # game s after toggle_door (door swing 0.7 s)
DRIVE_TIMEOUT_S = 3.0  # game s per walk
OPEN_YAW_DEG = 90.0    # the leaf swings 90 degrees (OpenAngle)
GRATE_XY = (4950.0, 150.0)   # Mysterious Figure's drain (dungeon_layout sewer_grate_torch)
FIGURE_CLEAR_CM = 600.0

lines = []
checks = []
state = {"gen": None, "cur": None, "elapsed": 0.0, "drive": None, "drive_map": "", "handle": None,
         "done": False, "t0_wall": 0.0, "frames": 0, "busy": False}


def say(msg):
    lines.append(str(msg))
    unreal.log("[T006TURN] " + str(msg))


def check(label, ok, detail=""):
    checks.append((label, bool(ok)))
    say("CHECK %s: %s %s" % (label, "PASS" if ok else "FAIL", detail))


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


def class_name(actor):
    try:
        return actor.get_class().get_name()
    except Exception:
        return ""


def all_actors(world):
    if world is None:
        return []
    return list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor))


def tag_parts(actor):
    # Tags are stored comma-joined ("DDId:e06,DDType:door"), so each tag is split on commas.
    out = []
    try:
        for t in actor.tags:
            for part in str(t).split(","):
                out.append(part.strip())
    except Exception:
        pass
    return out


def tag_value(actor, prefix):
    for p in tag_parts(actor):
        if p.startswith(prefix):
            return p[len(prefix):]
    return None


def of_class(world, suffix):
    return [a for a in all_actors(world) if class_name(a).endswith(suffix)]


def floor_doors(world):
    return [a for a in of_class(world, "DDFloorDoor") if "DDType:door" in tag_parts(a)]


def piece(world, rid, kind):
    for a in all_actors(world):
        parts = tag_parts(a)
        if ("DDId:" + rid) in parts and ("DDType:" + kind) in parts:
            return a
    return None


def dist2d(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


def xy(loc):
    return (loc.x, loc.y)


def nearest_light_cm(lights, p):
    best = None
    for a in lights:
        d = dist2d(xy(a.get_actor_location()), p)
        if best is None or d < best:
            best = d
    return best if best is not None else 0.0


def in_map(name):
    return lambda: (name in map_name(get_world()))


def pawn_xyz():
    pawn = get_pawn(get_world())
    if pawn is None:
        return None
    loc = pawn.get_actor_location()
    return (loc.x, loc.y, loc.z)


def near_pred(p):
    def fn():
        xyz = pawn_xyz()
        return xyz is not None and dist2d(xyz, p) < ARRIVE_NEAR_CM
    return fn


def place(x, y, yaw, cam_pitch=0.0):
    # Pawn on the floor at (x, y), looking along yaw, eye at EYE_Z (camera offset from the pawn).
    world = get_world()
    pawn = get_pawn(world)
    if pawn is None:
        return False
    pawn.set_actor_location(unreal.Vector(x, y, PAWN_Z), False, True)
    pawn.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), True)
    pc = unreal.GameplayStatics.get_player_controller(world, 0)
    if pc is not None:
        pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=cam_pitch, yaw=yaw))
    cam = pawn.get_component_by_class(unreal.CameraComponent)
    if cam is not None:
        cam.set_relative_location(unreal.Vector(0.0, 0.0, EYE_Z - PAWN_Z), False, True)
    say("PLACE pawn (%.0f, %.0f) yaw %.1f pitch %.1f, eye Z %.0f" % (x, y, yaw, cam_pitch, EYE_Z))
    return True


def shot(name):
    os.makedirs(SHOT_DIR, exist_ok=True)
    path = os.path.join(SHOT_DIR, name)
    unreal.AutomationLibrary.take_high_res_screenshot(SHOT_W, SHOT_H, path)
    say("SHOT %s requested -> %s" % (name, path))


def drive(vec, expect_map, timeout, label):
    state["drive"] = vec
    state["drive_map"] = map_name(get_world())
    say("DRIVE %s from map %s" % (label, state["drive_map"]))
    yield ("until", in_map(expect_map), timeout)
    state["drive"] = None
    say("DRIVE %s ends: map %s, pawn %s" % (label, map_name(get_world()), pawn_xyz()))


def drive_until(vec, pred, timeout, label):
    state["drive"] = vec
    state["drive_map"] = map_name(get_world())
    say("DRIVE %s from map %s" % (label, state["drive_map"]))
    yield ("until", pred, timeout)
    state["drive"] = None
    say("DRIVE %s ends: pawn %s" % (label, pawn_xyz()))


# ---- Door state (blocker box, as in door_walk_test.py) ----

def blocker_of(actor):
    boxes = actor.get_components_by_class(unreal.BoxComponent)
    return boxes[0] if boxes else None


def collision_name(box):
    try:
        return str(box.get_collision_enabled()).split(".")[-1]
    except Exception as e:
        return "unknown (" + str(e) + ")"


def door_state(door):
    # The door is a hinged swing door: the Hinge's relative yaw is 0 closed and +-90 open. Blocking: the blocker collides.
    hinge = None
    for c in door.get_components_by_class(unreal.SceneComponent):
        if c.get_name() == "Hinge":
            hinge = c
            break
    box = blocker_of(door)
    if hinge is None or box is None:
        return None, None
    # Hinge world yaw minus the door's yaw = the hinge's yaw relative to the door, wrapped to -180..180.
    yaw = hinge.get_world_rotation().yaw - door.get_actor_rotation().yaw
    yaw = (yaw + 180.0) % 360.0 - 180.0
    blocking = "NOCOLLISION" not in collision_name(box).upper().replace("_", "")
    return yaw, blocking


def part_report(door, eid):
    # Diagnostic only (not a pass criterion): collision and world position of each primitive on the door.
    for c in door.get_components_by_class(unreal.PrimitiveComponent):
        try:
            loc = c.get_world_location()
            say("PART %s %s: collision %s, world (%.0f, %.0f, %.0f)"
                % (eid, c.get_name(), collision_name(c), loc.x, loc.y, loc.z))
        except Exception as e:
            say("PART %s error: %s" % (eid, e))


# ---- Map: edges, join axis and corridor flag from floor1_map_squares.json ----

def span(n):
    return int(n.get("span_x", 1)), int(n.get("span_y", 1))


def host_of(nodes, n):
    if n.get("inside_room"):
        return nodes.get(n["inside_room"], n)
    return n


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


def load_map():
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    nodes = {n["id"]: n for n in data.get("nodes", [])}
    edges = {}
    for e in data.get("edges", []):
        a = host_of(nodes, nodes[e["from"]])
        b = host_of(nodes, nodes[e["to"]])
        cells = find_hall_cells(a, b)
        axis_x = None if cells is None else (cells[0][1] == cells[1][1])
        edges[e["id"]] = {"door": e.get("door", "plain"), "axis_x": axis_x,
                          "corridor": (a.get("type") == "corridor" or b.get("type") == "corridor"),
                          "room_ids": [a["id"] for a in [a, b] if a.get("type") == "room"],
                          "ends": (a["id"], b["id"])}
    rooms = [n["id"] for n in data.get("nodes", []) if n.get("type") == "room" and not n.get("inside_room")]
    return edges, rooms


# ---- Steps ----

def axis_count(world, edges):
    rows = []
    for d in floor_doors(world):
        eid = tag_value(d, "DDId:")
        fwd = d.get_actor_forward_vector()
        walk_x = abs(fwd.x) > abs(fwd.y)
        e = edges.get(eid)
        if e is None or e["axis_x"] is None:
            rows.append((eid, "no edge", None, walk_x, False))
            continue
        rows.append((eid, e["door"], e["axis_x"], walk_x, e["axis_x"] == walk_x))
    return rows


def static_axis_check(world, edges):
    rows = axis_count(world, edges)
    checked = [r for r in rows if r[1] != "no edge"]
    no_edge = [r for r in rows if r[1] == "no edge"]
    matched = [r for r in checked if r[4]]
    bad = [r for r in checked if not r[4]]
    say("AXIS COUNT: floor doors %d; with a map edge %d: walk axis matches opening %d, mismatch %d; "
        "no map edge (not checked against the JSON) %d"
        % (len(rows), len(checked), len(matched), len(bad), len(no_edge)))
    for eid, kind, open_x, walk_x, ok in checked:
        say("  door %s (%s): opening along %s, walk along %s -> %s"
            % (eid, kind, "X" if open_x else "Y", "X" if walk_x else "Y", "match" if ok else "MISMATCH"))
    check("every floor door with a map edge walks along its opening (%d doors)" % len(checked),
          len(checked) > 0 and len(bad) == 0, "matches %d, mismatches %d, no edge %d"
          % (len(matched), len(bad), len(no_edge)))


def arrival_and_room(world, rooms):
    lights = of_class(world, "PointLight")
    room_counts = []
    for rid in rooms:
        p = piece(world, rid, "room")
        if p is None:
            continue
        c = xy(p.get_actor_location())
        n = len([a for a in lights if dist2d(xy(a.get_actor_location()), c) < TORCH_ROOM_CM])
        room_counts.append((n, rid, c))
    room_counts.sort(key=lambda t: -t[0])
    say("ROOM candidates (torch lights within %.0f cm): %s"
        % (TORCH_ROOM_CM, [(n, rid, "(%.0f, %.0f)" % c) for n, rid, c in room_counts]))
    return lights, room_counts


def script():
    # 1. Town, then walk into the mine doorway.
    yield ("wait", 2.0)
    say("START map %s" % map_name(get_world()))
    place(FROM_DUNGEON_SPAWN[0], FROM_DUNGEON_SPAWN[1], 90.0)
    yield ("wait", 0.8)
    yield from drive(unreal.Vector(0.0, 1.0, 0.0), DUNGEON, 10.0, "town to mine doorway")
    name = map_name(get_world())
    check("walking into the mine doorway loads DemoLevel", DUNGEON in name, "map %s" % name)
    edges, rooms = load_map()
    say("MAP edges %d, room nodes %d, corridor edges %s"
        % (len(edges), len(rooms), sorted(k for k, v in edges.items() if v["corridor"])))

    # 2. Static door-axis count (no movement).
    world = get_world()
    static_axis_check(world, edges)
    yield ("wait", 0.5)

    # 3. Arrival shot.
    yield ("until", near_pred(FROM_TOWN_ARRIVAL), 12.0)
    yield ("wait", 1.0)
    xyz = pawn_xyz()
    check("arrival at town_entrance", xyz is not None and dist2d(xyz, FROM_TOWN_ARRIVAL) < ARRIVE_NEAR_CM,
          "pawn %s" % (xyz,))
    place(FROM_TOWN_ARRIVAL[0], FROM_TOWN_ARRIVAL[1], 180.0)
    yield ("wait", 1.0)
    shot("dun_arrival.png")
    yield ("wait", 0.5)

    # 4. Room corner shot: the room with the most torch lights, looked at from a corner.
    world = get_world()
    lights, room_counts = arrival_and_room(world, rooms)
    best_n, best_rid, best_c = room_counts[0] if room_counts else (0, "none", (0.0, 0.0))
    check("a room with torch lights exists", best_n >= 1, "room %s, lights %d" % (best_rid, best_n))
    place(best_c[0] - ROOM_CORNER_CM, best_c[1] - ROOM_CORNER_CM, ROOM_YAW)
    yield ("wait", 1.0)
    shot("dun_room.png")
    yield ("wait", 1.0)

    # 5. Corridor shot: from the corridor square (slag_passage), looking at its room door.
    world = get_world()
    corr = piece(world, "slag_passage", "corridor")
    check("corridor square found (slag_passage)", corr is not None, "")
    if corr is not None:
        cc = xy(corr.get_actor_location())
        corr_doors = [d for d in floor_doors(world) if edges.get(tag_value(d, "DDId:"), {}).get("corridor")]
        target = None
        for d in corr_doors:
            loc = d.get_actor_location()
            if dist2d(xy(loc), cc) >= CROSS_MIN_CM:
                target = d
                break
        if target is not None:
            tl = target.get_actor_location()
            dd = dist2d(xy(tl), cc)
            check("corridor door in view at 200 to 1500 cm", CROSS_MIN_CM <= dd <= CROSS_MAX_CM,
                  "door %s at %.0f cm" % (tag_value(target, "DDId:"), dd))
            yaw = math.degrees(math.atan2(tl.y - cc[1], tl.x - cc[0]))
            place(cc[0], cc[1], yaw)
            yield ("wait", 1.0)
            shot("dun_cross.png")
            yield ("wait", 0.5)
        else:
            check("corridor door in view at 200 to 1500 cm", False, "no corridor door found")

    # 6. Hall shot: stand 250 cm from a hall door in the room at its end, look at the door. Target: nearest torch
    # at least 700 cm. The hall strips are short (about 100 cm of travel), so this is the room end of the hall.
    world = get_world()
    lights = of_class(world, "PointLight")
    rows = []
    for d in floor_doors(world):
        eid = tag_value(d, "DDId:")
        e = edges.get(eid)
        if e is None or e["axis_x"] is None:
            continue
        loc = d.get_actor_location()
        fwd = d.get_actor_forward_vector()
        for side in (-1.0, 1.0):
            px = loc.x + side * fwd.x * HALL_SIDE_CM
            py = loc.y + side * fwd.y * HALL_SIDE_CM
            if dist2d((px, py), GRATE_XY) < FIGURE_CLEAR_CM:
                continue
            near = nearest_light_cm(lights, (px, py))
            yaw = math.degrees(math.atan2(loc.y - py, loc.x - px))
            rows.append((near, eid, px, py, yaw))
    rows.sort(key=lambda r: -r[0])
    say("HALL candidates (best 3 of %d): %s" % (len(rows), [(round(r[0]), r[1], "(%.0f, %.0f)" % (r[2], r[3]))
                                                            for r in rows[:3]]))
    check("hall spot has a torch at least %.0f cm away" % HALL_LIGHT_TARGET_CM,
          bool(rows) and rows[0][0] >= HALL_LIGHT_TARGET_CM,
          "best nearest torch %s cm" % (("%.0f" % rows[0][0]) if rows else "none"))
    if rows:
        near, eid, px, py, yaw = rows[0]
        place(px, py, yaw)
        yield ("wait", 1.0)
        shot("dun_hall.png")
        yield ("wait", 0.5)

    # 7. Door walks: three opened doors, corridor doors first. Walk axis = the door's forward vector.
    world = get_world()
    corr_ids = set(k for k, v in edges.items() if v["corridor"])
    corr_doors = [d for d in floor_doors(world) if tag_value(d, "DDId:") in corr_ids]
    corr_y = [d for d in corr_doors if edges[tag_value(d, "DDId:")]["axis_x"] is False]
    corr_x = [d for d in corr_doors if edges[tag_value(d, "DDId:")]["axis_x"] is True]
    say("CORRIDOR DOORS: %d (along Y: %s; along X: %s)" % (len(corr_doors),
                                                         [tag_value(d, "DDId:") for d in corr_y],
                                                         [tag_value(d, "DDId:") for d in corr_x]))
    walks = [(d, "corridor door along Y") for d in corr_y[:2]]
    if corr_x:
        walks.append((corr_x[0], "corridor door along X"))
    else:
        check("a corridor door along X exists (three corridor doors on X and Y)", False,
              "map has %d corridor doors, none joined along X" % len(corr_doors))
        plain_x = [d for d in floor_doors(world)
                   if edges.get(tag_value(d, "DDId:"), {}).get("axis_x") is True
                   and not edges[tag_value(d, "DDId:")]["corridor"]
                   and edges[tag_value(d, "DDId:")]["door"] == "plain"]
        if plain_x:
            walks.append((plain_x[0], "SUBSTITUTE plain room door along X (not a corridor door)"))
    for d, label in walks:
        yield from walk_door(d, label)

    # 8. Frame rate over 2 s wall clock.
    t0 = time.monotonic()
    f0 = state["frames"]
    yield ("wait", 2.0)
    dt = max(1e-6, time.monotonic() - t0)
    fps = (state["frames"] - f0) / dt
    say("FRAME RATE: %.1f fps over %.2f s wall clock (editor window, visible)" % (fps, dt))
    say("END map %s" % map_name(get_world()))


def walk_door(d, label):
    eid = tag_value(d, "DDId:")
    loc = d.get_actor_location()
    lx, ly = loc.x, loc.y
    fwd = d.get_actor_forward_vector()
    fx, fy = fwd.x, fwd.y
    yaw = d.get_actor_rotation().yaw
    sx = lx - fx * DOOR_BACK_CM
    sy = ly - fy * DOOR_BACK_CM
    say("WALK %s %s: door at (%.0f, %.0f), walk (%.2f, %.2f), yaw %.1f" % (label, eid, lx, ly, fx, fy, yaw))
    place(sx, sy, yaw)
    yield ("wait", 1.0)
    z0, b0 = door_state(d)
    check("%s %s is closed before the walk" % (label, eid), z0 is not None and abs(z0) < 1.0 and b0 is True,
          "hinge yaw %s blocking %s" % (z0, b0))
    opened = d.toggle_door()
    check("%s %s toggle_door opens it" % (label, eid), opened is True, "returned %s" % (opened,))
    yield ("wait", OPEN_WAIT_S)
    z1, b1 = door_state(d)
    check("%s %s is open (hinge swung 90 degrees, not blocking)" % (label, eid),
          z1 is not None and abs(abs(z1) - OPEN_YAW_DEG) < 5.0 and b1 is False,
          "hinge yaw %s blocking %s" % (z1, b1))
    part_report(d, eid)

    def past():
        p = pawn_xyz()
        return p is not None and ((p[0] - lx) * fx + (p[1] - ly) * fy) > PASS_PAST_CM
    yield from drive_until(unreal.Vector(fx, fy, 0.0), past, DRIVE_TIMEOUT_S, label + " " + eid)
    p = pawn_xyz()
    beyond = ((p[0] - lx) * fx + (p[1] - ly) * fy) if p is not None else -1e9
    check("%s %s: pawn walks through" % (label, eid), beyond > PASS_PAST_CM,
          "pawn %s cm past the door centre along the walk axis" % ("%.0f" % beyond))


def run_ready(cur):
    if cur is None:
        return True
    if cur[0] == "wait":
        return state["elapsed"] >= cur[1]
    if cur[0] == "until":
        try:
            ok = bool(cur[1]())
        except Exception:
            ok = False
        return ok or state["elapsed"] >= cur[2]
    return True


def finish():
    if state["done"]:
        return
    state["done"] = True
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
    except Exception as e:
        say("could not end play: %s" % e)
    if state["handle"] is not None:
        try:
            unreal.unregister_slate_post_tick_callback(state["handle"])
        except Exception as e:
            say("could not unregister the tick: %s" % e)
        state["handle"] = None
    for name in ("dun_arrival.png", "dun_room.png", "dun_cross.png", "dun_hall.png"):
        say("SHOT FILE %s present at finish: %s" % (name, os.path.exists(os.path.join(SHOT_DIR, name))))
    passed = len(checks) > 0 and all(ok for _, ok in checks)
    say("CHECKS: %d of %d passed" % (len([c for c in checks if c[1]]), len(checks)))
    say("T006 TURN TEST: %s" % ("PASS" if passed else "FAIL"))
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def tick(delta_seconds):
    # Screenshots pump the Slate tick again; a re-entrant call is skipped.
    if state["done"] or state["busy"]:
        return
    state["busy"] = True
    try:
        tick_inner(delta_seconds)
    finally:
        state["busy"] = False


def tick_inner(delta_seconds):
    if state["done"]:
        return
    try:
        state["frames"] += 1
        if time.monotonic() - state["t0_wall"] > GUARD_WALL_S:
            say("GUARD: wall-clock limit reached")
            check("finished within the wall-clock guard", False)
            finish()
            return
        dt = float(delta_seconds)
        world = get_world()
        name = map_name(world)
        if state["drive"] is not None and name != state["drive_map"]:
            say("level changed to %s; the drive stops" % name)
            state["drive"] = None
        if state["drive"] is not None:
            pawn = get_pawn(world)
            if pawn is not None:
                pawn.add_movement_input(state["drive"], 1.0, False)
        if state["cur"] is not None:
            state["elapsed"] += dt
            if not run_ready(state["cur"]):
                return
            state["cur"] = None
        cur = next(state["gen"])
        state["cur"] = cur
        state["elapsed"] = 0.0
    except StopIteration:
        finish()
    except Exception:
        say("ERROR:\n%s" % traceback.format_exc())
        check("no script error", False)
        finish()


def main():
    state["gen"] = script()
    state["t0_wall"] = time.monotonic()
    try:
        les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        loaded = les.load_level("/Game/Maps/TownLevel")
        say("load TownLevel for play: %s" % ("ok" if loaded else "returned False"))
    except Exception:
        say("could not load TownLevel:\n" + traceback.format_exc())
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
    except Exception:
        say("NOT RUN - editor_request_begin_play failed:\n" + traceback.format_exc())
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
        return
    state["handle"] = unreal.register_slate_post_tick_callback(tick)
    say("play requested; the turn test script runs")


main()
