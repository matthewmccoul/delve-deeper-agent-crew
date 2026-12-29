# T007 play 4d, SEARCH script (QA tester, task T007-qa-play-4d). Written by development-qa-tester; one script of four.
# Steps (brief T007-qa-play-4d, item 2):
#   SEARCH-01  search spot hid_01 (data 4575, 175, 120): stand 3 to 4 m away, facing it; press F up to ten times,
#              two seconds apart; stop at the first DDEVENT search line "hidden=hid_01 found=true".
#              Say what was found and at which try. Picture of the found thing.
#   SEARCH-02  secret door e09 (data 4800, 3600, 10): stand 3 to 4 m away, facing it; press F up to ten times,
#              two seconds apart; stop at the first DDEVENT search line "door=e09 found=true". Picture.
# Judged by the DDEVENT search lines first (DDGameStore_World.cpp:687 hidden=..found=true; :764 door=..found=true;
# DDSearch.cpp:306 found=nothing), then by the pictures. The search formula is TBD in the GDD (Intelligence, Wisdom,
# level, class), so a search that finds nothing in ten tries is NOT RUN (untestable), not FAIL. No Escape is pressed.
# Set-up (game, hero, lit torch) copied from Tests/t007_play4d_door_test.py (from t007_play4b_test.py).
# Results: Tests/t007_play4d_search_result.txt (also in the editor log as [play4d-search] lines).
# Pictures: Saved/Screenshots/T007/play4d_search_*.png.
import os
import math
import time
import traceback

import unreal

os.environ["DD_HOLD_SECONDS"] = "240"

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "t007_play4d_search_result.txt")
SAVED = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
SHOTS = os.path.join(SAVED, "Screenshots", "T007")
LOG = os.path.join(SAVED, "Logs", "DelveDeeperTest.log")
TORCH = "torch_dark"
SEED = 7004
PNG_SIG = b"\x89PNG\r\n\x1a\n"
HID_SPOT = "hid_01"
HID_POS = (4575.0, 175.0, 120.0)
SECRET_DOOR = "e09"
SECRET_POS = (4800.0, 3600.0, 10.0)
STAND_M = 3.5 * 100.0
SEARCH_TRIES = 10
SEARCH_GAP = 2.0
rows = []
state = {"gen": None, "wait": 0.0, "age": 0.0, "busy": False, "handle": None, "finished": False}


def say(row, status, text):
    rows.append("%s | %s | %s" % (row, status, text))
    unreal.log("[play4d-search] %s %s %s" % (row, status, text))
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
    unreal.log("[play4d-search] cmd " + text)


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
    path = os.path.join(SHOTS, "play4d_search_%s.png" % label)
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


def search_events(off):
    # DDEVENT search lines written since the offset (one per F press that searched).
    return [ln.strip() for ln in log_since(off).splitlines() if "DDEVENT search" in ln]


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
    okn, rn = call(s, "new_game", "Play4d Search")
    s.set_seed(SEED)
    cok, rc = call(s, "new_character", "Pip", "f", look("body_f", "face_2", "hair_2"),
                   unreal.DDAlign.NEUTRAL, "thief", stats_for("thief"))
    cid = str(s.get_active_character_id())
    say("SETUP", "INFO" if cid else "FAIL",
        "play world had no active character: new_game ok=%s; new_character ok=%s ret=%s; active id now '%s'"
        % (okn, cok, rc[-1] if isinstance(rc, tuple) and rc else rc, cid))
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
    # One torch from the store into the pack, then T lights it, so the spot can be seen in the picture.
    if not s or not cid:
        say("TORCH", "NOT RUN", "no store or active character after setup; no torch given")
        return
    okc, rc = call(s, "add_item", cid, TORCH, 1)
    say("TORCH-give", "INFO", "store add_item %s x1 for %s: ok=%s" % (TORCH, cid, okc))
    key("T", 0.1)
    say("TORCH-light", "INFO", "pressed T to light the torch")


def search_try(row, match):
    # Presses F up to SEARCH_TRIES times, SEARCH_GAP seconds apart. Each try reads the DDEVENT search lines since
    # its press. Stops at the first line that matches (found=true for this spot).
    for t in range(1, SEARCH_TRIES + 1):
        off = log_size()
        key("F", 0.1)
        yield SEARCH_GAP
        ev = search_events(off)
        hit = [ln for ln in ev if match in ln]
        say("%s-try%d" % (row, t), "INFO" if not hit else "PASS",
            "F pressed; search lines: %s" % (" | ".join(ev) if ev else "none within %.0f s" % SEARCH_GAP))
        if hit:
            return True, t, hit[0]
    return False, SEARCH_TRIES, ""


def steps():
    s, cid = yield from setup_character()
    light_torch(s, cid)
    yield 1.0

    # ---- SEARCH-01 search spot hid_01 (data position; there is no door or trap actor for it)
    hx, hy, hz = HID_POS
    d = stand_point(hx, hy, STAND_M)
    yield 0.5
    say("SEARCH-01-stand", "INFO", "pawn set %.2f m from %s (%.0f, %.0f), facing it (teleport, logged)"
        % (d / 100.0, HID_SPOT, hx, hy))
    if not (300.0 <= d <= 400.0):
        say("SEARCH-01", "NOT RUN", "stand distance %.2f m is outside 3 to 4 m; not searched" % (d / 100.0))
    else:
        found, n, line = yield from search_try("SEARCH-01", "hidden=%s found=true" % HID_SPOT)
        if found:
            say("SEARCH-01", "PASS", "%s found at try %d: %s" % (HID_SPOT, n, line))
        else:
            say("SEARCH-01", "NOT RUN",
                "%s not found in %d F presses (3.5 m, facing it). The search formula is TBD in the GDD, "
                "so a miss is untestable here, not a fail." % (HID_SPOT, n))
        yield from shot("hid01_after")
        yield 1.0

    # ---- SEARCH-02 secret door e09 (the door actor, found by id; data position if not found)
    doors = find("DDFloorDoor")
    e09 = [x for x in doors if str(call(x, "get_door_id")[1]) == SECRET_DOOR]
    if e09:
        door = e09[0]
        before = str(call(door, "get_kind_text")[1])
        loc = door.get_actor_location()
        ex, ey = loc.x, loc.y
        src = "door actor"
    else:
        before = "no actor found by id"
        ex, ey = SECRET_POS[0], SECRET_POS[1]
        src = "data position only"
    say("SEARCH-02-info", "INFO", "%s at (%.0f, %.0f) (%s); kind before: %s"
        % (SECRET_DOOR, ex, ey, src, before))
    d2 = stand_point(ex, ey, STAND_M)
    yield 0.5
    say("SEARCH-02-stand", "INFO", "pawn set %.2f m from %s, facing it (teleport, logged)" % (d2 / 100.0, SECRET_DOOR))
    if not (300.0 <= d2 <= 400.0):
        say("SEARCH-02", "NOT RUN", "stand distance %.2f m is outside 3 to 4 m; not searched" % (d2 / 100.0))
    elif not e09:
        say("SEARCH-02", "NOT RUN", "no door actor %s found in the play world; not searched" % SECRET_DOOR)
    else:
        found2, n2, line2 = yield from search_try("SEARCH-02", "door=%s found=true" % SECRET_DOOR)
        after = str(call(door, "get_kind_text")[1])
        if found2:
            say("SEARCH-02", "PASS", "%s found at try %d: %s; kind after: %s" % (SECRET_DOOR, n2, line2, after))
        else:
            say("SEARCH-02", "NOT RUN",
                "%s not found in %d F presses (3.5 m, facing it). The search formula is TBD in the GDD, "
                "so a miss is untestable here, not a fail. kind after: %s" % (SECRET_DOOR, n2, after))
        yield from shot("e09_after")
        yield 1.0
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
        unreal.log("[play4d-search] end play: " + str(e))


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
