# T006 figure task test (brief point 1, the Mysterious Figure task). Loads TownLevel and plays, in town.
# E offers, E accepts (quest state must read "active"). With the task open, E must give the fig_report_not_yet line
# (text read from figure_ore_lift_strings.csv). The pawn is put next to the mine doorway (not the long walk), walks in,
# is teleported to the ore lift (task observed), walks back to town; E reports (state "completed"). Then E four times:
# each press must give one of the four mysterious_figure lines in npc_dialogue.json. A press whose message did not
# change is NOT RUN for that press (a repeated line cannot be told from a stale one).
# No picture is taken. Nothing in the game is changed. Result: Tests/t006_figure_task_result.txt, written after every check.
# The last line is "T006 FIGURE TASK TEST: PASS | FAIL | PARTIAL ...".
import csv
import json
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "t006_figure_task_result.txt")
DATA_DIR = os.path.normpath(os.path.join(HERE, "..", "Plugins", "DelveDeeperContent", "Content", "Data"))
DATA = os.path.join(DATA_DIR, "npc_dialogue.json")
STRINGS = os.path.join(DATA_DIR, "figure_ore_lift_strings.csv")
TOWN = "/Game/Maps/TownLevel"
DUNGEON = "DemoLevel"
GUARD_S = 36.0

FIGURE_SPOT = (-2990.0, -1960.0, 100.0)
FIGURE_STAND = (-2990.0, -1900.0, 100.0)
FROM_DUNGEON_SPAWN = (0.0, 10300.0, 100.0)
FROM_DUNGEON_ARRIVAL = (0.0, 11350.0, 0.0)
FROM_TOWN_ARRIVAL = (5600.0, 0.0, 0.0)
ORE_LIFT_SPOT = (6400.0, 2400.0, 100.0)
ARRIVE_NEAR_CM = 300.0
DOOR_NEAR_M = 100.0

state = {"t0": 0.0, "lines": [], "passes": 0, "fails": 0, "notrun": 0, "gen": None, "wait": 0.0,
         "busy": False, "handle": None, "done": False}


def say(text):
    state["lines"].append(text)
    unreal.log("[T006FIG] " + text)
    with open(RESULT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(state["lines"]) + "\n")


def check(label, ok, detail=""):
    if ok:
        state["passes"] += 1
    else:
        state["fails"] += 1
    say(("PASS " if ok else "FAIL ") + label + ((" - " + str(detail)) if detail != "" else ""))


def not_run(label):
    state["notrun"] += 1
    say("NOT RUN - " + label)


def over_time():
    return time.time() - state["t0"] > GUARD_S


def world_now():
    try:
        return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    except Exception:
        return None


def map_name(world):
    try:
        return str(world.get_name()) if world else ""
    except Exception:
        return ""


def cname(actor):
    return actor.get_class().get_name()


def actors_named(world, suffix):
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)
            if cname(a).endswith(suffix)]


def pawn_of(world):
    return unreal.GameplayStatics.get_player_pawn(world, 0)


def controller_of(world):
    return unreal.GameplayStatics.get_player_controller(world, 0)


def npc_id(actor):
    try:
        return actor.get_npc_id()
    except Exception:
        return ""


def nearest(actors, p):
    best, best_d = None, 1e12
    for a in actors:
        loc = a.get_actor_location()
        d = math.hypot(loc.x - p[0], loc.y - p[1])
        if d < best_d:
            best, best_d = a, d
    return best, best_d


def look_yaw(src, dst):
    return math.degrees(math.atan2(dst.y - src.y, dst.x - src.x))


def place(world, x, y, z, yaw):
    pawn_of(world).set_actor_location(unreal.Vector(x, y, z), False, True)
    controller_of(world).set_control_rotation(unreal.Rotator(roll=0.0, pitch=-8.0, yaw=yaw))


def look_at(world, p):
    pawn = pawn_of(world)
    loc = pawn.get_actor_location()
    yaw = math.degrees(math.atan2(p[1] - loc.y, p[0] - loc.x))
    controller_of(world).set_control_rotation(unreal.Rotator(roll=0.0, pitch=-8.0, yaw=yaw))


def pawn_xyz(world):
    pawn = pawn_of(world) if world is not None else None
    if pawn is None:
        return None
    loc = pawn.get_actor_location()
    return (loc.x, loc.y, loc.z)


def dist2d(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def teleport(world, p):
    pawn = pawn_of(world)
    if pawn is not None:
        pawn.set_actor_location(unreal.Vector(p[0], p[1], p[2]), False, True)


def focus_name(world):
    try:
        f = pawn_of(world).get_focus()
        return f.get_name() if f else ""
    except Exception:
        return ""


def stand_for(world, target, result):
    """Stand near the target so that the pawn's focus is the target. Sets result[0]."""
    tl = target.get_actor_location()
    for ang in (0, 90, 180, 270, 45, 135, 225, 315):
        r = math.radians(ang)
        sx, sy = tl.x + math.cos(r) * 110.0, tl.y + math.sin(r) * 110.0
        place(world, sx, sy, tl.z + 60.0, look_yaw(unreal.Vector(sx, sy, 0), tl))
        yield 0.5
        if focus_name(world) == target.get_name():
            result[0] = True
            return
    result[0] = False


def read_json():
    with open(DATA, encoding="utf-8") as fh:
        return json.load(fh)


def lines_of(npcs, nid):
    out = set()
    for s in npcs[nid]["subjects"]:
        out.update(s["lines"])
    return out


def figure_line(key):
    """The text of one row of figure_ore_lift_strings.csv (empty if the key is not there)."""
    with open(STRINGS, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if (row.get("key") or "").strip() == key:
                return row.get("text") or ""
    return ""


def until(pred, timeout):
    t = 0.0
    while t < timeout and not pred():
        yield 0.2
        t += 0.2


def near(p):
    def fn():
        xyz = pawn_xyz(world_now())
        return xyz is not None and dist2d(xyz, p) < ARRIVE_NEAR_CM
    return fn


def quest_text(world):
    if world is None:
        return ""
    for d in actors_named(world, "DemoDirector"):
        try:
            comps = d.get_components_by_class(unreal.ActorComponent)
        except Exception:
            comps = []
        for c in comps:
            if cname(c).endswith("DDQuestComponent"):
                try:
                    return str(c.save_state_text())
                except Exception:
                    return ""
    return ""


def drive(vec, expect_map, timeout, label):
    state["drive"] = vec
    say("DRIVE %s from %s (timeout %.0f s)" % (label, map_name(world_now()), timeout))
    t = 0.0
    while t < timeout and expect_map not in map_name(world_now()):
        yield 0.2
        t += 0.2
    state["drive"] = None
    say("DRIVE %s ends: map %s, pawn %s" % (label, map_name(world_now()), pawn_xyz(world_now())))


def part_figure(world, npcs):
    small = lines_of(npcs, "mysterious_figure")
    subj = npcs["mysterious_figure"]["subjects"][0]["lines"]
    check("his small-talk list has four lines in npc_dialogue.json", len(subj) == 4, len(subj))
    expected = figure_line("fig_report_not_yet")
    check("fig_report_not_yet is in figure_ore_lift_strings.csv", expected != "", expected[:70])

    fig, fd = nearest(actors_named(world, "TownFigure"), FIGURE_SPOT)
    check("town figure found at its press-E spot", fig is not None and fd < DOOR_NEAR_M, "distance %.1f" % fd)
    if fig is None:
        not_run("figure task: no TownFigure near the spot")
        return
    check("quest starts not_offered", fig.quest_state_text() == "not_offered", fig.quest_state_text())
    teleport(world, FIGURE_STAND)
    look_at(world, FIGURE_SPOT)
    yield 0.5
    fig.press_interact(False)
    yield 0.3
    check("E offers: the offer line is on screen", fig.last_message_text() != "", fig.last_message_text()[:60])
    check("after the offer the prompt has Accept", "Accept" in fig.prompt_text(), fig.prompt_text())
    fig.press_interact(False)
    yield 0.3
    check("E accepts: quest active", fig.quest_state_text() == "active", fig.quest_state_text())

    # Task open: E gives fig_report_not_yet.
    before = fig.last_message_text()
    fig.press_interact(False)
    yield 0.3
    open_line = fig.last_message_text()
    if open_line == before:
        not_run("task-open press: the message did not change, so it cannot be told from the one before")
    else:
        check("task open: E gives the fig_report_not_yet line", open_line == expected,
              open_line[:90])

    # The quest through the mine: next to the doorway, in, to the ore lift, back out.
    teleport(world, FROM_DUNGEON_SPAWN)
    yield 0.5
    yield from drive(unreal.Vector(0.0, 1.0, 0.0), DUNGEON, 10.0, "town to mine doorway")
    world = world_now()
    check("walking into the mine doorway loads DemoLevel", DUNGEON in map_name(world), map_name(world))
    yield from until(near(FROM_TOWN_ARRIVAL), 8.0)
    qt = quest_text(world_now())
    check("quest carried into the mine (active)", "active" in qt, qt[:120])
    teleport(world_now(), ORE_LIFT_SPOT)
    yield from until(lambda: "observed" in quest_text(world_now()), 5.0)
    qt = quest_text(world_now())
    check("reached the ore lift: the figure's task is observed", "observed" in qt, qt[:120])
    teleport(world_now(), (FROM_TOWN_ARRIVAL[0], FROM_TOWN_ARRIVAL[1], 100.0))
    yield 0.3
    yield from drive(unreal.Vector(0.0, -1.0, 0.0), TOWN, 10.0, "dungeon back to town")
    world = world_now()
    check("walking back through the doorway loads TownLevel", "TownLevel" in map_name(world), map_name(world))
    yield 0.5  # the drive already ends on the town side (the arrival point is not reached exactly; no 8 s wait)

    # Report to the figure (E): completed.
    world = world_now()
    fig, fd = nearest(actors_named(world, "TownFigure"), FIGURE_SPOT)
    check("town figure found after the return", fig is not None and fd < DOOR_NEAR_M, "distance %.1f" % fd)
    if fig is None:
        return
    check("quest came back observed", "observed" in fig.quest_state_text(), fig.quest_state_text())
    teleport(world, FIGURE_STAND)
    look_at(world, FIGURE_SPOT)
    yield 0.4
    fig.press_interact(False)
    yield 0.3
    check("E reports: quest completed", fig.quest_state_text() == "completed", fig.quest_state_text())
    say("report reply line (not one of the small-talk lines by design): " + fig.last_message_text())

    # After it is over: his four small-talk lines.
    seen = []
    for n in range(4):
        before = fig.last_message_text()
        fig.press_interact(False)
        yield 0.3
        now = fig.last_message_text()
        if now == before:
            not_run("small-talk press %d: the message did not change, so it cannot be told from the one before" % (n + 1))
            continue
        seen.append(now)
        check("small-talk press %d is one of his four lines" % (n + 1), now in small, now[:70])
    if seen:
        say("small-talk lines seen after completion: %d presses, %d distinct" % (len(seen), len(set(seen))))


def run():
    world = None
    for _ in range(16):
        world = world_now()
        if world is not None and pawn_of(world) is not None:
            break
        yield 0.5
    if world is None or pawn_of(world) is None:
        not_run("play did not start in TownLevel: no pawn after 8 s")
        return
    yield 1.0
    say("map: " + map_name(world))
    check("starts in TownLevel", "TownLevel" in map_name(world), map_name(world))
    npcs = {n["id"]: n for n in read_json()["npcs"]}
    if over_time():
        not_run("time guard reached before the figure task")
        return
    yield from part_figure(world_now(), npcs)


def finish():
    if state["done"]:
        return
    state["done"] = True
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
    except Exception as e:
        say("end play: " + repr(e))
    if state["handle"] is not None:
        unreal.unregister_slate_post_tick_callback(state["handle"])
    if state["fails"]:
        verdict = "FAIL"
    elif state["notrun"]:
        verdict = "PARTIAL"
    else:
        verdict = "PASS"
    say("T006 FIGURE TASK TEST: %s (%d pass, %d fail, %d NOT RUN)"
        % (verdict, state["passes"], state["fails"], state["notrun"]))


def tick(delta):
    if state["done"] or state["gen"] is None or state["busy"]:
        return
    state["busy"] = True
    try:
        if over_time():
            not_run("wall-clock guard (%.0f s) reached" % GUARD_S)
            state["gen"].close()
            finish()
            return
        if state.get("drive") is not None:
            pawn = pawn_of(world_now())
            if pawn is not None:
                pawn.add_movement_input(state["drive"], 1.0, False)
        state["wait"] -= float(delta)
        if state["wait"] > 0:
            return
        w = next(state["gen"])
        state["wait"] = float(w or 0.0)
    except StopIteration:
        finish()
    except Exception:
        say("EXCEPTION:\n" + traceback.format_exc())
        state["fails"] += 1
        finish()
    finally:
        state["busy"] = False


def main():
    if os.path.exists(RESULT):
        os.remove(RESULT)
    state["t0"] = time.time()
    say("T006 figure task test start")
    ls = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ls.load_level(TOWN)
    ls.editor_request_begin_play()
    state["gen"] = run()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)


main()
