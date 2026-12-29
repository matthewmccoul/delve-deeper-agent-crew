# T006 town pictures (task T006-sw-town; author: development-software-engineer).
# Takes the five town pictures of brief step 6, in the RUNNING game (play), from the player's eye height +110
# (the play pawn is placed there, as review_pictures_test.py does), except town_above, about 40 m up.
#   town_square.png        the square by the well and stalls, looking north up the street
#   town_street.png        the shop front from the street
#   town_mine.png          the mine entrance, from the town side
#   town_shop_inside.png   inside the shop, looking out through the door
#   town_above.png         the town from about 40 m up (pawn flying, so it does not fall)
# WALLS: the wall height in this test setting is one-eighth of the reference. Every picture is judged with walls at full
# height (tops +410, ceiling on top, eye +110 inside the room). Walls seen from above are a test setting only.
# Also measures a frame-rate sample during the first hold (slate ticks, not a GPU frame counter; approximate).
# Pictures go to Saved/Screenshots/T006/ under the project. Result file: t006_shots_result.txt next to this script.
# Ends in edit mode. Writes the result after every picture. Last line: DONE: <n> failure(s).
import math
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_shots_result.txt")
LEVEL = "/Game/Maps/TownLevel"
SHOT_SUB = os.path.join("Screenshots", "T006")
SHOT_W = 1920
SHOT_H = 1080
EYE_Z = 110.0
EYE_OFFSET_WALK = 20.0  # walking pawn origin sits this far under the eye (measured 19.8-20.0 cm in the first run)
SETTLE_FRAMES = 3
STABLE_FRAMES = 2
FILE_TIMEOUT_S = 15.0
START_DELAY_S = 1.0
LOAD_SETTLE_S = 3.0
PLAY_READY_TIMEOUT_S = 20.0
PLAY_SETTLE_S = 2.0
PLAY_SETTLE_S_PIC = 1.0
PLAY_AFTER_SHOT_S = 1.0
PLAY_END_TIMEOUT_S = 10.0
FPS_WINDOW_S = 5.0
PNG_SIG = b"\x89PNG\r\n\x1a\n"

# name, camera x, y, z, pitch, yaw, fly, note
SHOTS = [
    ("town_square.png", 0.0, -500.0, EYE_Z, -5.0, 90.0, False,
     "town square by the well and stalls, eye +110, looking north up the street"),
    ("town_street.png", -1100.0, 1055.0, EYE_Z, -3.0, 180.0, False,
     "shop front from the street, eye +110, looking at the shop door"),
    ("town_mine.png", 0.0, 10000.0, EYE_Z, -2.0, 90.0, False,
     "mine entrance from the town side, eye +110"),
    ("town_shop_inside.png", -2700.0, 1000.0, EYE_Z, 0.0, 0.0, False,
     "inside the shop, eye +110, looking out through the door toward the street"),
    ("town_above.png", 0.0, -500.0, 4000.0, -75.0, 90.0, True,
     "town from about 40 m up, pitch -75 (pawn flying for this picture only)"),
]

lines = []
rows = []
fails = 0
state = {"done": False, "dir": "", "gen": None, "handle": None, "t0": 0.0, "busy": False,
         "measure": False, "deltas": [], "fps": ""}
ONCE = set()


def log(msg):
    lines.append("[%6.1f s] %s" % (time.time() - state["t0"], str(msg)))
    unreal.log("[T006SHOTS] " + str(msg))


def once(key, msg):
    if key not in ONCE:
        ONCE.add(key)
        log(msg)


def check(name, ok, detail=""):
    global fails
    if not ok:
        fails += 1
    log(("PASS " if ok else "FAIL ") + name + (("  | " + str(detail)) if detail != "" else ""))


def write_files():
    try:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write("\n".join(lines + ["", "PICTURES"] + rows + ["", "FRAME RATE", state["fps"]]) + "\n")
    except Exception as ex:
        unreal.log("[T006SHOTS] could not write %s: %s" % (OUT, ex))


def class_name(a):
    try:
        return str(a.get_class().get_name())
    except Exception:
        return ""


def aim(src, tgt):
    dx = tgt[0] - src[0]
    dy = tgt[1] - src[1]
    dz = tgt[2] - src[2]
    return math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx))


def rot(pitch, yaw):
    r = unreal.Rotator()
    r.pitch = pitch
    r.yaw = yaw
    r.roll = 0.0
    return r


def in_play():
    try:
        return bool(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
    except Exception:
        return None


def play_world():
    if in_play() is False:
        return None, None
    for label, getter in (
        ("UnrealEditorSubsystem.get_game_world",
         lambda: unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()),
        ("EditorLevelLibrary.get_game_world", lambda: unreal.EditorLevelLibrary.get_game_world()),
    ):
        try:
            w = getter()
        except Exception as ex:
            once("pw" + label, "INFO %s not used (%s)" % (label, ex))
            continue
        if w is None:
            once("pwnone" + label, "INFO %s returned None" % label)
            continue
        once("pwpath" + label, "INFO %s returned world path '%s'" % (label, str(w.get_path_name())))
        return label, w
    return None, None


def controller_pawn(pc):
    for n in ("pawn", "Pawn"):
        try:
            return pc.get_editor_property(n)
        except Exception:
            pass
    return None


def play_pawn(world):
    pc = None
    try:
        pc = unreal.GameplayStatics.get_player_controller(world, 0)
    except Exception as ex:
        once("pcx", "INFO get_player_controller failed (%s)" % ex)
    if pc is not None:
        pawn = controller_pawn(pc)
        if pawn is not None:
            return pc, pawn
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        if "DDDemoCharacter" in class_name(a):
            return pc, a
    return pc, None


def play_controller():
    label, world = play_world()
    if world is None:
        return None, None, None
    pc, pawn = play_pawn(world)
    return world, pc, pawn


def play_at_check(cam, origin_below_eye=0.0):
    # A walking pawn stands on the floor, so its origin sits below the eye by the eye offset (about 20 cm).
    # For the flying shot the origin is at the eye (origin_below_eye = 0).
    _, _, pawn = play_controller()
    if pawn is None:
        return False, "no pawn in the play world"
    p = pawn.get_actor_location()
    want_z = cam[2] - origin_below_eye
    dxy = math.sqrt((p.x - cam[0]) ** 2 + (p.y - cam[1]) ** 2)
    dz = abs(p.z - want_z)
    return (dxy <= 5.0 and dz <= 15.0), "pawn (%.1f, %.1f, %.1f) vs expected origin (%.1f, %.1f, %.1f) for eye %.1f, horizontal %.1f, vertical %.1f" % (
        p.x, p.y, p.z, cam[0], cam[1], want_z, cam[2], dxy, dz)


def camera_play(loc, pitch, yaw):
    world, pc, pawn = play_controller()
    if pawn is None:
        raise RuntimeError("no pawn in the play world")
    v = unreal.Vector(loc[0], loc[1], loc[2])
    try:
        pawn.set_actor_location(v, False, False)
    except TypeError:
        pawn.set_actor_location(v)
    if pc is not None:
        pc.set_control_rotation(rot(pitch, yaw))
    p = pawn.get_actor_location()
    return "pawn set to (%.1f, %.1f, %.1f), readback (%.1f, %.1f, %.1f), control pitch %.1f yaw %.1f" % (
        loc[0], loc[1], loc[2], p.x, p.y, p.z, pitch, yaw)


def fly_pawn():
    # Stops the pawn falling for the high picture: movement mode Flying, on the character movement component.
    _, _, pawn = play_controller()
    if pawn is None:
        return "no pawn to fly"
    try:
        cm = pawn.get_editor_property("character_movement")
        cm.set_movement_mode(unreal.MovementMode.MOVE_FLYING)
        return "movement mode set to Flying"
    except Exception as ex:
        return "could not set Flying (%s); the picture may show the pawn after a fall" % ex


def record(name, path, size, result, note):
    check("PICTURE %s (%s)" % (name, result), result == "PASS", "%s | bytes=%s | %s" % (path, size, note))
    rows.append("%s | %s | bytes=%s | %s | %s" % (result, name, size, path, note))
    write_files()


def wait_s(seconds):
    t0 = time.time()
    while time.time() - t0 < seconds:
        yield


def picture(name, cam, pitch, yaw, note, pre=None, origin_below_eye=0.0):
    path = os.path.join(state["dir"], name)
    try:
        if os.path.isfile(path):
            os.remove(path)
    except Exception as ex:
        log("INFO could not remove the old %s (%s)" % (name, ex))
    try:
        back = camera_play(cam, pitch, yaw)
    except Exception:
        record(name, path, 0, "FAIL", "camera: " + traceback.format_exc().strip().splitlines()[-1])
        return
    log("INFO %s: %s; %s" % (name, back, note))
    if pre is not None:
        try:
            log("INFO %s: %s" % (name, pre()))
        except Exception:
            record(name, path, 0, "FAIL", "pre-step: " + traceback.format_exc().strip().splitlines()[-1])
            return
    for _ in range(SETTLE_FRAMES):
        yield
    yield from wait_s(PLAY_SETTLE_S_PIC)
    okp, textp = play_at_check(cam, origin_below_eye)
    log("INFO %s at request: %s" % (name, textp))
    if not okp:
        record(name, path, 0, "FAIL", "camera not in place at request: " + textp)
        yield from wait_s(PLAY_AFTER_SHOT_S)
        return
    try:
        unreal.AutomationLibrary.take_high_res_screenshot(SHOT_W, SHOT_H, path)
    except Exception:
        record(name, path, 0, "FAIL", "request raised: " + traceback.format_exc().strip().splitlines()[-1])
        return
    t0 = time.time()
    last = -1
    stable = 0
    while True:
        yield
        if os.path.isfile(path):
            size = os.path.getsize(path)
            stable = stable + 1 if (size > 0 and size == last) else 0
            last = size
            if size > 0 and stable >= STABLE_FRAMES:
                with open(path, "rb") as f:
                    sig = f.read(8)
                if sig == PNG_SIG:
                    record(name, path, size, "PASS", note)
                else:
                    record(name, path, size, "FAIL", "not a PNG (first bytes %r)" % sig)
                yield from wait_s(PLAY_AFTER_SHOT_S)
                return
        if time.time() - t0 > FILE_TIMEOUT_S:
            record(name, path, max(last, 0), "FAIL", "not on disk after %.0f s (last size %s)" % (FILE_TIMEOUT_S, last))
            return


def end_play():
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
        log("INFO play ended (editor_request_end_play)")
    except Exception as ex:
        log("INFO end play failed: %s" % ex)


def wait_edit():
    t0 = time.time()
    while time.time() - t0 < PLAY_END_TIMEOUT_S:
        yield
        p = in_play()
        if p is False:
            break
        if p is None and time.time() - t0 > 3.0:
            break
    log("INFO back in edit mode: in_play=%s after %.1f s" % (in_play(), time.time() - t0))


def frame_rate_report():
    d = [x for x in state["deltas"] if x > 0.0]
    if not d:
        state["fps"] = "NOT MEASURED (no slate ticks recorded)"
        return
    mean = sum(d) / len(d)
    worst = max(d)
    state["fps"] = ("slate-tick mean %.1f fps (%.1f ms per tick), worst tick %.1f ms, over %d ticks in %.1f s; "
                    "approximate: slate ticks in the editor, not a GPU frame counter"
                    % (1.0 / mean, mean * 1000.0, worst * 1000.0, len(d), sum(d)))
    log("INFO frame rate: " + state["fps"])


def run():
    yield from wait_s(START_DELAY_S)
    try:
        ok = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(LEVEL)
        log("INFO load_level(%s) returned %s" % (LEVEL, ok))
    except Exception:
        check("load town level", False, traceback.format_exc().strip().splitlines()[-1])
    yield from wait_s(LOAD_SETTLE_S)

    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
    log("INFO play requested (editor_request_begin_play)")
    t0 = time.time()
    pawn = None
    while time.time() - t0 < PLAY_READY_TIMEOUT_S:
        yield
        _, _, pawn = play_controller()
        if pawn is not None:
            log("INFO play pawn found after %.1f s: %s" % (time.time() - t0, class_name(pawn)))
            break
    if pawn is None:
        record("town_square.png", "", 0, "FAIL", "no pawn in the play world after %.0f s; pictures NOT RUN" % PLAY_READY_TIMEOUT_S)
        end_play()
        yield from wait_edit()
        return
    yield from wait_s(PLAY_SETTLE_S)

    # Frame-rate sample: slate ticks over a few seconds of play, before any picture is taken.
    state["measure"] = True
    yield from wait_s(FPS_WINDOW_S)
    state["measure"] = False
    frame_rate_report()

    for name, x, y, z, pitch, yaw, fly, note in SHOTS:
        pre = fly_pawn if fly else None
        below = 0.0 if fly else EYE_OFFSET_WALK
        yield from picture(name, (x, y, z), pitch, yaw, note, pre=pre, origin_below_eye=below)

    end_play()
    yield from wait_edit()
    log("DONE: %d failure(s)" % fails)
    write_files()


def finish():
    if state["done"]:
        return
    state["done"] = True
    try:
        if state["handle"] is not None:
            unreal.unregister_slate_post_tick_callback(state["handle"])
    except Exception as ex:
        log("INFO could not unregister the capture callback: %s" % ex)
    if not any("DONE:" in str(x) for x in lines):
        log("DONE: %d failure(s) (ended early)" % fails)
    write_files()


def tick(delta_seconds):
    if state["measure"] and len(state["deltas"]) < 5000:
        state["deltas"].append(float(delta_seconds))
    if state["done"] or state.get("busy"):
        return
    state["busy"] = True
    try:
        next(state["gen"])
    except StopIteration:
        finish()
    except Exception:
        check("T006 SHOTS run raised", False, traceback.format_exc().strip().splitlines()[-1])
        log(traceback.format_exc())
        finish()
    finally:
        state["busy"] = False


def abs_shot_dir():
    base = unreal.Paths.project_saved_dir()
    try:
        base = unreal.Paths.convert_relative_path_to_full(base)
    except Exception as ex:
        log("INFO convert_relative_path_to_full not used (%s)" % ex)
    return os.path.normpath(os.path.join(base, SHOT_SUB))


state["t0"] = time.time()
try:
    state["dir"] = abs_shot_dir()
    os.makedirs(state["dir"], exist_ok=True)
    log("INFO picture folder (absolute): " + state["dir"])
    state["gen"] = run()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)
    log("INFO town shots registered; the wrapper's hold closes the editor after 45 s")
except Exception:
    check("T006 SHOTS setup raised", False, traceback.format_exc().strip().splitlines()[-1])
    write_files()
