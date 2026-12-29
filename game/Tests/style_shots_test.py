# T003 style, ceiling and overhead pictures (s8). Task T003-qa-shots-s8 (author: development-qa-tester).
# Changes from s7: read-only checks added (step 1 ceiling piece print, step 2 line traces, step 3 shell mesh bounds and
# torch-light centres against the gap rectangle), and two ceiling pictures added (ceiling_b.png, ceiling_entry.png).
# No game value, material, light, collision, mesh or concealment setting is changed by this script.
# Picture cameras stay at z 40 (CD-110); eye height 110 is unchanged (CD-16).
# Builds the floor-1 shell the way shell_checks_test.py does, runs the checks, then takes each picture from a per-frame
# callback (unreal.register_slate_post_tick_callback), one at a time: set the viewport camera, request a high-resolution
# screenshot to an absolute path built from unreal.Paths, and wait until the file exists, starts with the PNG signature
# and keeps the same size over several frames. The editor is closed by this script only after every picture is
# confirmed or has failed.
# orchestration/unreal_hold.py closes the editor 45 s after it starts, whatever this script has done.
# The built floor is left in the level (not cleared) so the frames show it.
# Writes style_shots_s8_result.txt next to this script, and the same text to style_shots_result.txt (CD-108 workaround).
# The last line is: DONE: <n> failure(s).
import math
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "style_shots_s8_result.txt")
OUT_MIRROR = os.path.join(HERE, "style_shots_result.txt")
MAP = "floor1_map.json"
MESS_X = 800.0        # mess_hall = cell (1,2) centre, room 700 wide (floor1_map.json)
MESS_Y = 1600.0
EYE_Z = 110.0         # eye height (CD-16, known limit: not changed)
PIC_Z = 40.0          # picture camera height (CD-110)
PIC_NOTE = "picture camera z %.0f (CD-110); eye height %.0f (CD-16) unchanged" % (PIC_Z, EYE_Z)
GAP_RECT = (1200.0, 1988.0, 2005.0, 3595.0)   # by-eye gap rectangle from s7 overhead.png (brief, CD-112)
MAP_RECT = (1200.0, 2000.0, 2000.0, 3600.0)   # map arithmetic (SIMULATED)
LIGHT_R_SIM = 800.0   # SIMULATED torch-light radius for the CD-113 count (radius NOT read from the lights)
C10_PIECES = 12       # concealment_checks_result.txt C10 line: 12 pieces ...
C10_NAMES = 10        # ... and 10 names
TORCH_LIGHTS_EXPECTED = 128
CEIL_EXPECT_BOTTOM = 60.0
CEIL_EXPECT_TOP = 80.0
SHOT_W = 1920
SHOT_H = 1080
SHOT_SUB = os.path.join("Screenshots", "T003", "s8")
SHELL_TYPES = ["floor", "ceiling", "wall", "torch", "torch_light", "storeroom_door"]
SHELL_CHECK_TYPES = ["floor", "ceiling", "wall", "torch", "storeroom_door"]
CEIL_TOP_Z = 80.0     # ceiling top (build report); used for the overhead height
START_DELAY_S = 3.0   # time after the build before the first picture, so the window settles
SETTLE_TICKS = 5      # frames to let the view draw before each request
STABLE_FRAMES = 3     # frames the file size must stay the same before a picture is confirmed
FILE_TIMEOUT_S = 10.0 # per picture: time allowed for the file to appear
PNG_SIG = b"\x89PNG\r\n\x1a\n"

lines = []
nr_fields = []
fails = 0
_handle = None
_state = {}
_result_written = False


def log(msg):
    lines.append(str(msg))
    unreal.log("[DDSHOTS] " + str(msg))


def log_only(msg):
    # editor log only (long lists); the result file gets a count and the 12 nearest lights instead
    unreal.log("[DDSHOTS] " + str(msg))


def short_exc(ex):
    s = str(ex).strip().splitlines()
    return (s[0] if s else type(ex).__name__)[:160]


def get(label, fn):
    # run one read-only field; on any error the field is NOT RUN and named in the result file
    try:
        return fn()
    except Exception as ex:
        nr_fields.append("%s (%s)" % (label, short_exc(ex)))
        log_only("NOT RUN %s: %s" % (label, short_exc(ex)))
        return "NOT RUN"


def check(name, ok, detail=""):
    global fails
    if not ok:
        fails += 1
    log(("PASS " if ok else "FAIL ") + name + (("  | " + str(detail)) if detail != "" else ""))


def tag_value(actor, prefix):
    for t in actor.tags:
        s = str(t)
        if s.startswith(prefix):
            return s[len(prefix):]
    return None


def tag_or(actor, prefix, default="none"):
    v = tag_value(actor, prefix)
    return v if v is not None else default


def has_tag(actor, name):
    for t in actor.tags:
        if str(t) == name:
            return True
    return False


def dd_type(actor):
    return tag_value(actor, "DDType:")


def level_actors():
    try:
        sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        return list(sub.get_all_level_actors())
    except Exception as ex:
        log("INFO EditorActorSubsystem.get_all_level_actors failed (%s); using EditorLevelLibrary" % ex)
        return list(unreal.EditorLevelLibrary.get_all_level_actors())


def new_shell(before_names):
    cur = level_actors()
    out = dict((t, []) for t in SHELL_TYPES)
    for a in cur:
        t = dd_type(a)
        if t in out and a.get_name() not in before_names:
            out[t].append(a)
    return out


def counts_text(d):
    return " ".join("%s=%d" % (t, len(d.get(t, []))) for t in SHELL_TYPES)


def abs_shot_dir():
    # Build an absolute folder from unreal.Paths (the editor's working directory is its Win64 folder).
    cands = []
    if hasattr(unreal.Paths, "project_saved_dir"):
        cands.append(("project_saved_dir", unreal.Paths.project_saved_dir()))
    cands.append(("project_dir+Saved", os.path.join(unreal.Paths.project_dir(), "Saved")))
    for name, base in cands:
        full = base
        try:
            full = unreal.Paths.convert_relative_path_to_full(base)
        except Exception as ex:
            log("INFO convert_relative_path_to_full not used (%s)" % ex)
        log("INFO unreal.Paths %s raw=%r full=%r" % (name, base, full))
        cand = os.path.normpath(os.path.join(full, SHOT_SUB))
        if os.path.isabs(cand):
            return cand
    raise RuntimeError("no absolute screenshot folder could be built from unreal.Paths")


def set_camera(loc, pitch, yaw):
    v = unreal.Vector(loc[0], loc[1], loc[2])
    r = unreal.Rotator()
    r.pitch = pitch
    r.yaw = yaw
    r.roll = 0.0
    try:
        ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
        ues.set_level_viewport_camera_info(v, r)
        try:
            back = ues.get_level_viewport_camera_info()
        except Exception as ex:
            back = "read-back not available (%s)" % ex
        return "UnrealEditorSubsystem.set_level_viewport_camera_info; readback=%r" % (back,)
    except Exception as ex:
        log("INFO UnrealEditorSubsystem camera set not used (%s); trying EditorLevelLibrary" % ex)
    unreal.EditorLevelLibrary.set_level_viewport_camera_info(v, r)
    return "EditorLevelLibrary.set_level_viewport_camera_info"


def aim_yaw_pitch(src, tgt):
    dx = tgt[0] - src[0]
    dy = tgt[1] - src[1]
    dz = tgt[2] - src[2]
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    return pitch, yaw


def get_world():
    try:
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        if w is not None:
            return w
    except Exception as ex:
        log_only("INFO UnrealEditorSubsystem.get_editor_world not used (%s)" % short_exc(ex))
    return unreal.EditorLevelLibrary.get_editor_world()


# ---------- step 1: ceiling piece print (CD-114), read only ----------

def step1(new):
    ceils = new.get("ceiling", [])
    log("STEP1 ceiling print: %d DDType:ceiling pieces (brief expects 16); expected bottom Z +%.0f, top Z +%.0f"
        % (len(ceils), CEIL_EXPECT_BOTTOM, CEIL_EXPECT_TOP))
    n_game = 0
    n_ed = 0
    n_col = 0
    for a in ceils:
        nm = a.get_name()
        b = get("actor bounds of " + nm, lambda: a.get_actor_bounds(False))
        if isinstance(b, str):
            bounds_txt = "origin=NOT RUN ext=NOT RUN bottom_z=NOT RUN top_z=NOT RUN"
        else:
            o, e = b
            bounds_txt = "origin=(%.1f,%.1f,%.1f) ext=(%.1f,%.1f,%.1f) bottom_z=%.2f top_z=%.2f" % (
                o.x, o.y, o.z, e.x, e.y, e.z, o.z - e.z, o.z + e.z)
        comps = get("static mesh components of " + nm, lambda: a.get_components_by_class(unreal.StaticMeshComponent))
        c = None
        if not isinstance(comps, str) and len(comps) > 0:
            c = comps[0]
        mesh = get("mesh name of " + nm, lambda: c.static_mesh.get_name())
        mat = get("material name of " + nm, lambda: c.get_material(0).get_name())
        hg = get("hidden in game of " + nm, lambda: bool(c.get_editor_property("hidden_in_game")))
        he = get("hidden in editor of " + nm, lambda: bool(a.is_temporarily_hidden_in_editor()))
        cv = get("component visible of " + nm, lambda: bool(c.get_editor_property("visible")))
        mob = get("mobility of " + nm, lambda: str(c.get_editor_property("mobility")))
        sh = get("cast shadow of " + nm, lambda: bool(c.get_editor_property("cast_shadow")))
        col = get("collision enabled of " + nm, lambda: str(c.get_collision_enabled()))
        two = get("two-sided flag of " + nm, lambda: bool(c.get_material(0).get_editor_property("two_sided")))
        ddid = tag_or(a, "DDId:")
        ddh = "yes" if has_tag(a, "DDHidden") else "no"
        if hg is False:
            n_game += 1
        if he is False:
            n_ed += 1
        if isinstance(col, str) and col != "NOT RUN" and "NO_COLLISION" not in col:
            n_col += 1
        log("STEP1 %s mesh=%s material=%s %s hidden_in_game=%s hidden_in_editor=%s component_visible=%s mobility=%s "
            "cast_shadow=%s collision=%s two_sided=%s DDId=%s DDHidden=%s"
            % (nm, mesh, mat, bounds_txt, hg, he, cv, mob, sh, col, two, ddid, ddh))
    log("STEP1 counts of %d ceiling pieces: visible in game=%d; visible in editor=%d; collision on=%d "
        "(NOT RUN values are not counted)" % (len(ceils), n_game, n_ed, n_col))


# ---------- step 2: line traces (CD-114), read only ----------

def hit_text(res):
    if isinstance(res, tuple):
        ok = bool(res[0])
        hit = res[1] if len(res) > 1 else None
    else:
        ok = bool(res)
        hit = None
    if not ok:
        return "no hit"
    if hit is None:
        return "hit flag true; hit struct not readable"
    act = get("hit actor", lambda: hit.get_actor().get_name())
    comp = get("hit component", lambda: hit.get_component().get_name())
    pt = get("hit point", lambda: hit.impact_point)
    if isinstance(pt, str):
        pt_s = "NOT RUN"
    else:
        pt_s = "(%.2f, %.2f, %.2f)" % (pt.x, pt.y, pt.z)
    return "hit actor=%s component=%s point=%s" % (act, comp, pt_s)


def trace_once(world, s, e):
    last = ""
    variants = [("draw_debug_type=NONE, ignore_self=True", True, True),
                ("no draw_debug_type, ignore_self=True", False, True),
                ("no draw_debug_type, no ignore_self", False, False)]
    for label, use_draw, use_ign in variants:
        try:
            kw = dict(world_context_object=world, start=unreal.Vector(s[0], s[1], s[2]),
                      end=unreal.Vector(e[0], e[1], e[2]),
                      trace_channel=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                      trace_complex=False, actors_to_ignore=[])
            if use_draw:
                kw["draw_debug_type"] = unreal.DrawDebugTrace.NONE
            if use_ign:
                kw["ignore_self"] = True
            res = unreal.SystemLibrary.line_trace_single(**kw)
            return label, res
        except Exception as ex:
            last = "%s: %s" % (label, short_exc(ex))
            log_only("INFO trace variant failed: " + last)
    raise RuntimeError("line_trace_single failed in every variant; last " + last)


def step2(world):
    e35 = (800.0 + 200.0 * math.cos(math.radians(35.0)), 1600.0, 40.0 + 200.0 * math.sin(math.radians(35.0)))
    traces = [("T1 straight up", (800.0, 1600.0, 40.0), (800.0, 1600.0, 70.0)),
              ("T2 pitch +35 yaw 0, 200 units", (800.0, 1600.0, 40.0), e35),
              ("T3 straight up", (1600.0, 1200.0, 40.0), (1600.0, 1200.0, 70.0))]
    for nm, s, e in traces:
        try:
            variant, res = trace_once(world, s, e)
            log("STEP2 %s from (%.2f, %.2f, %.2f) to (%.2f, %.2f, %.2f) API unreal.SystemLibrary.line_trace_single "
                "variant [%s]: %s" % (nm, s[0], s[1], s[2], e[0], e[1], e[2], variant, hit_text(res)))
        except Exception as ex:
            nr_fields.append("%s (%s)" % (nm, short_exc(ex)))
            log("STEP2 %s NOT RUN: %s" % (nm, short_exc(ex)))
    log("STEP2 note: a trace hit shows what the trace touched; it does not show whether a piece is drawn")


# ---------- step 3: shell mesh bounds and torch-light centres (CD-113), read only ----------

def has_light_component(a):
    for c in a.get_components_by_class(unreal.SceneComponent):
        if "light" in str(c.get_class().get_name()).lower():
            return True
    return False


def bounds_of(c):
    try:
        return c.bounds
    except Exception:
        return c.get_editor_property("bounds")


def mesh_rects(a):
    out = []
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        b = bounds_of(c)
        o = b.origin
        e = b.box_extent
        out.append((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y))
    return out


def rect_overlap(r, g):
    w = min(r[1], g[1]) - max(r[0], g[0])
    h = min(r[3], g[3]) - max(r[2], g[2])
    if w <= 0 or h <= 0:
        return 0.0
    return w * h


def step3(new):
    g = GAP_RECT
    m = MAP_RECT
    log("STEP3 by-eye gap rect X %.0f-%.0f Y %.0f-%.0f (s7 overhead.png); map arithmetic (SIMULATED) X %.0f-%.0f Y %.0f-%.0f"
        % (g[0], g[1], g[2], g[3], m[0], m[1], m[2], m[3]))
    # (a) shell mesh bounds, skipping actors with a light component
    checked = 0
    skipped = 0
    by_eye = []
    by_map = []
    for t in SHELL_CHECK_TYPES:
        for a in new.get(t, []):
            nm = a.get_name()
            try:
                if has_light_component(a):
                    skipped += 1
                    log_only("STEP3a skipped (has light component): %s type=%s" % (nm, t))
                    continue
                rects = mesh_rects(a)
            except Exception as ex:
                nr_fields.append("mesh bounds of " + nm + " (" + short_exc(ex) + ")")
                log_only("STEP3a NOT RUN mesh bounds of %s: %s" % (nm, short_exc(ex)))
                continue
            checked += 1
            ar = max([rect_overlap(r, g) for r in rects] or [0.0])
            am = max([rect_overlap(r, m) for r in rects] or [0.0])
            if ar > 0:
                by_eye.append((t, nm, ar, rects))
            if am > 0:
                by_map.append((t, nm, am, rects))
    log("STEP3a shell actors checked with mesh bounds=%d; skipped (light component)=%d; types %s"
        % (checked, skipped, ",".join(SHELL_CHECK_TYPES)))
    for t, nm, ar, rects in by_eye:
        log("STEP3a overlap by-eye: type=%s name=%s area=%.0f rects=%s" % (t, nm, ar, rects))
    names_e = sorted(set(x[1] for x in by_eye))
    log("STEP3a count with mesh bounds overlapping by-eye gap rect (area > 0)=%d (C10 says %d pieces, %d names); names=%s"
        % (len(by_eye), C10_PIECES, C10_NAMES, ", ".join(names_e) if names_e else "none"))
    names_m = sorted(set(x[1] for x in by_map))
    log("STEP3a count overlapping map-arithmetic rect (SIMULATED)=%d; names=%s"
        % (len(by_map), ", ".join(names_m) if names_m else "none"))
    # (b) torch-light centres
    lights = new.get("torch_light", [])
    rows = []
    n_in = 0
    n_sim = 0
    for a in lights:
        nm = a.get_name()
        p = a.get_actor_location()
        dx = max(g[0] - p.x, 0.0, p.x - g[1])
        dy = max(g[2] - p.y, 0.0, p.y - g[3])
        d = math.hypot(dx, dy)
        inside = (dx == 0.0 and dy == 0.0)
        par = get("attach parent of " + nm, lambda: a.get_attach_parent_actor())
        if isinstance(par, str):
            pn, pt, pid = "NOT RUN", "NOT RUN", "NOT RUN"
        elif par is None:
            pn, pt, pid = "none", "none", "none"
        else:
            pn = par.get_name()
            pt = dd_type(par) or "none"
            pid = tag_or(par, "DDId:")
        if inside:
            n_in += 1
        if d < LIGHT_R_SIM:
            n_sim += 1
        txt = ("%s X=%.2f Y=%.2f Z=%.2f dist2d_to_gap=%.2f inside_gap=%s attach_parent=%s parent_DDType=%s parent_DDId=%s"
               % (nm, p.x, p.y, p.z, d, "yes" if inside else "no", pn, pt, pid))
        rows.append((d, txt))
        log_only("STEP3b " + txt)
    log("STEP3b torch_light total=%d (brief expects %d); centre inside by-eye gap rect=%d; "
        "SIMULATED lights with 2D distance < %.0f to the gap rect=%d (radius not read from the lights)"
        % (len(lights), TORCH_LIGHTS_EXPECTED, n_in, LIGHT_R_SIM, n_sim))
    for i, (d, txt) in enumerate(sorted(rows, key=lambda r: r[0])[:12]):
        log("STEP3b nearest %d: %s" % (i + 1, txt))
    # (c) one line of numbers for CD-113
    log("STEP3c numbers: light centres inside gap=%d; shell mesh-bounds overlaps by-eye=%d (C10 says %d pieces); "
        "SIMULATED light-radius (%.0f) overlaps=%d; CD-113 is a SIMULATED hypothesis, these numbers are its test"
        % (n_in, len(by_eye), C10_PIECES, LIGHT_R_SIM, n_sim))


# ---------- pictures ----------

def overhead_pose(new):
    pts = []
    for t in SHELL_TYPES:
        for a in new.get(t, []):
            p = a.get_actor_location()
            pts.append((p.x, p.y, p.z))
    if not pts:
        return None
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    zs = [p[2] for p in pts]
    ext_x = (max(xs) - min(xs)) + 400.0
    ext_y = (max(ys) - min(ys)) + 400.0
    cx = (max(xs) + min(xs)) / 2.0
    cy = (max(ys) + min(ys)) / 2.0
    top = max(CEIL_TOP_Z, max(zs))
    h = max(0.6 * ext_x, 1.0 * ext_y)
    return (cx, cy, top + h), ext_x, ext_y, h, len(pts)


def build_shots(new):
    shots = []
    # 1 floor: mess_hall floor from a picture camera at z 40 (CD-110)
    shots.append(dict(name="floor.png", cam=(MESS_X, MESS_Y, PIC_Z), pitch=-40.0, yaw=0.0,
                      desc="mess_hall floor from a picture camera at z 40 (CD-110)", note=PIC_NOTE))
    # 2 wall with gap: aimed at the e03 gap centre (1200, 1600, 35)
    gap_cam = (850.0, 1600.0, PIC_Z)
    gap_tgt = (1200.0, 1600.0, 35.0)
    p2, y2 = aim_yaw_pitch(gap_cam, gap_tgt)
    shots.append(dict(name="wall_gap.png", cam=gap_cam, pitch=p2, yaw=y2,
                      desc="mess_hall +X wall with the e03 gap, aimed at (1200,1600,35)", note=PIC_NOTE))
    # 3 ceiling underside: camera at z 40, pitch +35 (looking up), yaw 0
    shots.append(dict(name="ceiling.png", cam=(MESS_X, MESS_Y, PIC_Z), pitch=35.0, yaw=0.0,
                      desc="mess_hall ceiling, looking up from z 40 at (800,1600), pitch +35 yaw 0", note=PIC_NOTE))
    # 4 ceiling_b: steeper look-up, yaw 90 (mandatory shot, s8)
    shots.append(dict(name="ceiling_b.png", cam=(MESS_X, MESS_Y, PIC_Z), pitch=55.0, yaw=90.0,
                      desc="mess_hall ceiling, looking up from z 40 at (800,1600), pitch +55 yaw 90", note=PIC_NOTE))
    # 5 ceiling_entry: entry hall (X 1250-1950, Y 450-1950), camera at (1600,1200,40), pitch +35 yaw 0 (s8)
    shots.append(dict(name="ceiling_entry.png", cam=(1600.0, 1200.0, PIC_Z), pitch=35.0, yaw=0.0,
                      desc="entry hall ceiling, looking up from z 40 at (1600,1200), pitch +35 yaw 0", note=PIC_NOTE))
    # 6 lit torch: brief camera and aim point
    tor_cam = (683.33, 1491.75, PIC_Z)
    tor_tgt = (683.33, 1251.75, 37.25)
    p6, y6 = aim_yaw_pitch(tor_cam, tor_tgt)
    best = None
    for a in new.get("torch_light", []):
        p = a.get_actor_location()
        d = math.sqrt((p.x - tor_tgt[0]) ** 2 + (p.y - tor_tgt[1]) ** 2 + (p.z - tor_tgt[2]) ** 2)
        if best is None or d < best[0]:
            best = (d, a.get_name(), tag_or(a, "DDId:", "no tag"), p)
    if best is not None:
        log("INFO torch.png aim point (683.33, 1251.75, 37.25): nearest torch_light %s (DDId %s) at (%.2f, %.2f, %.2f), "
            "distance %.2f" % (best[1], best[2], best[3].x, best[3].y, best[3].z, best[0]))
    shots.append(dict(name="torch.png", cam=tor_cam, pitch=p6, yaw=y6,
                      desc="lit torch on the mess_hall wall, aimed at the light centre", note=PIC_NOTE))
    # 7 overhead: straight down, above the built shell (unchanged from s7)
    ov = overhead_pose(new)
    if ov is None:
        check("SHOT overhead.png pose", False, "no shell pieces to frame")
    else:
        (cam, ext_x, ext_y, h, n) = ov
        log("INFO overhead.png framing: %d shell pieces; extent x=%.1f y=%.1f (with 400 margin); half-height H=%.1f; "
            "centre (%.1f, %.1f); camera z=%.1f" % (n, ext_x, ext_y, h, cam[0], cam[1], cam[2]))
        shots.append(dict(name="overhead.png", cam=cam, pitch=-90.0, yaw=0.0,
                          desc="overhead of the built floor shell (rooftop view, straight down)",
                          note="above the built shell; no piece changed"))
    return shots


def record(s, path, size, result, note):
    detail = "%s | bytes=%s | %s" % (path, size, note)
    check("SHOT %s on disk (%s)" % (s["name"], result), result == "PASS", detail)
    _state["rows"].append(dict(name=s["name"], path=path, size=size, cam=s["cam"], pitch=s["pitch"],
                               yaw=s["yaw"], result=result, note=note))


def write_files():
    text = "\n".join(lines) + "\n"
    for path in (OUT, OUT_MIRROR):
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
        except Exception as ex:
            unreal.log("[DDSHOTS] could not write %s: %s" % (path, ex))


def checkpoint():
    log("CHECKPOINT (not final; pictures still pending): %d lines so far" % len(lines))
    write_files()


def advance():
    _state["i"] += 1
    _state["phase"] = "settle"
    _state["n"] = 0
    if _state["i"] == 2:
        checkpoint()


def request_current(now):
    st = _state
    if st["i"] >= len(st["shots"]):
        _finish(True)
        return
    s = st["shots"][st["i"]]
    path = os.path.join(st["dir"], s["name"])
    st["path"] = path
    try:
        back = set_camera(s["cam"], s["pitch"], s["yaw"])
        log("INFO SHOT %s camera=(%.2f, %.2f, %.2f) rot pitch=%.2f yaw=%.2f roll=0 via %s; %s"
            % (s["name"], s["cam"][0], s["cam"][1], s["cam"][2], s["pitch"], s["yaw"], back, s["note"]))
        unreal.AutomationLibrary.take_high_res_screenshot(SHOT_W, SHOT_H, path)
        log("INFO SHOT %s screenshot requested -> %s" % (s["name"], path))
    except Exception:
        record(s, path, 0, "FAIL", "request raised: " + traceback.format_exc().strip().splitlines()[-1])
        advance()
        return
    st["req_t"] = now
    st["last"] = -1
    st["stable"] = 0
    st["phase"] = "wait_file"


def wait_file(now):
    st = _state
    s = st["shots"][st["i"]]
    path = st["path"]
    if os.path.isfile(path):
        size = os.path.getsize(path)
        if size > 0 and size == st["last"]:
            st["stable"] += 1
        else:
            st["stable"] = 0
        st["last"] = size
        if size > 0 and st["stable"] >= STABLE_FRAMES - 1:
            with open(path, "rb") as f:
                sig = f.read(8)
            if sig == PNG_SIG:
                record(s, path, size, "PASS", s["desc"])
            else:
                record(s, path, size, "FAIL", "file is not a PNG (first bytes %r)" % sig)
            advance()
            return
    if now - st["req_t"] > FILE_TIMEOUT_S:
        record(s, path, st["last"] if st["last"] > 0 else 0, "FAIL",
               "file not on disk after %.0f s (last size %s)" % (FILE_TIMEOUT_S, st["last"]))
        advance()


def _step():
    st = _state
    now = time.time()
    if st["phase"] == "start":
        if now - st["t0"] >= START_DELAY_S:
            st["phase"] = "settle"
            st["n"] = 0
        return
    if st["phase"] == "settle":
        st["n"] += 1
        if st["n"] >= SETTLE_TICKS:
            st["phase"] = "request"
        return
    if st["phase"] == "request":
        request_current(now)
        return
    if st["phase"] == "wait_file":
        wait_file(now)


def _tick(delta_seconds):
    if _state.get("done"):
        return
    try:
        _step()
    except Exception:
        check("SHOTS tick raised", False, traceback.format_exc().strip())
        _finish(True)


def write_result():
    global _result_written
    if _result_written:
        return
    _result_written = True
    for f in sorted(set(nr_fields)):
        log("NOT RUN field: " + f)
    log("DONE: %d failure(s)" % fails)
    write_files()


def _finish(quit_editor):
    global _handle
    if _state.get("done"):
        return
    _state["done"] = True
    try:
        if _handle is not None:
            unreal.unregister_slate_post_tick_callback(_handle)
    except Exception as ex:
        log("INFO could not unregister the capture callback: %s" % ex)
    for r in _state.get("rows", []):
        log("ROW %s | %s | bytes=%s | cam=(%.2f, %.2f, %.2f) pitch=%.2f yaw=%.2f | %s"
            % (r["name"], r["path"], r["size"], r["cam"][0], r["cam"][1], r["cam"][2], r["pitch"], r["yaw"], r["result"]))
    write_result()
    if quit_editor:
        log("INFO all pictures finished; closing the editor from this script")
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")


def run_step(name, fn, *args):
    try:
        return fn(*args)
    except Exception:
        check("STEP %s raised" % name, False, traceback.format_exc().strip().splitlines()[-1])
        log_only(traceback.format_exc())
        return None


def main():
    global _handle
    before = set(a.get_name() for a in level_actors())
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    shot_dir = abs_shot_dir()
    os.makedirs(shot_dir, exist_ok=True)
    log("INFO screenshot folder (absolute): " + shot_dir)

    r = unreal.DDMapLibrary.validate_floor(MAP)
    log("INFO validate_floor(%s) problems=%s" % (MAP, list(r) if r is not None else "returned false"))
    r = unreal.DDMapLibrary.load_floor(MAP)
    log("INFO load_floor(%s) returned %s" % (MAP, "a result" if r is not None else "false"))

    actor = sub.spawn_actor_from_class(unreal.DDFloorMapActor, unreal.Vector(0, 0, 0))
    actor.build_floor()
    attached = list(actor.get_attached_actors())
    log("INFO attached pieces=%d" % len(attached))

    new = new_shell(before)
    log("INFO world-iterated new shell pieces: " + counts_text(new))
    check("BUILD floor shell present (floor, ceiling, wall, torch_light each > 0)",
          all(len(new[t]) > 0 for t in ["floor", "ceiling", "wall", "torch_light"]), counts_text(new))

    run_step("step1 ceiling print", step1, new)
    world = run_step("editor world", get_world)
    if world is not None:
        run_step("step2 line traces", step2, world)
    else:
        nr_fields.append("step2 line traces (no editor world)")
        log("STEP2 NOT RUN: no editor world")
    run_step("step3 shell bounds and torch lights", step3, new)
    checkpoint()

    shots = build_shots(new)
    _state.update(dict(phase="start", t0=time.time(), i=0, n=0, shots=shots, dir=shot_dir, rows=[],
                       req_t=0.0, path="", last=-1, stable=0, done=False))
    _handle = unreal.register_slate_post_tick_callback(_tick)
    log("INFO per-frame capture registered: %d pictures, first after %.0f s; the editor stays open until they are done"
        % (len(shots), START_DELAY_S))


try:
    main()
except Exception:
    check("style shots run raised", False, traceback.format_exc())
    write_result()
