# T004 floor stone, play picture (task T004-sw-floor-stone; author: development-software-engineer).
# Takes ONE picture in play, so the game's lights are on: eye height +110 in the mess_hall room (800, 1600), looking
# down the floor (pitch -30, yaw 0). This is the same view as floor_checker_eye_110.png and floor_after_fix1.png.
# It builds the floor from floor1_map_squares.json (or spawns a DDFloorMapActor), begins play, moves the play pawn to the
# camera spot, takes the picture, and ends play. It changes no game value, material, light or mesh, and does not call
# ToggleSurfaceTheme: the floor keeps the look the code sets by default (M_FloorStone).
# WALLS: the wall height in this test setting is one-eighth of the reference. The picture is judged with walls at full
# height (tops +410, ceiling on top, eye +110 inside the room).
# This script does not judge the picture. QA and reviewers do that.
# Picture: Saved\Screenshots\T004\pictures\floor_stone_play.png under the project.
# Writes floor_stone_play_result.txt next to this script. Run once; there are no retries.
import math
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "floor_stone_play_result.txt")
MAP = "floor1_map_squares.json"
SHOT_SUB = os.path.join("Screenshots", "T004", "pictures")
NAME = "floor_stone_play.png"
SHOT_W = 1920
SHOT_H = 1080
EYE_Z = 110.0
CAM = (800.0, 1600.0, EYE_Z)
PITCH = -30.0
YAW = 0.0
SETTLE_FRAMES = 3
STABLE_FRAMES = 2
FILE_TIMEOUT_S = 12.0
START_DELAY_S = 1.0
PLAY_READY_TIMEOUT_S = 15.0
PLAY_SETTLE_S = 2.0
PLAY_SETTLE_S_PIC = 1.0   # real seconds the play camera is held still before the picture is requested
PLAY_AFTER_SHOT_S = 1.0   # real seconds held after the picture is written
PLAY_END_TIMEOUT_S = 8.0
PNG_SIG = b"\x89PNG\r\n\x1a\n"

lines = []
rows = []
fails = 0
state = {"done": False, "dir": "", "gen": None, "handle": None, "t0": 0.0, "busy": False}
ONCE = set()


def log(msg):
    lines.append("[%6.1f s] %s" % (time.time() - state["t0"], str(msg)))
    unreal.log("[DDFLOORPLAY] " + str(msg))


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
            f.write("\n".join(lines + ["", "PICTURES"] + rows) + "\n")
    except Exception as ex:
        unreal.log("[DDFLOORPLAY] could not write %s: %s" % (OUT, ex))


def class_name(a):
    try:
        return str(a.get_class().get_name())
    except Exception:
        return ""


def level_actors():
    try:
        return list(unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors())
    except Exception as ex:
        once("lvl", "INFO EditorActorSubsystem.get_all_level_actors failed (%s); using EditorLevelLibrary" % ex)
        return list(unreal.EditorLevelLibrary.get_all_level_actors())


def rot(pitch, yaw):
    r = unreal.Rotator()
    r.pitch = pitch
    r.yaw = yaw
    r.roll = 0.0
    return r


def record(name, path, size, result, note):
    check("PICTURE %s (%s)" % (name, result), result == "PASS", "%s | bytes=%s | %s" % (path, size, note))
    rows.append("%s | %s | bytes=%s | %s | %s" % (result, name, size, path, note))
    write_files()


def in_play():
    try:
        return bool(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
    except Exception:
        return None


def play_world():
    # The play (PIE) world exists only while the editor is in play. Test by the editor's play state, not the world name.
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
        return label, w
    return None, None


def controller_pawn(pc):
    # The PlayerController has no get_pawn() in this Python binding; read the pawn property instead.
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
    actors = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor))
    for a in actors:
        if "DDDemoCharacter" in class_name(a):
            return pc, a
    return pc, None


def play_controller():
    label, world = play_world()
    if world is None:
        return None, None, None
    pc, pawn = play_pawn(world)
    return world, pc, pawn


def play_at_check(cam):
    # True when the play pawn is where the camera was requested: within 5 units horizontally and 15 vertically
    # (the character capsule settles about 10 units below the requested eye height).
    _, _, pawn = play_controller()
    if pawn is None:
        return False, "no pawn in the play world"
    p = pawn.get_actor_location()
    dxy = math.sqrt((p.x - cam[0]) ** 2 + (p.y - cam[1]) ** 2)
    dz = abs(p.z - cam[2])
    return (dxy <= 5.0 and dz <= 15.0), "pawn (%.1f, %.1f, %.1f) vs camera (%.1f, %.1f, %.1f), horizontal %.1f, vertical %.1f" % (
        p.x, p.y, p.z, cam[0], cam[1], cam[2], dxy, dz)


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


def end_play():
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
        log("INFO play ended (editor_request_end_play)")
    except Exception as ex:
        log("INFO end play failed: %s" % ex)


def wait_s(seconds):
    t0 = time.time()
    while time.time() - t0 < seconds:
        yield


def wait_edit():
    # Waits until the editor reports edit mode again (or the timeout), so the run ends in edit mode.
    t0 = time.time()
    while time.time() - t0 < PLAY_END_TIMEOUT_S:
        yield
        p = in_play()
        if p is False:
            break
        if p is None and time.time() - t0 > 3.0:
            break
    log("INFO back in edit mode: in_play=%s after %.1f s" % (in_play(), time.time() - t0))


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
        r = unreal.DDMapLibrary.validate_floor(MAP)
        log("INFO validate_floor(%s) problems=%s" % (MAP, list(r) if r is not None else "returned false"))
    except Exception as ex:
        log("INFO validate_floor not run (%s)" % ex)
    return floor


def picture_play():
    path = os.path.join(state["dir"], NAME)
    try:
        if os.path.isfile(path):
            os.remove(path)
    except Exception as ex:
        log("INFO could not remove the old %s (%s)" % (NAME, ex))
    try:
        back = camera_play(CAM, PITCH, YAW)
    except Exception:
        record(NAME, path, 0, "FAIL", "camera: " + traceback.format_exc().strip().splitlines()[-1])
        return
    log("INFO %s: %s; mess_hall room, eye height +110, looking down the floor (floor stone default look)" % (NAME, back))
    for _ in range(SETTLE_FRAMES):
        yield
    yield from wait_s(PLAY_SETTLE_S_PIC)
    okp, textp = play_at_check(CAM)
    log("INFO %s at request: %s" % (NAME, textp))
    if not okp:
        record(NAME, path, 0, "FAIL", "camera not in place at request: " + textp)
        return
    try:
        unreal.AutomationLibrary.take_high_res_screenshot(SHOT_W, SHOT_H, path)
    except Exception:
        record(NAME, path, 0, "FAIL", "request raised: " + traceback.format_exc().strip().splitlines()[-1])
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
                note = "play, mess_hall room, eye height +110, pitch -30, yaw 0 (floor stone default look; not judged here)"
                if sig == PNG_SIG:
                    record(NAME, path, size, "PASS", note)
                else:
                    record(NAME, path, size, "FAIL", "not a PNG (first bytes %r)" % sig)
                yield from wait_s(PLAY_AFTER_SHOT_S)
                return
        if time.time() - t0 > FILE_TIMEOUT_S:
            record(NAME, path, max(last, 0), "FAIL", "not on disk after %.0f s (last size %s)" % (FILE_TIMEOUT_S, last))
            return


def run():
    yield from wait_s(START_DELAY_S)
    ensure_floor()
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
        record(NAME, "", 0, "FAIL", "no pawn in the play world after %.0f s; picture NOT RUN" % PLAY_READY_TIMEOUT_S)
        end_play()
        yield from wait_edit()
        return
    yield from wait_s(PLAY_SETTLE_S)
    yield from picture_play()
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
    # A play call can pump Slate ticks synchronously; a re-entered tick must not resume the generator.
    if state["done"] or state.get("busy"):
        return
    state["busy"] = True
    try:
        next(state["gen"])
    except StopIteration:
        finish()
    except Exception:
        check("FLOOR PLAY run raised", False, traceback.format_exc().strip().splitlines()[-1])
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
    log("INFO floor stone play run registered; the wrapper's hold closes the editor after 45 s")
except Exception:
    check("FLOOR PLAY setup raised", False, traceback.format_exc().strip().splitlines()[-1])
