# T006 door actions test (T006 brief, door test): in the mine (DemoLevel), about 30 s of play.
# Step 1: all floor doors are counted (82 expected), and each locked, stuck and secret door is checked for an E action
# (its marker has a prompt). The doors without one are named in the check's detail; plain doors are only listed.
# Step 2: a locked door is picked (2 s), another locked door is broken with three presses, a stuck door is broken, and a
# secret door is found by Search. On each marker, R cycles through its actions and comes back to the first. After each,
# the way is free (picked/opened, broken or revealed).
# The test stands near each marker (a teleport, then a look at it), checks that the player's own focus is that marker,
# then presses the marker's current action the way the E key does (PressCurrentAction). Waits are game seconds
# (Slate post-tick DeltaSeconds).
# Not tested here: a real E or R key press. Open doorways with no door actor are not part of this test.
# Deletes its old result file first. Writes Tests/t006_door_actions_result.txt after every check.
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_door_actions_result.txt")
DUNGEON = "DemoLevel"
DUNGEON_ASSET = "/Game/Maps/DemoLevel"
GUARD_WALL_S = 38.0                          # stop and write the result before the wrapper's 45 s hold closes the editor
EXPECT_DOORS = 82                            # the layout's floor doors; the door place test counts the same 82
NEAR_M = 300.0                               # a marker this close to a door (2D) is taken as that door's marker
STAND_CM = 80.0
KIND_USE, KIND_PICK, KIND_BREAK, KIND_SEARCH = 0, 2, 3, 5   # EDDDemoAction: Use=0, Alt=1, Pick=2, Break=3, Magic=4, Search=5

lines = []
checks = []
state = {"gen": None, "cur": None, "elapsed": 0.0, "handle": None,
         "done": False, "t0_wall": 0.0, "game_t": 0.0}


def write_result():
    try:
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as ex:
        unreal.log("[T006D] could not write %s: %s" % (OUT, ex))


def say(msg):
    lines.append(str(msg))
    unreal.log("[T006D] " + str(msg))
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
    # A floor door's marker has the door's id; if none does, the nearest marker within NEAR_M (PROPOSAL).
    did = str(door.get_door_id())
    for m in markers:
        if str(m.get_demo_id()) == did:
            return m, "by id"
    m, d = nearest(markers, xyz(door))
    if m is not None and d < NEAR_M:
        return m, "by place %.0f cm" % d
    return None, ""


def cycle_to_kind(marker, kind):
    for _ in range(len(marker.get_action_names())):
        if marker.get_current_action_kind() == kind:
            return True
        marker.cycle_action()
    return marker.get_current_action_kind() == kind


def lap_check(marker, label):
    names = list(marker.get_action_names())
    start = marker.get_action_index()
    seen = []
    for _ in range(len(names)):
        marker.cycle_action()
        seen.append(marker.get_current_action_kind())
    back = marker.get_action_index() == start
    # A door with one action (a stuck or secret door) must come back to that one action.
    check("%s: R cycles round and comes back to the first" % label, back,
          "actions %s, kinds in turn %s, back to start %s" % (names, seen, back))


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


def use_pick(door, marker):
    label = "locked door %s (pick)" % door.get_door_id()
    ok = yield from stand_near(marker, label)
    if not ok:
        return
    lap_check(marker, label)
    check("%s: R reaches picking" % label, cycle_to_kind(marker, KIND_PICK),
          "kind %s" % marker.get_current_action_kind())
    marker.press_current_action()
    yield ("wait", 2.5)
    check("%s: picked in 2 s" % label, door.is_unlocked(), "is_unlocked %s" % door.is_unlocked())
    cycle_to_kind(marker, KIND_USE)
    marker.press_current_action()
    yield ("wait", 1.0)
    check("%s: the way is free (E opens it)" % label, door.is_target_open(),
          "is_target_open %s" % door.is_target_open())


def use_break(door, marker, label):
    ok = yield from stand_near(marker, label)
    if not ok:
        return
    lap_check(marker, label)
    check("%s: R reaches breaking" % label, cycle_to_kind(marker, KIND_BREAK),
          "kind %s" % marker.get_current_action_kind())
    marker.press_current_action()
    yield ("wait", 0.5)
    marker.press_current_action()
    yield ("wait", 0.5)
    check("%s: not broken after two blows" % label, not door.is_broken(), "is_broken %s" % door.is_broken())
    marker.press_current_action()
    yield ("wait", 1.0)
    check("%s: broken with three blows, the way is free" % label, door.is_broken(),
          "is_broken %s" % door.is_broken())


def use_stuck(door, marker, label):
    # A stuck door breaks on the third press (T006 brief: it takes three now, not one), like a locked door broken by blows.
    ok = yield from stand_near(marker, label)
    if not ok:
        return
    lap_check(marker, label)
    check("%s: R reaches breaking" % label, cycle_to_kind(marker, KIND_BREAK),
          "kind %s" % marker.get_current_action_kind())
    marker.press_current_action()
    yield ("wait", 0.5)
    marker.press_current_action()
    yield ("wait", 0.5)
    check("%s: not broken after two blows" % label, not door.is_broken(), "is_broken %s" % door.is_broken())
    marker.press_current_action()
    yield ("wait", 1.0)
    check("%s: broken with three blows, the way is free" % label, door.is_broken(),
          "is_broken %s" % door.is_broken())


def use_search(door, marker):
    label = "secret door %s (search)" % door.get_door_id()
    ok = yield from stand_near(marker, label)
    if not ok:
        return
    lap_check(marker, label)
    check("%s: R reaches Search" % label, cycle_to_kind(marker, KIND_SEARCH),
          "kind %s" % marker.get_current_action_kind())
    marker.press_current_action()
    yield ("wait", 1.0)
    check("%s: found by Search, the way is free" % label, door.is_revealed(),
          "is_revealed %s" % door.is_revealed())


def script():
    yield ("wait", 1.0)
    world = get_world()
    name = map_name(world)
    say("START map %s" % name)
    check("starts in DemoLevel", DUNGEON in name, "map %s" % name)

    doors = actors_named(world, "DDFloorDoor")
    markers = actors_exact(world, "DDDemoInteractable")
    check("the floor doors are found (82 expected)", len(doors) == EXPECT_DOORS,
          "%d doors, %d markers" % (len(doors), len(markers)))

    # Step 1: every locked, stuck and secret door has something for E.
    usable = {"locked": [], "stuck": [], "secret": []}
    missing = []
    plain_missing = []
    for d in doors:
        kind = str(d.get_kind_text())
        m, how = marker_for(d, markers)
        prompt = str(m.get_prompt_text()) if m is not None else ""
        if kind == "plain":
            if not prompt:
                plain_missing.append("%s" % d.get_door_id())
            continue
        if not prompt:
            missing.append("%s(%s)" % (d.get_door_id(), kind))
        else:
            usable[kind].append((d, m))
    check("every locked, stuck and secret door has something for E", not missing,
          "without an E action: %s" % (", ".join(missing) if missing else "none"))
    say("INFO plain doors without an E action: %s" % (", ".join(plain_missing) if plain_missing else "none"))

    if len(usable["locked"]) < 2 or not usable["stuck"] or not usable["secret"]:
        check("a locked pair, a stuck and a secret door can be used", False,
              "locked %d, stuck %d, secret %d" % (len(usable["locked"]), len(usable["stuck"]), len(usable["secret"])))
        return

    d, m = usable["locked"][0]
    yield from use_pick(d, m)

    d, m = usable["locked"][1]
    yield from use_break(d, m, "locked door %s (break)" % d.get_door_id())

    d, m = usable["stuck"][0]
    yield from use_stuck(d, m, "stuck door %s (break)" % d.get_door_id())

    d, m = usable["secret"][0]
    yield from use_search(d, m)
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
    say("T006 DOOR ACTIONS TEST: %s" % ("PASS" if passed else "FAIL"))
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
        unreal.log("[T006D] could not remove the old result: %s" % ex)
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
    say("play requested; the door actions script runs")


main()
