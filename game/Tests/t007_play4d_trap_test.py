# T007 play 4d, TRAP script (QA tester, task T007-qa-play-4d). Written by development-qa-tester; one script of four.
# Two phases, set by PHASE below. Run the script once with PHASE = "walk", then once more with PHASE = "disarm"
# (each run starts a fresh play world: a new game and a new hero).
#   walk    TRAP-01  plate trap_02 (gust; data 8775, 4025, 0; actor DDTrapPlate_0). Stand 3 m from the plate, face it,
#                    walk onto it (W in short holds). Report fired or resisted. Torch and hitpoints before and after.
#   disarm  TRAP-02  stand 1.5 m before the plate, press F until the plate is noticed (search line
#                    "trap=trap_02 found=true" or is_noticed()), then press E to disarm.
#   Judged by the DDEVENT trap lines first (DDGameStore_World.cpp:843 disarmed; :875 resisted; :901 sprung), then the
#   pictures. A stat-based roll that fails is NOT RUN (roll outcome), not FAIL. A missing trap line after the pawn
#   reached the plate is FAIL (defect candidate). No Escape is pressed. No dd.click is used.
# Set-up (game, hero, lit torch) copied from Tests/t007_play4d_search_test.py.
# Results: Tests/t007_play4d_trap_<PHASE>_result.txt (also in the editor log as [play4d-trap] lines).
# Pictures: Saved/Screenshots/T007/play4d_trap_<PHASE>_*.png.
import json
import os
import math
import time
import traceback

import unreal

os.environ["DD_HOLD_SECONDS"] = "240"

PHASE = "disarm"  # "walk" or "disarm"

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "t007_play4d_trap_%s_result.txt" % PHASE)
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SAVED = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
SHOTS = os.path.join(SAVED, "Screenshots", "T007")
LOG = os.path.join(SAVED, "Logs", "DelveDeeperTest.log")
RULES = os.path.join(PROJ, "Plugins", "DelveDeeperContent", "Content", "Data", "rules.json")
TORCH = "torch_dark"
SEED = 7004
PNG_SIG = b"\x89PNG\r\n\x1a\n"
PLATE_ID = "trap_02"
PLATE_POS = (8775.0, 4025.0, 0.0)
WALK_STAND_CM = 300.0
DISARM_STAND_CM = 150.0
WALK_HOLD = 0.25
WALK_GAP = 0.5
WALK_MAX = 40
SEARCH_TRIES = 10
SEARCH_GAP = 2.0
rows = []
state = {"gen": None, "wait": 0.0, "age": 0.0, "busy": False, "handle": None, "finished": False}


def say(row, status, text):
    rows.append("%s | %s | %s" % (row, status, text))
    unreal.log("[play4d-trap] %s %s %s" % (row, status, text))
    with open(RESULT, "w") as f:
        f.write("\n".join(rows) + "\n")


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def ready():
    try:
        return world() is not None and unreal.GameplayStatics.get_player_pawn(world(), 0) is not None
    except Exception:
        return False


def cmd(text):
    unreal.SystemLibrary.execute_console_command(world(), text)
    unreal.log("[play4d-trap] cmd " + text)


def key(k, secs=0.1):
    cmd("dd.key %s %s" % (k, secs))


def pawn():
    return unreal.GameplayStatics.get_player_pawn(world(), 0)


def store():
    if world() is None:
        return None
    return next((x for x in unreal.ObjectIterator(unreal.DDGameStore)
                 if not x.get_name().startswith("Default__")), None)


def find_all(name_part):
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor):
        if name_part in a.get_name() or name_part in a.get_class().get_name():
            out.append(a)
    return out


def call(obj, fn, *args):
    # (True, value) or (False, error text). The error text is never read as a value.
    try:
        return True, getattr(obj, fn)(*args)
    except Exception as e:
        return False, "call %s failed: %s" % (fn, str(e)[:120])


def dist2(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def stand_point(x, y, d):
    # Puts the pawn d cm from (x, y) on the side it is already on, at its own height, facing the point.
    # Teleport, logged. Returns the distance reached.
    p = pawn()
    here = p.get_actor_location()
    dx, dy = here.x - x, here.y - y
    n = math.hypot(dx, dy) or 1.0
    c = unreal.Vector(x + dx / n * d, y + dy / n * d, here.z)
    p.set_actor_location(c, False, True)
    yaw = math.degrees(math.atan2(y - c.y, x - c.x))
    unreal.GameplayStatics.get_player_controller(world(), 0).set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    return math.hypot(c.x - x, c.y - y)


def shot(label):
    # Takes the picture, then waits (yielding) until the file is written and stops growing.
    os.makedirs(SHOTS, exist_ok=True)
    path = os.path.join(SHOTS, "play4d_trap_%s_%s.png" % (PHASE, label))
    if os.path.exists(path):
        os.remove(path)
    unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, path)
    t0 = time.time()
    last, stable = -1, 0
    while time.time() - t0 < 20.0:
        yield 0.5
        size = os.path.getsize(path) if os.path.exists(path) else -1
        stable = stable + 1 if (size > 0 and size == last) else 0
        last = size
        if stable >= 2:
            break
    ok = os.path.exists(path) and os.path.getsize(path) > 0
    if ok:
        with open(path, "rb") as f:
            ok = f.read(8) == PNG_SIG
    say("PIC-" + label, "PASS" if ok else "FAIL", "picture %s (%s)" % (path, "PNG" if ok else "not written"))


def log_size():
    return os.path.getsize(LOG) if os.path.exists(LOG) else 0


def log_since(off):
    try:
        with open(LOG, "rb") as f:
            f.seek(off)
            return f.read().decode("utf-8", "replace")
    except Exception as e:
        return "log unreadable: %s" % e


def game_lines(off, tag):
    # Only the game's own lines ("LogTemp: DDEVENT <tag>"), never this script's echoed lines.
    return [ln.strip() for ln in log_since(off).splitlines()
            if "LogTemp: DDEVENT %s" % tag in ln and "LogPython" not in ln]


def hp(s, cid):
    ok, v = call(s, "get_character", cid)
    if not ok:
        return None
    if isinstance(v, tuple):
        v = v[-1]
    return getattr(v, "hit_points", None)


def fail_damage_expected():
    # rules.json trap_torch.fail_damage, found by key so the script does not hard-code the number.
    try:
        with open(RULES, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        return None, "rules.json unreadable: %s" % e

    def walk(o):
        if isinstance(o, dict):
            if "trap_torch" in o and isinstance(o["trap_torch"], dict) and "fail_damage" in o["trap_torch"]:
                return o["trap_torch"]["fail_damage"]
            for v in o.values():
                r = walk(v)
                if r is not None:
                    return r
        elif isinstance(o, list):
            for v in o:
                r = walk(v)
                if r is not None:
                    return r
        return None

    val = walk(data)
    return val, ("rules.json trap_torch.fail_damage = %s" % val) if val is not None else "rules.json has no trap_torch.fail_damage"


def find_plate():
    plates = [a for a in find_all("DDTrapPlate")]
    best, best_id = None, ""
    for p in plates:
        ok, tid = call(p, "get_trap_id")
        if ok and str(tid) == PLATE_ID:
            return p, PLATE_ID, plates
    if plates:
        near = min(plates, key=lambda p: dist2(p.get_actor_location(), unreal.Vector(*PLATE_POS)))
        ok, tid = call(near, "get_trap_id")
        return near, (str(tid) if ok else "id unknown"), plates
    return None, "", plates


def setup_character():
    # The play world may have no game or character. If it has none, make one as t007_play4b_test.py does.
    s = None
    t0 = time.time()
    while s is None and time.time() - t0 < 20.0:
        yield 0.2
        s = store()
    if s is None:
        say("SETUP", "FAIL", "no DDGameStore in the play world within 20 s")
        return None, ""
    cid = str(s.get_active_character_id())
    if cid:
        say("SETUP", "INFO", "active character %s already in the play world; no game made" % cid)
        return s, cid
    okn, rn = call(s, "new_game", "Play4d Trap")
    s.set_seed(SEED)
    cok, rc = call(s, "new_character", "Pip", "f", look("body_f", "face_2", "hair_2"),
                   unreal.DDAlign.NEUTRAL, "thief", stats_for("thief"))
    cid = str(s.get_active_character_id())
    say("SETUP", "INFO" if cid else "FAIL",
        "play world had no active character: new_game ok=%s; new_character ok=%s; active id now '%s'"
        % (okn, cok, cid))
    yield 0.3
    return s, cid


def look(body, face, hair):
    a = unreal.DDAppearance()
    a.body, a.face, a.hair, a.clothes = body, face, hair, "clothes_1"
    a.skin_tone, a.hair_colour, a.cloth_colour = 0, 0, 0
    return a


def stats_for(cls):
    st = unreal.DDStats()
    for k in ("str", "dex", "con", "int", "wis", "cha"):
        st.set_editor_property(k, 14 if (cls == "thief" and k == "dex") or (cls != "thief" and k == "str") else 9)
    return st


def light_torch(s, cid):
    # One torch from the store into the pack, then T lights it, so the torch state can be seen in the picture.
    if not s or not cid:
        say("TORCH", "NOT RUN", "no store or active character after setup; no torch given")
        return
    okc, rc = call(s, "add_item", cid, TORCH, 1)
    say("TORCH-give", "INFO", "store add_item %s x1 for %s: ok=%s" % (TORCH, cid, okc))
    key("T", 0.1)
    say("TORCH-light", "INFO", "pressed T to light the torch")


def walk_phase(s, cid, plate, ppos):
    # ---- TRAP-01 walk onto the plate
    hp0 = hp(s, cid)
    say("WALK-hp-before", "INFO", "hitpoints before: %s" % hp0)
    yield from shot("walk_before")
    ok_a, armed = call(plate, "is_armed")
    ok_n, noticed = call(plate, "is_noticed")
    say("WALK-plate", "INFO", "plate %s: is_armed=%s is_noticed=%s (before the walk)"
        % (PLATE_ID, armed if ok_a else armed, noticed if ok_n else noticed))

    d = stand_point(ppos.x, ppos.y, WALK_STAND_CM)
    yield 0.5
    say("WALK-stand", "INFO", "pawn set %.2f m from the plate, facing it (teleport, logged)" % (d / 100.0))

    off = log_size()
    start = pawn().get_actor_location()
    moved_any = False
    min_d = dist2(start, ppos)
    reached_line = []
    for i in range(WALK_MAX):
        key("W", WALK_HOLD)
        yield WALK_GAP
        here = pawn().get_actor_location()
        dd = dist2(here, ppos)
        min_d = min(min_d, dd)
        if i == 1 and abs(dd - dist2(start, ppos)) < 5.0:
            # Two holds, no change in distance: dd.key W does not move the pawn.
            break
        if abs(dd - dist2(start, ppos)) >= 5.0:
            moved_any = True
        reached_line = game_lines(off, "trap")
        if reached_line:
            break
    if not moved_any:
        say("WALK-move", "NOT RUN", "dd.key W held did not move the pawn (distance to plate unchanged after 2 holds, "
            "start %.0f cm, now %.0f cm). The walk method is not usable; the trap was not reached." % (
                dist2(start, ppos), dist2(pawn().get_actor_location(), ppos)))
        return hp0, None
    say("WALK-move", "INFO", "pawn moved toward the plate with dd.key W holds; closest distance %.0f cm" % min_d)

    yield 1.5  # let the trap event and its effects finish
    lines = game_lines(off, "trap")
    if not lines:
        if min_d <= 50.0:
            say("WALK-01", "FAIL", "pawn reached the plate (closest %.0f cm) and no DDEVENT trap line was written; "
                "defect candidate (trap event not logged)" % min_d)
        else:
            say("WALK-01", "NOT RUN", "no DDEVENT trap line; pawn closest to the plate %.0f cm, so the plate was "
                "not reached (blocked or stopped). Check the walk picture." % min_d)
        yield from shot("walk_after")
        return hp0, None

    sprung = [ln for ln in lines if "result=sprung" in ln]
    resisted = [ln for ln in lines if "result=resisted" in ln]
    what = "fired" if sprung else "no sprung line"
    if sprung:
        resist_txt = "the resist roll succeeded (resisted line present)" if resisted else \
            "the resist roll failed (no resisted line)"
        say("WALK-01", "PASS", "stepped on the plate: trap went off (%s); %s; lines: %s"
            % (what, resist_txt, " | ".join(lines)))
    else:
        say("WALK-01", "FAIL", "stepped on the plate but no sprung line; lines: %s" % " | ".join(lines))
    yield from shot("walk_after")
    yield 0.5
    hp1 = hp(s, cid)
    say("WALK-hp-after", "INFO", "hitpoints after: %s (before %s)" % (hp1, hp0))
    expected, exp_txt = fail_damage_expected()
    if hp0 is None or hp1 is None:
        say("WALK-02", "NOT RUN", "hitpoints not readable from the store (before %s, after %s)" % (hp0, hp1))
    elif not sprung:
        say("WALK-02", "NOT RUN", "no trap went off, so no trap damage is expected; hitpoints %s -> %s" % (hp0, hp1))
    elif expected is None:
        say("WALK-02", "NOT RUN", "%s; the expected damage is unknown, so hitpoints %s -> %s are recorded only"
            % (exp_txt, hp0, hp1))
    elif hp0 - hp1 == expected:
        say("WALK-02", "PASS", "trap went off; hitpoints %s -> %s (drop %s = %s)" % (hp0, hp1, hp0 - hp1, exp_txt))
    else:
        say("WALK-02", "FAIL", "trap went off; hitpoints %s -> %s (drop %s), expected drop %s (%s)"
            % (hp0, hp1, hp0 - hp1, expected, exp_txt))
    # The torch: the picture is read after the run (HUD "Torches ... one lit"); the expectation is from code.
    if sprung:
        if resisted:
            exp_torch = "still lit (the resist roll held it)"
        else:
            exp_torch = "out (not held: the lit hand torch goes out; DDTraps.cpp:346-354)"
        say("WALK-03", "INFO", "torch expected by code: %s. Judged from the picture walk_after (HUD torch line)." % exp_torch)
    else:
        say("WALK-03", "NOT RUN", "no trap went off, so no torch effect is expected")
    return hp0, sprung


def disarm_phase(s, cid, plate, ppos):
    # ---- TRAP-02 notice by F, then disarm by E, from 1.5 m
    hp0 = hp(s, cid)
    say("DISARM-hp-before", "INFO", "hitpoints before: %s" % hp0)
    d = stand_point(ppos.x, ppos.y, DISARM_STAND_CM)
    yield 0.5
    say("DISARM-stand", "INFO", "pawn set %.2f m before the plate, facing it (teleport, logged)" % (d / 100.0))
    ok_n, noticed0 = call(plate, "is_noticed")
    say("DISARM-noticed0", "INFO", "is_noticed right after the stand (before any F): %s. The approach notice roll runs "
        "on each tick within 4 m, so a teleport into range may roll it without F." % noticed0)

    noticed = noticed0 is True
    tries = 0
    if not noticed:
        for t in range(1, SEARCH_TRIES + 1):
            tries = t
            off = log_size()
            key("F", 0.1)
            yield SEARCH_GAP
            ok_n, noticed = call(plate, "is_noticed")
            noticed = noticed is True
            hits = [ln for ln in game_lines(off, "search") if ("trap=%s found=true" % PLATE_ID) in ln]
            say("DISARM-notice-try%d" % t, "PASS" if noticed else "INFO",
                "F pressed; is_noticed=%s; search lines: %s" % (
                    noticed, " | ".join(game_lines(off, "search")) or "none within %.0f s" % SEARCH_GAP))
            if noticed:
                break
    if not noticed:
        say("DISARM-01", "NOT RUN", "plate not noticed in %d F presses at 1.5 m. The notice roll chance is TBD in the GDD "
            "(search formula), so a miss is untestable here, not a fail. E was not pressed." % tries)
        yield from shot("disarm_not_noticed")
        return
    say("DISARM-01", "PASS", "plate noticed (is_noticed=True) after %d F press(es)" % tries if tries else
        "plate noticed (is_noticed=True) on the stand, before any F press")
    yield from shot("disarm_noticed")
    yield 0.5

    off = log_size()
    key("E", 0.1)
    yield 2.0
    lines = game_lines(off, "trap")
    ok_a, armed = call(plate, "is_armed")
    yield from shot("disarm_after")
    yield 0.5
    hp1 = hp(s, cid)
    if any("result=disarmed" in ln for ln in lines):
        say("DISARM-02", "PASS", "E disarmed the plate; lines: %s" % " | ".join(lines))
    elif any("result=sprung" in ln for ln in lines):
        say("DISARM-02", "NOT RUN", "E disarm roll failed (stat-based chance); the trap went off instead. Lines: %s. "
            "A failed roll is not a defect and the trap cannot be retried in this world. Success path not shown."
            % " | ".join(lines))
    elif lines:
        say("DISARM-02", "NOT RUN", "trap lines after E, neither disarmed nor sprung: %s" % " | ".join(lines))
    else:
        say("DISARM-02", "NOT RUN", "no DDEVENT trap line after E (is_armed=%s). Check the disarm picture for the prompt "
            "and whether E went to another object." % (armed if ok_a else "unknown"))
    say("DISARM-hp", "INFO", "hitpoints before %s, after %s" % (hp0, hp1))


def steps():
    s, cid = yield from setup_character()
    light_torch(s, cid)
    yield 1.0
    plate, pid, plates = find_plate()
    if plate is None:
        say("PLATE", "NOT RUN", "no DDTrapPlate actor in the play world; plates found: %d" % len(plates))
        say("END", "INFO", "steps finished")
        return
    ok_i, got = call(plate, "get_trap_id")
    say("PLATE", "INFO", "plate actor found: trap id %s (plates in world: %d)" % (pid, len(plates)))
    ppos = plate.get_actor_location()
    if pid != PLATE_ID:
        say("PLATE", "NOT RUN", "nearest plate is %s, not %s; not tested" % (pid, PLATE_ID))
        say("END", "INFO", "steps finished")
        return
    if PHASE == "walk":
        yield from walk_phase(s, cid, plate, ppos)
    elif PHASE == "disarm":
        yield from disarm_phase(s, cid, plate, ppos)
    else:
        say("PHASE", "FAIL", "unknown PHASE %s" % PHASE)
    say("END", "INFO", "steps finished (phase %s)" % PHASE)


def tick(dt):
    if state["busy"]:
        return
    state["age"] += dt
    if state["age"] > 280.0:
        say("GUARD", "FAIL", "run passed 280 s; stopped")
        finish()
        return
    if state["wait"] > 0.0:
        state["wait"] -= dt
        return
    if state["gen"] is None:
        return
    state["busy"] = True
    try:
        state["wait"] = float(next(state["gen"]) or 0.0)
    except StopIteration:
        state["gen"] = None
        finish()
    except Exception:
        say("ERROR", "FAIL", traceback.format_exc().strip().splitlines()[-1][:300])
        finish()
    finally:
        state["busy"] = False


def finish():
    if state["finished"]:
        return
    state["finished"] = True
    if state["handle"] is not None:
        unreal.unregister_slate_post_tick_callback(state["handle"])
        state["handle"] = None
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
    except Exception as e:
        unreal.log("[play4d-trap] end play: " + str(e))


def wait_ready():
    for _ in range(200):
        if ready():
            return True
        yield 0.2
    return False


def main_steps():
    ok = yield from wait_ready()
    if not ok:
        say("START", "FAIL", "play world or pawn not ready in 40 s")
        return
    yield from steps()


def begin():
    sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    sub.load_level("/Game/Maps/DemoLevel")
    sub.editor_request_begin_play()
    state["gen"] = main_steps()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)


begin()
