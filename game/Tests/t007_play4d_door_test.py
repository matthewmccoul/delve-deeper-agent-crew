# T007 play 4d, DOOR script (QA tester, task T007-qa-play-4d). Written by development-qa-tester; one script of four.
# Steps (brief T007-qa-play-4d, item 1):
#   DOOR-01  hitpoints of the active character before (store.get_character(...).hit_points)
#   DOOR-02  locked door e135: stand 1.5 m in front, press E, wait up to 10 s, read is_target_open and the
#            DDEVENT door lines in the editor log. A try that failed is repeated, up to six tries.
#   DOOR-03  second locked door: press R once (the next way after Pick: Break), picture of the line, press E,
#            wait up to 10 s, read; a failed try is repeated, up to six tries. Judged by method=break in the DDEVENT line.
#   DOOR-04  picture of the doors after the tries.
#   DOOR-05  hitpoints of the active character after.
# Judged by the DDEVENT door lines first (result=opened / result=failed, see test-aids.md section 3), then by
# is_target_open, then by the pictures. No Escape is pressed. No dd.click is used at a door.
# Mend 1 (2026-12-24, after run 1): run 1 read DOOR-02 PASS (e135 opened on the first E, DDEVENT method=pick
#   result=opened) but FAILED DOOR-03 by its own fault: door actors (ADDFloorDoor) do not derive from
#   ADDDemoInteractable, so GetPromptText is not on them (no getter reads the R-cycle line). The R step now presses
#   R once (a locked door lists Pick, then Break: "R Other ways (1 of 2)" -> the next way), takes a picture of the
#   line, then presses E; the judge is the DDEVENT line with method=break. R is not repeated in a loop.
# Set-up (game, hero, lit torch) copied from Tests/t007_play4b_test.py.
# Results: Tests/t007_play4d_door_result.txt (also in the editor log as [play4d-door] lines).
# Pictures: Saved/Screenshots/T007/play4d_door_*.png.
import os
import math
import time
import traceback

import unreal

os.environ["DD_HOLD_SECONDS"] = "240"

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "t007_play4d_door_result.txt")
SAVED = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
SHOTS = os.path.join(SAVED, "Screenshots", "T007")
LOG = os.path.join(SAVED, "Logs", "DelveDeeperTest.log")
TORCH = "torch_dark"
SEED = 7004
PNG_SIG = b"\x89PNG\r\n\x1a\n"
FIRST_DOOR = "e135"
TRIES = 6
WAIT_OPEN = 10.0
rows = []
state = {"gen": None, "wait": 0.0, "age": 0.0, "busy": False, "handle": None, "finished": False}


def say(row, status, text):
    rows.append("%s | %s | %s" % (row, status, text))
    unreal.log("[play4d-door] %s %s %s" % (row, status, text))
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
    unreal.log("[play4d-door] cmd " + text)


def key(k, secs=0.1):
    cmd("dd.key %s %s" % (k, secs))


def pawn():
    return unreal.GameplayStatics.get_player_pawn(world(), 0)


def store():
    if world() is None:
        return None
    return next((x for x in unreal.ObjectIterator(unreal.DDGameStore)
                 if not x.get_name().startswith("Default__")), None)


def find(suffix):
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor):
        if suffix in a.get_class().get_name():
            out.append(a)
    return out


def call(obj, fn, *args):
    # (True, value) or (False, error text). The error text is never read as a value.
    try:
        return True, getattr(obj, fn)(*args)
    except Exception as e:
        return False, "call %s failed: %s" % (fn, str(e)[:120])


def ret(r):
    if isinstance(r, tuple):
        return r[-1] if r else None
    return r


def dist2(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def nearest(objs, p):
    return min(objs, key=lambda a: dist2(a.get_actor_location(), p)) if objs else None


def stand_at(obj, d):
    # Stands d cm from the object on the side nearer the pawn, facing it. The pawn is moved by teleport (logged).
    p = pawn()
    here = p.get_actor_location()
    loc = obj.get_actor_location()
    fwd = obj.get_actor_forward_vector()
    c1 = unreal.Vector(loc.x - fwd.x * d, loc.y - fwd.y * d, here.z)
    c2 = unreal.Vector(loc.x + fwd.x * d, loc.y + fwd.y * d, here.z)
    c = c1 if dist2(c1, here) <= dist2(c2, here) else c2
    p.set_actor_location(c, False, True)
    yaw = math.degrees(math.atan2(loc.y - c.y, loc.x - c.x))
    unreal.GameplayStatics.get_player_controller(world(), 0).set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    return c


def shot(label):
    # Takes the picture, then waits (yielding) until the file is written and stops growing.
    os.makedirs(SHOTS, exist_ok=True)
    path = os.path.join(SHOTS, "play4d_door_%s.png" % label)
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


def door_info(d):
    _, did = call(d, "get_door_id")
    _, kind = call(d, "get_kind_text")
    return str(did), str(kind)


def log_size():
    return os.path.getsize(LOG) if os.path.exists(LOG) else 0


def log_since(off):
    try:
        with open(LOG, "rb") as f:
            f.seek(off)
            return f.read().decode("utf-8", "replace")
    except Exception as e:
        return "log unreadable: %s" % e


def door_events(off):
    # DDEVENT door lines written since the offset (the attempt's own result lines).
    lines = [ln.strip() for ln in log_since(off).splitlines() if "DDEVENT door" in ln]
    return lines


def get_char(s, cid):
    okc, r = call(s, "get_character", cid)
    if not okc:
        return None, str(r)
    return ret(r), ""


def hp_of(s, cid):
    ch, err = get_char(s, cid)
    if ch is None:
        return "NOT RUN (%s)" % err
    for name in ("hit_points", "HitPoints"):
        if hasattr(ch, name):
            return str(getattr(ch, name))
    return "NOT RUN (no hit_points field on the character struct)"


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
    okn, rn = call(s, "new_game", "Play4d Door")
    s.set_seed(SEED)
    cok, rc = call(s, "new_character", "Pip", "f", look("body_f", "face_2", "hair_2"),
                   unreal.DDAlign.NEUTRAL, "thief", stats_for("thief"))
    cid = str(s.get_active_character_id())
    say("SETUP", "INFO" if cid else "FAIL",
        "play world had no active character: new_game ok=%s ret=%s; new_character ok=%s ret=%s; active id now '%s'"
        % (okn, ret(rn), cok, ret(rc), cid))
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
    # One torch from the store into the pack, then T lights it. Lit state is judged from the pictures.
    if not s or not cid:
        say("TORCH", "NOT RUN", "no store or active character after setup; no torch given")
        return
    okc, rc = call(s, "add_item", cid, TORCH, 1)
    say("TORCH-give", "INFO", "store add_item %s x1 for %s: ok=%s ret=%s" % (TORCH, cid, okc, ret(rc)))
    key("T", 0.1)
    say("TORCH-light", "INFO", "pressed T to light the torch")


def wait_open(door, secs):
    # Polls is_target_open for up to secs. Returns True as soon as the door reads open.
    t0 = time.time()
    while time.time() - t0 < secs:
        yield 0.5
        ok, op = call(door, "is_target_open")
        if ok and bool(op):
            return True
    return False


def try_key(door, did, press, row):
    # Repeats the press up to TRIES times. Each try: press, wait up to 10 s, read is_target_open and the DDEVENT lines.
    opened = False
    n = 0
    seen = []
    for t in range(1, TRIES + 1):
        n = t
        off = log_size()
        key(press)
        yield 0.2
        opened = yield from wait_open(door, WAIT_OPEN)
        ev = door_events(off)
        seen += ev
        ok, op = call(door, "is_target_open")
        say("%s-try%d" % (row, t), "PASS" if opened else "INFO",
            "pressed %s at %s; is_target_open=%s (call ok=%s); log: %s"
            % (press, did, op, ok, " | ".join(ev[:3]) if ev else "no DDEVENT door line within 10 s"))
        if opened:
            break
    return opened, n, seen


def press_r_once():
    # One R: a locked door lists Pick (E) then Break (E) under "Other ways". The line is read from the picture.
    key("R", 0.1)
    yield 1.0


def steps():
    s, cid = yield from setup_character()
    doors = find("DDFloorDoor")
    locked = [d for d in doors if door_info(d)[1] == "locked"]
    say("INV", "INFO", "doors=%d locked=%d (ids: %s)" % (
        len(doors), len(locked), ", ".join(door_info(d)[0] for d in locked)))
    light_torch(s, cid)
    yield 1.0

    # ---- DOOR-01 hitpoints before
    hp_before = hp_of(s, cid) if s and cid else "NOT RUN (no store or character)"
    say("DOOR-01", "INFO", "hitpoints before the door tries: %s" % hp_before)

    # ---- DOOR-02 locked door e135 (E = pick the lock, the first way named)
    e135 = [d for d in locked if door_info(d)[0] == FIRST_DOOR]
    if not e135:
        say("DOOR-02", "NOT RUN", "no locked door %s found by class" % FIRST_DOOR)
    else:
        door = e135[0]
        loc = door.get_actor_location()
        say("DOOR-02-before", "INFO", "%s locked at (%.0f, %.0f, %.0f); is_target_open before=%s"
            % (FIRST_DOOR, loc.x, loc.y, loc.z, call(door, "is_target_open")[1]))
        stand_at(door, 150.0)
        yield 0.5
        say("DOOR-02-stand", "INFO", "pawn set 1.5 m in front of %s, facing it (teleport, logged)" % FIRST_DOOR)
        opened, n, ev2 = yield from try_key(door, FIRST_DOOR, "E", "DOOR-02")
        say("DOOR-02", "PASS" if opened else "FAIL",
            "%s %s after %d E tries (each waited up to 10 s); DDEVENT lines: %s"
            % (FIRST_DOOR, "opened" if opened else "still shut", n, " | ".join(ev2) if ev2 else "none"))
        yield from shot("e135_after")
        yield 1.0

    # ---- DOOR-03 second locked door: R until bashing, then E
    others = [d for d in locked if door_info(d)[0] != FIRST_DOOR]
    door2 = nearest(others, pawn().get_actor_location())
    if door2 is None:
        say("DOOR-03", "NOT RUN", "no second locked door found by class")
    else:
        did2 = door_info(door2)[0]
        stand_at(door2, 150.0)
        yield 0.5
        say("DOOR-03-stand", "INFO", "pawn set 1.5 m in front of %s, facing it (teleport, logged)" % did2)
        off_r = log_size()
        yield from press_r_once()
        yield from shot("second_door_R")
        say("DOOR-03-R", "INFO", "R pressed once on %s; picture second_door_R shows the way named now (judge from the picture)"
            % did2)
        opened2, n2, ev3 = yield from try_key(door2, did2, "E", "DOOR-03")
        say("DOOR-03", "PASS" if (opened2 and any("method=break" in e for e in ev3)) else "FAIL",
            "%s %s after %d E tries; DDEVENT lines: %s"
            % (did2, "opened" if opened2 else "still shut", n2, " | ".join(ev3) if ev3 else "none"))
        yield from shot("second_door_after")
        yield 1.0

    # ---- DOOR-04 picture done above; DOOR-05 hitpoints after
    hp_after = hp_of(s, cid) if s and cid else "NOT RUN (no store or character)"
    say("DOOR-05", "INFO", "hitpoints after the door tries: %s (before %s)" % (hp_after, hp_before))
    say("END", "INFO", "steps finished")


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
        unreal.log("[play4d-door] end play: " + str(e))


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
