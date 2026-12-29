# T006 picture run for the town talk (T006 brief step 4; author: development-software-engineer).
# Takes two pictures in the RUNNING game (play), from the player's eye height 160 cm, with the game's own text only
# (no editor windows, as Tests/t006_fin_shots.py does):
#   fin_talk.png     the Mysterious Figure behind the bars of the drain, with his offer on screen
#   fin_healer.png   the healer's house and its door (to show the stray letters are gone)
# The figure's offer is made here by pressing E once on him (press_interact(False), the same call the key makes),
# only when his quest is still not_offered. The offer line is read back and logged before the picture is taken.
# WALLS: the wall height in this test setting is one-eighth of the reference. Judge with full-height walls
# (tops +410, ceiling on top, eye +110 inside the room). Walls seen from above are a test setting only.
# Pictures go to Saved/Screenshots/T006/ under the project. Result file: t006_fin_talk_shots_result.txt next to this
# script. Ends in edit mode. Writes the result after every step. Last line: DONE: <n> failure(s).
import math
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_fin_talk_shots_result.txt")
LEVEL = "/Game/Maps/TownLevel"
SHOT_SUB = os.path.join("Screenshots", "T006")
SHOT_W = 1920
SHOT_H = 1080
EYE_Z = 160.0
EYE_OFFSET_WALK = 20.0          # the walking pawn origin sits this far under the eye
FIGURE_SPOT = (-2990.0, -1960.0, 100.0)   # press-E spot in front of the figure (InteractRange 280)
TALK_EYE = (-2990.0, -1880.0, EYE_Z)
TALK_TARGET = (-2990.0, -2110.0, 145.0)   # the figure's face
HEALER_EYE = (0.0, -1900.0, EYE_Z)        # in front of the healer's house door
HEALER_TARGET = (0.0, -2200.0, 110.0)     # the door of bld_healer (town_layout.json: pos (0,-2600), door (0,400,0))
OFFER_WORD = "ore lift"                   # the offer line names the ore lift
SETTLE_FRAMES = 3
STABLE_FRAMES = 2
FILE_TIMEOUT_S = 12.0
START_DELAY_S = 1.0
LOAD_SETTLE_S = 3.0
PLAY_READY_TIMEOUT_S = 20.0
PLAY_SETTLE_S = 1.0
PLAY_SETTLE_S_PIC = 0.6
OFFER_SHOW_S = 1.2                        # time for the offer line to appear on screen before the picture
PLAY_AFTER_SHOT_S = 0.4
PLAY_END_TIMEOUT_S = 8.0
PNG_SIG = b"\x89PNG\r\n\x1a\n"

lines = []
rows = []
fails = 0
state = {"done": False, "dir": "", "gen": None, "handle": None, "t0": 0.0, "busy": False}


def log(msg):
    lines.append("[%6.1f s] %s" % (time.time() - state["t0"], str(msg)))
    unreal.log("[T006TALK] " + str(msg))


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
        unreal.log("[T006TALK] could not write %s: %s" % (OUT, ex))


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
        return None
    try:
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        if w is not None:
            return w
    except Exception:
        pass
    try:
        return unreal.EditorLevelLibrary.get_game_world()
    except Exception:
        return None


def play_pawn(world):
    pc = None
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
        if "DDDemoCharacter" in class_name(a):
            return pc, a
    return pc, None


def play_controller():
    world = play_world()
    if world is None:
        return None, None, None
    pc, pawn = play_pawn(world)
    return world, pc, pawn


def find_figure(world):
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        if class_name(a).endswith("TownFigure"):
            return a
    return None


def camera_play(loc, pitch, yaw):
    world, pc, pawn = play_controller()
    if pawn is None:
        raise RuntimeError("no pawn in the play world")
    v = unreal.Vector(loc[0], loc[1], loc[2] - EYE_OFFSET_WALK)
    try:
        pawn.set_actor_location(v, False, False)
    except TypeError:
        pawn.set_actor_location(v)
    if pc is not None:
        pc.set_control_rotation(rot(pitch, yaw))
    p = pawn.get_actor_location()
    return "pawn set to (%.1f, %.1f, %.1f), readback (%.1f, %.1f, %.1f), control pitch %.1f yaw %.1f" % (
        v.x, v.y, v.z, p.x, p.y, p.z, pitch, yaw)


def camera_check(eye):
    world, _, pawn = play_controller()
    if pawn is None:
        return False, "no pawn in the play world"
    cam = None
    try:
        cam = unreal.GameplayStatics.get_player_camera_manager(world, 0).get_camera_location()
    except Exception:
        cam = None
    if cam is None:
        p = pawn.get_actor_location()
        ref = unreal.Vector(p.x, p.y, p.z + EYE_OFFSET_WALK)
        label = "pawn origin plus 20 (camera not readable)"
    else:
        ref = cam
        label = "camera"
    dxy = math.sqrt((ref.x - eye[0]) ** 2 + (ref.y - eye[1]) ** 2)
    dz = abs(ref.z - eye[2])
    return (dxy <= 5.0 and dz <= 15.0), "%s (%.1f, %.1f, %.1f) vs eye (%.1f, %.1f, %.1f); horizontal %.1f, vertical %.1f" % (
        label, ref.x, ref.y, ref.z, eye[0], eye[1], eye[2], dxy, dz)


def record(name, path, size, result, note):
    check("PICTURE %s (%s)" % (name, result), result == "PASS", "%s | bytes=%s | %s" % (path, size, note))
    rows.append("%s | %s | bytes=%s | %s | %s" % (result, name, size, path, note))
    write_files()


def wait_s(seconds):
    t0 = time.time()
    while time.time() - t0 < seconds:
        yield


def picture(name, eye, target, note):
    pitch, yaw = aim(eye, target)
    path = os.path.join(state["dir"], name)
    try:
        if os.path.isfile(path):
            os.remove(path)
    except Exception as ex:
        log("INFO could not remove the old %s (%s)" % (name, ex))
    try:
        back = camera_play(eye, pitch, yaw)
    except Exception:
        record(name, path, 0, "FAIL", "camera: " + traceback.format_exc().strip().splitlines()[-1])
        return
    log("INFO %s: %s; %s" % (name, back, note))
    for _ in range(SETTLE_FRAMES):
        yield
    yield from wait_s(PLAY_SETTLE_S_PIC)
    okc, textc = camera_check(eye)
    log("INFO %s at request: %s" % (name, textc))
    tail = note if okc else note + "; CAMERA NOT AT EYE POSITION AT REQUEST: " + textc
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
                    record(name, path, size, "PASS" if okc else "FAIL", tail)
                else:
                    record(name, path, size, "FAIL", "not a PNG (first bytes %r)" % sig)
                yield from wait_s(PLAY_AFTER_SHOT_S)
                return
        if time.time() - t0 > FILE_TIMEOUT_S:
            record(name, path, max(last, 0), "FAIL", "not on disk after %.0f s (last size %s)" % (FILE_TIMEOUT_S, last))
            return


def offer_figure(world):
    # Stand the pawn at the press spot, face the figure, read his state, press E once if he has not offered yet.
    _, pc, pawn = play_controller()
    if pawn is None:
        check("pawn at the figure", False, "no pawn")
        return
    fig = find_figure(world)
    if fig is None:
        check("figure found", False, "no TownFigure actor in the play world")
        return
    fl = fig.get_actor_location()
    log("INFO figure at (%.1f, %.1f, %.1f)" % (fl.x, fl.y, fl.z))
    try:
        pawn.set_actor_location(unreal.Vector(FIGURE_SPOT[0], FIGURE_SPOT[1], FIGURE_SPOT[2] - EYE_OFFSET_WALK), False, False)
    except TypeError:
        pawn.set_actor_location(unreal.Vector(FIGURE_SPOT[0], FIGURE_SPOT[1], FIGURE_SPOT[2] - EYE_OFFSET_WALK))
    pitch, yaw = aim((FIGURE_SPOT[0], FIGURE_SPOT[1], EYE_Z), (fl.x, fl.y, 145.0))
    if pc is not None:
        pc.set_control_rotation(rot(pitch, yaw))
    yield from wait_s(PLAY_SETTLE_S_PIC)
    state_text = ""
    try:
        state_text = str(fig.quest_state_text())
    except Exception as ex:
        log("INFO quest_state_text not readable (%s)" % ex)
    log("INFO quest state before E: %s" % state_text)
    if "not_offered" not in state_text:
        log("INFO the figure has already offered or is past the offer; E is not pressed again")
    else:
        try:
            fig.press_interact(False)
            log("INFO E pressed on the figure (press_interact(False))")
        except Exception:
            check("E on the figure", False, traceback.format_exc().strip().splitlines()[-1])
            return
    yield from wait_s(OFFER_SHOW_S)
    last = ""
    try:
        last = str(fig.last_message_text())
    except Exception as ex:
        log("INFO last_message_text not readable (%s)" % ex)
    log("INFO last message from the figure: %s" % last)
    try:
        log("INFO prompt now: %s" % str(fig.prompt_text()))
    except Exception:
        pass
    check("the figure's offer is on screen", OFFER_WORD in last, last)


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
        record("fin_talk.png", "", 0, "FAIL", "no pawn in the play world after %.0f s; pictures NOT RUN" % PLAY_READY_TIMEOUT_S)
        end_play()
        yield from wait_edit()
        return
    yield from wait_s(PLAY_SETTLE_S)
    world = play_world()
    if world is None:
        check("play world", False, "no game world")
    else:
        yield from offer_figure(world)
    yield from picture("fin_talk.png", TALK_EYE, TALK_TARGET,
                       "the Mysterious Figure behind the drain bars, eye 160, looking at his face at 145 cm, offer on screen")
    yield from picture("fin_healer.png", HEALER_EYE, HEALER_TARGET,
                       "the healer's house and its door at 110 cm, eye 160, from the square")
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
    if state["done"] or state.get("busy"):
        return
    state["busy"] = True
    try:
        next(state["gen"])
    except StopIteration:
        finish()
    except Exception:
        check("T006 TALK SHOTS run raised", False, traceback.format_exc().strip().splitlines()[-1])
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
    log("INFO talk and healer pictures registered; the wrapper's hold closes the editor after 45 s")
except Exception:
    check("T006 TALK SHOTS setup raised", False, traceback.format_exc().strip().splitlines()[-1])
    write_files()
