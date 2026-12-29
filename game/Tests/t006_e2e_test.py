# T006 end-to-end checks (T006 brief step 2): the 14 non-quest checks, without the Mysterious Figure's steps
# (the quest run is Tests/t006_quest_test.py). Start in the town, open the shop door with ToggleFromPlayer (the reflected
# form of E) and close it again, walk into the mine doorway (DemoLevel loads), check the dungeon arrival and its doorway,
# walk back out (TownLevel loads), check the town arrival.
# Waits are game seconds (the Slate post-tick DeltaSeconds). Deletes its old result file first (t006_e2e_result.txt);
# writes that file after every check.
# Not tested here: a real E key press (the test calls the same function the key press calls).
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_e2e_result.txt")
TOWN = "TownLevel"
DUNGEON = "DemoLevel"
GUARD_WALL_S = 38.0                          # stop and write the result before the wrapper's 45 s hold closes the editor

SHOP_HINGE = (-2000.0, 1000.0, 0.0)          # town_layout.json: shop at (-2400, 1000), yaw 270, door offset (0, 400, 0)
SHOP_STAND = (-1850.0, 1000.0, 120.0)        # 150 cm out from the door on the +X side (local +Y at yaw 270)
SHOP_BACK = (-1600.0, 1000.0, 120.0)         # 400 cm out, for the close leg
TOWN_START = (0.0, -500.0, 100.0)            # town_square
FROM_DUNGEON_SPAWN = (0.0, 10300.0, 100.0)   # walk-in start in town, facing -Y
FROM_DUNGEON_ARRIVAL = (0.0, 11350.0, 0.0)   # the from_dungeon spawn the town should place us on
FROM_TOWN_ARRIVAL = (5600.0, 0.0, 0.0)       # the from_town spawn the dungeon should place us on
TO_TOWN_DOOR = (5600.0, -330.0, 150.0)       # dungeon doorway back to town (T006_ToTown)
DOOR_NEAR_M = 100.0                          # a placed actor must be within this of its expected spot
ARRIVE_NEAR_CM = 300.0

lines = []
checks = []
state = {"gen": None, "cur": None, "elapsed": 0.0, "drive": None, "drive_map": "", "handle": None,
         "done": False, "t0_wall": 0.0, "game_t": 0.0}


def write_result():
    try:
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as ex:
        unreal.log("[T006E2E] could not write %s: %s" % (OUT, ex))


def say(msg):
    lines.append(str(msg))
    unreal.log("[T006E2E] " + str(msg))
    write_result()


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


def actors_named(world, suffix):
    out = []
    if world is None:
        return out
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        if class_name(a).endswith(suffix):
            out.append(a)
    return out


def nearest(actors, p):
    best, best_d = None, 1e12
    for a in actors:
        loc = a.get_actor_location()
        d = ((loc.x - p[0]) ** 2 + (loc.y - p[1]) ** 2 + (loc.z - p[2]) ** 2) ** 0.5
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


def teleport(p):
    pawn = get_pawn(get_world())
    if pawn is not None:
        pawn.set_actor_location(unreal.Vector(p[0], p[1], p[2]), False, True)


def angle_diff(a, b):
    d = (a - b) % 360.0
    if d > 180.0:
        d -= 360.0
    return d


def in_map(name):
    return lambda: (name in map_name(get_world()))


def near_pred(p):
    def fn():
        xyz = pawn_xyz()
        return xyz is not None and dist2d(xyz, p) < ARRIVE_NEAR_CM
    return fn


def drive(vec, expect_map, timeout, label):
    # Walk in world direction vec until the map becomes expect_map or timeout (game seconds).
    state["drive"] = vec
    state["drive_map"] = map_name(get_world())
    say("DRIVE %s: heading %s from map %s (timeout %.1f s)" % (label, (vec.x, vec.y), state["drive_map"], timeout))
    yield ("until", in_map(expect_map), timeout)
    state["drive"] = None
    say("DRIVE %s ends: map %s, pawn %s" % (label, map_name(get_world()), pawn_xyz()))


def script():
    # 1. Town start.
    yield ("wait", 1.5)
    world = get_world()
    name = map_name(world)
    say("START map %s" % name)
    check("starts in TownLevel", TOWN in name, "map %s" % name)
    xyz = pawn_xyz()
    check("town start at town_square", xyz is not None and dist2d(xyz, TOWN_START) < ARRIVE_NEAR_CM,
          "pawn %s" % (xyz,))
    shop_doors = actors_named(world, "DDSceneDoor")
    doorways = actors_named(world, "DDSceneDoorway")
    layouts = actors_named(world, "DDSceneLayout")
    say("town actors: DDSceneDoor %d, DDSceneDoorway %d, DDSceneLayout %d"
        % (len(shop_doors), len(doorways), len(layouts)))
    check("layout built (doors and doorway present)", len(shop_doors) >= 1 and len(doorways) >= 1 and len(layouts) == 1,
          "doors %d, doorways %d, layouts %d" % (len(shop_doors), len(doorways), len(layouts)))

    # 2. Open the shop door (the same action as E), then close it.
    shop_doors = actors_named(get_world(), "DDSceneDoor")
    door, dd = nearest(shop_doors, SHOP_HINGE)
    check("shop door found", door is not None and dd < DOOR_NEAR_M, "distance %.1f" % dd)
    if door is not None:
        teleport(SHOP_STAND)
        yield ("wait", 0.6)
        base = door.get_actor_rotation().yaw
        ok = door.toggle_from_player()
        check("ToggleFromPlayer accepted the open", ok is True, "returned %s" % ok)
        yield ("wait", 0.3)
        mid = door.get_actor_rotation().yaw
        check("door is mid-swing after 0.3 s", 5.0 < abs(angle_diff(mid, base)) < 95.0,
              "yaw %.1f -> %.1f" % (base, mid))
        yield ("wait", 0.9)
        opened = door.get_actor_rotation().yaw
        swing = angle_diff(opened, base)
        check("door swings about 100 degrees", abs(abs(swing) - 100.0) < 4.0, "swing %.2f degrees" % swing)
        # Close from further out, so the closing check does not see the user near the leaf.
        teleport(SHOP_BACK)
        yield ("wait", 0.6)
        ok2 = door.toggle_from_player()
        check("ToggleFromPlayer accepted the close", ok2 is True, "returned %s" % ok2)
        yield ("wait", 1.2)
        closed = door.get_actor_rotation().yaw
        check("door closes back to its start yaw", abs(angle_diff(closed, base)) < 4.0,
              "yaw %.2f, start %.2f" % (closed, base))

    # 3. Walk into the mine doorway; the fade, then the dungeon loads.
    teleport(FROM_DUNGEON_SPAWN)
    yield ("wait", 0.5)
    yield from drive(unreal.Vector(0.0, 1.0, 0.0), DUNGEON, 10.0, "town to mine doorway")
    name = map_name(get_world())
    check("walking into the mine doorway loads DemoLevel", DUNGEON in name, "map %s" % name)

    # 4. Arrival in the dungeon at from_town, and its doorway back to town.
    yield ("until", near_pred(FROM_TOWN_ARRIVAL), 8.0)
    xyz = pawn_xyz()
    check("dungeon arrival at from_town (5600, 0)", xyz is not None and dist2d(xyz, FROM_TOWN_ARRIVAL) < ARRIVE_NEAR_CM,
          "pawn %s" % (xyz,))
    world = get_world()
    to_town = actors_named(world, "DDSceneDoorway")
    back_door, bd = nearest(to_town, TO_TOWN_DOOR)
    check("dungeon doorway to town found", back_door is not None and bd < DOOR_NEAR_M, "distance %.1f" % bd)

    # 5. Walk back out through the dungeon's town doorway; the fade, then the town loads.
    teleport((FROM_TOWN_ARRIVAL[0], FROM_TOWN_ARRIVAL[1], 100.0))   # walking height (z 100), as the spawn puts the pawn
    yield ("wait", 0.3)
    yield from drive(unreal.Vector(0.0, -1.0, 0.0), TOWN, 10.0, "dungeon back to town")
    name = map_name(get_world())
    check("walking back through the doorway loads TownLevel", TOWN in name, "map %s" % name)

    # 6. Arrival back in town at from_dungeon.
    yield ("until", near_pred(FROM_DUNGEON_ARRIVAL), 8.0)
    xyz = pawn_xyz()
    check("town arrival at from_dungeon (0, 11350)", xyz is not None and dist2d(xyz, FROM_DUNGEON_ARRIVAL) < ARRIVE_NEAR_CM,
          "pawn %s" % (xyz,))
    yield ("wait", 0.5)
    say("END map %s" % map_name(get_world()))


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
    say("T006 END-TO-END TEST: %s" % ("PASS" if passed else "FAIL"))
    write_result()


def tick(delta_seconds):
    if state["done"]:
        return
    try:
        if time.monotonic() - state["t0_wall"] > GUARD_WALL_S:
            say("GUARD: wall-clock limit reached (game clock %.2f s)" % state["game_t"])
            check("finished within the wall-clock guard", False)
            finish()
            return
        dt = float(delta_seconds)
        state["game_t"] += dt
        world = get_world()
        name = map_name(world)
        # An empty name means the world is still loading (get_world() is None); it is not a map change.
        if state["drive"] is not None and name and name != state["drive_map"]:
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
        say("ERROR (game clock %.2f s):\n%s" % (state["game_t"], traceback.format_exc()))
        check("no script error", False)
        finish()


def main():
    # Delete the old result before anything else, so a run that stops early cannot leave a stale PASS.
    try:
        if os.path.isfile(OUT):
            os.remove(OUT)
    except Exception as ex:
        unreal.log("[T006E2E] could not remove the old result: %s" % ex)
    state["gen"] = script()
    state["t0_wall"] = time.monotonic()
    # Play starts from the open level, so open the town first (the editor opens DemoLevel by default).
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
        return
    state["handle"] = unreal.register_slate_post_tick_callback(tick)
    say("play requested; the checks script runs")


main()
