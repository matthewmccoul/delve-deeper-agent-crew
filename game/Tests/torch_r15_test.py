# T004 torch round 15 (task T004-sw-torch-r15; author: development-software-engineer).
# Runtime test in the real editor, Play-in-Editor only. It changes no asset, no level actor and no code.
# It moves the pawn, and it changes the torch point lights' state IN PLAY ONLY (restored after the pictures).
#
#   1. begins play and finds the pawn;
#   2. finds every torch holder (the actor with a component named TorchHead) and logs, for each holder:
#      each part's name, static mesh asset, and material in every slot, with the material's parent;
#   3. finds the torch point lights. They are separate PointLight actors (not components on the holder), so they
#      are found in the play world and matched to the nearest torch holder by distance to its bounds;
#      each light's intensity, colour, radius, visibility and position is logged;
#   4. puts the camera at eye height 110, LEVEL (pitch 0), on the first torch (same rule as torch_r4_test.py);
#   5. takes three pictures in a row with the torch lights ON (flame motion: torch_r15_lighton_1..3.png);
#   6. turns the matched torch lights OFF in play (visibility and intensity), and holds them off every frame,
#      because the torch flicker sets them each tick; takes two pictures from the same camera
#      (torch_r15_lightoff_1..2.png); reads back each light's state; then restores them;
#   7. ends play and writes torch_r15_result.txt next to this script.
#
# WALLS: the wall height is a test setting. The pictures show the geometry as it stands and give no verdict.
# "NOT RUN" = an operation was not available. "ERROR" = an operation failed. Logging only; no verdict in this file.
import math
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "torch_r15_result.txt")
SHOT_SUB = os.path.join("Screenshots", "T004", "pictures")
SHOT_W = 1920
SHOT_H = 1080
EYE_Z = 110.0
TRACE_CAM = (800.0, 1600.0, EYE_Z)
DISTS = [200.0, 250.0, 300.0]
VFIT_MARGIN_DEG = 2.0
NEAR_TORCH_CM = 150.0
SETTLE_FRAMES = 3
STABLE_FRAMES = 2
FILE_TIMEOUT_S = 12.0
START_DELAY_S = 1.0
PLAY_READY_TIMEOUT_S = 15.0
PLAY_SETTLE_S = 3.0
PLAY_AFTER_SHOT_S = 0.4
PLAY_END_TIMEOUT_S = 8.0
PNG_SIG = b"\x89PNG\r\n\x1a\n"
FIXED_PARTS = ("TorchShaft", "TorchHead", "TorchFlame", "TorchRoot")
LIGHTON_SHOTS = ["torch_r15_lighton_1.png", "torch_r15_lighton_2.png", "torch_r15_lighton_3.png"]
LIGHTOFF_SHOTS = ["torch_r15_lightoff_1.png", "torch_r15_lightoff_2.png"]

lines = []
state = {"done": False, "dir": "", "gen": None, "handle": None, "t0": 0.0, "busy": False, "offset": (0.0, 0.0, 0.0)}
errors = [0]


def log(msg):
    lines.append("[%6.1f s] %s" % (time.time() - state["t0"], str(msg)))
    unreal.log("[DDTORCH15] " + str(msg))


def error(msg):
    errors[0] += 1
    log("ERROR " + str(msg))


def write_files():
    try:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as ex:
        unreal.log("[DDTORCH15] could not write %s: %s" % (OUT, ex))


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


def wait_s(seconds, hold=None):
    t0 = time.time()
    while time.time() - t0 < seconds:
        yield
        if hold is not None:
            hold()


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
            trace_channel=unreal.TraceTypeQuery.ECC_VISIBILITY,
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


# ---------- finding the torches, logging parts, materials and lights ----------

def find_torches(world):
    found = []
    for a in list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)):
        try:
            comps = list(a.get_components_by_class(unreal.SceneComponent))
        except Exception as ex:
            log("INFO get_components_by_class not used on %s (%s)" % (a.get_name(), last_line(ex)))
            continue
        if any(str(c.get_name()) == "TorchHead" for c in comps):
            found.append(a)
    return found


def component_names(a):
    try:
        return ", ".join(sorted(str(c.get_name()) for c in a.get_components_by_class(unreal.SceneComponent)))
    except Exception as ex:
        return "NOT RUN (%s)" % last_line(ex)


def name_of(obj):
    if obj is None:
        return "none"
    try:
        return str(obj.get_name())
    except Exception:
        return "unreadable"


def is_part(name):
    return name in FIXED_PARTS or name.startswith("TorchPart")


def log_parts(holder_label, holder):
    # Every torch part, slot by slot: static mesh asset (where there is one), material, and the material's parent.
    try:
        comps = list(holder.get_components_by_class(unreal.SceneComponent))
    except Exception as ex:
        log("INFO %s parts not read: %s" % (holder_label, last_line(ex)))
        return
    for c in sorted(comps, key=lambda x: str(x.get_name())):
        name = str(c.get_name())
        if not is_part(name):
            continue
        mesh_txt = ""
        try:
            if isinstance(c, unreal.StaticMeshComponent):
                mesh_txt = " | mesh = %s" % name_of(c.get_editor_property("static_mesh"))
        except Exception as ex:
            mesh_txt = " | mesh NOT RUN (%s)" % last_line(ex)
        try:
            loc = c.get_world_location()
            loc_txt = " | world location %s" % loc_text((loc.x, loc.y, loc.z))
        except Exception:
            loc_txt = ""
        try:
            n = int(c.get_num_materials())
        except Exception:
            n = 0
        log("INFO %s PART %s (%s)%s%s; material slots %d" % (holder_label, name, class_name(c), mesh_txt, loc_txt, n))
        for i in range(n):
            try:
                m = c.get_material(i)
            except Exception as ex:
                log("INFO %s   %s slot %d: NOT RUN (%s)" % (holder_label, name, i, last_line(ex)))
                continue
            parent = ""
            if m is not None:
                try:
                    parent = " | parent = %s" % name_of(m.get_editor_property("parent"))
                except Exception:
                    parent = ""
            log("INFO %s   %s slot %d = %s (class %s)%s" % (holder_label, name, i, name_of(m), class_name(m) if m else "none", parent))


ACCESS = {}
HOLD_ERR = {}


def light_visible(L):
    try:
        v = bool(L.is_visible())
        ACCESS.setdefault("visible read", "is_visible()")
        return v
    except Exception as ex:
        ACCESS.setdefault("is_visible() failed", last_line(ex))
    try:
        v = bool(L.get_editor_property("visible"))
        ACCESS.setdefault("visible read", "get_editor_property('visible')")
        return v
    except Exception as ex:
        ACCESS.setdefault("visible read failed", last_line(ex))
        return None


def light_intensity(L):
    try:
        v = float(L.get_editor_property("intensity"))
        ACCESS.setdefault("intensity read", "get_editor_property('intensity')")
        return v
    except Exception as ex:
        ACCESS.setdefault("intensity property failed", last_line(ex))
    v = float(L.get_intensity())
    ACCESS.setdefault("intensity read", "get_intensity()")
    return v


def set_light_intensity(L, v):
    try:
        L.set_intensity(float(v))
        ACCESS.setdefault("intensity set", "set_intensity()")
        return
    except Exception as ex:
        ACCESS.setdefault("set_intensity() failed", last_line(ex))
    L.set_editor_property("intensity", float(v))
    ACCESS.setdefault("intensity set", "set_editor_property('intensity')")


def light_text(L):
    try:
        col = L.get_editor_property("light_color")
        col_txt = "(%d, %d, %d)" % (col.r, col.g, col.b)
    except Exception:
        col_txt = "unreadable"
    try:
        radius = float(L.get_editor_property("attenuation_radius"))
    except Exception:
        radius = float("nan")
    try:
        loc = L.get_world_location()
        loc_txt = loc_text((loc.x, loc.y, loc.z))
    except Exception:
        loc_txt = "unreadable"
    return "intensity %.3f, visible %s, colour %s, attenuation radius %.1f, world location %s" % (
        light_intensity(L), light_visible(L), col_txt, radius, loc_txt)


def holder_centre(holder):
    o, e = holder.get_actor_bounds(False)
    return (o.x, o.y, o.z), (e.x, e.y, e.z)


def box_distance(p, c, e):
    d = 0.0
    for i in range(3):
        over = max(0.0, abs(p[i] - c[i]) - e[i])
        d += over * over
    return math.sqrt(d)


def find_lights(world, holders):
    # The torch light is a separate PointLight actor (spawned by the torch code, attached to the floor owner).
    # Every PointLight actor in the play world is listed; those whose light lies within NEAR_TORCH_CM of a torch
    # holder's bounds are matched to the nearest holder. Read only.
    boxes = []
    for k, h in enumerate(holders):
        c, e = holder_centre(h)
        boxes.append(("TORCH %d (%s)" % (k + 1, h.get_name()), c, e))
    try:
        actors = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PointLight))
    except Exception as ex:
        error("point light actors not listed: %s" % last_line(ex))
        return []
    with_comp = 0
    matched = []
    for a in actors:
        try:
            L = a.get_component_by_class(unreal.PointLightComponent)
        except Exception as ex:
            log("INFO %s: point light component not read (%s)" % (name_of(a), last_line(ex)))
            continue
        if L is None:
            continue
        with_comp += 1
        loc = L.get_world_location()
        p = (loc.x, loc.y, loc.z)
        best = None
        for label, c, e in boxes:
            d = box_distance(p, c, e)
            if best is None or d < best[0]:
                best = (d, label)
        if best is not None and best[0] <= NEAR_TORCH_CM:
            matched.append((best[1], best[0], a, L))
    log("INFO point light actors in the play world: %d; with a PointLightComponent: %d; within %.0f cm of a torch holder: %d"
        % (len(actors), with_comp, NEAR_TORCH_CM, len(matched)))
    for label, d, a, L in matched:
        log("INFO %s LIGHT actor %s (%s), %.1f cm from the holder bounds: %s"
            % (label, name_of(a), class_name(a), d, light_text(L)))
    return matched


def vertical_half_fov(hfov):
    return math.degrees(math.atan(math.tan(math.radians(hfov / 2.0)) * SHOT_H / SHOT_W))


def pick_camera(world, pawn, holder, tgt, top_z, hfov):
    # Same rule as torch_r4_test.py: level camera at eye height 110, nearest distance in DISTS at which the top of the
    # torch lies inside the frame, with a clear sightline (the torch's parts have no collision).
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


# ---------- pictures ----------

def light_summary(light_comps, label):
    off = 0
    for L in light_comps:
        try:
            if light_intensity(L) <= 0.0001 and light_visible(L) is False:
                off += 1
        except Exception as ex:
            HOLD_ERR.setdefault("readback " + name_of(L), last_line(ex))
    log("INFO %s: %d of %d torch lights read back at intensity 0 and not visible" % (label, off, len(light_comps)))


def take_picture(name, label, hold=None, light_comps=None):
    path = os.path.join(state["dir"], name)
    try:
        if os.path.isfile(path):
            os.remove(path)
    except Exception as ex:
        log("INFO could not remove the old %s (%s)" % (name, ex))
    if hold is not None:
        hold()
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
        if hold is not None:
            hold()
        if os.path.isfile(path):
            size = os.path.getsize(path)
            stable = stable + 1 if (size > 0 and size == last) else 0
            last = size
            if size > 0 and stable >= STABLE_FRAMES:
                with open(path, "rb") as f:
                    sig = f.read(8)
                if sig == PNG_SIG:
                    log("WRITTEN %s | bytes=%s | %s" % (path, size, label))
                    if light_comps is not None:
                        light_summary(light_comps, "state at picture " + name)
                else:
                    error("picture is not a PNG (first bytes %r): %s" % (sig, path))
                yield from wait_s(PLAY_AFTER_SHOT_S, hold)
                return
        if time.time() - t0 > FILE_TIMEOUT_S:
            error("picture not on disk after %.0f s (last size %s): %s" % (FILE_TIMEOUT_S, last, path))
            return


def set_vis(L, on):
    try:
        L.set_visibility(on, False)
    except TypeError:
        L.set_visibility(on)


def hold_off(light_comps):
    # Play-only. The torch flicker sets intensity and visibility every tick, so they are re-applied every frame.
    for L in light_comps:
        try:
            set_light_intensity(L, 0.0)
            set_vis(L, False)
        except Exception as ex:
            HOLD_ERR.setdefault("hold " + name_of(L), last_line(ex))


def set_lights(light_comps, on, saved):
    # Play-only change: set on the live light and read back. Nothing is saved to any asset.
    for i, L in enumerate(light_comps):
        try:
            if on:
                set_light_intensity(L, saved[i])
                set_vis(L, True)
            else:
                saved[i] = light_intensity(L)
                set_light_intensity(L, 0.0)
                set_vis(L, False)
            if i < 2:
                log("INFO light %s set %s; now %s" % (name_of(L), "ON" if on else "OFF", light_text(L)))
        except Exception as ex:
            error("light %s could not be set %s: %s" % (name_of(L), "on" if on else "off", last_line(ex)))
    if not on:
        log("INFO light access so far: " + "; ".join("%s = %s" % kv for kv in sorted(ACCESS.items())))
        if HOLD_ERR:
            log("INFO light errors so far (first 5): " + "; ".join("%s: %s" % kv for kv in list(HOLD_ERR.items())[:5]))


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

    light_comps = []
    try:
        world, pc, pawn = play_controller()
        holders = find_torches(world)
        log("INFO torch holders with a TorchHead component: %d" % len(holders))
        for k, h in enumerate(holders):
            label = "TORCH %d (%s)" % (k + 1, h.get_name())
            log("INFO %s components: %s" % (label, component_names(h)))
            log_parts(label, h)
            c, e = holder_centre(h)
            cam_now = view_of(pawn)[0]
            log("INFO %s bounds centre %s, half-extent (%.1f, %.1f, %.1f); distance from the camera %.1f cm"
                % (label, loc_text(c), e[0], e[1], e[2], dist(cam_now, c)))
        matched = find_lights(world, holders)
        light_comps = [L for _, _, _, L in matched]
        if not holders:
            error("no torch holder with a TorchHead component in the play world; pictures NOT RUN")
        else:
            h = holders[0]
            tgt, ext = holder_centre(h)
            top_z = tgt[2] + ext[2]
            pick = pick_camera(world, pawn, h, tgt, top_z, fov0)
            if pick is None:
                error("no clear level camera point 200-300 cm from the first torch that fits the frame; pictures NOT RUN")
            else:
                cp, pitch, yaw, status = pick
                log("INFO camera point %s, pitch %.2f yaw %.2f; sightline %s" % (loc_text(cp), pitch, yaw, status))
                cam_now, rot_now, fov_now = yield from aim(cp, pitch, yaw)
                world, pc, pawn = play_controller()
                log("INFO centre of the picture reads: %s" % centre_read(world, pawn, cam_now, rot_now, fov_now))
                cam_txt = "camera %s, pitch %.1f yaw %.1f" % (loc_text(cam_now), rot_now[0], rot_now[1])
                for n, name in enumerate(LIGHTON_SHOTS):
                    yield from take_picture(name, "torch lights ON, frame %d of %d, %s" % (n + 1, len(LIGHTON_SHOTS), cam_txt))
                saved = [0.0 for _ in light_comps]
                set_lights(light_comps, False, saved)
                hold = lambda: hold_off(light_comps)
                yield from wait_s(0.3, hold)
                light_summary(light_comps, "lights OFF before the pictures")
                for n, name in enumerate(LIGHTOFF_SHOTS):
                    yield from take_picture(name, "torch lights OFF (torch point lights switched off in play, held), frame %d of %d, %s"
                                            % (n + 1, len(LIGHTOFF_SHOTS), cam_txt), hold, light_comps)
                set_lights(light_comps, True, saved)
                yield from wait_s(0.3)
                light_summary(light_comps, "lights restored ON")
    except Exception:
        error("torch pictures: %s" % last_line(traceback.format_exc()))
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
    log("INFO torch round 15 (light fix) registered; the wrapper's hold closes the editor after 45 s")
except Exception:
    error("setup raised: " + last_line(traceback.format_exc()))
    write_files()
