# T006 boss test (brief point 2, the bandit boss toll). Loads DemoLevel and plays.
# The boss is an ADDDemoInteractable with demo id bandit_boss at (6400, 4800, 100); the purse is one with demo id
# gold_purse at (6400, 3080, 40). The Director's message feed and Gold are C++ only, so the test cannot read the
# spoken lines or the gold amounts. Everything it can read is checked: the boss prompt (which names the toll), the
# toll-paid state (the prompt changes only when Gold >= TollGold), and the purse (its actor is destroyed when taken).
# Lines and gold amounts are recorded NOT RUN with the reason. Nothing in the game is changed.
# Result: Tests/t006_boss_words_result.txt, written after every check. The last line is "T006 BOSS WORDS: ...".
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "t006_boss_words_result.txt")
DEMO = "/Game/Maps/DemoLevel"
GUARD_S = 36.0
BOSS_AT = (6400.0, 4800.0, 100.0)
PURSE_AT = (6400.0, 3080.0, 40.0)
BOSS_STAND = (6400.0, 4650.0, 100.0)
PURSE_STAND = (6400.0, 2930.0, 100.0)
NEAR_CM = 300.0

state = {"t0": 0.0, "lines": [], "passes": 0, "fails": 0, "notrun": 0, "gen": None, "wait": 0.0,
         "busy": False, "handle": None, "done": False}


def say(text):
    state["lines"].append(text)
    unreal.log("[T006BOSS] " + text)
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


def pawn_of(world):
    return unreal.GameplayStatics.get_player_pawn(world, 0)


def controller_of(world):
    return unreal.GameplayStatics.get_player_controller(world, 0)


def place(world, p, face):
    pawn_of(world).set_actor_location(unreal.Vector(p[0], p[1], p[2]), False, True)
    yaw = math.degrees(math.atan2(face[1] - p[1], face[0] - p[0]))
    controller_of(world).set_control_rotation(unreal.Rotator(roll=0.0, pitch=-8.0, yaw=yaw))


def interactables(world):
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        if cname(a).endswith("DemoInteractable"):
            out.append(a)
    return out


def demo_id(actor):
    try:
        return str(actor.get_demo_id())
    except Exception as e:
        return "ERR " + repr(e)


def prompt(actor):
    try:
        return str(actor.get_prompt_text())
    except Exception as e:
        return "ERR " + repr(e)


def find(world, did, at):
    best, best_d = None, 1e12
    for a in interactables(world):
        if demo_id(a) != did:
            continue
        loc = a.get_actor_location()
        d = math.hypot(loc.x - at[0], loc.y - at[1])
        if d < best_d:
            best, best_d = a, d
    return (best, best_d) if best is not None and best_d < NEAR_CM else (None, best_d)


def press(actor, alt):
    actor.press_e(alt)


def actions(actor):
    try:
        return [str(a) for a in actor.get_action_names()]
    except Exception as e:
        return ["ERR " + repr(e)]


def toll_offered(actor):
    return any(a == "Pay the toll (100 gold)" for a in actions(actor))


SHOT_W, SHOT_H = 1920, 1080
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def shot_dir():
    full = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
    d = os.path.join(full, "Screenshots", "T006")
    os.makedirs(d, exist_ok=True)
    return d


def picture(name):
    path = os.path.join(shot_dir(), name)
    if os.path.exists(path):
        os.remove(path)
    unreal.AutomationLibrary.take_high_res_screenshot(SHOT_W, SHOT_H, path)
    waited = 0.0
    while waited < 6.0:
        yield 0.5
        waited += 0.5
        if os.path.exists(path) and os.path.getsize(path) > 8:
            with open(path, "rb") as fh:
                head = fh.read(8)
            check("picture " + name, head == PNG_SIG, path)
            return
    check("picture " + name, False, "no PNG within 6 s: " + path)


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
    say("map: " + map_name(world))
    check("starts in DemoLevel", "DemoLevel" in map_name(world), map_name(world))

    boss, bd = find(world, "bandit_boss", BOSS_AT)
    check("boss found (demo id bandit_boss, near 6400,4800)", boss is not None, "distance %.1f" % bd)
    purse, pd = find(world, "gold_purse", PURSE_AT)
    check("gold purse found (demo id gold_purse, near 6400,3080)", purse is not None, "distance %.1f" % pd)
    if boss is None:
        not_run("boss: no bandit_boss interactable near its spot; the rest of the test cannot run")
        return

    # Before any press: the boss prompt names the toll.
    place(world, BOSS_STAND, BOSS_AT)
    yield 0.5
    p0 = prompt(boss)
    say("boss prompt before any press: " + p0)
    # The prompt shows only the first page of actions (E and R "Other ways"), so the toll is read from the action list.
    check("boss prompt offers Speak (E)", "Speak to the bandit boss" in p0, p0)
    check("boss action list names the toll (Q, 100 gold)", toll_offered(boss), str(actions(boss)))
    not_run("threatening line after E (\"Well now, ... The way down costs 100 gold ...\"): the Director message feed "
            "has no getter; the line is C++ only")

    # E on the boss: threatening. The prompt must still offer the toll (the stage did not change).
    press(boss, False)
    yield 0.4
    p1 = prompt(boss)
    check("E on the boss: still threatening, toll still offered", toll_offered(boss), str(actions(boss)))

    # Q without gold: refused. Gold starts at 0 (DDDemoDirector.h Gold = 0), and the toll stays unpaid.
    press(boss, True)
    yield 0.4
    p2 = prompt(boss)
    check("Q with no gold: refused, toll still unpaid", toll_offered(boss), str(actions(boss)))
    not_run("refusal line (bandit_boss_cannot_pay_01): the Director message feed has no getter")

    for w in picture("fin_boss_talk_1.png"):
        yield w
    # Purse: take it with E. Taking destroys the purse actor (DDDemoDirector.cpp, gold purse case).
    if purse is None:
        not_run("take purse: no gold_purse interactable near its spot")
    else:
        say("purse prompt before take: " + prompt(purse))
        place(world, PURSE_STAND, PURSE_AT)
        yield 0.4
        press(purse, False)
        yield 0.5
        still, _ = find(world, "gold_purse", PURSE_AT)
        check("E on the purse: purse taken (its actor is removed from the world)", still is None,
              "still present" if still is not None else "gone")
        not_run("gold after taking the purse (100 expected): Gold is C++ only and the message is not readable")

    # Back to the boss: Q pays the toll.
    place(world, BOSS_STAND, BOSS_AT)
    yield 0.4
    press(boss, True)
    yield 0.5
    p3 = prompt(boss)
    say("boss prompt after Q: " + p3)
    check("Q at the boss: toll paid (prompt now Talk to the boss)", p3 == "E  Talk to the boss", p3)
    check("Q at the boss: toll no longer in the action list", not toll_offered(boss), str(actions(boss)))
    not_run("toll amount taken (100 expected): Gold and TollGold are C++ only")
    not_run("paid line (bandit_boss_toll_paid_01) and log line (log_toll_paid): the Director message feed has no getter")

    # After the toll: E three times. The lines are npc_dialogue.json bandit_boss; they cannot be read from Python.
    for n in range(3):
        press(boss, False)
        yield 0.3
        not_run("boss talk press %d: the line is not readable from Python (Director message feed is C++ only)" % (n + 1))
    for w in picture("fin_boss_talk_2.png"):
        yield w
    check("the boss still offers Talk after three presses", prompt(boss) == "E  Talk to the boss", prompt(boss))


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
    say("T006 BOSS WORDS: %s (%d pass, %d fail, %d NOT RUN)"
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
    say("T006 boss test start")
    ls = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ls.load_level(DEMO)
    ls.editor_request_begin_play()
    state["gen"] = run()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)


main()
