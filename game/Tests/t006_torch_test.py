# T006 torch test (T006 brief, torch test): in town (TownLevel), about 30 s of play.
# The barrel of unlit torches: E takes one. Take three; the fourth E is refused (the barrel's prompt says "no more").
# Light one with T (toggle_hand) and put it away with T again: only the lit one loses time (about 2 s over a 2 s wait),
# the pack torches keep their time, and the one put away keeps its time. Light one, set its time to 2 s left, and wait:
# it goes out and is removed from the bag (a screen line says so).
# Waits are game seconds (Slate post-tick DeltaSeconds). The bag is reached with unreal.DDTorchBag.get_bag(world).
# Not tested here: a real E or T key press (the test calls the same functions the keys call). The bag's time is driven
# by game code (Advance) in town; if that does not run in town, the time checks fail and say so.
# Deletes its old result file first. Writes Tests/t006_torch_result.txt after every check.
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_torch_result.txt")
TOWN = "TownLevel"
TOWN_ASSET = "/Game/Maps/TownLevel"
GUARD_WALL_S = 38.0                          # stop and write the result before the wrapper's 45 s hold closes the editor
FULL_SECONDS = 3600.0
STAND_OFFSETS = (90.0, 150.0, -90.0)         # cm along the target's forward vector, tried in turn

lines = []
checks = []
state = {"gen": None, "cur": None, "elapsed": 0.0, "handle": None,
         "done": False, "t0_wall": 0.0, "game_t": 0.0}


def write_result():
    try:
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as ex:
        unreal.log("[T006T] could not write %s: %s" % (OUT, ex))


def say(msg):
    lines.append(str(msg))
    unreal.log("[T006T] " + str(msg))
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


def xyz(a):
    loc = a.get_actor_location()
    return (loc.x, loc.y, loc.z)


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


def bag():
    try:
        return unreal.DDTorchBag.get_bag(get_world())
    except Exception:
        say("bag not reachable (unreal.DDTorchBag.get_bag):\n" + traceback.format_exc())
        return None


def stand_for(target, label):
    # Stand in front of the target (or a little to its side) until the player's focus is that target.
    fwd = target.get_actor_forward_vector()
    p = xyz(target)
    fo = None
    for off in STAND_OFFSETS:
        teleport((p[0] + off * fwd.x, p[1] + off * fwd.y, 100.0))
        look_at(p)
        yield ("wait", 0.5)
        fo = pawn_focus()
        if fo is not None and fo.get_name() == target.get_name():
            break
    ok = fo is not None and fo.get_name() == target.get_name()
    check("%s: focus is the barrel" % label, ok, "focus %s" % (fo.get_name() if fo is not None else "none"))
    return ok


def pack_list(b):
    return [float(s) for s in b.pack_seconds()]


def script():
    yield ("wait", 1.0)
    world = get_world()
    name = map_name(world)
    say("START map %s" % name)
    check("starts in TownLevel", TOWN in name, "map %s" % name)

    b = bag()
    if b is None:
        check("the torch bag is reachable from Python", False)
        return
    check("the torch bag is reachable from Python", True)

    barrels = actors_named(world, "DDTorchBarrel")
    check("the barrel of torches is found in town", len(barrels) >= 1, "%d found" % len(barrels))
    if not barrels:
        return
    barrel = barrels[0]
    say("INFO barrel prompt: %r" % barrel.get_prompt_text())
    check("starts with no torches carried", b.carried() == 0, "carried %d" % b.carried())

    ok = yield from stand_for(barrel, "barrel")
    if not ok:
        return

    # Take four torches; the fourth is refused.
    for i in range(1, 4):
        barrel.press_e(False)
        yield ("wait", 0.3)
        check("E %d takes torch %d" % (i, i), b.carried() == i, "carried %d" % b.carried())
    barrel.press_e(False)
    yield ("wait", 0.3)
    check("the fourth E is refused: still three carried", b.carried() == 3, "carried %d" % b.carried())
    prompt = str(barrel.get_prompt_text())
    check("the refused barrel prompt says no more", "no more" in prompt.lower(), "prompt %r" % prompt)

    # Light one with T; only the lit one loses time.
    lit = b.toggle_hand()
    yield ("wait", 0.2)
    check("T lights one torch", b.has_lit_hand() and lit, "lit %s" % b.has_lit_hand())
    check("the lit torch starts with its full hour", b.hand_seconds() > FULL_SECONDS - 10.0,
          "hand %.1f s" % b.hand_seconds())
    check("the two unlit torches stay in the pack", len(pack_list(b)) == 2, "pack %s" % pack_list(b))
    hand_before = float(b.hand_seconds())
    pack_before = pack_list(b)
    yield ("wait", 2.0)
    drop = hand_before - float(b.hand_seconds())
    check("only the lit torch loses time (about 2 s)", 1.0 <= drop <= 3.5, "drop %.2f s" % drop)
    pack_after = pack_list(b)
    same = len(pack_after) == len(pack_before) and all(abs(x - y) < 0.01 for x, y in zip(pack_after, pack_before))
    check("the pack torches keep their time", same, "before %s after %s" % (pack_before, pack_after))

    # Put it away with T; it keeps the time it has left.
    b.toggle_hand()
    yield ("wait", 0.3)
    check("T again puts the torch away", not b.has_lit_hand(), "lit %s" % b.has_lit_hand())
    check("three torches carried after putting away", b.carried() == 3, "carried %d" % b.carried())
    kept = [s for s in pack_list(b) if 3580.0 < s < 3599.5]
    check("the torch put away keeps its time", len(kept) == 1, "pack %s" % pack_list(b))

    # Light one, leave it with 2 s, and it goes out.
    b.toggle_hand()
    yield ("wait", 0.2)
    b.set_hand_seconds(2.0)
    yield ("wait", 3.0)
    check("with 2 s left the torch goes out", not b.has_lit_hand(), "lit %s" % b.has_lit_hand())
    check("the burnt torch is removed (two carried)", b.carried() == 2, "carried %d" % b.carried())
    line = str(b.last_line())
    check("a screen line says the torch burned out", "burn" in line.lower(), "line %r" % line)
    say("END map %s" % map_name(get_world()))


def run_ready(cur):
    if cur is None:
        return True
    if cur[0] == "wait":
        return state["elapsed"] >= cur[1]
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
    say("T006 TORCH TEST: %s" % ("PASS" if passed else "FAIL"))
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
        unreal.log("[T006T] could not remove the old result: %s" % ex)
    state["gen"] = script()
    state["t0_wall"] = time.monotonic()
    try:
        les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        loaded = les.load_level(TOWN_ASSET)
        say("load TownLevel for play: %s" % ("ok" if loaded else "returned False"))
    except Exception:
        say("could not load TownLevel:\n" + traceback.format_exc())
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
    except Exception:
        say("NOT RUN - editor_request_begin_play failed:\n" + traceback.format_exc())
        return
    state["handle"] = unreal.register_slate_post_tick_callback(tick)
    say("play requested; the torch script runs")


main()
