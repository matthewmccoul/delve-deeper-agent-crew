# T004 grid fix 1 (task T004-sw-grid-fix1; author: development-software-engineer).
# Takes ONE picture of the floor at eye height +110 after the checker fix:
#   Saved\Screenshots\T004\pictures\floor_after_fix1.png
# Camera (800, 1600, 110), pitch -30, yaw 0 (the same view as floor_checker_eye_110.png in review_pictures_test.py).
# The script builds the floor from floor1_map_squares.json, takes the picture, waits for the file to be complete and
# writes floor_after_fix1_result.txt next to this script. It does not judge the picture.
# WALLS: the wall height in this test setting is one-eighth of the reference. Judge with walls at full height.
# The script changes no game value, material, light, collision or mesh, and does not save the level.
# Last line of the result file: DONE: <n> failure(s).
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "floor_after_fix1_result.txt")
MAP = "floor1_map_squares.json"
SHOT_SUB = os.path.join("Screenshots", "T004", "pictures")
SHOT_NAME = "floor_after_fix1.png"
SHOT_W = 1920
SHOT_H = 1080
CAM = (800.0, 1600.0, 110.0)
PITCH = -30.0
YAW = 0.0
SETTLE_FRAMES = 3
STABLE_FRAMES = 2
FILE_TIMEOUT_S = 12.0
START_DELAY_S = 1.0
PNG_SIG = b"\x89PNG\r\n\x1a\n"

lines = []
rows = []
fails = 0
state = {"done": False, "dir": "", "gen": None, "handle": None, "t0": 0.0, "busy": False}


def log(msg):
    lines.append("[%6.1f s] %s" % (time.time() - state["t0"], str(msg)))
    unreal.log("[DDFIX1] " + str(msg))


def check(name, ok, detail=""):
    global fails
    if not ok:
        fails += 1
    log(("PASS " if ok else "FAIL ") + name + (("  | " + str(detail)) if detail != "" else ""))


def write_files():
    try:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write("\n".join(lines + ["", "PICTURES"] + rows) + "\n")
    except Exception as ex:
        unreal.log("[DDFIX1] could not write %s: %s" % (OUT, ex))


def class_name(a):
    try:
        return str(a.get_class().get_name())
    except Exception:
        return ""


def level_actors():
    try:
        return list(unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors())
    except Exception as ex:
        log("INFO EditorActorSubsystem.get_all_level_actors failed (%s); using EditorLevelLibrary" % ex)
        return list(unreal.EditorLevelLibrary.get_all_level_actors())


def rot(pitch, yaw):
    r = unreal.Rotator()
    r.pitch = pitch
    r.yaw = yaw
    r.roll = 0.0
    return r


def camera_edit(loc, pitch, yaw):
    v = unreal.Vector(loc[0], loc[1], loc[2])
    try:
        ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
        ues.set_level_viewport_camera_info(v, rot(pitch, yaw))
        return "UnrealEditorSubsystem.set_level_viewport_camera_info"
    except Exception as ex:
        log("INFO UnrealEditorSubsystem camera not used (%s); trying EditorLevelLibrary" % ex)
    unreal.EditorLevelLibrary.set_level_viewport_camera_info(v, rot(pitch, yaw))
    return "EditorLevelLibrary.set_level_viewport_camera_info"


def ensure_floor():
    floors = [a for a in level_actors() if "DDFloorMapActor" in class_name(a)]
    if floors:
        floor = floors[0]
        log("INFO using the DDFloorMapActor already in the level (%d found)" % len(floors))
    else:
        sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        floor = sub.spawn_actor_from_class(unreal.DDFloorMapActor, unreal.Vector(0, 0, 0))
        log("INFO no DDFloorMapActor in the level; spawned one at the origin")
    floor.set_editor_property("map_file", MAP)
    floor.build_floor()
    log("INFO floor built from %s; attached pieces %d" % (MAP, len(floor.get_attached_actors())))
    try:
        log("INFO themed surfaces (GetThemedSurfaceCount) %s" % floor.get_themed_surface_count())
    except Exception as ex:
        log("INFO GetThemedSurfaceCount not read (%s)" % ex)
    return floor


def wait_frames(n):
    for _ in range(n):
        yield


def wait_s(seconds):
    t0 = time.time()
    while time.time() - t0 < seconds:
        yield


def run():
    yield from wait_s(START_DELAY_S)
    ensure_floor()
    yield from wait_frames(SETTLE_FRAMES)
    path = os.path.join(state["dir"], SHOT_NAME)
    try:
        if os.path.isfile(path):
            os.remove(path)
    except Exception as ex:
        log("INFO could not remove the old %s (%s)" % (SHOT_NAME, ex))
    try:
        back = camera_edit(CAM, PITCH, YAW)
    except Exception:
        record(path, 0, "FAIL", "camera: " + traceback.format_exc().strip().splitlines()[-1])
        return
    log("INFO %s: %s at (%g, %g, %g), pitch %g, yaw %g" % (SHOT_NAME, back, CAM[0], CAM[1], CAM[2], PITCH, YAW))
    yield from wait_frames(SETTLE_FRAMES)
    try:
        unreal.AutomationLibrary.take_high_res_screenshot(SHOT_W, SHOT_H, path)
    except Exception:
        record(path, 0, "FAIL", "request raised: " + traceback.format_exc().strip().splitlines()[-1])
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
                    record(path, size, "PASS", "eye +110, one picture, not judged by this script")
                else:
                    record(path, size, "FAIL", "not a PNG (first bytes %r)" % sig)
                return
        if time.time() - t0 > FILE_TIMEOUT_S:
            record(path, max(last, 0), "FAIL", "not on disk after %.0f s (last size %s)" % (FILE_TIMEOUT_S, last))
            return


def record(path, size, result, note):
    check("PICTURE %s (%s)" % (SHOT_NAME, result), result == "PASS", "%s | bytes=%s | %s" % (path, size, note))
    rows.append("%s | %s | bytes=%s | %s | %s" % (result, SHOT_NAME, size, path, note))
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
    log("DONE: %d failure(s)" % fails)
    write_files()


def tick(delta_seconds):
    # A camera or build call can pump Slate ticks synchronously; a re-entered tick must not resume the generator.
    if state["done"] or state.get("busy"):
        return
    state["busy"] = True
    try:
        next(state["gen"])
    except StopIteration:
        finish()
    except Exception:
        check("PICTURE run raised", False, traceback.format_exc().strip().splitlines()[-1])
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
    log("INFO picture run registered; the wrapper's hold closes the editor after 45 s")
except Exception:
    check("PICTURE setup raised", False, traceback.format_exc().strip().splitlines()[-1])
    write_files()
