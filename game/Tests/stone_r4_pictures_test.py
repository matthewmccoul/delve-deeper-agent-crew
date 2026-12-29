# T004 stone round 4 picture script (task T004-sw-stone-r4; author: development-software-engineer).
# It READS values and takes two pictures in Play. It changes no asset, no level actor and no code.
#
#   1. begins play (the game's own BeginPlay builds the floor and places the start platform);
#   2. reads the player pawn's position at the start (the start platform, eye height 110);
#   3. takes ONE picture there with pitch -30, yaw 90, unmoved:
#      Saved\Screenshots\T004\pictures\stone_r4_start_platform_play.png
#   4. moves the pawn to the mess hall eye point (800, 1600, 110), pitch -30, yaw 0 (same as the r3 picture) and takes
#      ONE picture: Saved\Screenshots\T004\pictures\stone_r4_mess_hall_play.png
#   5. ends play and writes stone_r4_pictures_result.txt next to this script.
#
# WALLS: pictures and readings are for the reference wall height (tops +410, ceiling on top, eye +110 inside the room).
# This script gives no verdict. "ERROR" lines mean an operation failed.
import math
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "stone_r4_pictures_result.txt")
SHOT_SUB = os.path.join("Screenshots", "T004", "pictures")
SHOT_W = 1920
SHOT_H = 1080
EYE_Z = 110.0
MESS_CAM = (800.0, 1600.0, EYE_Z)
MESS_PITCH = -30.0
MESS_YAW = 0.0
START_PITCH = -30.0
START_YAW = 90.0
SETTLE_FRAMES = 3
STABLE_FRAMES = 2
FILE_TIMEOUT_S = 12.0
START_DELAY_S = 1.0
PLAY_READY_TIMEOUT_S = 15.0
PLAY_SETTLE_S = 3.0
PLAY_AFTER_SHOT_S = 1.0
PLAY_END_TIMEOUT_S = 8.0
PNG_SIG = b"\x89PNG\r\n\x1a\n"

lines = []
state = {"done": False, "dir": "", "gen": None, "handle": None, "t0": 0.0, "busy": False}
errors = [0]


def log(msg):
    lines.append("[%6.1f s] %s" % (time.time() - state["t0"], str(msg)))
    unreal.log("[DDSTONER4] " + str(msg))


def error(msg):
    errors[0] += 1
    log("ERROR " + str(msg))


def write_files():
    try:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as ex:
        unreal.log("[DDSTONER4] could not write %s: %s" % (OUT, ex))


def last_line(text):
    text = str(text).strip()
    return text.splitlines()[-1] if text else ""


def class_name(a):
    try:
        return str(a.get_class().get_name())
    except Exception:
        return ""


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
        return None
    try:
        return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    except Exception as ex:
        log("INFO get_game_world via UnrealEditorSubsystem not used (%s)" % ex)
    try:
        return unreal.EditorLevelLibrary.get_game_world()
    except Exception as ex:
        log("INFO get_game_world via EditorLevelLibrary not used (%s)" % ex)
    return None


def play_pawn(world):
    pc = None
    try:
        pc = unreal.GameplayStatics.get_player_controller(world, 0)
    except Exception as ex:
        log("INFO get_player_controller failed (%s)" % ex)
    if pc is not None:
        for n in ("pawn", "Pawn"):
            try:
                pawn = pc.get_editor_property(n)
            except Exception:
                pawn = None
            if pawn is not None:
                return pc, pawn
    for a in list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)):
        if "DDDemoCharacter" in class_name(a):
            return pc, a
    return pc, None


def play_controller():
    world = play_world()
    if world is None:
        return None, None, None
    pc, pawn = play_pawn(world)
    return world, pc, pawn


def loc_text(p):
    return "(%.1f, %.1f, %.1f)" % (p.x, p.y, p.z)


def set_pawn(loc, pitch, yaw):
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
    return "pawn at %s, control pitch %.1f yaw %.1f" % (loc_text(p), pitch, yaw)


def end_play():
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
        log("INFO play ended (editor_request_end_play)")
    except Exception as ex:
        error("end play failed: %s" % ex)


def wait_s(seconds):
    t0 = time.time()
    while time.time() - t0 < seconds:
        yield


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


def shot_path(name):
    return os.path.join(state["dir"], name)


def take_picture(name, label):
    path = shot_path(name)
    try:
        if os.path.isfile(path):
            os.remove(path)
    except Exception as ex:
        log("INFO could not remove the old %s (%s)" % (name, ex))
    try:
        unreal.AutomationLibrary.take_high_res_screenshot(SHOT_W, SHOT_H, path)
    except Exception:
        error("picture request raised: " + last_line(traceback.format_exc()))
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
                    log("WRITTEN %s | bytes=%s | %s" % (path, size, label))
                else:
                    error("picture is not a PNG (first bytes %r): %s" % (sig, path))
                yield from wait_s(PLAY_AFTER_SHOT_S)
                return
        if time.time() - t0 > FILE_TIMEOUT_S:
            error("picture not on disk after %.0f s (last size %s): %s" % (FILE_TIMEOUT_S, last, path))
            return


def run():
    yield from wait_s(START_DELAY_S)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
    log("INFO play requested (editor_request_begin_play)")
    t0 = time.time()
    pawn = None
    while time.time() - t0 < PLAY_READY_TIMEOUT_S:
        yield
        try:
            _, _, pawn = play_controller()
        except Exception:
            pawn = None
        if pawn is not None:
            log("INFO play pawn found after %.1f s: %s" % (time.time() - t0, class_name(pawn)))
            break
    if pawn is None:
        error("no pawn in the play world after %.0f s; the pictures are NOT RUN" % PLAY_READY_TIMEOUT_S)
        end_play()
        yield from wait_edit()
        return
    yield from wait_s(PLAY_SETTLE_S)
    world = play_world()
    if world is not None:
        try:
            floors = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor))
            floor_like = [a for a in floors if "DDFloorMapActor" in class_name(a)]
            log("INFO DDFloorMapActor instances in the play world: %d" % len(floor_like))
        except Exception as ex:
            log("INFO floor count not read (%s)" % ex)
    _, _, pawn = play_controller()
    if pawn is None:
        error("pawn lost after settle; the pictures are NOT RUN")
        end_play()
        yield from wait_edit()
        return
    start = pawn.get_actor_location()
    log("INFO start position read in play (game's start platform): %s, eye height above it is the pawn's Z" % loc_text(start))

    # Picture 1: the start platform, unmoved, looking down at the platform.
    log("INFO start platform look: " + set_pawn((start.x, start.y, start.z), START_PITCH, START_YAW))
    for _ in range(SETTLE_FRAMES):
        yield
    yield from wait_s(1.0)
    yield from take_picture("stone_r4_start_platform_play.png",
                            "start platform, play, pawn at the game's start %s, pitch %.0f yaw %.0f" % (
                                loc_text(start), START_PITCH, START_YAW))

    # Picture 2: the mess hall, same eye point and look as the r3 picture.
    log("INFO mess hall look: " + set_pawn(MESS_CAM, MESS_PITCH, MESS_YAW))
    for _ in range(SETTLE_FRAMES):
        yield
    yield from wait_s(1.0)
    _, _, pawn = play_controller()
    if pawn is not None:
        p = pawn.get_actor_location()
        log("INFO mess hall at request: pawn %s vs eye point %s" % (loc_text(p), loc_text(unreal.Vector(*MESS_CAM))))
    yield from take_picture("stone_r4_mess_hall_play.png",
                            "mess hall, play, eye height +110 at (800, 1600), pitch -30, yaw 0")

    end_play()
    yield from wait_edit()
    log("DONE: run finished; script errors %d (operational only; no verdict in this file)" % errors[0])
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
        log("DONE: run ended early; script errors %d" % errors[0])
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
        error("run raised: " + last_line(traceback.format_exc()))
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
    log("INFO stone round 4 pictures registered; the wrapper's hold closes the editor after 45 s")
except Exception:
    error("setup raised: " + last_line(traceback.format_exc()))
    write_files()
