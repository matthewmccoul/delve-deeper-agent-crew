# T006 doors and torches shots: from the town, walk through the mine doorway into the dungeon, then take the
# arrival shot (dun_arrival.png), a middle room corner shot (dun_room.png), the nearest plain floor door shut from
# 3 m (dun_door.png) and a hall shot toward the arrival room (dun_hall.png). Eye height 160 cm above floor (floor
# top Z 10, eye Z 170). Writes Tests/t006_doors_shots_result.txt and PNGs to Saved/Screenshots/T006/. Frame rate is
# measured in the hall spot.
# Not checked here: whether a person fits the open door (the picture is for that), and walls at full height.
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "t006_doors_shots_result.txt")
SHOT_DIR = os.path.join(PROJECT, "Saved", "Screenshots", "T006")
TOWN = "TownLevel"
DUNGEON = "DemoLevel"
GUARD_WALL_S = 240.0
SHOT_W = 1920
SHOT_H = 1080
EYE_Z = 170.0          # world Z of the eye: floor top 10 + 160 (T006 brief: eye height 160 cm)
PAWN_Z = 98.0          # capsule half-height 88 on floor top 10
FROM_DUNGEON_SPAWN = (0.0, 10300.0, 100.0)
FROM_TOWN_ARRIVAL = (5600.0, 0.0, 0.0)
ARRIVE_NEAR_CM = 300.0
DOOR_STAND_CM = 300.0  # T006 brief: the shut door from 3 m
HALL_STAND_CM = 300.0  # stand this far from a hall torch light, away from the drain grate (150 cm gave glare)
ROOM_YAW = 45.0
# Grid cell (x, y) of the floor is at world (4000 + 800 x, +/-800 y) (ddsquare_layout.h Pitch 800; town_entrance cell 2,0
# is at 5600,0). mess_hall is cell (1, 2), a 700 cm room; the sign of Y is not known, so both are tried and the one with
# torch lights is used.
ROOM_CENTRES = [(4800.0, 1600.0), (4800.0, -1600.0)]
ROOM_CORNER_CM = 250.0  # stand this far from the room centre on both axes: 100 cm clear of each wall
# Drain grate of the Mysterious Figure (sewer_grate, cell 1,0; dungeon_layout sewer_grate_torch at 4950, 150). The
# figure's "E Talk" prompt shows within a few metres of it, so hall shots keep this far away.
GRATE_XY = (4950.0, 150.0)
FIGURE_CLEAR_CM = 600.0

lines = []
checks = []
state = {"gen": None, "cur": None, "elapsed": 0.0, "drive": None, "drive_map": "", "handle": None,
         "done": False, "t0_wall": 0.0, "frames": 0}


def say(msg):
    lines.append(str(msg))
    unreal.log("[T006SHOTS] " + str(msg))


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


def tagged(world, tag):
    out = []
    for a in all_actors(world):
        try:
            if tag in [str(t) for t in a.tags]:
                out.append(a)
        except Exception:
            pass
    return out


def of_class(world, suffix):
    return [a for a in all_actors(world) if class_name(a).endswith(suffix)]


def dist3(loc, p):
    return ((loc.x - p[0]) ** 2 + (loc.y - p[1]) ** 2 + (loc.z - p[2]) ** 2) ** 0.5


def nearest(actors, p):
    best, best_d = None, 1e12
    for a in actors:
        d = dist3(a.get_actor_location(), p)
        if d < best_d:
            best, best_d = a, d
    return best, best_d


def pawn_xyz():
    pawn = get_pawn(get_world())
    if pawn is None:
        return None
    loc = pawn.get_actor_location()
    return (loc.x, loc.y, loc.z)


def dist2d(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


def in_map(name):
    return lambda: (name in map_name(get_world()))


def near_pred(p):
    def fn():
        xyz = pawn_xyz()
        return xyz is not None and dist2d(xyz, p) < ARRIVE_NEAR_CM
    return fn


def drive(vec, expect_map, timeout, label):
    state["drive"] = vec
    state["drive_map"] = map_name(get_world())
    say("DRIVE %s from map %s" % (label, state["drive_map"]))
    yield ("until", in_map(expect_map), timeout)
    state["drive"] = None
    say("DRIVE %s ends: map %s, pawn %s" % (label, map_name(get_world()), pawn_xyz()))


def place(x, y, yaw, cam_pitch=0.0):
    # Put the pawn on the floor at (x, y), look along yaw, eye at 160 cm above floor (EYE_Z).
    world = get_world()
    pawn = get_pawn(world)
    if pawn is None:
        return False
    pawn.set_actor_location(unreal.Vector(x, y, PAWN_Z), False, True)
    # unreal.Rotator takes roll, pitch, yaw in that order (T006 fix: yaw had been passed in the pitch place).
    pawn.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), True)
    pc = unreal.GameplayStatics.get_player_controller(world, 0)
    if pc is not None:
        pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=cam_pitch, yaw=yaw))
    cam = pawn.get_component_by_class(unreal.CameraComponent)
    if cam is not None:
        cam.set_relative_location(unreal.Vector(0.0, 0.0, EYE_Z - PAWN_Z), False, True)
    return True


def shot(name):
    os.makedirs(SHOT_DIR, exist_ok=True)
    path = os.path.join(SHOT_DIR, name)
    unreal.AutomationLibrary.take_high_res_screenshot(SHOT_W, SHOT_H, path)
    say("SHOT %s requested -> %s" % (name, path))


def script():
    # 1. Town, then walk into the mine doorway.
    yield ("wait", 2.0)
    say("START map %s" % map_name(get_world()))
    place(FROM_DUNGEON_SPAWN[0], FROM_DUNGEON_SPAWN[1], 90.0)
    yield ("wait", 0.8)
    yield from drive(unreal.Vector(0.0, 1.0, 0.0), DUNGEON, 10.0, "town to mine doorway")
    name = map_name(get_world())
    check("walking into the mine doorway loads DemoLevel", DUNGEON in name, "map %s" % name)

    # 2. Arrival room (town_entrance, centre 5600, 0).
    yield ("until", near_pred(FROM_TOWN_ARRIVAL), 12.0)
    yield ("wait", 1.0)
    world = get_world()
    xyz = pawn_xyz()
    check("arrival at town_entrance", xyz is not None and dist2d(xyz, FROM_TOWN_ARRIVAL) < ARRIVE_NEAR_CM,
          "pawn %s" % (xyz,))
    # The arrival spot, looking into the mine (the mine lies toward -X from the arrival room).
    place(FROM_TOWN_ARRIVAL[0], FROM_TOWN_ARRIVAL[1], 180.0)
    yield ("wait", 1.5)
    shot("dun_arrival.png")
    yield ("wait", 1.0)

    lights = of_class(world, "PointLight")

    # 3. Middle-sized room (mess_hall, cell 1,2): a corner look at its centre.
    def torch_count(c):
        return len([a for a in lights if dist2d((a.get_actor_location().x, a.get_actor_location().y), c) < 450.0])
    counts = [(torch_count(c), c) for c in ROOM_CENTRES]
    say("room centre candidates (lights within 450 cm): %s" % (counts,))
    best_n, room_c = max(counts, key=lambda t: t[0])
    check("middle room has torch lights", best_n >= 1, "lights %d at (%.0f, %.0f)" % (best_n, room_c[0], room_c[1]))
    place(room_c[0] - ROOM_CORNER_CM, room_c[1] - ROOM_CORNER_CM, ROOM_YAW)
    yield ("wait", 1.5)
    shot("dun_room.png")
    yield ("wait", 1.0)

    # 4. Shut plain floor door from 3 m (stood in the arrival room, the door's near side).
    doors = tagged(world, "DDType:door")
    plain = [d for d in doors if "DDDoor:plain" in [str(t) for t in d.tags]]
    say("door actors %d, plain %d" % (len(doors), len(plain)))
    door, dd = nearest(plain, FROM_TOWN_ARRIVAL)
    check("plain floor door found", door is not None, "distance from arrival %.1f" % (dd if door else -1.0))
    if door is not None:
        dloc = door.get_actor_location()
        fwd = door.get_actor_forward_vector()
        yaw = door.get_actor_rotation().yaw
        sx = dloc.x - fwd.x * DOOR_STAND_CM
        sy = dloc.y - fwd.y * DOOR_STAND_CM
        say("door at (%.0f, %.0f, %.0f) yaw %.1f; standing at (%.0f, %.0f)" % (dloc.x, dloc.y, dloc.z, yaw, sx, sy))
        place(sx, sy, yaw)
        yield ("wait", 1.5)
        shot("dun_door.png")
        yield ("wait", 1.0)

    # 5. Hall: the midpoint between two torch lights of the same hall (both well away from the arrival room and
    # the Mysterious Figure at the drain grate), so the view is between torches, not by one. Look back toward the
    # arrival room.
    # Round 3 placement: the midpoint between two torches was pitch black (PIL 0.8), probably out of sight of the
    # torch lights. So the hall shot stands HALL_STAND_CM from one hall torch, on the side away from the Figure's grate,
    # and looks at that torch: the torch-lit stone is in view and the picture is not glare (150 cm gave PIL 75).
    # Stand HALL_STAND_CM to the side of a hall torch (perpendicular to the line from the torch to the grate), so the
    # grate is well off to one side of the view and the Figure stand-in is not in the picture. Keep it far from the grate.
    far = [a for a in lights if dist3(a.get_actor_location(), FROM_TOWN_ARRIVAL) > 700.0]
    spots = []
    for a in far:
        la = a.get_actor_location()
        dg = dist2d((la.x, la.y), GRATE_XY)
        if dg < 1.0:
            continue
        # unit vector from the grate to the torch, and its perpendicular
        ux = (la.x - GRATE_XY[0]) / dg
        uy = (la.y - GRATE_XY[1]) / dg
        for sx_, sy_ in ((-uy, ux), (uy, -ux)):
            px = la.x + sx_ * HALL_STAND_CM
            py = la.y + sy_ * HALL_STAND_CM
            gx, gy = GRATE_XY[0] - px, GRATE_XY[1] - py
            vx, vy = la.x - px, la.y - py
            gl = (gx * gx + gy * gy) ** 0.5
            vl = (vx * vx + vy * vy) ** 0.5
            if gl <= FIGURE_CLEAR_CM or vl < 1.0:
                continue
            cosang = (gx * vx + gy * vy) / (gl * vl)
            if cosang < 0.5:  # grate at least 60 degrees off the view direction
                spots.append((dist2d((la.x, la.y), FROM_TOWN_ARRIVAL), (px, py), (la.x, la.y)))
    spots.sort(key=lambda t: t[0])
    check("hall spot by a torch found", len(spots) > 0, "far lights %d, spots %d" % (len(far), len(spots)))
    if spots:
        _, (px, py), (tx, ty) = spots[0]
        hall_yaw = math.degrees(math.atan2(ty - py, tx - px))
        say("hall spot: standing at (%.0f, %.0f) looking at torch (%.0f, %.0f), %.0f cm away, yaw %.1f"
            % (px, py, tx, ty, HALL_STAND_CM, hall_yaw))
        place(px, py, hall_yaw)
        yield ("wait", 1.5)
        shot("dun_hall.png")
        yield ("wait", 0.8)

    # 5. Frame rate over 3 s wall clock in the hall spot.
    t0 = time.monotonic()
    f0 = state["frames"]
    yield ("wait", 3.0)
    dt = max(1e-6, time.monotonic() - t0)
    fps = (state["frames"] - f0) / dt
    say("FRAME RATE: %.1f fps over %.2f s wall clock (editor window, visible)" % (fps, dt))
    say("END map %s" % map_name(get_world()))


def teleport(p):
    pawn = get_pawn(get_world())
    if pawn is not None:
        pawn.set_actor_location(unreal.Vector(p[0], p[1], p[2]), False, True)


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
    passed = len(checks) > 0 and all(ok for _, ok in checks)
    say("CHECKS: %d of %d passed" % (len([c for c in checks if c[1]]), len(checks)))
    say("T006 DOORS AND TORCHES SHOTS: %s" % ("PASS" if passed else "FAIL"))
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def tick(delta_seconds):
    # Screenshots pump the Slate tick again; a re-entrant call is skipped.
    if state["done"] or state.get("busy"):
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
    say("play requested; the shots script runs")


main()
