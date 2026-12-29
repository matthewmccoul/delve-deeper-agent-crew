# T006 final town pictures (task T006-sw-town-final; author: development-software-engineer).
# Takes the pictures of T006 brief step 3 in the RUNNING game (play), from the player's eye height 160 cm
# (the play pawn origin sits 20 cm under the eye, as t006_shots_test.py does).
#   fin_town_square.png     whole square with people, from the square
#   fin_town_mine.png       toward the mine entrance and the mountains
#   fin_town_back.png       the other way, south down the street
#   fin_shop_inside.png     inside the shop, looking out through the door
#   fin_house_front.png     the shop front from 3 m: the window and the plaster beside it, eye 160
#   fin_hobb.png            Hobb Teague (sits), at his face
#   fin_shopkeeper.png      the shopkeeper, at his face
#   fin_innkeeper.png       the innkeeper, at his face
#   fin_healer.png          the healer, at his face
#   fin_seer.png            the seer, at her face
#   fin_mysterious.png      the Mysterious Figure at his place (model only)
#   fin_mine_near.png       the mine entrance from near the square's far side
# WALLS: the wall height in this test setting is one-eighth of the reference. Every picture is judged with walls at full
# height (tops +410, ceiling on top, eye +110 inside the room). Walls seen from above are a test setting only.
# Also measures a slate-tick frame rate during a short hold before the first picture (approximate, not a GPU counter).
# Pictures go to Saved/Screenshots/T006/ under the project. Result file: t006_fin_shots_result.txt next to this script.
# Ends in edit mode. Writes the result after every picture. Last line: DONE: <n> failure(s).
import math
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_fin_shots_result.txt")
LEVEL = "/Game/Maps/TownLevel"
SHOT_SUB = os.path.join("Screenshots", "T006")
SHOT_W = 1920
SHOT_H = 1080
EYE_Z = 160.0
EYE_OFFSET_WALK = 20.0  # walking pawn origin sits this far under the eye
SETTLE_FRAMES = 3
STABLE_FRAMES = 2
FILE_TIMEOUT_S = 12.0
START_DELAY_S = 1.0
LOAD_SETTLE_S = 3.0
PLAY_READY_TIMEOUT_S = 20.0
PLAY_SETTLE_S = 1.0
PLAY_SETTLE_S_PIC = 0.6
PLAY_AFTER_SHOT_S = 0.4
PLAY_END_TIMEOUT_S = 8.0
FPS_WINDOW_S = 3.0
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def aim(src, tgt):
    # Pitch and yaw (Unreal convention: yaw 0 looks along +X, 90 along +Y) from the camera to a target.
    dx = tgt[0] - src[0]
    dy = tgt[1] - src[1]
    dz = tgt[2] - src[2]
    return math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx))


# name, camera (x, y, eye z), target (x, y, z) the camera looks at, note
# T006 brief step 3 (2026-12-23): the person cameras are at the brief's (x, y), eye 160; each looks at the face
# at 150 cm unless the brief says otherwise (Hobb sits: 110 cm; Mysterious Figure 145 cm; mine entrance 200 cm).
SHOTS = [
    ("fin_town_square.png", (600.0, -1100.0, EYE_Z), (-200.0, 300.0, 100.0),
     "whole square with people, eye 160, from the square"),
    ("fin_town_mine.png", (0.0, 7000.0, EYE_Z), (0.0, 11000.0, 250.0),
     "toward the mine entrance and the mountains, eye 160"),
    ("fin_town_back.png", (300.0, 200.0, EYE_Z), (0.0, -6000.0, 150.0),
     "the other way, south down the street, eye 160"),
    ("fin_shop_inside.png", (-2700.0, 1000.0, EYE_Z), (-2000.0, 1000.0, 130.0),
     "inside the shop, eye 160, looking out through the door"),
    # T006 sky/house round (2026-12-23): shop at (-2400, 1000), yaw 270; its front (door) face is at X = -2000.
    # The window at local x +3 m is at world Y 700 (the awning covers local x -4.0..-0.9, so it is clear of it).
    # The camera stands 3 m out in front of that window (X -1700), eye 160, looking straight at the wall.
    ("fin_house_front.png", (-1700.0, 700.0, EYE_Z), (-2000.0, 700.0, 160.0),
     "shop front from 3 m, eye 160: the window and the plaster beside it"),
    ("fin_hobb.png", (-264.0, 3884.0, EYE_Z), (-420.0, 4040.0, 110.0),
     "Hobb Teague (sits), eye 160, looking at his face at 110 cm"),
    ("fin_shopkeeper.png", (-1530.0, 1250.0, EYE_Z), (-1750.0, 1250.0, 150.0),
     "shopkeeper, eye 160, looking at his face at 150 cm"),
    ("fin_innkeeper.png", (1780.0, 1450.0, EYE_Z), (2000.0, 1450.0, 150.0),
     "innkeeper, eye 160, looking at his face at 150 cm"),
    ("fin_healer.png", (-250.0, -1830.0, EYE_Z), (-250.0, -2050.0, 150.0),
     "healer, eye 160, looking at his face at 150 cm"),
    ("fin_seer.png", (1730.0, -2000.0, EYE_Z), (1950.0, -2000.0, 150.0),
     "seer, eye 160, looking at her face at 150 cm"),
    ("fin_mysterious.png", (-2990.0, -1880.0, EYE_Z), (-2990.0, -2110.0, 145.0),
     "Mysterious Figure at his place, eye 160, looking at 145 cm, model only"),
    ("fin_mine_near.png", (0.0, 10500.0, EYE_Z), (0.0, 12000.0, 200.0),
     "the mine entrance from near the square's far side, eye 160, looking at 200 cm"),
]

lines = []
rows = []
fails = 0
state = {"done": False, "dir": "", "gen": None, "handle": None, "t0": 0.0, "busy": False,
         "measure": False, "deltas": [], "fps": ""}
ONCE = set()


def log(msg):
    lines.append("[%6.1f s] %s" % (time.time() - state["t0"], str(msg)))
    unreal.log("[T006FIN] " + str(msg))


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
        unreal.log("[T006FIN] could not write %s: %s" % (OUT, ex))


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


def play_at_check(eye):
    # The camera (the eye the picture is taken from) should sit at the eye position.
    # A walking pawn falls to the floor, so its origin cannot be set to a fixed height: read the camera instead.
    world, _, pawn = play_controller()
    if pawn is None:
        return False, "no pawn in the play world"
    p = pawn.get_actor_location()
    cam = None
    try:
        cam = unreal.GameplayStatics.get_player_camera_manager(world, 0).get_camera_location()
    except Exception as ex:
        once("camx", "INFO camera location not readable (%s); checking the pawn origin instead" % ex)
    if cam is None:
        want_z = eye[2] - EYE_OFFSET_WALK
        ref, label = p, "pawn origin"
        want = unreal.Vector(eye[0], eye[1], want_z)
    else:
        ref, label = cam, "camera"
        want = unreal.Vector(eye[0], eye[1], eye[2])
    dxy = math.sqrt((ref.x - want.x) ** 2 + (ref.y - want.y) ** 2)
    dz = abs(ref.z - want.z)
    return (dxy <= 5.0 and dz <= 15.0), "pawn (%.1f, %.1f, %.1f); %s (%.1f, %.1f, %.1f) vs expected (%.1f, %.1f, %.1f) for eye %.1f, horizontal %.1f, vertical %.1f" % (
        p.x, p.y, p.z, label, ref.x, ref.y, ref.z, want.x, want.y, want.z, eye[2], dxy, dz)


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
    okp, textp = play_at_check(eye)
    log("INFO %s at request: %s" % (name, textp))
    # The picture is taken even when the check misses, so the miss is logged beside it (the row says FAIL).
    tail = note if okp else note + "; CAMERA NOT AT EYE POSITION AT REQUEST: " + textp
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
                    record(name, path, size, "PASS" if okp else "FAIL", tail)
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
        record("fin_town_square.png", "", 0, "FAIL", "no pawn in the play world after %.0f s; pictures NOT RUN" % PLAY_READY_TIMEOUT_S)
        end_play()
        yield from wait_edit()
        return
    yield from wait_s(PLAY_SETTLE_S)

    # Frame-rate sample: slate ticks over a short hold in play, before any picture is taken.
    state["measure"] = True
    yield from wait_s(FPS_WINDOW_S)
    state["measure"] = False
    frame_rate_report()

    for name, eye, target, note in SHOTS:
        yield from picture(name, eye, target, note)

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
        check("T006 FIN SHOTS run raised", False, traceback.format_exc().strip().splitlines()[-1])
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
    log("INFO town final shots registered; the wrapper's hold closes the editor after 45 s")
except Exception:
    check("T006 FIN SHOTS setup raised", False, traceback.format_exc().strip().splitlines()[-1])
    write_files()
