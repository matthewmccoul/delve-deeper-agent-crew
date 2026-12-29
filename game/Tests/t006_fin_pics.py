# T006 final pictures for brief step 3 (task T006-sw-creatures-2; author: development-software-engineer).
# GROUP chooses the set: "town" (TownLevel: fin_mysterious, fin_shopkeeper, fin_healer), "dungeon_a" or "dungeon_b"
# (DemoLevel: the eleven dungeon pictures, split in two). The wrapper (orchestration/unreal_test.sh) starts its 45 s hold
# as soon as this script returns and then closes the editor, so each group is one run of this script: set GROUP, run;
# then set the next group and run again.
# Takes the pictures in the RUNNING game (play) from the player's eye height 160 cm (the play pawn origin sits 20 cm under the eye).
# Pictures go to Saved/Screenshots/T006/ under the project. Result file: t006_fin_pics_<group>_result.txt next to this script.
# WALLS: the wall height in this test setting is one-eighth of the reference. Every picture is judged with walls at full
# height (tops +410, ceiling on top, eye +110 inside the room). Walls seen from above are a test setting only.
# Also measures a slate-tick frame rate during a short hold before the first picture (approximate, not a GPU counter).
# Ends in edit mode. Writes the result after every picture. Last line: DONE: <n> failure(s).
import math
import os
import time
import traceback
import unreal

GROUP = "last"  # "town", "dungeon_a", "dungeon_b" or "last" (fin_carving and fin_stairs, DemoLevel)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_fin_pics_%s_result.txt" % GROUP)
LEVEL = "/Game/Maps/TownLevel" if GROUP == "town" else "/Game/Maps/DemoLevel"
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
FPS_WINDOW_S = 2.0
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def aim(src, tgt):
    # Pitch and yaw (Unreal convention: yaw 0 looks along +X, 90 along +Y) from the camera to a target.
    dx = tgt[0] - src[0]
    dy = tgt[1] - src[1]
    dz = tgt[2] - src[2]
    return math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx))


# name, camera (x, y, eye z), target (x, y, z) the camera looks at, note
TOWN_SHOTS = [
    ("fin_mysterious.png", (-2990.0, -1935.0, EYE_Z), (-2990.0, -2135.0, 145.0),
     "Mysterious Figure at his place (-2990, -2135, -17), eye 160, 200 cm in front of him, looking at 145 cm; model only"),
    ("fin_shopkeeper.png", (-1530.0, 1250.0, EYE_Z), (-1750.0, 1250.0, 150.0),
     "shopkeeper, eye 160, looking at his face at 150 cm"),
    ("fin_healer.png", (-250.0, -1830.0, EYE_Z), (-250.0, -2050.0, 150.0),
     "healer, eye 160, looking at his face at 150 cm"),
]

DUNGEON_A = [
    ("fin_boss.png", (6400.0, 5050.0, EYE_Z), (6400.0, 4800.0, 130.0),
     "bandit_boss (boss_room_bandit_boss, yaw 0) from 250 cm on his facing side; eye 160"),
    ("fin_carving.png", (3850.0, 1512.0, EYE_Z), (3850.0, 1262.0, 120.0),
     "carving (foreman_office_carving_3, yaw 0, back to the south wall at (3850,1262)) from 250 cm in front, facing the room; eye 160"),
    ("fin_monster1.png", (7127.0, 4073.0, EYE_Z), (6950.0, 4250.0, 50.0),
     "mon_1 (fig_enc_new_04_1, yaw 225), single, room (9,5); eye 160"),
    ("fin_monster2.png", (7927.0, 6473.0, EYE_Z), (7750.0, 6650.0, 120.0),
     "mon_2 (fig_enc_new_05_1, yaw 225), single, room (10,8); eye 160"),
    ("fin_monster3.png", (3273.0, -73.0, EYE_Z), (3450.0, -250.0, 120.0),
     "mon_3 (fig_enc_new_03_1, yaw 45), single, room (4,0); eye 160"),
    ("fin_bandit.png", (6473.0, 4073.0, EYE_Z), (6650.0, 4250.0, 120.0),
     "bandit_toll_1 (fig_enc_bandit_toll_1, yaw 135) from 250 cm in front; eye 160"),
]

DUNGEON_B = [
    ("fin_door_near.png", (5000.0, -55.0, EYE_Z), (5200.0, -55.0, 130.0),
     "closed door door_e01 (5200, -55, yaw 90) from 2 m on the room side; eye 160"),
    ("fin_levers.png", (4750.0, 2950.0, EYE_Z), (4700.0, 3200.0, 120.0),
     "smelter_hall control levers (4800, 3200), (4600, 3200), (4550, 2950); eye 160"),
    ("fin_stairs.png", (6400.0, 5300.0, EYE_Z), (6400.0, 5600.0, 100.0),
     "descent_stairs (6400, 5600, yaw 0), from 300 cm in front (the spot at 5420 overlapped the stairs' collision and the pawn was pushed out); eye 160"),
    ("fin_old_map_room.png", (4560.0, 1360.0, EYE_Z), (4800.0, 1600.0, 100.0),
     "mess room, cell (6,2), old map (fig_enc_mess_1_1 and _2), from the room's south-west corner; eye 160"),
    ("fin_camp.png", (4550.0, 3800.0, EYE_Z), (4800.0, 4000.0, 120.0),
     "camp in new_room (6,5): bandits fig_camp_bandit_1..3 round the table (4800, 4000); camera 280 cm from the door (4745, 3600); eye 160"),
]

# T006 last fixes (brief T006-sw-last-fixes): the carving moved to x 3760 (camera moved with it) and the descent
# stairs were turned to yaw 180 so the steps face the door. The stairs camera stands inside door e15 (6345, 5200).
LAST = [
    ("fin_carving.png", (3760.0, 1512.0, EYE_Z), (3760.0, 1262.0, 120.0),
     "carving (foreman_office_carving_3, yaw 0, now at (3760,1262), 200 cm wide) from 250 cm in front, facing the room; eye 160"),
    ("fin_stairs.png", (6345.0, 5265.0, EYE_Z), (6400.0, 5600.0, 100.0),
     "descent_stairs (6400, 5600, yaw 180) from just inside door e15 (6345, 5200), looking down the steps; eye 160"),
]

SHOTS = {"town": TOWN_SHOTS, "dungeon_a": DUNGEON_A, "dungeon_b": DUNGEON_B, "last": LAST}[GROUP]

lines = []
rows = []
fails = 0
state = {"done": False, "dir": "", "gen": None, "handle": None, "t0": 0.0, "busy": False,
         "measure": False, "deltas": [], "fps": ""}
ONCE = set()


def log(msg):
    lines.append("[%6.1f s] %s" % (time.time() - state["t0"], str(msg)))
    unreal.log("[T006PIC] " + str(msg))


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
            f.write("\n".join(lines + ["", "GROUP " + GROUP + " (level " + LEVEL + ")", "PICTURES"] + rows
                              + ["", "FRAME RATE", state["fps"]]) + "\n")
    except Exception as ex:
        unreal.log("[T006PIC] could not write %s: %s" % (OUT, ex))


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
    log("INFO frame rate (%s): %s" % (GROUP, state["fps"]))


def run():
    yield from wait_s(START_DELAY_S)
    try:
        ok = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(LEVEL)
        log("INFO load_level(%s) returned %s" % (LEVEL, ok))
    except Exception:
        check("load level", False, traceback.format_exc().strip().splitlines()[-1])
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
        record(SHOTS[0][0], "", 0, "FAIL", "no pawn in the play world after %.0f s; pictures NOT RUN" % PLAY_READY_TIMEOUT_S)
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
        check("T006 PICTURES run raised", False, traceback.format_exc().strip().splitlines()[-1])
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
    log("INFO group %s: %d picture(s) on %s" % (GROUP, len(SHOTS), LEVEL))
    state["gen"] = run()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)
    log("INFO pictures registered; the wrapper's hold closes the editor after 45 s")
except Exception:
    check("T006 PICTURES setup raised", False, traceback.format_exc().strip().splitlines()[-1])
    write_files()
