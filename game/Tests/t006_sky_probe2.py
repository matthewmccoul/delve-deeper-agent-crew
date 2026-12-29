# T006 sky probe 2 (task T006-sw-town-sky; author: development-software-engineer).
# Finds which actor makes the mine sky navy. IN MEMORY ONLY: it hides actors in the PLAY session (set_actor_hidden_in_game)
# and never saves the level. Stages: A nothing hidden; B SM_SkySphere hidden; C SM_SkySphere and ExponentialHeightFog hidden.
# Each stage takes two pictures from the town: the mine view and the square view, to compare directions.
# Pictures: Saved/Screenshots/T006/sky_<stage>_<view>.png. Result file: t006_sky_probe2_result.txt. Last line: PROBE2 DONE.
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_sky_probe2_result.txt")
LEVEL = "/Game/Maps/TownLevel"
SHOT_SUB = os.path.join("Screenshots", "T006")
EYE_OFFSET_WALK = 20.0
PNG_SIG = b"\x89PNG\r\n\x1a\n"
LINES = []
STATE = {"gen": None, "handle": None, "dir": "", "busy": False, "done": False}


def out(text):
    LINES.append(str(text))
    unreal.log("[T006SKY2] " + str(text))


def write_result():
    try:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write("\n".join(LINES) + "\n")
    except Exception as ex:
        unreal.log("[T006SKY2] could not write %s: %s" % (OUT, ex))


def wait_s(seconds):
    t0 = time.time()
    while time.time() - t0 < seconds:
        yield


def play_world():
    try:
        return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    except Exception:
        return unreal.EditorLevelLibrary.get_game_world()


def in_play():
    try:
        return bool(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
    except Exception:
        return None


def find_pawn(world):
    pc = None
    try:
        pc = unreal.GameplayStatics.get_player_controller(world, 0)
    except Exception:
        pc = None
    if pc is not None:
        for n in ("pawn", "Pawn"):
            try:
                p = pc.get_editor_property(n)
                if p is not None:
                    return pc, p
            except Exception:
                pass
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        if "DDDemoCharacter" in a.get_class().get_name():
            return pc, a
    return pc, None


def aim(src, tgt):
    import math
    dx, dy, dz = tgt[0] - src[0], tgt[1] - src[1], tgt[2] - src[2]
    return math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx))


def set_view(world, pc, pawn, eye, target):
    pitch, yaw = aim(eye, target)
    v = unreal.Vector(eye[0], eye[1], eye[2] - EYE_OFFSET_WALK)
    try:
        pawn.set_actor_location(v, False, False)
    except TypeError:
        pawn.set_actor_location(v)
    if pc is not None:
        r = unreal.Rotator()
        r.pitch = pitch
        r.yaw = yaw
        r.roll = 0.0
        pc.set_control_rotation(r)
    p = pawn.get_actor_location()
    return "pawn (%.1f, %.1f, %.1f) pitch %.1f yaw %.1f" % (p.x, p.y, p.z, pitch, yaw)


def hide_set(world, labels):
    # Hides the play-world copies of the named actors; un-hides everything else first.
    shown = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        label = a.get_actor_label()
        want = label in labels
        try:
            a.set_actor_hidden_in_game(want)
        except Exception as ex:
            out("  hide %s failed: %s" % (label, ex))
        if want:
            shown.append(label)
    return shown


def shot(name):
    path = os.path.join(STATE["dir"], name)
    try:
        if os.path.isfile(path):
            os.remove(path)
    except Exception:
        pass
    unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, path)
    t0 = time.time()
    last, stable = -1, 0
    while time.time() - t0 < 12.0:
        yield
        if os.path.isfile(path):
            size = os.path.getsize(path)
            stable = stable + 1 if (size > 0 and size == last) else 0
            last = size
            if size > 0 and stable >= 2:
                with open(path, "rb") as f:
                    sig = f.read(8)
                out("PICTURE %s | bytes=%d | PNG %s" % (path, size, sig == PNG_SIG))
                return
    out("PICTURE %s | NOT ON DISK after 12 s" % path)


VIEWS = [
    ("mine", (0.0, 7000.0, 160.0), (0.0, 11000.0, 250.0)),
    ("square", (600.0, -1100.0, 160.0), (-200.0, 300.0, 100.0)),
]
STAGES = [
    ("A", []),
    ("B", ["SM_SkySphere"]),
    ("C", ["SM_SkySphere", "ExponentialHeightFog"]),
]


def run():
    yield from wait_s(1.0)
    try:
        ok = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(LEVEL)
        out("load_level returned %s" % ok)
    except Exception:
        out("load_level FAILED: " + traceback.format_exc().strip().splitlines()[-1])
    yield from wait_s(3.0)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
    out("play requested")
    pawn = None
    pc = None
    t0 = time.time()
    while time.time() - t0 < 20.0:
        yield
        world = play_world()
        if world is not None:
            pc, pawn = find_pawn(world)
            if pawn is not None:
                break
    if pawn is None:
        out("no pawn in the play world; NOT RUN")
    else:
        yield from wait_s(1.0)
        for stage, hide in STAGES:
            world = play_world()
            shown = hide_set(world, hide)
            out("STAGE %s: hidden in play = %s" % (stage, shown if shown else "nothing"))
            for view, eye, target in VIEWS:
                pc, pawn = find_pawn(world)
                out("  %s view: %s" % (view, set_view(world, pc, pawn, eye, target)))
                for _ in range(3):
                    yield
                yield from wait_s(0.6)
                yield from shot("sky_%s_%s.png" % (stage, view))
            hide_set(world, [])
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
        out("play ended")
    except Exception as ex:
        out("end play failed: %s" % ex)
    yield from wait_s(4.0)
    out("back in edit mode: in_play=%s" % in_play())
    out("PROBE2 DONE")
    write_result()


def tick(delta_seconds):
    if STATE["done"] or STATE["busy"]:
        return
    STATE["busy"] = True
    try:
        next(STATE["gen"])
    except StopIteration:
        finish()
    except Exception:
        out("RAISED: " + traceback.format_exc())
        finish()
    finally:
        STATE["busy"] = False


def finish():
    if STATE["done"]:
        return
    STATE["done"] = True
    try:
        if STATE["handle"] is not None:
            unreal.unregister_slate_post_tick_callback(STATE["handle"])
    except Exception:
        pass
    if not any("PROBE2 DONE" in x for x in LINES):
        out("PROBE2 DONE (ended early)")
    write_result()


try:
    base = unreal.Paths.project_saved_dir()
    try:
        base = unreal.Paths.convert_relative_path_to_full(base)
    except Exception:
        pass
    STATE["dir"] = os.path.normpath(os.path.join(base, SHOT_SUB))
    os.makedirs(STATE["dir"], exist_ok=True)
    out("picture folder: " + STATE["dir"])
    STATE["gen"] = run()
    STATE["handle"] = unreal.register_slate_post_tick_callback(tick)
except Exception:
    out("SETUP RAISED: " + traceback.format_exc())
    write_result()
