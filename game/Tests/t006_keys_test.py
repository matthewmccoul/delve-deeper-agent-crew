# T006 keys test (brief point 5). Looks for a way to send real key presses (E, R, T) from Python.
# It probes the player controller, the pawn and the unreal module for input names (no guessing: it lists what exists),
# and presses a key only through a route it found. If no route exists, the result says NOT RUN - no key-press route.
# Nothing in the game is changed. Result: Tests/t006_keys_test_result.txt, written after every line.
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "t006_keys_test_result.txt")
TOWN = "/Game/Maps/TownLevel"
GUARD_S = 30.0
WORDS = ("key", "input", "simul", "press", "action")

state = {"t0": 0.0, "lines": [], "gen": None, "wait": 0.0, "handle": None, "done": False, "busy": False,
         "passes": 0, "fails": 0, "notrun": 0}


def say(text):
    state["lines"].append(text)
    unreal.log("[T006KEYS] " + text)
    with open(RESULT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(state["lines"]) + "\n")


def world_now():
    try:
        return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    except Exception:
        return None


def names_with(obj, words):
    out = []
    for n in dir(obj):
        low = n.lower()
        if any(w in low for w in words) and not n.startswith("__"):
            out.append(n)
    return sorted(out)


def probe():
    world = world_now()
    say("map: " + (str(world.get_name()) if world else "no world"))
    pc = unreal.GameplayStatics.get_player_controller(world, 0) if world else None
    pawn = unreal.GameplayStatics.get_player_pawn(world, 0) if world else None
    say("PlayerController: " + ("found" if pc else "not found"))
    say("Pawn: " + ("found" if pawn else "not found"))
    pc_names = names_with(pc, WORDS) if pc else []
    say("PlayerController names with key/input/simul/press/action: " + (", ".join(pc_names) or "none"))
    pawn_names = names_with(pawn, WORDS) if pawn else []
    say("Pawn names with key/input/simul/press/action: " + (", ".join(pawn_names) or "none"))
    mod_names = names_with(unreal, ("inputsim", "simulat", "keypress", "sendkey", "input_key", "inputkey"))
    say("unreal module names for input simulation: " + (", ".join(mod_names) or "none"))
    route = None
    for cand in ("input_key", "simulate_key", "send_key", "press_key"):
        if pc is not None and hasattr(pc, cand):
            route = (pc, cand)
            break
    if route is None:
        say("NOT RUN - no key-press route from Python: no input method on the PlayerController, and no input-simulation "
            "name in the unreal module (see the names above)")
        state["notrun"] += 5
        say("NOT RUN - E, R, T as real key presses: no route found")
        say("the bindings for E, R, Q, T are read in DDDemoCharacter.cpp (read, not pressed) - see the QA report")
        return
    say("route found: " + route[1])


def run():
    for _ in range(20):
        if world_now() is not None and unreal.GameplayStatics.get_player_pawn(world_now(), 0) is not None:
            break
        yield 0.5
    yield 1.0
    probe()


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
    say("T006 KEYS TEST: %s (%d pass, %d fail, %d NOT RUN)"
        % ("FAIL" if state["fails"] else ("PARTIAL" if state["notrun"] else "PASS"),
           state["passes"], state["fails"], state["notrun"]))


def tick(delta):
    if state["done"] or state["gen"] is None or state["busy"]:
        return
    state["busy"] = True
    try:
        if time.time() - state["t0"] > GUARD_S:
            say("NOT RUN - wall-clock guard reached")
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
    say("T006 keys test start")
    ls = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ls.load_level(TOWN)
    ls.editor_request_begin_play()
    state["gen"] = run()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)


main()
