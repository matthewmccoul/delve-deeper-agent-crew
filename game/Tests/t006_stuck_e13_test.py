# T006 point 6 check: stuck door e13 takes three presses of E (the first two shake it, the third breaks it open).
# In the mine (DemoLevel), about 15 s of play. Stands at the e13 marker (a teleport, then a look at it), checks the
# player's focus is that marker, then presses the marker's current action the way the E key does (PressCurrentAction).
# After press 1 and press 2 the door must still be standing; after press 3 it must be broken and the way free.
# Not tested here: a real E key press, and the shake itself (its movement is not read back).
# Deletes its old result file first. Writes Tests/t006_stuck_e13_result.txt after every check.
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_stuck_e13_result.txt")
DUNGEON = "DemoLevel"
DUNGEON_ASSET = "/Game/Maps/DemoLevel"
GUARD_WALL_S = 38.0                          # stop and write the result before the wrapper's 45 s hold closes the editor
NEAR_M = 300.0                               # a marker this close to a door (2D) is taken as that door's marker
STAND_CM = 80.0
DOOR_ID = "e13"

lines = []
checks = []
state = {"gen": None, "cur": None, "elapsed": 0.0, "handle": None,
         "done": False, "t0_wall": 0.0, "game_t": 0.0}


def write_result():
    try:
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as ex:
        unreal.log("[T006S] could not write %s: %s" % (OUT, ex))


def say(msg):
    lines.append(str(msg))
    unreal.log("[T006S] " + str(msg))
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


def actors_exact(world, name):
    out = []
    if world is None:
        return out
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        if class_name(a) == name:
            out.append(a)
    return out


def xyz(a):
    loc = a.get_actor_location()
    return (loc.x, loc.y, loc.z)


def dist2d(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


def nearest(actors, p):
    best, best_d = None, 1e12
    for a in actors:
        d = dist2d(xyz(a), p)
        if d < best_d:
            best, best_d = a, d
    return best, best_d


def teleport(p):
    pawn = get_pawn(get_world())
    if pawn is not None:
        pawn.set_actor_location(unreal.Vector(p[0], p[1], p[2]), False, True)


def look_at(p):
    world = get_world()
    pawn = get_pawn(world)
    if pawn is None:
        return
    loc = pawn.get_actor_location()
    yaw = math.degrees(math.atan2(p[1] - loc.y, p[0] - loc.x))
    try:
        ctrl = unreal.GameplayStatics.get_player_controller(world, 0)
        ctrl.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-8.0, yaw=yaw))
    except Exception:
        say("look_at: could not set the view: " + traceback.format_exc())


def pawn_focus():
    pawn = get_pawn(get_world())
    if pawn is None:
        return None
    try:
        return pawn.get_focus()
    except Exception:
        say("get_focus is not reachable from Python:\n" + traceback.format_exc())
        return None


def marker_for(door, markers):
    # The stuck door's marker has the door's id; if none does, the nearest marker within NEAR_M (PROPOSAL).
    did = str(door.get_door_id())
    for m in markers:
        if str(m.get_demo_id()) == did:
            return m, "by id"
    m, d = nearest(markers, xyz(door))
    if m is not None and d < NEAR_M:
        return m, "by place %.0f cm" % d
    return None, ""


def stand_near(marker, label):
    # Try a spot in front of the marker, then behind it, until the player's focus is that marker.
    fwd = marker.get_actor_forward_vector()
    p = xyz(marker)
    fo = None
    for sign in (1.0, -1.0):
        teleport((p[0] + sign * STAND_CM * fwd.x, p[1] + sign * STAND_CM * fwd.y, 100.0))
        look_at(p)
        yield ("wait", 0.6)
        fo = pawn_focus()
        if fo is not None and fo.get_name() == marker.get_name():
            break
    ok = fo is not None and fo.get_name() == marker.get_name()
    check("%s: focus is its marker" % label, ok,
          "focus %s" % (fo.get_name() if fo is not None else "none"))
    return ok


def script():
    yield ("wait", 1.0)
    world = get_world()
    name = map_name(world)
    say("START map %s" % name)
    check("starts in DemoLevel", DUNGEON in name, "map %s" % name)

    doors = [d for d in actors_named(world, "DDFloorDoor") if str(d.get_door_id()) == DOOR_ID]
    markers = actors_exact(world, "DDDemoInteractable")
    check("door %s is found" % DOOR_ID, len(doors) == 1, "%d found" % len(doors))
    if not doors:
        return
    door = doors[0]
    marker, how = marker_for(door, markers)
    check("door %s has an E marker with a prompt" % DOOR_ID,
          marker is not None and bool(str(marker.get_prompt_text())),
          "marker %s (%s), prompt '%s'" % (marker.get_name() if marker else "none", how,
                                           str(marker.get_prompt_text()) if marker else ""))
    if marker is None:
        return
    check("door %s starts standing" % DOOR_ID, not door.is_broken(), "is_broken %s" % door.is_broken())

    ok = yield from stand_near(marker, "stuck door %s" % DOOR_ID)
    if not ok:
        return

    marker.press_current_action()
    yield ("wait", 0.8)
    check("%s: press 1 does not break it" % DOOR_ID, not door.is_broken(), "is_broken %s" % door.is_broken())

    marker.press_current_action()
    yield ("wait", 0.8)
    check("%s: press 2 does not break it" % DOOR_ID, not door.is_broken(), "is_broken %s" % door.is_broken())

    marker.press_current_action()
    yield ("wait", 1.0)
    check("%s: press 3 breaks it, the way is free" % DOOR_ID, door.is_broken(),
          "is_broken %s" % door.is_broken())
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
    say("T006 STUCK E13 TEST: %s" % ("PASS" if passed else "FAIL"))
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
    try:
        if os.path.isfile(OUT):
            os.remove(OUT)
    except Exception as ex:
        unreal.log("[T006S] could not remove the old result: %s" % ex)
    state["gen"] = script()
    state["t0_wall"] = time.monotonic()
    try:
        les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        loaded = les.load_level(DUNGEON_ASSET)
        say("load DemoLevel for play: %s" % ("ok" if loaded else "returned False"))
    except Exception:
        say("could not load DemoLevel:\n" + traceback.format_exc())
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
    except Exception:
        say("NOT RUN - editor_request_begin_play failed:\n" + traceback.format_exc())
        return
    state["handle"] = unreal.register_slate_post_tick_callback(tick)
    say("play requested; the stuck door script runs")


main()
