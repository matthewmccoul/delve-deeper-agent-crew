# T004 torch simple-r2 build check (task T004-sw-torch-simple-r2; author: development-software-engineer).
# Runtime test in the real editor, Play-in-Editor only. It changes no asset, no level actor and no code.
# Lights and flames stay as the game sets them: nothing is hidden, switched or held.
#
#   1. begins play, finds the pawn, reads the play camera (eye height used as is);
#   2. finds every torch (the actor with a Torch_wall_plate component); logs torch 1's parts in full (mesh, material
#      slots and each slot's parent), then a summary of every torch's parts;
#   3. finds the torch point lights (PointLight actors within 150 cm of a holder's bounds) and counts them per torch;
#   4. play picture (torch_simple_r2_play.png): the play camera as it stands, if it is level and torch 1 and its
#      nearest neighbour (200-900 cm away) both fit the frame with a clear sightline; otherwise the pawn moves in X and
#      Y only to a level point that frames both (logged);
#   5. close picture (torch_simple_r2_close.png): torch 1 from 200-300 cm, level, pawn moved in X and Y only;
#   6. play ends; torch_simple_r2_result.txt is written.
#
# WALLS: the wall height is a test setting. The pictures show the geometry as it stands and give no verdict.
# "NOT RUN" = an operation was not available. "ERROR" = an operation failed. Logging only; no verdict in this file.
import math
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "torch_simple_r2_result.txt")
SHOT_SUB = os.path.join("Screenshots", "T004", "pictures")
PLAY_NAME = "torch_simple_r2_play.png"
CLOSE_NAME = "torch_simple_r2_close.png"
SHOT_W = 1920
SHOT_H = 1080
DISTS = [200.0, 250.0, 300.0]
WIDE_DISTS = [400.0, 500.0, 600.0, 700.0, 800.0, 900.0, 1000.0, 1100.0, 1200.0]
TRACE_CAM = (800.0, 1600.0)
VFIT_MARGIN_DEG = 2.0
HFIT_MARGIN_DEG = 3.0
LEVEL_TOL_DEG = 0.5
PAIR_MIN_CM = 200.0
PAIR_MAX_CM = 900.0
NEAR_TORCH_CM = 150.0
SIGHT_END_CM = 15.0
XY_TOL_CM = 2.0
AIM_TRIES = 4
SETTLE_FRAMES = 3
AIM_WAIT_S = 0.4
STABLE_FRAMES = 2
FILE_TIMEOUT_S = 12.0
START_DELAY_S = 1.0
PLAY_READY_TIMEOUT_S = 15.0
PLAY_SETTLE_S = 3.0
PLAY_AFTER_SHOT_S = 0.3
PLAY_END_TIMEOUT_S = 8.0
PRE_SHOT_S = 0.5
PNG_SIG = b"\x89PNG\r\n\x1a\n"
TORCH_MARK = "Torch_wall_plate"

lines = []
state = {"done": False, "dir": "", "gen": None, "handle": None, "t0": 0.0, "busy": False, "eye": None}
errors = [0]
ACCESS = {}


def log(msg):
    lines.append("[%6.1f s] %s" % (time.time() - state["t0"], str(msg)))
    unreal.log("[DDSIMPLE2] " + str(msg))


def error(msg):
    errors[0] += 1
    log("ERROR " + str(msg))


def write_files():
    try:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as ex:
        unreal.log("[DDSIMPLE2] could not write %s: %s" % (OUT, ex))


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


# ---------- camera and traces (read only, except the pawn move in aim) ----------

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


def sight(world, pawn, cp, c):
    # True = clear, False = blocked, None = NOT RUN (the binding returns a boolean only, so the hit cannot be read).
    dv = (cp[0] - c[0], cp[1] - c[1], cp[2] - c[2])
    L = math.sqrt(dv[0] ** 2 + dv[1] ** 2 + dv[2] ** 2)
    if L < 1.0:
        return None
    end = (c[0] + dv[0] / L * SIGHT_END_CM, c[1] + dv[1] / L * SIGHT_END_CM, c[2] + dv[2] / L * SIGHT_END_CM)
    ok, hit = hit_of(trace(world, cp, end, [pawn]))
    if not ok:
        return True
    if hit is None:
        ACCESS.setdefault("sightline", "trace is boolean only: NOT RUN (sightline not read)")
        return None
    return False


def vertical_half_fov(hfov):
    return math.degrees(math.atan(math.tan(math.radians(hfov / 2.0)) * SHOT_H / SHOT_W))


def box_corners(c, e):
    out = []
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                out.append((c[0] + sx * e[0], c[1] + sy * e[1], c[2] + sz * e[2]))
    return out


def fits_frame(cp, yaw, pts, hfov, half_v):
    for p in pts:
        dx = p[0] - cp[0]
        dy = p[1] - cp[1]
        dz = p[2] - cp[2]
        horiz = math.hypot(dx, dy)
        if horiz < 1.0:
            return False
        rel = wrap(math.degrees(math.atan2(dy, dx)) - yaw)
        if abs(rel) > hfov / 2.0 - HFIT_MARGIN_DEG:
            return False
        if abs(math.degrees(math.atan2(dz, horiz))) > half_v - VFIT_MARGIN_DEG:
            return False
    return True


# ---------- finding the torches, logging parts, materials and lights ----------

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


def component_names(a):
    try:
        return ", ".join(sorted(str(c.get_name()) for c in a.get_components_by_class(unreal.SceneComponent)))
    except Exception as ex:
        return "NOT RUN (%s)" % last_line(ex)


def is_part(name):
    return name == "TorchFlame" or name == "TorchRoot" or name.startswith("Torch_")


def part_rows(holder):
    try:
        comps = list(holder.get_components_by_class(unreal.SceneComponent))
    except Exception as ex:
        return None, last_line(ex)
    rows = []
    for c in sorted(comps, key=lambda x: str(x.get_name())):
        name = str(c.get_name())
        if not is_part(name):
            continue
        mesh = ""
        try:
            if isinstance(c, unreal.StaticMeshComponent):
                mesh = name_of(c.get_editor_property("static_mesh"))
        except Exception as ex:
            mesh = "NOT RUN (%s)" % last_line(ex)
        try:
            n = int(c.get_num_materials())
        except Exception:
            n = 0
        slots = []
        for i in range(n):
            try:
                m = c.get_material(i)
            except Exception as ex:
                slots.append((i, "NOT RUN (%s)" % last_line(ex), ""))
                continue
            parent = ""
            if m is not None:
                try:
                    parent = name_of(m.get_editor_property("parent"))
                except Exception:
                    parent = "unreadable"
            slots.append((i, name_of(m), parent))
        rows.append((name, class_name(c), mesh, n, slots))
    return rows, ""


def summarise_parts(holders):
    sigs = {}
    order = []
    for k, h in enumerate(holders):
        rows, err = part_rows(h)
        if rows is None:
            log("INFO TORCH %d parts not read: %s" % (k + 1, err))
            continue
        bits = []
        for name, cls, mesh, n, slots in rows:
            slot_bits = ["slot%d=%s<%s>" % (i, m, p) for i, m, p in slots]
            bits.append("%s[%s]{%s}" % (name, mesh, ", ".join(slot_bits)))
        sig = " | ".join(bits)
        if sig not in sigs:
            sigs[sig] = 0
            order.append(sig)
        sigs[sig] += 1
        if k == 0:
            c, e = holder_centre(h)
            log("INFO TORCH 1 (%s) components: %s" % (name_of(h), component_names(h)))
            log("INFO TORCH 1 bounds centre %s, half-extent (%.1f, %.1f, %.1f)" % (loc_text(c), e[0], e[1], e[2]))
            for name, cls, mesh, n, slots in rows:
                mesh_txt = (" | mesh = %s" % mesh) if mesh else ""
                log("INFO TORCH 1 PART %s (%s)%s; material slots %d" % (name, cls, mesh_txt, n))
                for i, m, p in slots:
                    log("INFO TORCH 1   %s slot %d = %s | parent = %s" % (name, i, m, p))
    log("INFO torch parts: %d torches read; distinct part signatures: %d" % (len(holders), len(order)))
    for sig in order:
        log("INFO %d torch(es) share this signature: %s" % (sigs[sig], sig))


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


def light_visible(L):
    try:
        return bool(L.is_visible())
    except Exception as ex:
        ACCESS.setdefault("is_visible() failed", last_line(ex))
        return None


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


def box_distance(p, c, e):
    d = 0.0
    for i in range(3):
        over = max(0.0, abs(p[i] - c[i]) - e[i])
        d += over * over
    return math.sqrt(d)


def find_lights(world, holders):
    # Read only. Each PointLight within NEAR_TORCH_CM of a holder's bounds is matched to the nearest holder.
    boxes = []
    for k, h in enumerate(holders):
        c, e = holder_centre(h)
        boxes.append(("TORCH %d (%s)" % (k + 1, name_of(h)), c, e))
    try:
        actors = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PointLight))
    except Exception as ex:
        error("point light actors not listed: %s" % last_line(ex))
        return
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
    per = {}
    for label, c, e in boxes:
        per[label] = 0
    for label, d, a, L in matched:
        per[label] += 1
    counts = list(per.values()) or [0]
    log("INFO point light actors in the play world: %d; with a PointLightComponent: %d; within %.0f cm of a torch holder: %d"
        % (len(actors), with_comp, NEAR_TORCH_CM, len(matched)))
    log("INFO torch lights per torch: min %d, max %d; torches with no light: %d of %d"
        % (min(counts), max(counts), sum(1 for v in counts if v == 0), len(counts)))
    shown = 0
    for label, d, a, L in matched:
        if label.startswith("TORCH 1 ") and shown < 2:
            log("INFO %s LIGHT actor %s (%s), %.1f cm from the holder bounds: %s"
                % (label, name_of(a), class_name(a), d, light_text(L)))
            shown += 1


# ---------- frame choice (read only) ----------

def pair_for(h1, holders):
    # Torch 1 and the nearest other torch 200-900 cm away.
    c1, e1 = holder_centre(h1)
    best = None
    for h in holders:
        if name_of(h) == name_of(h1):
            continue
        c2, e2 = holder_centre(h)
        d2 = math.hypot(c2[0] - c1[0], c2[1] - c1[1])
        if PAIR_MIN_CM <= d2 <= PAIR_MAX_CM and (best is None or d2 < best[0]):
            best = (d2, h, c2, e2)
    if best is None:
        return None
    d2, h2, c2, e2 = best
    return h2, c1, e1, c2, e2, d2


def frame_as_it_stands(world, pawn, h1, holders, hfov):
    # The play camera as it is now: only accepted if level, and both torches fit with a clear sightline.
    cam, rot_v, fov = view_of(pawn)
    if abs(rot_v[0]) > LEVEL_TOL_DEG:
        return False, "camera pitch %.2f is not level" % rot_v[0]
    pr = pair_for(h1, holders)
    if pr is None:
        return False, "no second torch %.0f-%.0f cm from torch 1" % (PAIR_MIN_CM, PAIR_MAX_CM)
    h2, c1, e1, c2, e2, d2 = pr
    pts = box_corners(c1, e1) + box_corners(c2, e2)
    if not fits_frame(cam, rot_v[1], pts, fov, vertical_half_fov(fov)):
        return False, "both torches' bounds are not inside the frame"
    s1 = sight(world, pawn, cam, c1)
    s2 = sight(world, pawn, cam, c2)
    if s1 is False or s2 is False:
        return False, "sightline blocked to a torch centre"
    sight_txt = "clear sightline to each" if (s1 is True and s2 is True) else "sightline NOT RUN (boolean trace only)"
    return True, "level; both torches inside the frame; %s; torch 2 is %.0f cm from torch 1 (%s)" % (
        sight_txt, d2, name_of(h2))


def pick_wide(world, pawn, holders, h1, eye, hfov):
    pr = pair_for(h1, holders)
    if pr is None:
        return None, "no second torch %.0f-%.0f cm from torch 1" % (PAIR_MIN_CM, PAIR_MAX_CM)
    h2, c1, e1, c2, e2, d2 = pr
    mid = ((c1[0] + c2[0]) / 2.0, (c1[1] + c2[1]) / 2.0, (c1[2] + c2[2]) / 2.0)
    pts = box_corners(c1, e1) + box_corners(c2, e2)
    half_v = vertical_half_fov(hfov)
    base = math.degrees(math.atan2(TRACE_CAM[1] - mid[1], TRACE_CAM[0] - mid[0]))
    for D in WIDE_DISTS:
        for k in range(24):
            bear = base + k * 15.0
            br = math.radians(bear)
            cp = (mid[0] + D * math.cos(br), mid[1] + D * math.sin(br), eye)
            yaw = math.degrees(math.atan2(mid[1] - cp[1], mid[0] - cp[0]))
            if not fits_frame(cp, yaw, pts, hfov, half_v):
                continue
            if sight(world, pawn, cp, c1) is False or sight(world, pawn, cp, c2) is False:
                continue
            return (cp, yaw, "level; both torches' bounds inside the frame; %.0f cm from the midpoint, bearing %.0f; "
                             "torch 2 is %.0f cm from torch 1 (%s)" % (D, bear, d2, name_of(h2))), "ok"
    return None, "no camera point 400-1200 cm from the midpoint frames both torches"


def pick_close(world, pawn, holder, tgt, top_z, hfov, eye):
    # Level, at the play camera's own eye height, nearest distance in DISTS at which the top of the torch is inside the
    # frame, with a clear sightline (the torch's parts have no collision).
    half_v = vertical_half_fov(hfov)
    base = math.degrees(math.atan2(TRACE_CAM[1] - tgt[1], TRACE_CAM[0] - tgt[0]))
    for d in DISTS:
        top_angle = math.degrees(math.atan2(top_z - eye, d))
        fit = "top of the torch %.1f deg above level, frame half-height %.1f deg" % (top_angle, half_v)
        if top_angle > half_v - VFIT_MARGIN_DEG:
            log("INFO close: distance %.0f cm; %s; does not fit" % (d, fit))
            continue
        for k in range(12):
            br = math.radians(base + k * 30.0)
            cp = (tgt[0] + d * math.cos(br), tgt[1] + d * math.sin(br), eye)
            yaw = math.degrees(math.atan2(tgt[1] - cp[1], tgt[0] - cp[0]))
            s = sight(world, pawn, cp, tgt)
            if s is False:
                continue
            txt = "clear sightline" if s is True else "sightline NOT RUN (boolean trace only; first point that fits)"
            return cp, yaw, "level; %s; %.0f cm, bearing %.0f; %s" % (txt, d, base + k * 30.0, fit)
    return None


# ---------- camera placement (moves the pawn in X and Y only) ----------

def aim(cam_target, yaw):
    for attempt in range(AIM_TRIES):
        world, pc, pawn = play_controller()
        if pawn is None:
            raise RuntimeError("no pawn in the play world")
        if pc is not None:
            pc.set_control_rotation(rot(0.0, yaw))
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
    log("INFO aim final: camera %s; pitch %.2f yaw %.2f (wanted yaw %.2f); FOV %.2f; X/Y miss %.1f cm"
        % (loc_text(cam), rot_v[0], rot_v[1], yaw, fov, miss))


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
    world, pc, pawn = play_controller()
    if world is None or pawn is None:
        error("pawn or world lost after settle; NOT RUN")
        end_play()
        yield from wait_edit()
        write_files()
        return
    try:
        cam0, rot0, fov0 = view_of(pawn)
        state["eye"] = cam0[2]
        p0 = pawn.get_actor_location()
        log("INFO play camera before any move: pawn %s; camera %s; pitch %.2f yaw %.2f; FOV %.2f; eye height %.1f (used as is)"
            % (loc_text((p0.x, p0.y, p0.z)), loc_text(cam0), rot0[0], rot0[1], fov0, cam0[2]))
    except Exception:
        error("camera not read before the move: " + last_line(traceback.format_exc()))
        end_play()
        yield from wait_edit()
        write_files()
        return

    try:
        world, pc, pawn = play_controller()
        holders = find_torches(world)
        log("INFO torch holders with a Torch_wall_plate component: %d" % len(holders))
        summarise_parts(holders)
        find_lights(world, holders)
        write_files()
        if not holders:
            error("no torch holder with a Torch_wall_plate component in the play world; pictures NOT RUN")
        else:
            h1 = holders[0]
            tgt, ext = holder_centre(h1)
            top_z = tgt[2] + ext[2]
            eye = state["eye"]
            fov = fov0

            # Play picture: the play camera as it stands, or moved in X and Y only if it does not frame both torches.
            wide = None
            ok, txt = frame_as_it_stands(world, pawn, h1, holders, fov)
            if ok:
                log("INFO play picture from the play camera as it stands: %s" % txt)
            else:
                log("INFO play camera as it stands does not frame both torches: %s" % txt)
                wide, wtxt = pick_wide(world, pawn, holders, h1, eye, fov)
                if wide is None:
                    error("play picture: %s; NOT RUN" % wtxt)
                else:
                    wcp, wyaw, wstatus = wide
                    log("INFO play camera point %s, yaw %.2f; %s" % (loc_text(wcp), wyaw, wstatus))
                    yield from aim(wcp, wyaw)
                    txt = "moved in X/Y to a level point; " + wstatus
            if ok or wide is not None:
                yield from take_picture(PLAY_NAME, "play picture, both torches (torch 1 and its nearest neighbour)")

            # Close picture of torch 1.
            pick = pick_close(world, pawn, h1, tgt, top_z, fov, eye)
            if pick is None:
                error("no level camera point 200-300 cm from torch 1 that fits the frame; close picture NOT RUN")
            else:
                cp, yaw_c, status = pick
                log("INFO close camera point %s, yaw %.2f; %s" % (loc_text(cp), yaw_c, status))
                yield from aim(cp, yaw_c)
                yield from take_picture(CLOSE_NAME, "close picture of torch 1")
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
    log("INFO torch simple-r2 test registered; the wrapper's hold closes the editor after 45 s")
except Exception:
    error("setup raised: " + last_line(traceback.format_exc()))
    write_files()
