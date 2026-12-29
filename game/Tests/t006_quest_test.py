# T006 quest test (T006 brief step 1): the Mysterious Figure's task from start to end, in one short editor run.
# Town: E offers, E accepts (the same calls the key press makes). Walk into the mine doorway; the dungeon loads with the
# quest. Teleport to the ore lift node (the arrival check records the observation there). Walk back out through the
# dungeon's town doorway; in town, E reports to the figure: quest completed.
# Nothing else: no pictures, no shop, no waits beyond what a step needs. Waits are game seconds (Slate post-tick DeltaSeconds).
# Deletes its old result file first. Writes Tests/t006_quest_result.txt after every check.
# Not tested here: a real E key press (the test calls the same functions the key press calls), and the walk inside the
# mine (the test teleports to the ore lift node).
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_quest_result.txt")
TOWN = "TownLevel"
DUNGEON = "DemoLevel"
GUARD_WALL_S = 38.0                          # stop and write the result before the wrapper's 45 s hold closes the editor

FIGURE_SPOT = (-2990.0, -1960.0, 100.0)      # the Mysterious Figure's press-E spot (ADDTownFigure)
FIGURE_STAND = (-2990.0, -1900.0, 100.0)     # 60 cm in front of it
FROM_DUNGEON_SPAWN = (0.0, 10300.0, 100.0)   # walk-in start in town, facing -Y, just short of the mine doorway
FROM_DUNGEON_ARRIVAL = (0.0, 11350.0, 0.0)   # the from_dungeon spawn the town should place us on
FROM_TOWN_ARRIVAL = (5600.0, 0.0, 0.0)       # the from_town spawn the dungeon should place us on
ORE_LIFT_SPOT = (6400.0, 2400.0, 100.0)      # dungeon layout ore_lift_ore_lift, node "ore_lift"
ARRIVE_NEAR_CM = 300.0
DOOR_NEAR_M = 100.0

lines = []
checks = []
state = {"gen": None, "cur": None, "elapsed": 0.0, "drive": None, "drive_map": "", "handle": None,
         "done": False, "t0_wall": 0.0, "game_t": 0.0}


def write_result():
    try:
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as ex:
        unreal.log("[T006Q] could not write %s: %s" % (OUT, ex))


def say(msg):
    lines.append(str(msg))
    unreal.log("[T006Q] " + str(msg))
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


def look_at(p):
    # Turn the view toward a point, so the figure is in view when E is pressed.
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


def in_map(name):
    return lambda: (name in map_name(get_world()))


def near_pred(p):
    def fn():
        xyz = pawn_xyz()
        return xyz is not None and dist2d(xyz, p) < ARRIVE_NEAR_CM
    return fn


def quest_text(world):
    # The save text of the quest component on the dungeon Director (empty when not in the dungeon).
    for d in actors_named(world, "DemoDirector"):
        try:
            comps = d.get_components_by_class(unreal.ActorComponent)
        except Exception:
            comps = []
        for c in comps:
            if class_name(c).endswith("DDQuestComponent"):
                try:
                    return str(c.save_state_text())
                except Exception:
                    return ""
    return ""


def observed_in_dungeon():
    return "observed" in quest_text(get_world())


def drive(vec, expect_map, timeout, label):
    # Walk in world direction vec until the map becomes expect_map or timeout (game seconds).
    state["drive"] = vec
    state["drive_map"] = map_name(get_world())
    say("DRIVE %s: heading %s from map %s (timeout %.1f s)" % (label, (vec.x, vec.y), state["drive_map"], timeout))
    yield ("until", in_map(expect_map), timeout)
    state["drive"] = None
    say("DRIVE %s ends: map %s, pawn %s" % (label, map_name(get_world()), pawn_xyz()))


def script():
    # Start in town.
    yield ("wait", 1.0)
    name = map_name(get_world())
    say("START map %s" % name)
    check("starts in TownLevel", TOWN in name, "map %s" % name)

    # E offers, E accepts the Mysterious Figure's task.
    fig_list = actors_named(get_world(), "TownFigure")
    fig, fd = nearest(fig_list, FIGURE_SPOT)
    check("town figure found at its press-E spot", fig is not None and fd < DOOR_NEAR_M, "distance %.1f" % fd)
    if fig is not None:
        check("quest starts not_offered", fig.quest_state_text() == "not_offered",
              "state %r" % fig.quest_state_text())
        check("figure prompt reads take the task", fig.prompt_text() == "E  Talk to the figure",
              "prompt %r" % fig.prompt_text())
        teleport(FIGURE_STAND)
        look_at(FIGURE_SPOT)
        yield ("wait", 0.5)
        fig.press_interact(False)                       # E: he offers
        yield ("wait", 0.2)
        check("E offers: the offer line is on screen", fig.last_message_text() != "",
              "line %r" % fig.last_message_text())
        check("after the offer the prompt is accept or refuse", "Accept" in fig.prompt_text(),
              "prompt %r" % fig.prompt_text())
        fig.press_interact(False)                       # E: the player takes the task
        yield ("wait", 0.2)
        check("E accepts: quest active", fig.quest_state_text() == "active", "state %r" % fig.quest_state_text())

    # Walk into the mine doorway; the fade, then the dungeon loads with the quest.
    teleport(FROM_DUNGEON_SPAWN)
    yield ("wait", 0.5)
    yield from drive(unreal.Vector(0.0, 1.0, 0.0), DUNGEON, 10.0, "town to mine doorway")
    name = map_name(get_world())
    check("walking into the mine doorway loads DemoLevel", DUNGEON in name, "map %s" % name)

    # Arrival in the dungeon; the quest is carried in.
    yield ("until", near_pred(FROM_TOWN_ARRIVAL), 8.0)
    xyz = pawn_xyz()
    check("dungeon arrival at from_town (5600, 0)", xyz is not None and dist2d(xyz, FROM_TOWN_ARRIVAL) < ARRIVE_NEAR_CM,
          "pawn %s" % (xyz,))
    qt = quest_text(get_world())
    check("quest carried into the mine (active)", "active" in qt, "save text %r" % qt[:160])

    # The ore lift: the arrival check should record the figure's observation.
    teleport(ORE_LIFT_SPOT)
    yield ("until", observed_in_dungeon, 5.0)
    qt = quest_text(get_world())
    check("reached the ore lift: the figure's task is observed", "observed" in qt, "save text %r" % qt[:160])

    # Walk back out through the dungeon's town doorway.
    teleport((FROM_TOWN_ARRIVAL[0], FROM_TOWN_ARRIVAL[1], 100.0))   # walking height (z 100), as the spawn puts the pawn
    yield ("wait", 0.3)
    yield from drive(unreal.Vector(0.0, -1.0, 0.0), TOWN, 10.0, "dungeon back to town")
    name = map_name(get_world())
    check("walking back through the doorway loads TownLevel", TOWN in name, "map %s" % name)
    yield ("until", near_pred(FROM_DUNGEON_ARRIVAL), 8.0)
    xyz = pawn_xyz()
    check("town arrival at from_dungeon (0, 11350)", xyz is not None and dist2d(xyz, FROM_DUNGEON_ARRIVAL) < ARRIVE_NEAR_CM,
          "pawn %s" % (xyz,))

    # Report to the figure in town (E).
    fig_list = actors_named(get_world(), "TownFigure")
    fig, fd = nearest(fig_list, FIGURE_SPOT)
    check("town figure found again after the return", fig is not None and fd < DOOR_NEAR_M, "distance %.1f" % fd)
    if fig is not None:
        check("quest came back from the mine (observed)", "observed" in fig.quest_state_text(),
              "state %r" % fig.quest_state_text())
        teleport(FIGURE_STAND)
        look_at(FIGURE_SPOT)
        yield ("wait", 0.4)
        fig.press_interact(False)                       # E: report what was seen
        yield ("wait", 0.3)
        check("E reports: quest completed", fig.quest_state_text() == "completed",
              "state %r" % fig.quest_state_text())
        check("the report gave a reply line", fig.last_message_text() != "", "line %r" % fig.last_message_text())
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
    say("T006 QUEST TEST: %s" % ("PASS" if passed else "FAIL"))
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
        unreal.log("[T006Q] could not remove the old result: %s" % ex)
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
        return
    state["handle"] = unreal.register_slate_post_tick_callback(tick)
    say("play requested; the quest script runs")


main()
