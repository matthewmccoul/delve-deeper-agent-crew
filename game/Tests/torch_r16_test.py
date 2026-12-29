# T004 torch round 16 (task T004-sw-torch-r16; author: development-software-engineer).
# Runtime test in the real editor, Play-in-Editor only. It changes no asset, no level actor and no code.
# It moves the pawn in X and Y only; its height is left as the game sets it (the play camera's eye was 164.2 cm in
# r15, not the 110 cm test setting; the camera height is logged and used as is). In play only it switches the torch
# point lights, and then the torch flame meshes, off and on again. Nothing is saved to any asset.
#
#   1. begins play, finds the pawn, reads the play camera (its eye height is measured here and used as is);
#   2. Content Browser: a Python probe only (NOT RUN: no minimise call is known in this binding);
#   3. finds every torch holder (the actor with a TorchHead component); logs torch 1's parts in full, then a summary of
#      every torch's parts (mesh, material and parent per slot) and how many torches share each signature;
#   4. finds the torch point lights (PointLight actors within 150 cm of a holder's bounds) and counts them per torch;
#   5. close camera on torch 1 (200-300 cm, level, clear sightline, top of the torch in frame): three pictures in a row
#      with the lights ON (torch_r16_close_lighton.png, torch_r16_flame_2.png, torch_r16_flame_3.png);
#   6. wide camera with two torches (torch 1 and the nearest other torch 200-900 cm away): torch_r16_play_lighton.png;
#   7. torch point lights OFF, held every frame: wide torch_r16_play_lightoff.png, then close
#      torch_r16_close_lightoff.png;
#   8. every TorchFlame mesh hidden as well, held: close torch_r16_close_lightoff_noflame.png (checks where the warm
#      glow on the walls comes from; the flame mesh is hidden in play only);
#   9. everything restored, play ended, torch_r16_test_result.txt written.
#
# Every picture's camera position and file time are logged. The result file is written at each picture.
# WALLS: the wall height is a test setting. The pictures show the geometry as it stands and give no verdict.
# "NOT RUN" = an operation was not available. "ERROR" = an operation failed. Logging only; no verdict in this file.
import math
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
# AMBIENT_OFF = True: a measurement variant (play only, held every frame). The level's DirectionalLight and SkyLight
# are set to intensity 0 in the play world, so the torch lights are the only light left. Nothing is saved to any asset.
# AMBIENT_OFF = False is the r16 run as first made (files torch_r16_*). True writes torch_r16_amb2_* files
# (the third run: 3 s settle before each lights-off picture; the earlier variant wrote torch_r16_amb_*).
AMBIENT_OFF = True
PFX = "torch_r16_amb2_" if AMBIENT_OFF else "torch_r16_"
OUT = os.path.join(HERE, PFX + "test_result.txt")
SHOT_SUB = os.path.join("Screenshots", "T004", "pictures")
SHOT_W = 1920
SHOT_H = 1080
DISTS = [200.0, 250.0, 300.0]
WIDE_DISTS = [400.0, 500.0, 600.0, 700.0, 800.0, 900.0, 1000.0, 1100.0, 1200.0]
TRACE_CAM = (800.0, 1600.0)
VFIT_MARGIN_DEG = 2.0
HFIT_MARGIN_DEG = 3.0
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
# Lights-off pictures wait longer: the first ambient-off run still showed a warm wash about one second after the switch.
OFF_SETTLE_S = 3.0
PNG_SIG = b"\x89PNG\r\n\x1a\n"
FIXED_PARTS = ("TorchShaft", "TorchHead", "TorchFlame", "TorchRoot")
CLOSE_SHOTS = [PFX + "close_lighton.png", PFX + "flame_2.png", PFX + "flame_3.png"]
PLAY_ON = PFX + "play_lighton.png"
PLAY_OFF = PFX + "play_lightoff.png"
CLOSE_OFF = PFX + "close_lightoff.png"
CLOSE_OFF_NOFLAME = PFX + "close_lightoff_noflame.png"

lines = []
state = {"done": False, "dir": "", "gen": None, "handle": None, "t0": 0.0, "busy": False,
         "hold": None, "eye": None, "holders": []}
errors = [0]
ACCESS = {}
HOLD_ERR = {}


def log(msg):
    lines.append("[%6.1f s] %s" % (time.time() - state["t0"], str(msg)))
    unreal.log("[DDTORCH16] " + str(msg))


def error(msg):
    errors[0] += 1
    log("ERROR " + str(msg))


def write_files():
    try:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as ex:
        unreal.log("[DDTORCH16] could not write %s: %s" % (OUT, ex))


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


def set_vis(obj, on):
    try:
        obj.set_visibility(on, False)
    except TypeError:
        obj.set_visibility(on)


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


def hit_actor_name(hit):
    try:
        a = hit.get_actor()
        return a.get_name() if a is not None else "none"
    except Exception:
        return "unreadable"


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
        if any(str(c.get_name()) == "TorchHead" for c in comps):
            found.append(a)
    return found


def component_names(a):
    try:
        return ", ".join(sorted(str(c.get_name()) for c in a.get_components_by_class(unreal.SceneComponent)))
    except Exception as ex:
        return "NOT RUN (%s)" % last_line(ex)


def is_part(name):
    return name in FIXED_PARTS or name.startswith("TorchPart")


def part_rows(holder):
    # Every torch part: name, class, static mesh (where there is one), and each material slot with its parent.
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


def probe_browser():
    names = sorted(n for n in dir(unreal) if "ContentBrowser" in n or "TabManager" in n or "EditorTab" in n)
    log("INFO Content Browser: Python names seen: %s" % (", ".join(names[:12]) if names else "none"))
    log("INFO Content Browser minimise: NOT RUN (no Python call to minimise or close an editor tab was found; see report)")


ACCESS_KEYS = {}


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


def box_distance(p, c, e):
    d = 0.0
    for i in range(3):
        over = max(0.0, abs(p[i] - c[i]) - e[i])
        d += over * over
    return math.sqrt(d)


def find_lights(world, holders):
    # The torch light is a separate PointLight actor. Each PointLight within NEAR_TORCH_CM of a holder's bounds is
    # matched to the nearest holder. Read only.
    boxes = []
    for k, h in enumerate(holders):
        c, e = holder_centre(h)
        boxes.append(("TORCH %d (%s)" % (k + 1, name_of(h)), c, e))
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
    return matched


def set_flames(holders, on):
    # Play-only: the TorchFlame mesh of every torch is hidden or shown again.
    n = 0
    for h in holders:
        try:
            comps = list(h.get_components_by_class(unreal.SceneComponent))
        except Exception:
            continue
        for c in comps:
            if str(c.get_name()) == "TorchFlame":
                try:
                    set_vis(c, on)
                    n += 1
                except Exception as ex:
                    HOLD_ERR.setdefault("flame visibility", last_line(ex))
    log("INFO TorchFlame meshes %s in play: %d" % ("shown again" if on else "hidden", n))


# ---------- camera points (read only) ----------

def pick_close(world, pawn, holder, tgt, top_z, hfov, eye):
    # Level camera at the play camera's own eye height, nearest distance in DISTS at which the top of the torch lies
    # inside the frame, with a clear sightline (the torch's parts have no collision).
    half_v = vertical_half_fov(hfov)
    base = math.degrees(math.atan2(TRACE_CAM[1] - tgt[1], TRACE_CAM[0] - tgt[0]))
    holder_name = name_of(holder)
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
            ok, hit = hit_of(trace(world, cp, tgt, [pawn]))
            if not ok:
                return cp, yaw, "level; no blocking hit to the torch (%.0f cm, bearing %.0f); %s" % (d, base + k * 30.0, fit)
            if hit is not None and hit_actor_name(hit) == holder_name:
                return cp, yaw, "level; first hit is the torch (%.0f cm, bearing %.0f); %s" % (d, base + k * 30.0, fit)
            if hit is None:
                # The binding gives a boolean only (r15): the sightline cannot be checked. Accept the first point that
                # fits the frame and say so in the log; the pictures show any occlusion.
                ACCESS.setdefault("sightline", "trace is boolean only: NOT RUN (first point that fits the frame used)")
                return cp, yaw, "level; sightline NOT RUN (trace is boolean only; first point that fits); %.0f cm, bearing %.0f; %s" % (d, base + k * 30.0, fit)
    return None


def pick_wide(world, pawn, holders, h1, eye, hfov):
    # Two torches in one frame: torch 1 and the nearest other torch 200-900 cm away. Level, at the play camera's eye
    # height, yaw towards the midpoint. Every corner of both torches' bounds must lie inside the frame, and the
    # sightline to each torch's centre must be clear (15 cm short of the centre).
    c1, e1 = holder_centre(h1)
    other = None
    for h in holders:
        if name_of(h) == name_of(h1):
            continue
        c2, e2 = holder_centre(h)
        d2 = math.hypot(c2[0] - c1[0], c2[1] - c1[1])
        if PAIR_MIN_CM <= d2 <= PAIR_MAX_CM and (other is None or d2 < other[0]):
            other = (d2, h, c2, e2)
    if other is None:
        return None, "no second torch %.0f-%.0f cm from torch 1" % (PAIR_MIN_CM, PAIR_MAX_CM)
    d2, h2, c2, e2 = other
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
            blocked = False
            unknown = 0
            for c in (c1, c2):
                dv = (cp[0] - c[0], cp[1] - c[1], cp[2] - c[2])
                L = math.sqrt(dv[0] ** 2 + dv[1] ** 2 + dv[2] ** 2)
                end = (c[0] + dv[0] / L * SIGHT_END_CM, c[1] + dv[1] / L * SIGHT_END_CM, c[2] + dv[2] / L * SIGHT_END_CM)
                ok, hit = hit_of(trace(world, cp, end, [pawn]))
                if ok and hit is None:
                    unknown += 1
                    ACCESS.setdefault("sightline", "trace is boolean only: NOT RUN (first point that fits the frame used)")
                elif ok:
                    blocked = True
                    break
            if blocked:
                continue
            sight = "clear sightline to each" if unknown == 0 else "sightline NOT RUN for %d of 2 (trace is boolean only)" % unknown
            return cp, yaw, ("level; both torches' bounds inside the frame; %s; %.0f cm from the midpoint, "
                             "bearing %.0f; torch 2 is %.0f cm from torch 1 (%s)" % (sight, D, bear, d2, name_of(h2)))
    return None, "no camera point 400-1200 cm from the midpoint frames both torches with a clear sightline"


# ---------- camera placement (moves the pawn in X and Y only) ----------

def aim(cam_target, yaw):
    # The pawn moves by the camera's X/Y miss, and its height is left alone (the floor holds it). Up to AIM_TRIES.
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
        log("INFO aim %d: camera %s; wanted X/Y (%.1f, %.1f); X/Y miss %.1f cm" % (attempt + 1, loc_text(cam), cam_target[0], cam_target[1], miss))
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
    return cam, rot_v, fov, miss


# ---------- pictures and light state ----------

def light_summary(light_comps, label):
    off = 0
    for L in light_comps:
        try:
            if light_intensity(L) <= 0.0001 and light_visible(L) is False:
                off += 1
        except Exception as ex:
            HOLD_ERR.setdefault("readback " + name_of(L), last_line(ex))
    log("INFO %s: %d of %d torch lights read back at intensity 0 and not visible" % (label, off, len(light_comps)))


def hold_off(light_comps):
    # Play-only. The torch flicker sets intensity and visibility every tick, so they are re-applied every frame.
    for L in light_comps:
        try:
            set_light_intensity(L, 0.0)
            set_vis(L, False)
        except Exception as ex:
            HOLD_ERR.setdefault("hold " + name_of(L), last_line(ex))


def set_lights(light_comps, on, saved):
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
    log("INFO light access so far: " + "; ".join("%s = %s" % kv for kv in sorted(ACCESS.items())))
    if HOLD_ERR:
        log("INFO light/flame errors so far (first 5): " + "; ".join("%s: %s" % kv for kv in list(HOLD_ERR.items())[:5]))


# ---------- level ambient lights (AMBIENT_OFF variant only; play world only) ----------

def ambient_actors(world):
    found = []
    for cls, comp_cls, label in ((unreal.DirectionalLight, unreal.DirectionalLightComponent, "DirectionalLight"),
                                 (unreal.SkyLight, unreal.SkyLightComponent, "SkyLight")):
        try:
            acts = unreal.GameplayStatics.get_all_actors_of_class(world, cls)
        except Exception as ex:
            error("ambient %s: actor search failed: %s" % (label, last_line(ex)))
            continue
        for a in acts:
            try:
                comp = a.get_component_by_class(comp_cls)
                found.append((label + " " + a.get_name(), comp))
            except Exception as ex:
                error("ambient %s %s: component not found: %s" % (label, a.get_name(), last_line(ex)))
    return found


def set_ambient(found, value):
    for name, comp in found:
        try:
            comp.set_intensity(value)
        except Exception:
            try:
                comp.set_editor_property("intensity", value)
            except Exception as ex:
                error("ambient %s could not be set to %s: %s" % (name, value, last_line(ex)))


def take_picture(name, label, light_comps=None, settle=PRE_SHOT_S):
    # Settle first: the earlier r16 run showed some pictures with a different framing from the one logged.
    yield from wait_s(settle)
    log("INFO before %s: camera %s" % (name, cam_text()))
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
                    if light_comps is not None:
                        light_summary(light_comps, "state at picture " + name)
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
        log("INFO play camera before any move: pawn %s; camera %s; FOV %.2f; eye height %.1f (used as is)"
            % (loc_text((p0.x, p0.y, p0.z)), loc_text(cam0), fov0, cam0[2]))
    except Exception:
        error("camera not read before the move: " + last_line(traceback.format_exc()))
        end_play()
        yield from wait_edit()
        write_files()
        return

    probe_browser()
    light_comps = []
    holders = []
    try:
        world, pc, pawn = play_controller()
        if AMBIENT_OFF:
            amb = ambient_actors(world)
            for name, comp in amb:
                try:
                    before = comp.get_editor_property("intensity")
                except Exception as ex:
                    before = "read failed (" + last_line(ex) + ")"
                log("INFO ambient %s: intensity %s; set to 0.0 in play only, held (measurement, not a change)" % (name, before))
            log("INFO ambient lights found: %d (DirectionalLight and SkyLight in the play world)" % len(amb))
            set_ambient(amb, 0.0)
            state["amb"] = lambda: set_ambient(amb, 0.0)
        holders = find_torches(world)
        state["holders"] = holders
        log("INFO torch holders with a TorchHead component: %d" % len(holders))
        summarise_parts(holders)
        matched = find_lights(world, holders)
        light_comps = [L for _, _, _, L in matched]
        write_files()
        if not holders:
            error("no torch holder with a TorchHead component in the play world; pictures NOT RUN")
        else:
            fov = fov0
            h1 = holders[0]
            tgt, ext = holder_centre(h1)
            top_z = tgt[2] + ext[2]
            eye = state["eye"]
            pick = pick_close(world, pawn, h1, tgt, top_z, fov, eye)
            if pick is None:
                error("no clear level camera point 200-300 cm from torch 1 that fits the frame; close pictures NOT RUN")
            else:
                cp, yaw_c, status = pick
                log("INFO close camera point %s, yaw %.2f; %s" % (loc_text(cp), yaw_c, status))
                yield from aim(cp, yaw_c)
                for n, name in enumerate(CLOSE_SHOTS):
                    yield from take_picture(name, "close, torch lights ON, frame %d of %d (torch 1)" % (n + 1, len(CLOSE_SHOTS)))

                wide = pick_wide(world, pawn, holders, h1, eye, fov)
                if wide[0] is None:
                    error("wide camera: %s; wide pictures NOT RUN" % wide[1])
                else:
                    wcp, wyaw, wstatus = wide
                    log("INFO wide camera point %s, yaw %.2f; %s" % (loc_text(wcp), wyaw, wstatus))
                    yield from aim(wcp, wyaw)
                    yield from take_picture(PLAY_ON, "wide, torch lights ON, both torches (torch 1 and its nearest neighbour)")

                saved = [0.0 for _ in light_comps]
                set_lights(light_comps, False, saved)
                state["hold"] = lambda: hold_off(light_comps)
                yield from wait_s(0.3)
                light_summary(light_comps, "lights OFF before the pictures")
                if wide[0] is not None:
                    yield from take_picture(PLAY_OFF, "wide, torch lights OFF (switched off in play, held), both torches", light_comps, OFF_SETTLE_S)
                yield from aim(cp, yaw_c)
                yield from take_picture(CLOSE_OFF, "close, torch lights OFF (switched off in play, held), torch 1", light_comps, OFF_SETTLE_S)
                set_flames(holders, False)
                yield from wait_s(0.2)
                yield from take_picture(CLOSE_OFF_NOFLAME, "close, torch lights OFF and every TorchFlame mesh hidden (play only, held), torch 1", light_comps, OFF_SETTLE_S)
                set_flames(holders, True)
                state["hold"] = None
                set_lights(light_comps, True, saved)
                yield from wait_s(0.3)
                light_summary(light_comps, "lights restored ON")
    except Exception:
        error("torch pictures: %s" % last_line(traceback.format_exc()))
        log(traceback.format_exc())

    state["hold"] = None
    state["amb"] = None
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
        a = state.get("amb")
        if a is not None:
            a()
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
    log("INFO torch round 16 registered; the wrapper's hold closes the editor after 45 s")
except Exception:
    error("setup raised: " + last_line(traceback.format_exc()))
    write_files()
