# T006 walk-to-town test (T006 brief, dungeon fixes step 5): the player stands in the mine just short of the town doorway
# and walks straight toward y -500 (the -Y direction). The doorway trigger should carry the player out into town.
# No pictures. Waits are game seconds (Slate post-tick DeltaSeconds). Deletes its old result file first.
# Writes Tests/t006_walk_town_result.txt after every check.
# Not tested here: a real key press or a real walk from the town side; this test teleports to the start spot and walks.
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_walk_town_result.txt")
TOWN = "TownLevel"
DUNGEON = "DemoLevel"
GUARD_WALL_S = 38.0                          # stop and write the result before the wrapper's 45 s hold closes the editor
WALK_START = (5380.0, -100.0, 100.0)         # in the mine, just short of the town doorway (walking height z 100)
WALK_DIR = (0.0, -1.0, 0.0)                  # straight toward y -500
TOWN_ARRIVAL = (0.0, 11350.0, 0.0)           # the from_dungeon spawn the town should place us on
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
        unreal.log("[T006W] could not write %s: %s" % (OUT, ex))


def say(msg):
    lines.append(str(msg))
    unreal.log("[T006W] " + str(msg))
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
    say("DRIVE %s: heading %s from map %s, start %s (timeout %.1f s)"
        % (label, (vec.x, vec.y), state["drive_map"], pawn_xyz(), timeout))
    yield ("until", in_map(expect_map), timeout)
    state["drive"] = None
    say("DRIVE %s ends: map %s, pawn %s" % (label, map_name(get_world()), pawn_xyz()))


def script():
    yield ("wait", 1.0)
    name = map_name(get_world())
    say("START map %s" % name)
    check("starts in DemoLevel (the mine)", DUNGEON in name, "map %s" % name)

    teleport(WALK_START)
    yield ("wait", 0.5)
    xyz = pawn_xyz()
    check("placed just short of the town doorway", xyz is not None and dist2d(xyz, WALK_START) < ARRIVE_NEAR_CM,
          "pawn %s" % (xyz,))

    yield from drive(unreal.Vector(WALK_DIR[0], WALK_DIR[1], WALK_DIR[2]), TOWN, 10.0, "mine to town")
    name = map_name(get_world())
    check("walking straight toward y -500 brings the player into TownLevel", TOWN in name, "map %s" % name)

    yield ("until", near_pred(TOWN_ARRIVAL), 8.0)
    xyz = pawn_xyz()
    check("town arrival at from_dungeon (0, 11350)", xyz is not None and dist2d(xyz, TOWN_ARRIVAL) < ARRIVE_NEAR_CM,
          "pawn %s" % (xyz,))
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
    say("T006 WALK TO TOWN TEST: %s" % ("PASS" if passed else "FAIL"))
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
        unreal.log("[T006W] could not remove the old result: %s" % ex)
    state["gen"] = script()
    state["t0_wall"] = time.monotonic()
    try:
        les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        loaded = les.load_level("/Game/Maps/DemoLevel")
        say("load DemoLevel for play: %s" % ("ok" if loaded else "returned False"))
    except Exception:
        say("could not load DemoLevel:\n" + traceback.format_exc())
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
    except Exception:
        say("NOT RUN - editor_request_begin_play failed:\n" + traceback.format_exc())
        return
    state["handle"] = unreal.register_slate_post_tick_callback(tick)
    say("play requested; the walk script runs")


main()
