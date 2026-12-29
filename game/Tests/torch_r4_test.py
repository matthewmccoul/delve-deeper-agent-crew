# T004 torch round 4 (task T004-sw-torch-r4; author: development-software-engineer).
# READ-ONLY in Play. It moves the pawn only; it changes no asset, no level actor and no code.
# Copy of torch_r3_test.py with two additions: it logs the material each torch part draws (TorchShaft, TorchHead,
# TorchFlame, and the flame's dynamic instance and its parent), and it names the r4 result and picture files.
#
#   1. begins play and finds the pawn;
#   2. finds the first torch: the holder actor that has a component named TorchHead;
#   3. logs the material of each torch part;
#   4. puts the camera at eye height 110, LEVEL (pitch 0), on a bearing from the torch with a clear line to it,
#      at the nearest distance from 200 to 300 cm at which the whole torch (flame top included) fits in the frame;
#   5. takes ONE picture (Saved\Screenshots\T004\pictures\torch_r4_play.png) and checks it is a PNG;
#   6. ends play and writes torch_r4_result.txt next to this script.
#
# WALLS: the wall height is a test setting. The picture shows the geometry as it stands and gives no verdict.
# "NOT RUN" = an operation was not available. "ERROR" = an operation failed.
import math
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "torch_r5_result.txt")
SHOT_SUB = os.path.join("Screenshots", "T004", "pictures")
SHOT_NAME = "torch_r5_play.png"
SHOT_W = 1920
SHOT_H = 1080
EYE_Z = 110.0
TRACE_CAM = (800.0, 1600.0, EYE_Z)
DISTS = [200.0, 250.0, 300.0]
VFIT_MARGIN_DEG = 2.0
SETTLE_FRAMES = 3
STABLE_FRAMES = 2
FILE_TIMEOUT_S = 12.0
START_DELAY_S = 1.0
PLAY_READY_TIMEOUT_S = 15.0
PLAY_SETTLE_S = 3.0
PLAY_AFTER_SHOT_S = 0.5
PLAY_END_TIMEOUT_S = 8.0
PNG_SIG = b"\x89PNG\r\n\x1a\n"
PART_NAMES = ("TorchShaft", "TorchHead", "TorchFlame")

lines = []
state = {"done": False, "dir": "", "gen": None, "handle": None, "t0": 0.0, "busy": False, "offset": (0.0, 0.0, 0.0)}
errors = [0]


def log(msg):
    lines.append("[%6.1f s] %s" % (time.time() - state["t0"], str(msg)))
    unreal.log("[DDTORCH4] " + str(msg))


def error(msg):
    errors[0] += 1
    log("ERROR " + str(msg))


def write_files():
    try:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as ex:
        unreal.log("[DDTORCH4] could not write %s: %s" % (OUT, ex))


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


def dist(a, b):
    return math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(3)))


def loc_text(p):
    return "(%.1f, %.1f, %.1f)" % (p[0], p[1], p[2])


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


# ---------- camera and traces (read only) ----------

def camera_component(pawn):
    return pawn.get_component_by_class(unreal.CameraComponent)


def view_of(pawn):
    cam = camera_component(pawn)
    if cam is None:
        raise RuntimeError("no CameraComponent on the pawn")
    loc = cam.get_world_location()
    r = cam.get_world_rotation()
    fov = float(cam.get_editor_property("field_of_view"))
    return (loc.x, loc.y, loc.z), (r.pitch, r.yaw, r.roll), fov


def trace(world, start, end, ignore):
    try:
        return unreal.SystemLibrary.line_trace_single(
            world_context_object=world,
            start=unreal.Vector(start[0], start[1], start[2]),
            end=unreal.Vector(end[0], end[1], end[2]),
            trace_channel=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
            trace_complex=False,
            actors_to_ignore=ignore,
            draw_debug_type=unreal.DrawDebugTrace.NONE,
            ignore_self=True)
    except Exception as ex:
        raise RuntimeError("line_trace_single raised: %s" % last_line(ex))


def hit_of(res):
    if isinstance(res, tuple):
        return bool(res[0]), (res[1] if len(res) > 1 else None)
    return bool(res), None


def hit_actor_name(hit):
    try:
        a = hit.get_actor()
        return a.get_name() if a is not None else "none"
    except Exception:
        try:
            a = hit.get_editor_property("actor")
            return a.get_name() if a is not None else "none"
        except Exception:
            return "unreadable"


def centre_read(world, pawn, cam, rot_v, fov):
    # Reads the first hit at the centre of the picture, for the log only.
    p = math.radians(rot_v[0])
    y = math.radians(rot_v[1])
    d = (math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p))
    end = (cam[0] + d[0] * 30000.0, cam[1] + d[1] * 30000.0, cam[2] + d[2] * 30000.0)
    ok, hit = hit_of(trace(world, cam, end, [pawn]))
    if not ok:
        return "no hit"
    if hit is None:
        return "hit flag true; hit struct not readable"
    return "first hit actor %s" % hit_actor_name(hit)


# ---------- finding the torch, the frame, the materials and the sightline ----------

def find_torch(world):
    for a in list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)):
        try:
            comps = list(a.get_components_by_class(unreal.StaticMeshComponent))
        except Exception as ex:
            log("INFO get_components_by_class not used (%s)" % last_line(ex))
            continue
        for c in comps:
            if c.get_name() == "TorchHead":
                return a
    return None


def component_names(a):
    # T004 r5: Actor has no get_components() in Python; the scene components are read by class instead.
    try:
        return ", ".join(sorted(str(c.get_name()) for c in a.get_components_by_class(unreal.SceneComponent)))
    except Exception as ex:
        return "NOT RUN (%s)" % last_line(ex)


def material_name(m):
    if m is None:
        return "none"
    try:
        return str(m.get_name())
    except Exception:
        return "unreadable"


def log_materials(holder):
    # Logs the material each torch part draws, slot by slot, and for the flame its dynamic instance and that instance's parent.
    # T004 r5: the parts are read with get_components_by_class(SceneComponent); the flame is a procedural mesh, not a
    # StaticMeshComponent, so the scene-component class is the one that covers all three parts.
    try:
        comps = list(holder.get_components_by_class(unreal.SceneComponent))
    except Exception as ex:
        log("INFO materials not read: get_components_by_class failed (%s)" % last_line(ex))
        return
    for c in comps:
        name = str(c.get_name())
        if name not in PART_NAMES:
            continue
        try:
            n = c.get_num_materials()
        except Exception:
            n = None
        if n is None:
            try:
                m0 = c.get_material(0)
                log("INFO MATERIAL %s (%s): slot 0 = %s; slot count not read" % (name, class_name(c), material_name(m0)))
            except Exception as ex:
                log("INFO MATERIAL %s: NOT RUN (%s)" % (name, last_line(ex)))
            continue
        for i in range(int(n)):
            try:
                m = c.get_material(i)
            except Exception as ex:
                log("INFO MATERIAL %s slot %d: NOT RUN (%s)" % (name, i, last_line(ex)))
                continue
            extra = ""
            if m is not None:
                try:
                    parent = m.get_editor_property("parent")
                    extra = " | parent = %s" % material_name(parent)
                except Exception:
                    extra = ""
            log("INFO MATERIAL %s slot %d = %s (class %s)%s" % (name, i, material_name(m), class_name(m) if m else "none", extra))


def vertical_half_fov(hfov):
    # Half the vertical field of view for a 16:9 picture, from the horizontal field of view the camera reports.
    return math.degrees(math.atan(math.tan(math.radians(hfov / 2.0)) * SHOT_H / SHOT_W))


def pick_camera(world, pawn, holder, tgt, top_z, hfov):
    # Level camera (pitch 0) at eye height 110, on rings around the torch. The distance is the nearest in DISTS at which
    # the top of the torch (flame included) lies inside the level frame. A point is clear when no blocking hit lies
    # between it and the torch (the torch's parts have no collision), or when the first hit is the torch.
    half_v = vertical_half_fov(hfov)
    base = math.degrees(math.atan2(TRACE_CAM[1] - tgt[1], TRACE_CAM[0] - tgt[0]))
    bearings = [base + k * 30.0 for k in range(12)]
    holder_name = holder.get_name()
    for d in DISTS:
        top_angle = math.degrees(math.atan2(top_z - EYE_Z, d))
        if top_angle > half_v - VFIT_MARGIN_DEG:
            log("INFO distance %.0f cm: top of the torch at %.1f deg above level, frame half-height %.1f deg; does not fit"
                % (d, top_angle, half_v))
            continue
        for b in bearings:
            br = math.radians(b)
            cp = (tgt[0] + d * math.cos(br), tgt[1] + d * math.sin(br), EYE_Z)
            yaw = math.degrees(math.atan2(tgt[1] - cp[1], tgt[0] - cp[0]))
            ok, hit = hit_of(trace(world, cp, tgt, [pawn]))
            fit = "top of the torch %.1f deg above level, frame half-height %.1f deg" % (top_angle, half_v)
            if not ok:
                return cp, 0.0, yaw, "level; clear: no blocking hit between the camera and the torch (%.0f cm away, bearing %.0f); %s" % (d, b, fit)
            if hit is not None and hit_actor_name(hit) == holder_name:
                return cp, 0.0, yaw, "level; clear: first hit is the torch (%.0f cm away, bearing %.0f); %s" % (d, b, fit)
    return None


# ---------- camera placement (moves the pawn only) ----------

def set_pawn_for_camera(pawn, pc, cam_target, pitch, yaw):
    off = state["offset"]
    v = unreal.Vector(cam_target[0] - off[0], cam_target[1] - off[1], cam_target[2] - off[2])
    try:
        pawn.set_actor_location(v, False, False)
    except TypeError:
        pawn.set_actor_location(v)
    if pc is not None:
        pc.set_control_rotation(rot(pitch, yaw))


def aim(cam_target, pitch, yaw):
    cam, rot_v, fov = None, None, None
    for attempt in range(2):
        world, pc, pawn = play_controller()
        if pawn is None:
            raise RuntimeError("no pawn in the play world")
        set_pawn_for_camera(pawn, pc, cam_target, pitch, yaw)
        for _ in range(SETTLE_FRAMES):
            yield
        yield from wait_s(0.5)
        world, pc, pawn = play_controller()
        cam, rot_v, fov = view_of(pawn)
        p = pawn.get_actor_location()
        state["offset"] = (cam[0] - p.x, cam[1] - p.y, cam[2] - p.z)
        miss = dist(cam, cam_target)
        log("INFO aim %d: camera %s (wanted %s, miss %.1f cm); rotation pitch %.2f yaw %.2f; FOV %.2f"
            % (attempt + 1, loc_text(cam), loc_text(cam_target), miss, rot_v[0], rot_v[1], fov))
        if miss <= 5.0:
            break
    return cam, rot_v, fov


# ---------- the one picture ----------

def take_picture(name, label):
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
        error("no pawn in the play world after %.0f s; NOT RUN" % PLAY_READY_TIMEOUT_S)
        end_play()
        yield from wait_edit()
        return
    yield from wait_s(PLAY_SETTLE_S)
    world, pc, pawn = play_controller()
    if world is None or pawn is None:
        error("pawn or world lost after settle; NOT RUN")
        end_play()
        yield from wait_edit()
        return
    try:
        cam0, rot0, fov0 = view_of(pawn)
        p0 = pawn.get_actor_location()
        state["offset"] = (cam0[0] - p0.x, cam0[1] - p0.y, cam0[2] - p0.z)
        log("INFO before the move: pawn %s; camera %s; FOV %.2f" % (loc_text((p0.x, p0.y, p0.z)), loc_text(cam0), fov0))
    except Exception:
        error("camera not read before the move: " + last_line(traceback.format_exc()))
        end_play()
        yield from wait_edit()
        return

    try:
        world, pc, pawn = play_controller()
        holder = find_torch(world)
        if holder is None:
            error("no torch holder with a TorchHead component in the play world; picture NOT RUN")
        else:
            o, e = holder.get_actor_bounds(False)
            tgt = (o.x, o.y, o.z)
            top_z = o.z + e.z
            log("INFO torch holder: %s; components: %s" % (holder.get_name(), component_names(holder)))
            log_materials(holder)
            log("INFO torch bounds centre %s, half-extent (%.1f, %.1f, %.1f); top at z %.1f"
                % (loc_text(tgt), e.x, e.y, e.z, top_z))
            pick = pick_camera(world, pawn, holder, tgt, top_z, fov0)
            if pick is None:
                error("no clear level camera point 200-300 cm from the torch that fits the frame; picture NOT RUN")
            else:
                cp, pitch, yaw, status = pick
                log("INFO camera point %s, pitch %.2f yaw %.2f; sightline %s" % (loc_text(cp), pitch, yaw, status))
                cam_now, rot_now, fov_now = yield from aim(cp, pitch, yaw)
                world, pc, pawn = play_controller()
                log("INFO centre of the picture reads: %s" % centre_read(world, pawn, cam_now, rot_now, fov_now))
                yield from take_picture(SHOT_NAME, "torch, play, level camera %s, pitch %.1f yaw %.1f"
                                        % (loc_text(cam_now), rot_now[0], rot_now[1]))
    except Exception:
        error("torch picture: %s" % last_line(traceback.format_exc()))
        log(traceback.format_exc())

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
    log("INFO torch round 4 registered; the wrapper's hold closes the editor after 45 s")
except Exception:
    error("setup raised: " + last_line(traceback.format_exc()))
    write_files()
