# T006 dungeon talk test (brief points 1 and 2): the bandits and the boss, in DemoLevel.
# Loads DemoLevel directly and plays. Stands 150 cm before three of the eight bandits, looks at each, presses E three
# times and reads the prompt and the line each time. A bandit counts as walking when it moved 6 cm or more in the
# 0.3 s before a press; it is judged as stopped if it moved less than 2 cm in the 0.8 s after the press.
# Then the boss: his talk before the toll is paid is recorded as it is (the brief gives no text to judge it by); his
# lines after the toll are reached only if the gold can be set from Python (the quest test does not set gold).
# Nothing in the game is changed. Result: Tests/t006_talk_dungeon_result.txt, written after every check.
# The last line is "T006 DUNGEON TALK TEST: PASS | FAIL | NOT RUN ...".
import json
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "t006_talk_dungeon_result.txt")
DATA = os.path.normpath(os.path.join(HERE, "..", "Plugins", "DelveDeeperContent",
                                     "Content", "Data", "npc_dialogue.json"))
DEMO = "/Game/Maps/DemoLevel"
GUARD_S = 36.0                 # stop and write the result before the wrapper closes the editor
RADII = (150.0, 120.0)         # stand 150 cm before the talker; 120 cm if it cannot be faced from there
WALK_CM = 6.0                  # moved this far in 0.3 s: walking
STILL_CM = 2.0                 # moved less than this in 0.8 s: standing

state = {"t0": 0.0, "lines": [], "fails": 0, "passes": 0, "notrun": 0, "gen": None, "wait": 0.0,
         "busy": False, "handle": None, "done": False}


def say(text):
    state["lines"].append(text)
    unreal.log("[T006D] " + text)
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


def cname(actor):
    return actor.get_class().get_name()


def find_by(world, needle):
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)
            if needle in cname(a)]


def pawn_of(world):
    return unreal.GameplayStatics.get_player_pawn(world, 0)


def controller_of(world):
    return unreal.GameplayStatics.get_player_controller(world, 0)


def focus_name(world):
    try:
        f = pawn_of(world).get_focus()
        return f.get_name() if f else ""
    except Exception:
        return ""


def npc_id(actor):
    try:
        return actor.get_npc_id()
    except Exception:
        return ""


def pos(actor):
    loc = actor.get_actor_location()
    return (loc.x, loc.y)


def d2(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


def look_yaw(src, dst):
    return math.degrees(math.atan2(dst.y - src.y, dst.x - src.x))


def place(world, x, y, z, yaw):
    pawn_of(world).set_actor_location(unreal.Vector(x, y, z), False, True)
    controller_of(world).set_control_rotation(unreal.Rotator(roll=0.0, pitch=-8.0, yaw=yaw))


def stand_for(world, target, result):
    """Stand before the target, facing it. result[0] is True when the view's focus is the target."""
    tl = target.get_actor_location()
    for rad in RADII:
        for ang in (0, 90, 180, 270):
            r = math.radians(ang)
            sx, sy = tl.x + math.cos(r) * rad, tl.y + math.sin(r) * rad
            place(world, sx, sy, tl.z + 60.0, look_yaw(unreal.Vector(sx, sy, 0), tl))
            yield 0.5
            if focus_name(world) == target.get_name():
                result[0] = True
                return
    result[0] = False


def press_e(talker):
    """One press of E on the talker, through the call the key press makes. Returns the name used, or ''."""
    for name in ("press_e", "press_current_action"):
        fn = getattr(talker, name, None)
        if fn is None:
            continue
        try:
            fn()
            return name
        except Exception as ex:
            say("  %s() raised %r; trying the next" % (name, ex))
    return ""


def said_count(actor):
    try:
        return actor.get_said_count()
    except Exception:
        return None


def read_json():
    with open(DATA, encoding="utf-8") as fh:
        return json.load(fh)


def lines_of(npcs, nid):
    out = set()
    for s in npcs[nid]["subjects"]:
        out.update(s["lines"])
    return out


def run():
    world = None
    for _ in range(16):
        world = world_now()
        if world is not None and pawn_of(world) is not None:
            break
        yield 0.5
    if world is None or pawn_of(world) is None:
        not_run("play did not start in DemoLevel: no pawn after 8 s")
        return
    yield 1.0
    say("map: " + str(world.get_name()))
    npcs = {n["id"]: n for n in read_json()["npcs"]}
    bandit_lines = lines_of(npcs, "bandit")
    boss_lines = lines_of(npcs, "bandit_boss")

    talkers = find_by(world, "DDTalker")
    scenes = find_by(world, "DDSceneCreature")
    say("DDTalker actors, npc ids: " + (", ".join(sorted(npc_id(t) for t in talkers)) or "none"))
    say("DDSceneCreature actors: %d" % len(scenes))
    bandits = [t for t in talkers if npc_id(t) == "bandit"]
    boss = [t for t in talkers if npc_id(t) == "bandit_boss"]

    if not bandits:
        not_run("bandit talk: no DDTalker with npc id bandit in DemoLevel (DDSceneCreature actors: %d; "
                "their talk functions are not known to this test)" % len(scenes))
    else:
        check("eight bandits in DemoLevel (DDTalker, npc id bandit)", len(bandits) == 8, len(bandits))

    all_said = []
    stop_judged = []
    for bi, b in enumerate(bandits[:3]):
        if over_time():
            not_run("time guard reached before bandit %d" % (bi + 1))
            break
        tag = "bandit %d" % (bi + 1)
        res = [False]
        yield from stand_for(world, b, res)
        check("focus reaches " + tag, res[0], b.get_name())
        if not res[0]:
            continue
        own = []
        for n in (1, 2, 3):
            if focus_name(world) != b.get_name():
                yield from stand_for(world, b, res)
                if not res[0]:
                    not_run("%s press %d: could not face it again" % (tag, n))
                    break
            p0 = pos(b)
            yield 0.3
            p1 = pos(b)
            walking = d2(p0, p1) >= WALK_CM
            prompt = b.get_prompt_text()
            check("prompt starts E [%s press %d]" % (tag, n), prompt.startswith("E"), prompt[:50])
            before = said_count(b)
            used = press_e(b)
            yield 0.2
            said = b.get_last_said()
            after = said_count(b)
            own.append(said)
            all_said.append(said)
            check("line from the bandit list [%s press %d]" % (tag, n),
                  used != "" and said in bandit_lines, (said[:70] if said else "(empty, press via %r)" % used))
            if before is None or after is None:
                not_run("count [%s press %d]: no said-count function" % (tag, n))
            else:
                check("count +1 [%s press %d]" % (tag, n), after == before + 1, "%s -> %s" % (before, after))
            p2 = pos(b)
            yield 0.8
            p3 = pos(b)
            if walking:
                still = d2(p2, p3) < STILL_CM
                check("walking bandit stops to talk [%s press %d]" % (tag, n), still,
                      "moved %.1f cm after the press" % d2(p2, p3))
                stop_judged.append(still)
            else:
                say("  %s press %d: not walking in the 0.3 s before the press (stop not judged here)" % (tag, n))
            yield 0.2
        if len(own) == 3:
            check("new line each time [%s]: no line twice running" % tag,
                  own[0] != own[1] and own[1] != own[2], " | ".join(s[:40] for s in own))
            say("lines of %s: %s" % (tag, " | ".join(own)))

    if all_said:
        say("distinct lines in %d bandit presses: %d" % (len(all_said), len(set(all_said))))
    if not stop_judged:
        not_run("walking bandit stops to talk: no bandit was walking in the 0.3 s before a press (%d presses)"
                % len(all_said))

    if not boss:
        not_run("boss: no DDTalker with npc id bandit_boss in DemoLevel")
    elif over_time():
        not_run("boss: time guard reached")
    else:
        b = boss[0]
        res = [False]
        yield from stand_for(world, b, res)
        check("focus reaches the boss", res[0], b.get_name())
        if res[0]:
            say("boss prompt before the toll: " + b.get_prompt_text())
            press_e(b)
            yield 0.3
            pre = b.get_last_said()
            say("boss before the toll says: " + pre)
            say("boss before the toll: line is in 'Talk to the boss': %s (not judged: the brief gives no text "
                "for the toll talk)" % (pre in boss_lines))
            pawn = pawn_of(world)
            names = sorted(n for n in set(dir(pawn) + dir(b))
                           if any(k in n.lower() for k in ("gold", "coin", "toll", "money", "purse")))
            say("gold, coin or toll names on the pawn and the boss: " + (", ".join(names) or "none"))
            setters = [n for n in names if n.lower().startswith(("set", "add", "give"))
                       and hasattr(pawn, n)]
            if not setters:
                not_run("boss after the toll: no set or add gold function on the pawn, so the gold cannot be set "
                        "from Python. The quest test (t006_quest_test.py) does not set gold either, so it does not "
                        "earn it. The boss's lines after the toll are not reached.")
            else:
                try:
                    getattr(pawn, setters[0])(100)
                    say("gold set with %s(100)" % setters[0])
                except Exception as ex:
                    not_run("boss after the toll: %s(100) raised %r" % (setters[0], ex))
                    setters = []
            if setters:
                post = []
                for n in (1, 2, 3):
                    press_e(b)
                    yield 0.3
                    said = b.get_last_said()
                    post.append(said)
                    check("boss line after the toll is one of his lines [press %d]" % n,
                          said in boss_lines, said[:70])
                say("boss lines after the toll: " + " | ".join(post))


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
    elif state["passes"]:
        verdict = "PASS"
    else:
        verdict = "NOT RUN"
    say("T006 DUNGEON TALK TEST: %s (%d pass, %d fail, %d NOT RUN)"
        % (verdict, state["passes"], state["fails"], state["notrun"]))


def tick(delta):
    if state["done"] or state["gen"] is None or state["busy"]:
        return
    state["wait"] -= delta
    if state["wait"] > 0:
        return
    state["busy"] = True
    try:
        if over_time():
            not_run("wall-clock guard (%.0f s) reached" % GUARD_S)
            state["gen"].close()
            finish()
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
    say("T006 dungeon talk test start")
    ls = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ls.load_level(DEMO)
    ls.editor_request_begin_play()
    state["gen"] = run()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)


main()
