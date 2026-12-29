# T004 panel round 1 (task T004-sw-panel-r1; author: development-software-engineer).
# READ-ONLY in Play. It changes no asset, no level actor and no code.
#
#   1. begins play; reads the pawn's CameraComponent (location, rotation, field of view);
#   2. moves the pawn so that the camera stands at (800, 1600, 110), pitch -30, yaw 0 (the mess hall picture's eye point);
#   3. traces rays from that camera through a 9 x 5 grid of picture pixels (1920 x 1080). For each hit it reports the
#      actor, the component, the static mesh and every material slot (with parent and Tint where readable);
#   4. for the storeroom seal, one ore lift pillar and the ore drum: finds the actor, moves the camera to a point with a
#      clear sightline to it, and takes ONE close picture each (Saved\Screenshots\T004\pictures\panel_r1_*_play.png);
#   5. ends play and writes panel_r1_result.txt next to this script.
#
# WALLS: readings and pictures show the test setting's geometry as it stands. They give no verdict.
# "NOT RUN" = an operation was not available. "ERROR" = an operation failed.
import math
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "notorch_drum_result.txt")
SHOT_SUB = os.path.join("Screenshots", "T004", "pictures")
SHOT_W = 1920
SHOT_H = 1080
EYE_Z = 110.0
TRACE_CAM = (800.0, 1600.0, EYE_Z)
TRACE_PITCH = -30.0
TRACE_YAW = 0.0
TRACE_LEN = 30000.0
GRID_X = [120, 360, 600, 840, 960, 1080, 1320, 1560, 1800]
GRID_Y = [180, 360, 540, 720, 900]
# label, actor name (from place_match_result.txt), expected centre, picture name, camera distances to try (cm)
TARGETS = [
    ("ore drum", "StaticMeshActor_195", (2400.0, 2400.0, 45.0), "torchesout_drum_play.png",
     [400.0, 300.0, 200.0, 120.0]),
]
SETTLE_FRAMES = 3
STABLE_FRAMES = 2
FILE_TIMEOUT_S = 12.0
START_DELAY_S = 1.0
PLAY_READY_TIMEOUT_S = 15.0
PLAY_SETTLE_S = 3.0
PLAY_AFTER_SHOT_S = 0.5
PLAY_END_TIMEOUT_S = 8.0
PNG_SIG = b"\x89PNG\r\n\x1a\n"

lines = []
state = {"done": False, "dir": "", "gen": None, "handle": None, "t0": 0.0, "busy": False, "offset": (0.0, 0.0, 0.0)}
errors = [0]


def log(msg):
    lines.append("[%6.1f s] %s" % (time.time() - state["t0"], str(msg)))
    unreal.log("[DDPANEL1] " + str(msg))


def error(msg):
    errors[0] += 1
    log("ERROR " + str(msg))


def write_files():
    try:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as ex:
        unreal.log("[DDPANEL1] could not write %s: %s" % (OUT, ex))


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


# ---------- camera, rays and traces (read only) ----------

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


def view_dir(pitch, yaw, px, py, fov):
    # Unreal axes: X forward, Y right, Z up. Horizontal field of view; roll 0.
    p = math.radians(pitch)
    y = math.radians(yaw)
    f = (math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p))
    rt = (-math.sin(y), math.cos(y), 0.0)
    up = (-math.sin(p) * math.cos(y), -math.sin(p) * math.sin(y), math.cos(p))
    t = math.tan(math.radians(fov) / 2.0)
    nx = (px - SHOT_W / 2.0) / (SHOT_W / 2.0)
    ny = (SHOT_H / 2.0 - py) / (SHOT_H / 2.0)
    ax = t * nx
    ay = t * ny * SHOT_H / SHOT_W
    d = [f[i] + ax * rt[i] + ay * up[i] for i in range(3)]
    n = math.sqrt(sum(c * c for c in d))
    return [c / n for c in d]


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


def hit_part(hit, method, prop):
    try:
        return getattr(hit, method)()
    except Exception:
        try:
            return hit.get_editor_property(prop)
        except Exception:
            return None


def tint_of(m):
    fn = getattr(unreal.MaterialEditingLibrary, "get_material_instance_vector_parameter_value", None)
    if fn is None:
        return "NOT RUN (MaterialEditingLibrary getter missing)"
    try:
        v = fn(m, "Tint")
        if isinstance(v, tuple):
            v = v[-1]
        return "(%.3f, %.3f, %.3f)" % (v.r, v.g, v.b)
    except Exception as ex:
        return "NOT RUN (%s)" % last_line(ex)


def material_text(m):
    if m is None:
        return "none"
    try:
        s = "%s [%s] path=%s" % (m.get_name(), m.get_class().get_name(), m.get_path_name())
    except Exception as ex:
        return "NOT RUN (%s)" % last_line(ex)
    try:
        if m.get_class().get_name() == "MaterialInstanceConstant":
            par = m.get_editor_property("parent")
            s += " parent=%s" % (par.get_path_name() if par is not None else "none")
            s += " Tint=%s" % tint_of(m)
    except Exception as ex:
        s += " parent/Tint NOT RUN (%s)" % last_line(ex)
    return s


def component_text(c):
    if c is None:
        return "none"
    try:
        s = "%s (%s)" % (c.get_name(), c.get_class().get_name())
    except Exception as ex:
        return "NOT RUN (%s)" % last_line(ex)
    try:
        sm = c.get_editor_property("static_mesh")
        s += " mesh=%s" % (sm.get_path_name() if sm is not None else "none")
    except Exception:
        pass
    mats = None
    try:
        n = c.get_num_materials()
        mats = [c.get_material(i) for i in range(n)]
    except Exception:
        try:
            mats = list(c.get_materials())
        except Exception as ex:
            s += " materials NOT RUN (%s)" % last_line(ex)
    if mats is not None:
        for i, m in enumerate(mats):
            s += " | slot %d: %s" % (i, material_text(m))
        if not mats:
            s += " | no material slots"
    return s


def actor_text(a):
    if a is None:
        return "none"
    try:
        return "%s [label %s, class %s]" % (a.get_name(), a.get_actor_label(), a.get_class().get_name())
    except Exception as ex:
        return "NOT RUN (%s)" % last_line(ex)


def describe_hit(hit):
    act = hit_part(hit, "get_actor", "actor")
    comp = hit_part(hit, "get_component", "component")
    where = ""
    try:
        ip = hit.impact_point
        where = " at (%.0f, %.0f, %.0f)" % (ip.x, ip.y, ip.z)
    except Exception:
        where = ""
    key = (act.get_name() if act is not None else "none") + " / " + (comp.get_name() if comp is not None else "none")
    return "actor %s | component %s%s" % (actor_text(act), component_text(comp), where), key


def centre_read(world, pawn, cam, rot_v, fov, px, py):
    d = view_dir(rot_v[0], rot_v[1], px, py, fov)
    end = (cam[0] + d[0] * TRACE_LEN, cam[1] + d[1] * TRACE_LEN, cam[2] + d[2] * TRACE_LEN)
    ok, hit = hit_of(trace(world, cam, end, [pawn]))
    if not ok:
        return "no hit", "none"
    if hit is None:
        return "hit flag true; hit struct not readable", "unreadable"
    return describe_hit(hit)


def trace_grid(world, pawn, cam, rot_v, fov):
    counts = {}
    log("INFO grid: camera %s, rotation pitch %.2f yaw %.2f roll %.2f, FOV %.2f; %d x %d rays over the %dx%d picture"
        % (loc_text(cam), rot_v[0], rot_v[1], rot_v[2], fov, len(GRID_X), len(GRID_Y), SHOT_W, SHOT_H))
    for py in GRID_Y:
        for px in GRID_X:
            try:
                txt, key = centre_read(world, pawn, cam, rot_v, fov, px, py)
            except Exception as ex:
                txt, key = "NOT RUN (%s)" % last_line(ex), "not run"
            counts[key] = counts.get(key, 0) + 1
            log("GRID px=%4d py=%3d: %s" % (px, py, txt))
    log("GRID summary (hit key = actor / component; count of the %d rays):" % (len(GRID_X) * len(GRID_Y)))
    for k in sorted(counts, key=lambda x: -counts[x]):
        log("GRID   %3d x  %s" % (counts[k], k))


# ---------- camera placement (moves the pawn only; no asset changes) ----------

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


# ---------- finding actors and sightlines ----------

def find_actor(world, name, expected):
    acts = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor))
    for a in acts:
        if a.get_name() == name:
            return a
    best, bd = None, 1e9
    for a in acts:
        p = a.get_actor_location()
        d = dist((p.x, p.y, p.z), expected)
        if d < bd:
            best, bd = a, d
    if best is not None and bd <= 100.0:
        log("INFO %s not found by name; nearest StaticMeshActor is %s, %.1f cm from %s"
            % (name, best.get_name(), bd, loc_text(expected)))
        return best
    return None


def pick_camera(world, pawn, actor, tgt, dists):
    base = math.degrees(math.atan2(TRACE_CAM[1] - tgt[1], TRACE_CAM[0] - tgt[0]))
    bearings = [base, base + 45.0, base - 45.0, base + 90.0, base - 90.0, base + 135.0, base - 135.0, base + 180.0]
    weak = None
    for d in dists:
        for b in bearings:
            br = math.radians(b)
            cp = (tgt[0] + d * math.cos(br), tgt[1] + d * math.sin(br), EYE_Z)
            horiz = math.hypot(tgt[0] - cp[0], tgt[1] - cp[1])
            pitch = math.degrees(math.atan2(tgt[2] - cp[2], horiz))
            yaw = math.degrees(math.atan2(tgt[1] - cp[1], tgt[0] - cp[0]))
            ok, hit = hit_of(trace(world, cp, tgt, [pawn]))
            if ok and hit is not None:
                try:
                    first = hit.get_actor()
                    first_name = first.get_name() if first is not None else "none"
                except Exception:
                    first_name = "unreadable"
                if first_name == actor.get_name():
                    return cp, pitch, yaw, "clear: the first hit on the sightline is the target (%.0f cm away)" % d
            elif weak is None:
                weak = (cp, pitch, yaw, "target point not hit and no blocker before it (%.0f cm away); "
                                       "collision of the target may be off" % d)
    return weak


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
    ew = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for a in list(unreal.GameplayStatics.get_all_actors_of_class(ew, unreal.DirectionalLight)):
        state["sun"] = a.get_component_by_class(unreal.DirectionalLightComponent).get_editor_property("intensity")
    log("INFO editor-world sun intensity %s" % state.get("sun"))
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
        log("INFO before the move: pawn %s; camera %s; rotation pitch %.2f yaw %.2f; FOV %.2f; camera offset from pawn %s"
            % (loc_text((p0.x, p0.y, p0.z)), loc_text(cam0), rot0[0], rot0[1], fov0, loc_text(state["offset"])))
    except Exception:
        error("camera not read before the move: " + last_line(traceback.format_exc()))
        end_play()
        yield from wait_edit()
        return

    # Only change from the earlier drum picture: torch lights off. The level's sun is put back to its
    # editor-world value, because the earlier picture was taken with it on.
    world, pc, pawn = play_controller()
    for a in list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)):
        if "DDFloorMapActor" in class_name(a):
            a.set_actor_tick_enabled(False)   # its tick re-shows the torches every frame
            log("INFO tick stopped on %s" % a.get_name())
    off_n = 0
    for a in list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)):
        for c in list(a.get_components_by_class(unreal.PointLightComponent)):
            c.set_visibility(False)
            off_n += 1
    log("INFO point lights turned off: %d" % off_n)
    glow_n = 0
    for a in list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)):
        for c in list(a.get_components_by_class(unreal.PrimitiveComponent)):
            if c.get_name().startswith("TorchGlow"):
                c.set_visibility(False)
                glow_n += 1
    log("INFO torch flames hidden: %d" % glow_n)
    for a in list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.DirectionalLight)):
        c = a.get_component_by_class(unreal.DirectionalLightComponent)
        c.set_visibility(True)
        c.set_intensity(state["sun"])
        log("INFO sun %s set back to intensity %.3f" % (a.get_name(), state["sun"]))
    yield from wait_s(2.0)

    # Part 2: one close picture of each target, with its material read from the picture centre.
    for label, actor_name, expected, pic, dists in TARGETS:
        try:
            world, pc, pawn = play_controller()
            actor = find_actor(world, actor_name, expected)
            if actor is None:
                error("%s: no actor named %s and none within 100 cm of %s; its picture is NOT RUN"
                      % (label, actor_name, loc_text(expected)))
                continue
            o, e = actor.get_actor_bounds(False)
            tgt = (o.x, o.y, o.z)
            log("INFO %s: %s, bounds centre %s, half-extent (%.1f, %.1f, %.1f)"
                % (label, actor_text(actor), loc_text(tgt), e.x, e.y, e.z))
            pick = pick_camera(world, pawn, actor, tgt, dists)
            if pick is None:
                error("%s: no camera point found; its picture is NOT RUN" % label)
                continue
            cp, pitch, yaw, status = pick
            log("INFO %s: camera point %s, pitch %.2f yaw %.2f; sightline %s" % (label, loc_text(cp), pitch, yaw, status))
            cam_now, rot_now, fov_now = yield from aim(cp, pitch, yaw)
            world, pc, pawn = play_controller()
            log("INFO %s: centre of the picture reads: %s" % (label, centre_read(world, pawn, cam_now, rot_now, fov_now, 960, 540)[0]))
            lv = gv = 0
            for a in list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)):
                for c in list(a.get_components_by_class(unreal.PointLightComponent)):
                    lv += 1 if c.is_visible() else 0
                for c in list(a.get_components_by_class(unreal.PrimitiveComponent)):
                    gv += 1 if (c.get_name().startswith("TorchGlow") and c.is_visible()) else 0
            log("INFO before picture: point lights visible %d, flames visible %d" % (lv, gv))
            for a in list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.DirectionalLight)):
                c = a.get_component_by_class(unreal.DirectionalLightComponent)
                log("INFO before picture: sun intensity %.3f visible %s" % (c.get_editor_property("intensity"), c.is_visible()))
            yield from take_picture(pic, "%s, play, camera %s, pitch %.1f yaw %.1f" % (label, loc_text(cam_now), rot_now[0], rot_now[1]))
        except Exception:
            error("%s: %s" % (label, last_line(traceback.format_exc())))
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
    log("INFO panel round 1 registered; the wrapper's hold closes the editor after 45 s")
except Exception:
    error("setup raised: " + last_line(traceback.format_exc()))
    write_files()
