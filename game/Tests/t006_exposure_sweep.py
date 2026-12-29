# T006 exposure sweep (task T006-sw-town; author: development-software-engineer).
# The first town pictures came out black (only the HUD and the centre dot). This test runs the town level in play,
# stands the player at the town square at eye height +110 (origin 20 cm lower, as in t006_shots_test.py), and takes
# one picture for each manual exposure bias in BIASES, so the working bias can be chosen from the pictures.
# Pictures go to Saved/Screenshots/T006/sweep/ (not the five town pictures). Result: t006_exposure_sweep_result.txt.
# Lines are prefixed [T006SWEEP]. Ends in edit mode. Last line: DONE: <n> failure(s).
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_exposure_sweep_result.txt")
LEVEL = "/Game/Maps/TownLevel"
SWEEP_SUB = os.path.join("Screenshots", "T006", "sweep")
SHOT_W = 1920
SHOT_H = 1080
EYE_Z = 110.0
ORIGIN_Z = 90.0
BIASES = [4.0, 8.0, 12.0]
SETTLE_FRAMES = 3
PPV_LABEL = "T006_TownExposure"
PNG_SIG = b"\x89PNG\r\n\x1a\n"
FILE_TIMEOUT_S = 15.0
START_DELAY_S = 1.0
LOAD_SETTLE_S = 3.0
PLAY_READY_TIMEOUT_S = 20.0
PLAY_SETTLE_S = 2.0
PLAY_END_TIMEOUT_S = 10.0

lines = []
rows = []
fails = 0
state = {"done": False, "dir": "", "gen": None, "handle": None, "t0": 0.0, "busy": False}


def log(msg):
    lines.append("[%6.1f s] %s" % (time.time() - state["t0"], str(msg)))
    unreal.log("[T006SWEEP] " + str(msg))


def write_files():
    try:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write("\n".join(lines + ["", "PICTURES"] + rows) + "\n")
    except Exception as ex:
        unreal.log("[T006SWEEP] could not write %s: %s" % (OUT, ex))


def in_play():
    try:
        return bool(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
    except Exception:
        return None


def play_world():
    try:
        return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    except Exception as ex:
        log("INFO get_game_world failed (%s)" % ex)
        return None


def play_pawn(world):
    try:
        pc = unreal.GameplayStatics.get_player_controller(world, 0)
    except Exception:
        pc = None
    if pc is not None:
        for n in ("pawn", "Pawn"):
            try:
                pawn = pc.get_editor_property(n)
                if pawn is not None:
                    return pc, pawn
            except Exception:
                pass
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        if "DDDemoCharacter" in str(a.get_class().get_name()):
            return pc, a
    return pc, None


def rot(pitch, yaw):
    r = unreal.Rotator()
    r.pitch = pitch
    r.yaw = yaw
    r.roll = 0.0
    return r


def set_bias(world, value):
    # Sets the manual exposure bias on the play copy of the town exposure volume and reads it back.
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PostProcessVolume):
        if a.get_actor_label() == PPV_LABEL:
            s = a.get_editor_property("settings")
            s.set_editor_property("override_auto_exposure_bias", True)
            s.set_editor_property("auto_exposure_bias", float(value))
            a.set_editor_property("settings", s)
            back = a.get_editor_property("settings").get_editor_property("auto_exposure_bias")
            return "bias set %.2f, read back %.2f" % (value, back)
    return "no %s in the play world" % PPV_LABEL


def wait_s(seconds):
    t0 = time.time()
    while time.time() - t0 < seconds:
        yield


def take(tag, bias):
    global fails
    world = play_world()
    if world is None:
        log("FAIL %s: no play world" % tag)
        return
    pc, pawn = play_pawn(world)
    if pawn is None:
        log("FAIL %s: no pawn" % tag)
        return
    log("INFO %s: %s" % (tag, set_bias(world, bias)))
    v = unreal.Vector(0.0, -500.0, ORIGIN_Z)
    try:
        pawn.set_actor_location(v, False, False)
    except TypeError:
        pawn.set_actor_location(v)
    if pc is not None:
        pc.set_control_rotation(rot(-5.0, 90.0))
    for _ in range(SETTLE_FRAMES):
        yield
    yield from wait_s(1.0)
    path = os.path.join(state["dir"], "bias_%s.png" % tag)
    try:
        if os.path.isfile(path):
            os.remove(path)
    except Exception:
        pass
    unreal.AutomationLibrary.take_high_res_screenshot(SHOT_W, SHOT_H, path)
    t0 = time.time()
    last = -1
    stable = 0
    while True:
        yield
        if os.path.isfile(path):
            size = os.path.getsize(path)
            stable = stable + 1 if (size > 0 and size == last) else 0
            last = size
            if size > 0 and stable >= 2:
                with open(path, "rb") as f:
                    sig = f.read(8)
                ok = sig == PNG_SIG
                if not ok:
                    fails += 1
                rows.append("%s | bias %.2f | bytes=%s | %s" % ("PASS" if ok else "FAIL", bias, size, path))
                log(("PASS " if ok else "FAIL ") + "picture %s bias %.2f bytes=%s" % (tag, bias, size))
                write_files()
                yield from wait_s(1.0)
                return
        if time.time() - t0 > FILE_TIMEOUT_S:
            fails += 1
            rows.append("FAIL | bias %.2f | not on disk after %.0f s | %s" % (bias, FILE_TIMEOUT_S, path))
            log("FAIL picture %s not on disk" % tag)
            write_files()
            return


def run():
    yield from wait_s(START_DELAY_S)
    try:
        ok = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(LEVEL)
        log("INFO load_level(%s) returned %s" % (LEVEL, ok))
    except Exception:
        log("FAIL load town level: " + traceback.format_exc().strip().splitlines()[-1])
    yield from wait_s(LOAD_SETTLE_S)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
    log("INFO play requested")
    t0 = time.time()
    pawn = None
    while time.time() - t0 < PLAY_READY_TIMEOUT_S:
        yield
        w = play_world()
        if w is not None:
            _, pawn = play_pawn(w)
            if pawn is not None:
                break
    if pawn is None:
        log("FAIL no pawn in the play world; sweep NOT RUN")
    else:
        yield from wait_s(PLAY_SETTLE_S)
        for b in BIASES:
            tag = ("m%d" % int(-b)) if b < 0 else ("p%d" % int(b))
            yield from take(tag, b)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
    log("INFO play ended")
    t0 = time.time()
    while time.time() - t0 < PLAY_END_TIMEOUT_S:
        yield
        if in_play() is False:
            break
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
        log("INFO could not unregister: %s" % ex)
    if not any("DONE:" in str(x) for x in lines):
        log("DONE: %d failure(s) (ended early)" % fails)
    write_files()


def tick(delta_seconds):
    if state["done"] or state.get("busy"):
        return
    state["busy"] = True
    try:
        next(state["gen"])
    except StopIteration:
        finish()
    except Exception:
        log("FAIL sweep raised: " + traceback.format_exc().strip().splitlines()[-1])
        finish()
    finally:
        state["busy"] = False


state["t0"] = time.time()
try:
    base = unreal.Paths.project_saved_dir()
    try:
        base = unreal.Paths.convert_relative_path_to_full(base)
    except Exception:
        pass
    state["dir"] = os.path.normpath(os.path.join(base, SWEEP_SUB))
    os.makedirs(state["dir"], exist_ok=True)
    log("INFO sweep folder: " + state["dir"] + "; biases " + ", ".join("%.1f" % b for b in BIASES))
    state["gen"] = run()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)
except Exception:
    log("FAIL setup raised: " + traceback.format_exc().strip().splitlines()[-1])
    write_files()
