# T005 torch light sweep (task T005-sw-torch-light-1; author: development-software-engineer).
# Copied from Tests/torch_simple_r2b_test.py (T004). Runtime test in the real editor, Play-in-Editor only, one run.
# It changes no asset, no level actor and no code. While it runs it changes the torch point lights, the flame quads and
# the play camera's post process, one kind at a time, takes one picture per setting, and puts every value back before the
# next. The game's flicker writes each light's intensity and visibility every frame, so while a step holds an intensity or
# visibility value the test writes that value again on every tick.
#
#   1. begins play at the round r2 play spot (X/Y, yaw, level pitch as in torch_simple_r2b_test.py), pawn moved in X/Y only;
#   2. finds the torch holders (Torch_wall_plate) and the point lights within 150 cm of a holder, and the flame quads;
#   3. one picture per step, in the order of STEPS (the Inverse Squared Falloff steps come early, so they survive a cut-off);
#      each picture is named t005_light_<what>.png in Saved/Screenshots/T005/pictures;
#   4. play ends; t005_light_result.txt is written after every picture.
#
# The editor's hold closes the editor 45 seconds after this script starts (orchestration/unreal_hold.py). The log has the
# time of each picture, so a sweep cut short shows where it stopped.
# WALLS: the wall height is a test setting. The pictures show the geometry as it stands and give no verdict.
# "NOT RUN" = an operation was not available. "ERROR" = an operation failed. Logging only; no verdict in this file.
import math
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t005_light_result.txt")
SHOT_SUB = os.path.join("Screenshots", "T005", "pictures")
SHOT_W = 1920
SHOT_H = 1080
# Play spot: the same as round r2 and r2b (torch_simple_r2b_result.txt).
PLAY_X = 1385.2
PLAY_Y = 680.6
PLAY_YAW = -57.52
PLAY_PITCH = 0.0
XY_TOL_CM = 2.0
AIM_TRIES = 3
SETTLE_FRAMES = 2
AIM_WAIT_S = 0.2
STEP_SETTLE_S = 0.15
STABLE_FRAMES = 2
FILE_TIMEOUT_S = 8.0
START_DELAY_S = 0.5
PLAY_READY_TIMEOUT_S = 12.0
PLAY_SETTLE_S = 1.5
PRE_SHOT_S = 0.2
PLAY_AFTER_SHOT_S = 0.1
PLAY_END_TIMEOUT_S = 6.0
PNG_SIG = b"\x89PNG\r\n\x1a\n"
TORCH_MARK = "Torch_wall_plate"
FLAME_NAME = "TorchFlame"
NEAR_TORCH_CM = 150.0
MOVE_CM = 20.0
LIGHT_KEYS = ("intensity", "source_radius", "soft_source_radius", "attenuation_radius",
              "use_inverse_squared_falloff", "light_falloff_exponent")

# One entry per picture. Keys: name, label, and any of: invsq (bool), exp (float), intensity (float, held on every tick),
# visible (bool, held on every tick), source_radius (cm), move_out (cm into the room), move_up (cm), flame (bool),
# bloom (float), exposure (float, bias).
# Intensity units: with Inverse Squared Falloff on, the values are candelas (the game's 0.35 cd). With it off, the value is
# not in candelas, so 1.0 is a starting guess; the brightness is compared with the baseline afterwards, not in this run.
STEPS = [
    {"name": "t005_light_baseline.png", "label": "scene as the game sets it now"},
    {"name": "t005_light_invsq_off_exp2.png", "label": "Inverse Squared Falloff OFF, exponent 2.0, intensity 1.0 (not candela)",
     "invsq": False, "exp": 2.0, "intensity": 1.0},
    {"name": "t005_light_invsq_off_exp4.png", "label": "Inverse Squared Falloff OFF, exponent 4.0, intensity 1.0 (not candela)",
     "invsq": False, "exp": 4.0, "intensity": 1.0},
    {"name": "t005_light_invsq_off_exp8.png", "label": "Inverse Squared Falloff OFF, exponent 8.0, intensity 1.0 (not candela)",
     "invsq": False, "exp": 8.0, "intensity": 1.0},
    {"name": "t005_check_restore_a.png", "label": "CHECK: no change, after the Inverse Squared steps (should match baseline)"},
    {"name": "t005_light_off_intensity0.png", "label": "torch light intensity 0 held (visibility untouched)", "intensity": 0.0},
    {"name": "t005_check_restore_b.png", "label": "CHECK: no change, after intensity 0 (should match baseline)"},
    {"name": "t005_light_flame_quad_off.png", "label": "flame quads hidden (held every tick), light as the game sets it", "flame": False},
    {"name": "t005_check_restore_c.png", "label": "CHECK: no change, after the flame quads were hidden (should match baseline)"},
    {"name": "t005_light_visible_off.png", "label": "torch lights hidden (visibility held every tick)", "visible": False},
    {"name": "t005_check_restore_d.png", "label": "CHECK: no change, after the lights were hidden (should match baseline)"},
    {"name": "t005_light_intensity_0p7.png", "label": "intensity 0.70 cd held (was 0.35)", "intensity": 0.70},
    {"name": "t005_check_restore_e.png", "label": "CHECK: no change, after intensity 0.70 (should match baseline)"},
]

lines = []
state = {"done": False, "dir": "", "gen": None, "handle": None, "t0": 0.0, "busy": False, "eye": None,
         "rows": [], "flames": [], "hold": None, "cam_pp_weight": None}
errors = [0]
ACCESS = {}


def log(msg):
    lines.append("[%6.1f s] %s" % (time.time() - state["t0"], str(msg)))
    unreal.log("[T005LIGHT] " + str(msg))


def error(msg):
    errors[0] += 1
    log("ERROR " + str(msg))


def write_files():
    try:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as ex:
        unreal.log("[T005LIGHT] could not write %s: %s" % (OUT, ex))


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


def wrap(a):
    return (a + 180.0) % 360.0 - 180.0


def loc_text(p):
    return "(%.1f, %.1f, %.1f)" % (p[0], p[1], p[2])


def name_of(obj):
    if obj is None:
        return "none"
    try:
        return str(obj.get_name())
    except Exception:
        return "unreadable"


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


# ---------- camera (the pawn moves in X and Y only) ----------

def view_of(pawn):
    cam = pawn.get_component_by_class(unreal.CameraComponent)
    if cam is None:
        raise RuntimeError("no CameraComponent on the pawn")
    loc = cam.get_world_location()
    r = cam.get_world_rotation()
    fov = float(cam.get_editor_property("field_of_view"))
    return (loc.x, loc.y, loc.z), (r.pitch, r.yaw, r.roll), fov


def cam_text():
    try:
        world, pc, pawn = play_controller()
        cam, rot_v, fov = view_of(pawn)
        return "camera %s, pitch %.2f yaw %.2f, FOV %.1f" % (loc_text(cam), rot_v[0], rot_v[1], fov)
    except Exception as ex:
        return "camera NOT READ (%s)" % last_line(ex)


def aim(cam_target, yaw, pitch):
    for attempt in range(AIM_TRIES):
        world, pc, pawn = play_controller()
        if pawn is None:
            raise RuntimeError("no pawn in the play world")
        if pc is not None:
            pc.set_control_rotation(rot(pitch, yaw))
        cam, rot_v, fov = view_of(pawn)
        dx = cam_target[0] - cam[0]
        dy = cam_target[1] - cam[1]
        miss = math.hypot(dx, dy)
        log("INFO aim %d: camera %s; wanted X/Y (%.1f, %.1f); X/Y miss %.1f cm"
            % (attempt + 1, loc_text(cam), cam_target[0], cam_target[1], miss))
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
    world, pc, pawn = play_controller()
    cam, rot_v, fov = view_of(pawn)
    miss = math.hypot(cam_target[0] - cam[0], cam_target[1] - cam[1])
    log("INFO aim final: camera %s; pitch %.2f yaw %.2f (wanted pitch %.2f yaw %.2f); FOV %.2f; X/Y miss %.1f cm"
        % (loc_text(cam), rot_v[0], rot_v[1], pitch, yaw, fov, miss))


# ---------- finding the torches, lights and flame quads (read only) ----------

def holder_centre(holder):
    o, e = holder.get_actor_bounds(False)
    return (o.x, o.y, o.z), (e.x, e.y, e.z)


def find_torches(world):
    found = []
    for a in list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)):
        try:
            comps = list(a.get_components_by_class(unreal.SceneComponent))
        except Exception as ex:
            log("INFO get_components_by_class not used on %s (%s)" % (name_of(a), last_line(ex)))
            continue
        if any(str(c.get_name()) == TORCH_MARK for c in comps):
            found.append(a)
    return found


def box_distance(p, c, e):
    d = 0.0
    for i in range(3):
        over = max(0.0, abs(p[i] - c[i]) - e[i])
        d += over * over
    return math.sqrt(d)


def read_prop(obj, key):
    try:
        return obj.get_editor_property(key)
    except Exception as ex:
        ACCESS.setdefault("property read failed: " + key, last_line(ex))
        return None


def gather(world, holders):
    boxes = []
    for h in holders:
        c, e = holder_centre(h)
        boxes.append((h, c, e))
    rows = []
    try:
        actors = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PointLight))
    except Exception as ex:
        error("point light actors not listed: %s" % last_line(ex))
        actors = []
    for a in actors:
        try:
            L = a.get_component_by_class(unreal.PointLightComponent)
        except Exception:
            L = None
        if L is None:
            continue
        loc = L.get_world_location()
        p = (loc.x, loc.y, loc.z)
        best = None
        for h, c, e in boxes:
            d = box_distance(p, c, e)
            if best is None or d < best[0]:
                best = (d, h)
        if best is None or best[0] > NEAR_TORCH_CM:
            continue
        hl = best[1].get_actor_location()
        orig = {}
        for key in LIGHT_KEYS:
            orig[key] = read_prop(L, key)
        try:
            orig["intensity"] = float(L.get_intensity())
            ACCESS.setdefault("intensity read", "get_intensity()")
        except Exception as ex:
            ACCESS.setdefault("intensity read failed", last_line(ex))
        try:
            orig["visible"] = bool(L.is_visible())
        except Exception:
            orig["visible"] = True
        rows.append({"L": L, "name": name_of(a), "holder": name_of(best[1]), "hloc": (hl.x, hl.y, hl.z),
                     "loc": p, "orig": orig})
    flames = []
    for h in holders:
        try:
            for c in h.get_components_by_class(unreal.SceneComponent):
                if str(c.get_name()) == FLAME_NAME:
                    flames.append((name_of(h), c))
        except Exception as ex:
            log("INFO flame quads not listed on %s (%s)" % (name_of(h), last_line(ex)))
    return rows, flames


def light_text(L):
    vals = []
    for key in LIGHT_KEYS:
        v = read_prop(L, key)
        if isinstance(v, float):
            vals.append("%s %.3f" % (key, v))
        elif v is not None:
            vals.append("%s %s" % (key, v))
    try:
        vis = bool(L.is_visible())
    except Exception:
        vis = None
    return "visible %s, %s" % (vis, ", ".join(vals))


# ---------- writing light values (the flicker rewrites intensity and visibility every frame) ----------

def set_prop(obj, key, value):
    try:
        obj.set_editor_property(key, value)
        return True
    except Exception as ex:
        ACCESS.setdefault("set failed: " + key, last_line(ex))
        return False


def set_intensity(L, v):
    try:
        L.set_intensity(float(v))
    except Exception:
        set_prop(L, "intensity", float(v))


def set_vis(comp, v):
    try:
        comp.set_visibility(bool(v))
    except Exception as ex:
        ACCESS.setdefault("set_visibility failed", last_line(ex))


def set_loc(L, p):
    v = unreal.Vector(p[0], p[1], p[2])
    try:
        L.set_world_location(v, False, False)
    except TypeError:
        L.set_world_location(v)


def apply_hold():
    # Called once per editor tick while a step holds a value; the flicker's write in the same tick is overwritten here.
    h = state.get("hold")
    if not h:
        return
    for row in state["rows"]:
        L = row["L"]
        if h.get("intensity") is not None:
            set_intensity(L, h["intensity"])
        if h.get("visible") is not None:
            set_vis(L, h["visible"])
    if h.get("flame") is False:
        for _, c in state["flames"]:
            set_vis(c, False)


def cam_component():
    world, pc, pawn = play_controller()
    if pawn is None:
        return None
    return pawn.get_component_by_class(unreal.CameraComponent)


def pp_apply(step):
    if "bloom" not in step and "exposure" not in step:
        return
    cam = cam_component()
    if cam is None:
        error("post process: no camera component; NOT RUN")
        return
    try:
        if state["cam_pp_weight"] is None:
            state["cam_pp_weight"] = float(cam.get_editor_property("post_process_blend_weight"))
        pp = cam.get_editor_property("post_process_settings")
        if "bloom" in step:
            pp.set_editor_property("override_bloom_intensity", True)
            pp.set_editor_property("bloom_intensity", float(step["bloom"]))
        if "exposure" in step:
            pp.set_editor_property("override_auto_exposure_bias", True)
            pp.set_editor_property("auto_exposure_bias", float(step["exposure"]))
        cam.set_editor_property("post_process_settings", pp)
        cam.set_editor_property("post_process_blend_weight", 1.0)
        log("INFO post process set: %s" % ", ".join("%s=%s" % (k, step[k]) for k in ("bloom", "exposure") if k in step))
    except Exception as ex:
        log("NOT RUN: post process change failed (%s)" % last_line(ex))


def pp_restore():
    if state["cam_pp_weight"] is None:
        return
    cam = cam_component()
    if cam is None:
        return
    try:
        pp = cam.get_editor_property("post_process_settings")
        pp.set_editor_property("override_bloom_intensity", False)
        pp.set_editor_property("override_auto_exposure_bias", False)
        cam.set_editor_property("post_process_settings", pp)
        cam.set_editor_property("post_process_blend_weight", state["cam_pp_weight"])
        log("INFO post process restored (overrides off, blend weight %.2f)" % state["cam_pp_weight"])
    except Exception as ex:
        log("NOT RUN: post process restore failed (%s)" % last_line(ex))
    state["cam_pp_weight"] = None


def restore_lights():
    for row in state["rows"]:
        L = row["L"]
        o = row["orig"]
        set_vis(L, o.get("visible", True) if o.get("visible") is not None else True)
        if o.get("intensity") is not None:
            set_intensity(L, o["intensity"])
        for key in ("use_inverse_squared_falloff", "light_falloff_exponent", "source_radius",
                    "soft_source_radius", "attenuation_radius"):
            if o.get(key) is not None:
                set_prop(L, key, o[key])
        set_loc(L, row["loc"])
    for _, c in state["flames"]:
        set_vis(c, True)


def apply_step(step):
    hold = {"intensity": step.get("intensity"), "visible": step.get("visible")}
    for row in state["rows"]:
        L = row["L"]
        if "invsq" in step:
            set_prop(L, "use_inverse_squared_falloff", step["invsq"])
        if "exp" in step:
            set_prop(L, "light_falloff_exponent", step["exp"])
        if "source_radius" in step:
            set_prop(L, "source_radius", step["source_radius"])
            set_prop(L, "soft_source_radius", step["source_radius"])
        if "move_out" in step or "move_up" in step:
            hx, hy, hz = row["hloc"]
            lx, ly, lz = row["loc"]
            dx, dy = lx - hx, ly - hy
            n = math.hypot(dx, dy)
            ux, uy = (dx / n, dy / n) if n > 1.0 else (0.0, 0.0)
            out = step.get("move_out", 0.0)
            up = step.get("move_up", 0.0)
            set_loc(L, (lx + ux * out, ly + uy * out, lz + up))
    if "flame" in step and step["flame"] is False:
        hold["flame"] = False
        for _, c in state["flames"]:
            set_vis(c, False)
    pp_apply(step)
    held = hold["intensity"] is not None or hold["visible"] is not None or hold.get("flame") is False
    state["hold"] = hold if held else None


def do_step(step):
    apply_step(step)
    yield from wait_s(STEP_SETTLE_S)
    for row in state["rows"][:2]:
        log("INFO step %s: light %s on %s: %s" % (step["name"], row["name"], row["holder"], light_text(row["L"])))
    log("INFO step %s: flame quads hidden: %s" % (step["name"], "flame" in step and step["flame"] is False))
    yield from take_picture(step["name"], step["label"])
    state["hold"] = None
    restore_lights()
    pp_restore()
    yield from wait_s(STEP_SETTLE_S)


# ---------- pictures ----------

def take_picture(name, label):
    yield from wait_s(PRE_SHOT_S)
    log("INFO before %s: %s" % (name, cam_text()))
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
                    log("WRITTEN %s | bytes=%s | file time %s | %s | %s" % (path, size, mt, label, cam_text()))
                else:
                    error("picture is not a PNG (first bytes %r): %s" % (sig, path))
                write_files()
                yield from wait_s(PLAY_AFTER_SHOT_S)
                return
        if time.time() - t0 > FILE_TIMEOUT_S:
            error("picture not on disk after %.0f s (last size %s): %s" % (FILE_TIMEOUT_S, last, path))
            return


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
            log("INFO play pawn found after %.1f s: %s" % (time.time() - t0, class_name(pawn)))
            break
    if pawn is None:
        error("no pawn in the play world after %.0f s; NOT RUN" % PLAY_READY_TIMEOUT_S)
        end_play()
        yield from wait_edit()
        write_files()
        return
    yield from wait_s(PLAY_SETTLE_S)
    try:
        world, pc, pawn = play_controller()
        cam0, rot0, fov0 = view_of(pawn)
        state["eye"] = cam0[2]
        log("INFO play camera before any move: camera %s; pitch %.2f yaw %.2f; FOV %.2f"
            % (loc_text(cam0), rot0[0], rot0[1], fov0))
        holders = find_torches(world)
        log("INFO torch holders with a Torch_wall_plate component: %d" % len(holders))
        rows, flames = gather(world, holders)
        state["rows"] = rows
        state["flames"] = flames
        log("INFO point lights within %.0f cm of a torch holder: %d; flame quads: %d" % (NEAR_TORCH_CM, len(rows), len(flames)))
        for row in rows[:2]:
            log("INFO before any step, light %s on %s: %s" % (row["name"], row["holder"], light_text(row["L"])))
        write_files()
        if not rows:
            error("no torch point light found; the sweep is NOT RUN")
        else:
            yield from aim((PLAY_X, PLAY_Y), PLAY_YAW, PLAY_PITCH)
            for step in STEPS:
                yield from do_step(step)
    except Exception:
        error("light sweep: %s" % last_line(traceback.format_exc()))
        log(traceback.format_exc())
        state["hold"] = None
        try:
            restore_lights()
            pp_restore()
        except Exception as ex:
            log("INFO restore after an error failed: %s" % last_line(ex))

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
        apply_hold()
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
    log("INFO T005 light sweep registered; %d pictures planned; the wrapper's hold closes the editor after 45 s" % len(STEPS))
except Exception:
    error("setup raised: " + last_line(traceback.format_exc()))
    write_files()
