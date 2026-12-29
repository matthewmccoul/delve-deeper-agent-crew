# T004 torch r16, wash source discovery. PLAY ONLY. Changes no asset, no code and no saved level.
# Lists every actor class in the play world, every light (torch PointLights counted apart; any other light is
# listed by name), post-process volumes and the camera's post-process settings, and the stone-like materials in use.
# Then takes three pictures at the close camera point used by r16: as the game is, with every non-torch light held
# off, and with every light held off. Non-torch lights and torch PointLights are held in play only and restored.
# Prefix [DDTORCH16W]; result torch_r16_wash_result.txt next to this script.
import math
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "torch_r16_wash_result.txt")
SHOT_SUB = os.path.join("Screenshots", "T004", "pictures")
PFX = "torch_r16_wash_"
SHOT_W = 1920
SHOT_H = 1080
CLOSE_CAM = (1380.4, 518.3)
CLOSE_YAW = -61.78
XY_TOL_CM = 2.0
AIM_TRIES = 4
SETTLE_FRAMES = 3
AIM_WAIT_S = 0.4
STABLE_FRAMES = 2
FILE_TIMEOUT_S = 12.0
START_DELAY_S = 1.0
PLAY_READY_TIMEOUT_S = 15.0
PLAY_SETTLE_S = 3.0
SHOT_SETTLE_S = 3.0
PLAY_END_TIMEOUT_S = 8.0
PNG_SIG = b"\x89PNG\r\n\x1a\n"
PIC_BASE = PFX + "close_as_game.png"
PIC_OTHER_OFF = PFX + "close_nontorch_lights_off.png"
PIC_ALL_OFF = PFX + "close_all_lights_off.png"
STONE_WORDS = ("stone", "wall", "brick", "rock", "tile", "floor", "mortar", "cobble")

lines = []
state = {"done": False, "dir": "", "gen": None, "handle": None, "t0": 0.0, "busy": False, "hold": None}
errors = [0]


def log(msg):
    lines.append("[%6.1f s] %s" % (time.time() - state["t0"], str(msg)))
    unreal.log("[DDTORCH16W] " + str(msg))


def error(msg):
    errors[0] += 1
    log("ERROR " + str(msg))


def write_files():
    try:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as ex:
        unreal.log("[DDTORCH16W] could not write %s: %s" % (OUT, ex))


def last_line(text):
    text = str(text).strip()
    return text.splitlines()[-1] if text else ""


def cls(obj):
    try:
        return str(obj.get_class().get_name())
    except Exception:
        return "?"


def nm(obj):
    try:
        return str(obj.get_name())
    except Exception:
        return "?"


def read(obj, prop):
    try:
        v = obj.get_editor_property(prop)
        return str(v)
    except Exception as ex:
        return "n/a(" + last_line(ex) + ")"


def loc_text(p):
    return "(%.1f, %.1f, %.1f)" % (p.x, p.y, p.z)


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


def play_controller():
    world = play_world()
    if world is None:
        return None, None, None
    pc = None
    try:
        pc = unreal.GameplayStatics.get_player_controller(world, 0)
    except Exception as ex:
        log("INFO get_player_controller failed (%s)" % ex)
    pawn = None
    if pc is not None:
        try:
            pawn = pc.get_editor_property("pawn")
        except Exception:
            pawn = None
    if pawn is None:
        for a in list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)):
            if "DDDemoCharacter" in cls(a):
                pawn = a
                break
    return world, pc, pawn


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
        if in_play() is False:
            break


def camera_of(pawn):
    cam = pawn.get_component_by_class(unreal.CameraComponent)
    return cam


def cam_text(pawn):
    try:
        cam = camera_of(pawn)
        return "camera %s, rotation %s, FOV %s" % (loc_text(cam.get_world_location()),
                                                   str(cam.get_world_rotation()), read(cam, "field_of_view"))
    except Exception as ex:
        return "camera unreadable (%s)" % last_line(ex)


def aim(pawn_getter, cam_xy, yaw):
    # The pawn moves by the camera's X/Y miss; its height is left alone (as r16).
    for attempt in range(AIM_TRIES):
        world, pc, pawn = pawn_getter()
        if pawn is None:
            raise RuntimeError("no pawn in the play world")
        if pc is not None:
            pc.set_control_rotation(rot(0.0, yaw))
        cam = camera_of(pawn).get_world_location()
        dx = cam_xy[0] - cam.x
        dy = cam_xy[1] - cam.y
        miss = math.hypot(dx, dy)
        log("INFO aim %d: camera %s; wanted X/Y (%.1f, %.1f); X/Y miss %.1f cm" % (attempt + 1, loc_text(cam), cam_xy[0], cam_xy[1], miss))
        if miss <= XY_TOL_CM:
            break
        p = pawn.get_actor_location()
        v = unreal.Vector(p.x + dx, p.y + dy, p.z)
        try:
            pawn.set_actor_location(v, False, False)
        except TypeError:
            pawn.set_actor_location(v)
        for _ in range(SETTLE_FRAMES):
            yield
        yield from wait_s(AIM_WAIT_S)
    world, pc, pawn = pawn_getter()
    cam = camera_of(pawn).get_world_location()
    log("INFO aim final: camera %s; X/Y miss %.1f cm; yaw wanted %.2f" % (loc_text(cam), math.hypot(cam_xy[0] - cam.x, cam_xy[1] - cam.y), yaw))


def set_light(comp, on, saved_key, saved):
    # Intensity is held at zero (and hidden) for measurement; restored from the value read before.
    try:
        if on:
            comp.set_intensity(saved.get(saved_key, 1.0))
            comp.set_visibility(True)
        else:
            comp.set_intensity(0.0)
            comp.set_visibility(False)
    except Exception as ex:
        error("light %s could not be set %s: %s" % (saved_key, "on" if on else "off", last_line(ex)))


def take_picture(name, label, pawn_getter):
    yield from wait_s(SHOT_SETTLE_S)
    world, pc, pawn = pawn_getter()
    log("INFO before %s (%s): %s" % (name, label, cam_text(pawn)))
    path = os.path.join(state["dir"], name)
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
                mt = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(path)))
                if sig == PNG_SIG:
                    log("WRITTEN %s | bytes=%s | file time %s | %s" % (path, size, mt, label))
                else:
                    error("picture is not a PNG (first bytes %r): %s" % (sig, path))
                write_files()
                return
        if time.time() - t0 > FILE_TIMEOUT_S:
            error("picture not on disk after %.0f s (last size %s): %s" % (FILE_TIMEOUT_S, last, path))
            return


# ---------- discovery (play world; read only) ----------

def enumerate_world(world, pawn):
    actors = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor))
    counts = {}
    for a in actors:
        counts[cls(a)] = counts.get(cls(a), 0) + 1
    log("actors in the play world: %d" % len(actors))
    for k in sorted(counts, key=lambda x: -counts[x])[:60]:
        log("  class %s: %d" % (k, counts[k]))

    torch_lights = []
    other_lights = []
    for a in actors:
        try:
            comps = list(a.get_components_by_class(unreal.LightComponent))
        except Exception as ex:
            error("components_by_class failed for %s: %s" % (nm(a), last_line(ex)))
            comps = []
        for c in comps:
            entry = (nm(a) + " / " + nm(c), c)
            if cls(a) == "PointLight":
                torch_lights.append(entry)
            else:
                other_lights.append((nm(a) + " (" + cls(a) + ") / " + cls(c), c))
    for a in actors:
        if cls(a) == "SkyLight":
            try:
                sc = a.get_component_by_class(unreal.SkyLightComponent)
                other_lights.append((nm(a) + " (SkyLight) / SkyLightComponent", sc))
            except Exception as ex:
                error("sky light component not found on %s: %s" % (nm(a), last_line(ex)))

    log("torch PointLight actors (class PointLight): %d" % len(torch_lights))
    if torch_lights:
        vals = []
        for _, c in torch_lights:
            vals.append(read(c, "intensity"))
        log("  first 3 intensities: %s" % "; ".join(vals[:3]))
    log("non-torch light components: %d" % len(other_lights))
    for label, c in other_lights:
        log("  %s | %s | intensity %s | visible %s | colour %s" % (
            label, cls(c), read(c, "intensity"), safe_vis(c), read(c, "light_color")))

    log("post-process volumes and camera post-process:")
    try:
        vols = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PostProcessVolume))
    except Exception as ex:
        vols = []
        error("post-process volume search failed: %s" % last_line(ex))
    log("  post-process volumes in the play world: %d" % len(vols))
    for v in vols:
        log("  %s | enabled %s | unbound %s | priority %s" % (nm(v), read(v, "enabled"), read(v, "unbound"), read(v, "priority")))
        describe_pp(v.get_editor_property("settings") if has(v, "settings") else None, "    volume settings")
    try:
        cam = camera_of(pawn)
        log("  camera post_process_blend_weight %s" % read(cam, "post_process_blend_weight"))
        describe_pp(cam.get_editor_property("post_process_settings"), "    camera settings")
    except Exception as ex:
        error("camera post-process not read: %s" % last_line(ex))

    log("stone-like materials on static meshes (names only, first 25 distinct):")
    seen = {}
    try:
        smcs = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor))
    except Exception as ex:
        smcs = []
        error("static mesh actor search failed: %s" % last_line(ex))
    for a in smcs:
        try:
            comp = a.get_component_by_class(unreal.StaticMeshComponent)
            for m in comp.get_materials():
                mn = nm(m)
                if any(w in mn.lower() for w in STONE_WORDS) and mn not in seen:
                    seen[mn] = (cls(m), nm(a))
        except Exception:
            continue
    for mn in sorted(seen)[:25]:
        log("  %s | %s | first seen on %s" % (mn, seen[mn][0], seen[mn][1]))
    log("stone-like material names: %d" % len(seen))
    return torch_lights, other_lights


def has(obj, prop):
    try:
        obj.get_editor_property(prop)
        return True
    except Exception:
        return False


def safe_vis(c):
    try:
        return str(c.is_visible())
    except Exception as ex:
        return "n/a(" + last_line(ex) + ")"


PP_FIELDS = ("auto_exposure_method", "auto_exposure_bias", "auto_exposure_min_brightness",
             "auto_exposure_max_brightness", "bloom_intensity", "ambient_occlusion_intensity",
             "indirect_lighting_intensity", "color_saturation", "color_gamma", "color_contrast",
             "color_gain", "color_offset", "override_auto_exposure_method", "override_indirect_lighting_intensity",
             "override_bloom_intensity", "override_color_saturation", "override_color_gamma", "override_color_gain")


def describe_pp(settings, label):
    if settings is None:
        log(label + ": none read")
        return
    parts = []
    for f in PP_FIELDS:
        try:
            parts.append("%s=%s" % (f, str(settings.get_editor_property(f))))
        except Exception:
            pass
    log(label + ": " + "; ".join(parts) if parts else label + ": no fields readable")


# ---------- the run ----------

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
            log("INFO play pawn found after %.1f s: %s" % (time.time() - t0, cls(pawn)))
            break
    if pawn is None:
        error("no pawn in the play world; NOT RUN")
        end_play()
        yield from wait_edit()
        write_files()
        return
    yield from wait_s(PLAY_SETTLE_S)
    world, pc, pawn = play_controller()
    if world is None or pawn is None:
        error("pawn or world lost after settle; NOT RUN")
        end_play()
        yield from wait_edit()
        write_files()
        return
    try:
        log("INFO play camera before any move: %s" % cam_text(pawn))
        torch_lights, other_lights = enumerate_world(world, pawn)
        write_files()

        # Aim at the r16 close point (X/Y only; the pawn's height is left alone).
        yield from aim(play_controller, CLOSE_CAM, CLOSE_YAW)
        yield from take_picture(PIC_BASE, "close, as the game is (no change)", play_controller)

        saved = {}
        for label, c in other_lights:
            try:
                saved[label] = c.get_editor_property("intensity")
            except Exception:
                saved[label] = 1.0
        held_other = [(label, c) for label, c in other_lights]
        state["hold"] = lambda: [set_light(c, False, l, saved) for l, c in held_other]
        yield from wait_s(0.3)
        log("INFO non-torch lights held off (play only): %d" % len(held_other))
        yield from take_picture(PIC_OTHER_OFF, "close, non-torch lights held off, torch PointLights as the game is", play_controller)

        torch_saved = {}
        for label, c in torch_lights:
            try:
                torch_saved[label] = c.get_editor_property("intensity")
            except Exception:
                torch_saved[label] = 0.35
        held_torch = [(label, c) for label, c in torch_lights]
        state["hold"] = lambda: ([set_light(c, False, l, saved) for l, c in held_other]
                                 + [set_light(c, False, l, torch_saved) for l, c in held_torch])
        yield from wait_s(0.3)
        log("INFO all lights held off (play only): non-torch %d, torch PointLights %d" % (len(held_other), len(held_torch)))
        yield from take_picture(PIC_ALL_OFF, "close, every light held off (play only)", play_controller)

        state["hold"] = None
        held = [(l, c) for l, c in held_other] + [(l, c) for l, c in held_torch]
        for label, c in held_other:
            set_light(c, True, label, saved)
        for label, c in held_torch:
            set_light(c, True, label, torch_saved)
        yield from wait_s(0.3)
        log("INFO lights restored ON (play only); count %d" % len(held))
    except Exception:
        error("wash discovery: %s" % last_line(traceback.format_exc()))
        log(traceback.format_exc())

    state["hold"] = None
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
        h = state.get("hold")
        if h is not None:
            h()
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
    log("INFO torch r16 wash discovery registered; the wrapper's hold closes the editor after 45 s")
except Exception:
    error("setup raised: " + last_line(traceback.format_exc()))
    write_files()
