# T006 pictures in town: the lit torch in the hand in daylight, and Hobb Teague with his name in view (T006 brief, pictures of point 5; author: development-software-engineer).
# Copied in its method from t006_fin_torch_shots.py (take_high_res_screenshot at 1920 x 1080). One play session, one run.
#   fin_torch_hand.png   the lit torch in the hand, the barrel and the shopkeeper in view, from beside them (town, daylight)
#   fin_hobb_name.png    Hobb Teague from the front at about 3 m, his name in view, after one line of his
# Hobb's line is requested through his talker (DDTalker, npc id "hobb") with press_e once; the line is read back with get_last_said().
# Result: t006_fin_move_town_result.txt next to this script. Ends the play session itself.
# Last line: T006 FIN MOVE TOWN SHOTS: DONE: <n> failure(s).
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_fin_move_town_result.txt")
TOWN = "TownLevel"
TOWN_ASSET = "/Game/Maps/TownLevel"
GUARD_WALL_S = 40.0                          # the wrapper's hold closes the editor 45 s after the test command
EYE_Z = 160.0
EYE_OFFSET = 20.0                            # the walking pawn origin sits this far under the eye
SHOT_W = 1920
SHOT_H = 1080
SHOT_SUB = os.path.join("Screenshots", "T006")
FILE_TIMEOUT_S = 12.0
STABLE_FRAMES = 2
PNG_SIG = b"\x89PNG\r\n\x1a\n"
SHOPKEEPER = (-1750.0, 1250.0)               # town_layout.json, shopkeeper
BARREL_LAYOUT = (-1700.0, 1100.0)            # town_layout.json, torch_barrel (used only if the barrel cannot be found)
SHOP_SIDE_CM = 230.0
HOBB_LAYOUT = (-420.0, 4040.0, 0.0)          # town_layout.json, hobb
HOBB_YAW_LAYOUT = 225.0                      # town_layout.json, hobb (used only if the figure's yaw cannot be read)
HOBB_CAM_CM = 300.0                          # about 3 m in front of his face
HOBB_AIM_Z = 125.0                           # between his feet and his name label (label sits at z 135)
ARRIVE_NEAR_CM = 300.0
ATTACH_NEAR_CM = 150.0                       # the attached actor is used for Hobb only if it stands this near his layout spot
# RETAKE_ONLY = True takes only fin_hobb_name.png again. RETAKE_ONLY = False takes both town pictures (the hand-light run used False).
RETAKE_ONLY = False

lines = []
rows = []
checks = []
state = {"gen": None, "cur": None, "handle": None, "done": False, "t0": 0.0, "dir": "", "shot_t": None}


def write_result():
    try:
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines + ["", "PICTURES"] + rows) + "\n")
    except Exception as ex:
        unreal.log("[T006FT] could not write %s: %s" % (OUT, ex))


def say(msg):
    lines.append(str(msg))
    unreal.log("[T006FT] " + str(msg))
    write_result()


def check(label, ok, detail=""):
    checks.append((label, bool(ok)))
    say("CHECK %s: %s %s" % (label, "PASS" if ok else "FAIL", detail))


def record(name, path, size, result, note):
    check("PICTURE %s (%s)" % (name, result), result == "PASS", "%s | bytes=%s | %s" % (path, size, note))
    rows.append("%s | %s | bytes=%s | %s | %s" % (result, name, size, path, note))
    write_result()


def get_world():
    try:
        return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    except Exception:
        return unreal.EditorLevelLibrary.get_game_world()


def map_name(world):
    try:
        return str(world.get_name()) if world else ""
    except Exception:
        return ""


def get_pawn(world):
    if world is None:
        return None
    try:
        return unreal.GameplayStatics.get_player_pawn(world, 0)
    except Exception:
        return None


def get_pc(world):
    try:
        return unreal.GameplayStatics.get_player_controller(world, 0)
    except Exception:
        return None


def class_name(actor):
    try:
        return actor.get_class().get_name()
    except Exception:
        return ""


def actors_named(world, suffix):
    out = []
    if world is None:
        return out
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        if class_name(a).endswith(suffix):
            out.append(a)
    return out


def xyz(a):
    loc = a.get_actor_location()
    return (loc.x, loc.y, loc.z)


def dist2d(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def pawn_xyz():
    pawn = get_pawn(get_world())
    if pawn is None:
        return None
    loc = pawn.get_actor_location()
    return (loc.x, loc.y, loc.z)


def place_pawn(x, y, z):
    pawn = get_pawn(get_world())
    if pawn is None:
        say("INFO place_pawn: no pawn to move to (%.0f, %.0f, %.0f)" % (x, y, z))
        return False
    ok = None
    try:
        ok = pawn.set_actor_location(unreal.Vector(x, y, z), False, True)
    except Exception:
        say("INFO set_actor_location raised:\n" + traceback.format_exc())
    return ok


def rot(pitch, yaw):
    return unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)


def face(pitch, yaw):
    pc = get_pc(get_world())
    if pc is not None:
        pc.set_control_rotation(rot(pitch, yaw))


def aim(src, tgt):
    # Pitch and yaw (Unreal convention: yaw 0 looks along +X, 90 along +Y) from the camera to a target.
    dx = tgt[0] - src[0]
    dy = tgt[1] - src[1]
    dz = tgt[2] - src[2]
    return math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx))


def camera_location():
    try:
        c = unreal.GameplayStatics.get_player_camera_manager(get_world(), 0).get_camera_location()
        return (c.x, c.y, c.z)
    except Exception:
        return None


def bag():
    try:
        return unreal.DDTorchBag.get_bag(get_world())
    except Exception:
        say("bag not reachable (unreal.DDTorchBag.get_bag):\n" + traceback.format_exc())
        return None


def shot_dir():
    base = unreal.Paths.project_saved_dir()
    try:
        base = unreal.Paths.convert_relative_path_to_full(base)
    except Exception as ex:
        say("INFO convert_relative_path_to_full not used (%s)" % ex)
    return os.path.normpath(os.path.join(base, SHOT_SUB))


def picture(name, cam_xy, target, note):
    # Puts the pawn so the camera sits at eye height over cam_xy, aims it at target, then takes the picture.
    pitch, yaw = aim((cam_xy[0], cam_xy[1], EYE_Z), target)
    path = os.path.join(state["dir"], name)
    state["shot_t"] = None
    try:
        if os.path.isfile(path):
            os.remove(path)
    except Exception as ex:
        say("INFO could not remove the old %s (%s)" % (name, ex))
    moved = place_pawn(cam_xy[0], cam_xy[1], EYE_Z - EYE_OFFSET)
    face(pitch, yaw)
    yield ("wait", 0.5)
    pl = pawn_xyz()
    if pl is None or dist2d(pl, (cam_xy[0], cam_xy[1], 0.0)) > 60.0:
        say("INFO %s: pawn at %s, not at the spot (%.0f, %.0f); set_actor_location returned %s; placing again"
            % (name, pl, cam_xy[0], cam_xy[1], moved))
        moved = place_pawn(cam_xy[0], cam_xy[1], EYE_Z - EYE_OFFSET)
        face(pitch, yaw)
        yield ("wait", 0.5)
    cam = camera_location()
    if cam is not None and abs(cam[2] - EYE_Z) > 25.0:
        # The eye sits a fixed height above the pawn origin (measured about 64 cm); move the origin once by the measured gap.
        pl = pawn_xyz() or (cam_xy[0], cam_xy[1], EYE_Z - EYE_OFFSET)
        corrected = pl[2] - (cam[2] - EYE_Z)
        say("INFO %s: camera z %.1f, eye should be %.0f; moving pawn origin %.1f -> %.1f" % (name, cam[2], EYE_Z, pl[2], corrected))
        place_pawn(cam_xy[0], cam_xy[1], corrected)
        face(pitch, yaw)
        yield ("wait", 0.5)
        cam = camera_location()
    cam_ok = cam is not None and dist2d(cam, (cam_xy[0], cam_xy[1], cam[2])) <= 60.0 and abs(cam[2] - EYE_Z) <= 25.0
    say("INFO %s: pawn %s; camera %s (expected eye %.0f over (%.0f, %.0f)); aimed pitch %.1f yaw %.1f; %s"
        % (name, pawn_xyz(), cam, EYE_Z, cam_xy[0], cam_xy[1], pitch, yaw, note))
    tail = note if cam_ok else note + "; CAMERA NOT AT EYE POSITION: %s" % (cam,)
    try:
        unreal.AutomationLibrary.take_high_res_screenshot(SHOT_W, SHOT_H, path)
        state["shot_t"] = time.monotonic()
    except Exception:
        record(name, path, 0, "FAIL", "request raised: " + traceback.format_exc().strip().splitlines()[-1])
        return
    t0 = time.monotonic()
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
                    record(name, path, size, "PASS" if cam_ok else "FAIL", tail)
                else:
                    record(name, path, size, "FAIL", "not a PNG (first bytes %r)" % sig)
                yield ("wait", 0.1)
                return
        if time.monotonic() - t0 > FILE_TIMEOUT_S:
            record(name, path, max(last, 0), "FAIL", "not on disk after %.0f s (last size %s)" % (FILE_TIMEOUT_S, last))
            return


def find_hobb_talker():
    # The talker that Hobb's figure carries: a DDTalker whose npc id is "hobb" (DDSceneLayout TalkIdFor, npc_dialogue.json).
    for t in actors_named(get_world(), "DDTalker"):
        try:
            if str(t.get_npc_id()) == "hobb":
                return t
        except Exception:
            say("INFO get_npc_id not readable on a talker:\n" + traceback.format_exc())
            return None
    return None


def script():
    yield ("until", lambda: get_pawn(get_world()) is not None, 10.0)
    world = get_world()
    name = map_name(world)
    say("START map %s" % name)
    check("the play pawn is found in TownLevel", get_pawn(world) is not None and TOWN in name, "map %s" % name)
    if TOWN not in name:
        return

    b = bag()
    if b is None:
        check("the torch bag is reachable from Python", False)
        return
    barrels = actors_named(world, "DDTorchBarrel")
    check("the barrel of torches is found in town", len(barrels) >= 1, "%d found" % len(barrels))
    if barrels:
        barrel_pos = xyz(barrels[0])
    else:
        barrel_pos = (BARREL_LAYOUT[0], BARREL_LAYOUT[1], 0.0)
        say("INFO barrel actor not found; using the layout position (%.0f, %.0f)" % BARREL_LAYOUT)
    if int(b.carried()) < 1 and barrels:
        barrels[0].press_e(False)                  # take one torch from the barrel
        yield ("wait", 0.3)
    check("one torch is carried", int(b.carried()) >= 1, "carried %d" % int(b.carried()))
    if int(b.carried()) < 1:
        return

    # 1. The lit torch in the hand, in daylight, with the barrel and the shopkeeper in view.
    if not b.has_lit_hand():
        b.toggle_hand()                            # T lights the carried torch
        yield ("wait", 0.3)
    check("the torch is lit in the hand in town", bool(b.has_lit_hand()), "lit %s" % bool(b.has_lit_hand()))
    bp = barrel_pos
    mx = (bp[0] + SHOPKEEPER[0]) / 2.0
    my = (bp[1] + SHOPKEEPER[1]) / 2.0
    dx = SHOPKEEPER[0] - bp[0]
    dy = SHOPKEEPER[1] - bp[1]
    d = math.hypot(dx, dy) or 1.0
    cam = (mx - dy / d * SHOP_SIDE_CM, my + dx / d * SHOP_SIDE_CM)
    say("INFO barrel at (%.0f, %.0f); shopkeeper at (%.0f, %.0f); camera at (%.0f, %.0f)"
        % (bp[0], bp[1], SHOPKEEPER[0], SHOPKEEPER[1], cam[0], cam[1]))
    if not RETAKE_ONLY:
        yield from picture("fin_torch_hand.png", cam, (mx, my, 100.0),
                           "lit torch in the hand in town, the barrel and the shopkeeper in view; broad daylight")
    b = bag() or b
    check("the torch is still lit after the torch picture", bool(b.has_lit_hand()), "lit %s" % bool(b.has_lit_hand()))

    # 2. Hobb Teague: one line through his talker, then a picture from the front at about 3 m, his name in view.
    talker = find_hobb_talker()
    check("Hobb's talker is found (npc id hobb)", talker is not None)
    hobb_actor = None
    if talker is not None:
        try:
            hobb_actor = talker.get_attach_parent_actor()
        except Exception:
            say("INFO get_attach_parent_actor not readable:\n" + traceback.format_exc())
    if hobb_actor is not None and dist2d(xyz(hobb_actor), HOBB_LAYOUT) <= ATTACH_NEAR_CM:
        hp = xyz(hobb_actor)
        yaw_deg = float(hobb_actor.get_actor_rotation().yaw)
        src = "the attached figure"
    else:
        if hobb_actor is not None:
            say("INFO the attached actor reads at (%.0f, %.0f, %.0f), not at Hobb's layout spot; using the layout"
                % (xyz(hobb_actor)[0], xyz(hobb_actor)[1], xyz(hobb_actor)[2]))
        hp = HOBB_LAYOUT
        yaw_deg = HOBB_YAW_LAYOUT
        src = "the layout (figure not read)"
    a = math.radians(yaw_deg)
    fx, fy = -math.sin(a), math.cos(a)             # front of a figure at actor yaw A is (-sin A, cos A); 0 = +Y
    hobb_cam = (hp[0] + HOBB_CAM_CM * fx, hp[1] + HOBB_CAM_CM * fy)
    say("INFO Hobb at (%.0f, %.0f, %.0f) yaw %.1f from %s; front (%.3f, %.3f); camera at (%.0f, %.0f)"
        % (hp[0], hp[1], hp[2], yaw_deg, src, fx, fy, hobb_cam[0], hobb_cam[1]))

    if talker is not None:
        try:
            talker.press_e(False)                  # one line of Hobb's
        except Exception:
            say("INFO press_e on Hobb's talker raised:\n" + traceback.format_exc())
        yield ("wait", 0.5)
        try:
            said = int(talker.get_said_count())
            last = str(talker.get_last_said())
        except Exception:
            said = -1
            last = "(not readable)"
            say("INFO said count / last line not readable:\n" + traceback.format_exc())
        check("Hobb says one line after the request", said >= 1, "said count %d; line: %s" % (said, last))
        yield ("wait", 0.5)
    yield from picture("fin_hobb_name.png", hobb_cam, (hp[0], hp[1], HOBB_AIM_Z),
                       "Hobb Teague from the front at about 3 m, his name in view, after one line; line: %s"
                       % (str(talker.get_last_said()) if talker is not None else "no talker"))

    # Information only: the Mysterious Figure's R line (the build changed it to "Something else"); not a picture.
    figs = actors_named(get_world(), "DDTownFigure")
    if figs:
        f = min(figs, key=lambda x: dist2d(xyz(x), (-2990.0, -2135.0)))
        try:
            say("INFO Mysterious Figure prompt text (read from Python): %r" % (str(f.get_prompt_text()),))
        except Exception:
            say("INFO Mysterious Figure prompt text not readable from Python; the on-screen R line is in the pictures if shown")
    else:
        say("INFO no DDTownFigure actor found")


def finish():
    if state["done"]:
        return
    state["done"] = True
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
        say("INFO play ended (editor_request_end_play)")
    except Exception as ex:
        say("INFO end play failed: %s" % ex)
    if state["handle"] is not None:
        try:
            unreal.unregister_slate_post_tick_callback(state["handle"])
        except Exception as ex:
            say("INFO could not unregister the tick: %s" % ex)
        state["handle"] = None
    nfail = len([c for c in checks if not c[1]])
    say("CHECKS: %d of %d passed" % (len(checks) - nfail, len(checks)))
    say("T006 FIN MOVE TOWN SHOTS: DONE: %d failure(s)" % nfail)
    write_result()


def tick(delta_seconds):
    # take_high_res_screenshot can pump the frame and call this tick again while the script is inside it: skip those calls.
    if state["done"] or state.get("busy"):
        return
    state["busy"] = True
    try:
        _tick()
    finally:
        state["busy"] = False


def _tick():
    try:
        if time.monotonic() - state["t0"] > GUARD_WALL_S:
            say("GUARD: wall-clock limit reached")
            check("finished within the wall-clock guard", False)
            finish()
            return
        cur = state["cur"]
        if cur is not None:
            if cur[0] == "wait" and time.monotonic() < cur[1]:
                return
            if cur[0] == "until" and time.monotonic() < cur[2] and not cur[1]():
                return
            state["cur"] = None
        y = next(state["gen"])
        if y is None:
            return
        if y[0] == "wait":
            state["cur"] = ("wait", time.monotonic() + float(y[1]))
        elif y[0] == "until":
            state["cur"] = ("until", y[1], time.monotonic() + float(y[2]))
    except StopIteration:
        finish()
    except Exception:
        say("ERROR:\n%s" % traceback.format_exc())
        check("no script error", False)
        finish()


def main():
    try:
        if os.path.isfile(OUT):
            os.remove(OUT)
    except Exception as ex:
        unreal.log("[T006FT] could not remove the old result: %s" % ex)
    state["t0"] = time.monotonic()
    try:
        state["dir"] = shot_dir()
        os.makedirs(state["dir"], exist_ok=True)
        say("INFO picture folder (absolute): " + state["dir"])
    except Exception:
        say("could not make the picture folder:\n" + traceback.format_exc())
        return
    state["gen"] = script()
    try:
        loaded = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(TOWN_ASSET)
        say("load TownLevel for play: %s" % ("ok" if loaded else "returned False"))
    except Exception:
        say("could not load TownLevel:\n" + traceback.format_exc())
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
    except Exception:
        say("NOT RUN - editor_request_begin_play failed:\n" + traceback.format_exc())
        return
    state["handle"] = unreal.register_slate_post_tick_callback(tick)
    say("play requested; the town pictures run")


main()
