# T003 ceiling underside diagnostic (task T003-qa-ceiling-diag; author: development-qa-tester).
# Read-only. It changes no value, material, light, collision, mesh, visibility or shell piece. It only moves the
# viewport camera and takes two screenshots. It builds the floor-1 shell the same way style_shots_test.py does
# (validate_floor, load_floor, DDFloorMapActor.build_floor), so the ceiling pieces exist in the level.
# Step 1: material print for each DDType:ceiling piece: material name, class, two-sided reads (material and base).
# Step 2: line traces through the ceiling piece at X 800, Y 1600: up from Z 40 to Z 70; down from Z 100 to Z 70.
# Step 3: pictures from under a ceiling piece, straight up (pitch +89, yaw 0):
#         ceiling_up_a.png at (800, 1600, 40); ceiling_up_b.png at (1600, 1200, 40).
#         Saved under Saved/Screenshots/T003/diag/.
# Writes ceiling_diag_result.txt next to this script. The last console line is: DONE
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "ceiling_diag_result.txt")
MAP = "floor1_map.json"
PROBE_X = 800.0
PROBE_Y = 1600.0
CEIL_BOTTOM = 60.0
CEIL_TOP = 80.0
PIC_SUB = os.path.join("Screenshots", "T003", "diag")
SHOT_W = 1920
SHOT_H = 1080
PNG_SIG = b"\x89PNG\r\n\x1a\n"
START_DELAY_S = 3.0
SETTLE_TICKS = 5
STABLE_FRAMES = 3
FILE_TIMEOUT_S = 10.0
PICS = [
    ("ceiling_up_a.png", (800.0, 1600.0, 40.0), 89.0, 0.0),
    ("ceiling_up_b.png", (1600.0, 1200.0, 40.0), 89.0, 0.0),
]

lines = []
nr_list = []
_st = {}
_handle = None
_done = False


def log(msg):
    lines.append(str(msg))
    unreal.log("[DDCEIL] " + str(msg))


def short_exc(ex):
    s = str(ex).strip().splitlines()
    return (s[0] if s else type(ex).__name__)[:160]


def get(label, fn):
    # one read; on any error returns a NOT RUN string and records it
    try:
        return fn()
    except Exception as ex:
        txt = "NOT RUN (%s: %s)" % (label, short_exc(ex))
        nr_list.append(txt)
        return txt


def is_nr(v):
    return isinstance(v, str) and v.startswith("NOT RUN")


def fmt_v(v):
    if is_nr(v):
        return v
    try:
        return "(%.2f, %.2f, %.2f)" % (v.x, v.y, v.z)
    except Exception as ex:
        return "NOT RUN (vector format: %s)" % short_exc(ex)


def tag_value(actor, prefix):
    for t in actor.tags:
        s = str(t)
        if s.startswith(prefix):
            return s[len(prefix):]
    return None


def level_actors():
    try:
        sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        return list(sub.get_all_level_actors())
    except Exception as ex:
        log("INFO EditorActorSubsystem.get_all_level_actors failed (%s); using EditorLevelLibrary" % short_exc(ex))
        return list(unreal.EditorLevelLibrary.get_all_level_actors())


def get_world():
    try:
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        if w is not None:
            return w
    except Exception as ex:
        log("INFO UnrealEditorSubsystem.get_editor_world not used (%s)" % short_exc(ex))
    return unreal.EditorLevelLibrary.get_editor_world()


def ceiling_pieces(before):
    out = []
    for a in level_actors():
        if a.get_name() in before:
            continue
        if tag_value(a, "DDType:") == "ceiling":
            out.append(a)
    return out


def bounds_of(a):
    r = a.get_actor_bounds(False)
    return r[0], r[1]


def run_step(name, fn, *args):
    try:
        return fn(*args)
    except Exception:
        log("FAIL %s raised: %s" % (name, traceback.format_exc()))
        return None


# ---------- step 1: material print, read only ----------

def two_sided_reads(obj):
    # returns (text, flag). flag is the first read that works (is_two_sided, then get_editor_property), or None
    texts = []
    flag = None
    f = getattr(obj, "is_two_sided", None)
    if f is None:
        texts.append("is_two_sided NOT RUN (attribute not available)")
    else:
        v = get("is_two_sided()", f)
        if is_nr(v):
            texts.append(v)
        else:
            texts.append("is_two_sided()=%s" % v)
            flag = bool(v)
    v2 = get('get_editor_property("two_sided")', lambda: obj.get_editor_property("two_sided"))
    if is_nr(v2):
        texts.append(v2)
    else:
        texts.append('get_editor_property("two_sided")=%s' % v2)
        if flag is None:
            flag = bool(v2)
    return " | ".join(texts), flag


def step1(ceils):
    log("S1 material print: %d piece(s) tagged DDType:ceiling this run (brief expects 16)" % len(ceils))
    n_two = 0
    parents = {}
    for a in ceils:
        nm = a.get_name()
        comp = get("StaticMeshComponent of " + nm, lambda: a.get_component_by_class(unreal.StaticMeshComponent))
        if is_nr(comp) or comp is None:
            log("S1 piece=%s component NOT RUN (%s)" % (nm, comp))
            continue
        mat = get("get_material(0) of " + nm, lambda: comp.get_material(0))
        if is_nr(mat) or mat is None:
            log("S1 piece=%s material NOT RUN (%s)" % (nm, mat))
            continue
        mname = mat.get_name()
        mcls = get("get_class of material", lambda: mat.get_class().get_name())
        mtxt, mflag = two_sided_reads(mat)
        base_name = mname
        base_txt = "base: n/a (not a dynamic instance)"
        eff = mflag
        if mcls == "MaterialInstanceDynamic":
            base = get("get_base_material() of " + nm, lambda: mat.get_base_material())
            if is_nr(base) or base is None:
                base_txt = "base: " + str(base)
                eff = None
            else:
                base_name = base.get_name()
                btxt, bflag = two_sided_reads(base)
                base_txt = "base=%s base_class=%s reads: %s" % (base_name, base.get_class().get_name(), btxt)
                eff = bflag
        if eff is True:
            n_two += 1
        parents[base_name] = parents.get(base_name, 0) + 1
        log("S1 piece=%s material=%s class=%s | material reads: %s | %s | two_sided_effective=%s"
            % (nm, mname, mcls, mtxt, base_txt, eff))
    log("S1 SUMMARY two_sided_pieces=%d of %d; parent material(s) and piece counts=%s"
        % (n_two, len(ceils), parents))


# ---------- step 2: line traces, read only ----------

def pick_probe(ceils):
    fallback = None
    for a in ceils:
        o, e = bounds_of(a)
        if abs(o.x - PROBE_X) <= e.x and abs(o.y - PROBE_Y) <= e.y:
            if abs((o.z - e.z) - CEIL_BOTTOM) < 1.0:
                return a, "piece whose bounds contain X 800 Y 1600 and whose bottom is Z 60"
            if fallback is None:
                fallback = a
    if fallback is not None:
        return fallback, "first piece whose bounds contain X 800 Y 1600 (none had bottom Z 60)"
    return None, "no ceiling piece's bounds contain X 800 Y 1600"


def trace(world, s, e):
    variants = [
        ("draw_debug_type=NONE, ignore_self=True", True, True),
        ("ignore_self=True", False, True),
        ("defaults", False, False),
    ]
    last = ""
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
            return label, unreal.SystemLibrary.line_trace_single(**kw)
        except Exception as ex:
            last = "%s: %s" % (label, short_exc(ex))
    return "NOT RUN", "unreal.SystemLibrary.line_trace_single failed in every variant (%s)" % last


def hit_summary(res):
    # returns (text, hit_z, normal_z, found); found is None when the trace did not run
    variant, r = res
    if variant == "NOT RUN":
        return "NOT RUN (%s)" % r, None, None, None
    if isinstance(r, tuple):
        ok = bool(r[0])
        hit = r[1] if len(r) > 1 else None
    else:
        ok = bool(r)
        hit = None
    if not ok:
        return "no hit (variant %s)" % variant, None, None, False
    if hit is None:
        return ("hit flag true, hit struct not readable (variant %s; returned type=%s repr=%s)"
                % (variant, type(r).__name__, repr(r)[:120])), None, None, True
    act = get("hit actor", lambda: hit.get_actor().get_name())
    comp = get("hit component", lambda: hit.get_component().get_name())
    ip = get("hit impact_point", lambda: hit.impact_point)
    nrm = get("hit normal", lambda: hit.normal)
    inrm = get("hit impact_normal", lambda: hit.impact_normal)
    hz = None if is_nr(ip) else ip.z
    nz = None if is_nr(nrm) else nrm.z
    text = ("hit actor=%s component=%s impact_point=%s normal=%s impact_normal=%s (variant %s)"
            % (act, comp, fmt_v(ip), fmt_v(nrm), fmt_v(inrm), variant))
    return text, hz, nz, True


def face_line(label, found, hz, nz):
    if found is None:
        return "%s: NOT RUN" % label
    if found is False:
        return "%s: no hit, so no collision face is hit between these points" % label
    if hz is None or nz is None:
        return "%s: hit, but its Z or normal could not be read" % label
    if abs(hz - CEIL_BOTTOM) <= 1.0 and nz <= -0.5:
        return "%s: BOTTOM face has collision (hit Z %.2f, normal pointing down)" % (label, hz)
    if abs(hz - CEIL_TOP) <= 1.0 and nz >= 0.5:
        return "%s: TOP face has collision (hit Z %.2f, normal pointing up)" % (label, hz)
    return ("%s: other surface (hit Z %.2f, normal z %.2f); not the expected bottom or top face"
            % (label, hz, nz))


def step2(ceils, world):
    probe, why = pick_probe(ceils)
    if probe is None:
        log("S2 NOT RUN: %s" % why)
        return
    o, e = bounds_of(probe)
    log("S2 probe piece=%s (%s); origin=%s extent=%s bottom_z=%.2f top_z=%.2f"
        % (probe.get_name(), why, fmt_v(o), fmt_v(e), o.z - e.z, o.z + e.z))
    if world is None or is_nr(world):
        log("S2 NOT RUN: no editor world")
        return
    ra = trace(world, (PROBE_X, PROBE_Y, 40.0), (PROBE_X, PROBE_Y, 70.0))
    ta, za, na, fa = hit_summary(ra)
    log("S2a trace up from (800, 1600, 40) to (800, 1600, 70) via %s: %s" % (ra[0], ta))
    log("S2a reading: " + face_line("S2a", fa, za, na))
    rb = trace(world, (PROBE_X, PROBE_Y, 100.0), (PROBE_X, PROBE_Y, 70.0))
    tb, zb, nb, fb = hit_summary(rb)
    log("S2b trace down from (800, 1600, 100) to (800, 1600, 70) via %s: %s" % (rb[0], tb))
    log("S2b reading: " + face_line("S2b", fb, zb, nb))


# ---------- step 3: pictures from under a ceiling piece ----------

def pic_dir():
    base = None
    try:
        base = unreal.Paths.project_saved_dir()
    except Exception as ex:
        log("INFO unreal.Paths.project_saved_dir not used (%s)" % short_exc(ex))
    if not base:
        base = os.path.join(unreal.Paths.project_dir(), "Saved")
    try:
        base = unreal.Paths.convert_relative_path_to_full(base)
    except Exception as ex:
        log("INFO unreal.Paths.convert_relative_path_to_full not used (%s)" % short_exc(ex))
    full = os.path.normpath(os.path.join(base, PIC_SUB))
    if not os.path.isabs(full):
        raise RuntimeError("picture folder is not absolute: " + full)
    return full


def set_cam(loc, pitch, yaw):
    v = unreal.Vector(loc[0], loc[1], loc[2])
    r = unreal.Rotator()
    r.pitch = pitch
    r.yaw = yaw
    r.roll = 0.0
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    ues.set_level_viewport_camera_info(v, r)
    back = get("get_level_viewport_camera_info", lambda: ues.get_level_viewport_camera_info())
    if is_nr(back):
        return "UnrealEditorSubsystem.set_level_viewport_camera_info; readback " + back
    try:
        bl, br = back[0], back[1]
        return ("UnrealEditorSubsystem.set_level_viewport_camera_info; readback loc=%s pitch=%.2f yaw=%.2f"
                % (fmt_v(bl), br.pitch, br.yaw))
    except Exception as ex:
        return "UnrealEditorSubsystem.set_level_viewport_camera_info; readback raw=%r (%s)" % (back, short_exc(ex))


def record(name, size, note):
    _st["out"].append((name, size, note))
    log("S3 RESULT %s bytes=%s %s" % (name, size if size is not None else "NOT RUN", note))
    _st["idx"] += 1
    _st["phase"] = "set"


def _step():
    ph = _st["phase"]
    if ph == "start":
        if time.time() - _st["t0"] >= START_DELAY_S:
            _st["phase"] = "set"
        return
    if ph == "set":
        if _st["idx"] >= len(PICS):
            finish()
            return
        name, loc, pitch, yaw = PICS[_st["idx"]]
        try:
            cam = set_cam(loc, pitch, yaw)
        except Exception as ex:
            record(name, None, "NOT RUN (camera set: %s)" % short_exc(ex))
            return
        log("S3 %s camera set loc=(%.1f, %.1f, %.1f) pitch=%.1f yaw=%.1f; %s"
            % (name, loc[0], loc[1], loc[2], pitch, yaw, cam))
        _st["n"] = 0
        _st["phase"] = "settle"
        return
    if ph == "settle":
        _st["n"] += 1
        if _st["n"] >= SETTLE_TICKS:
            name = PICS[_st["idx"]][0]
            path = os.path.join(_st["dir"], name)
            # phase is set before the call: the call can pump the slate tick re-entrantly (run 1 requested 3 times)
            _st.update(phase="wait", path=path, t_req=time.time(), last=-1, stable=0)
            try:
                unreal.AutomationLibrary.take_high_res_screenshot(SHOT_W, SHOT_H, path)
            except Exception as ex:
                record(name, None, "NOT RUN (take_high_res_screenshot: %s)" % short_exc(ex))
                return
            log("S3 %s screenshot requested -> %s (%dx%d)" % (name, path, SHOT_W, SHOT_H))
        return
    if ph == "wait":
        name = PICS[_st["idx"]][0]
        path = _st["path"]
        if os.path.exists(path):
            size = os.path.getsize(path)
            _st["stable"] = _st["stable"] + 1 if (size > 0 and size == _st["last"]) else 0
            _st["last"] = size
            if size > 0 and _st["stable"] >= STABLE_FRAMES:
                with open(path, "rb") as f:
                    sig = f.read(8)
                record(name, size, "PNG signature ok" if sig == PNG_SIG
                       else "NOT a PNG (first bytes %r)" % sig)
                return
        if time.time() - _st["t_req"] > FILE_TIMEOUT_S:
            size = os.path.getsize(path) if os.path.exists(path) else 0
            record(name, size, "NOT RUN (file not stable within %.0f s)" % FILE_TIMEOUT_S)
        return


def _tick(delta_seconds):
    if _done:
        return
    try:
        _step()
    except Exception:
        log("FAIL picture step raised: " + traceback.format_exc())
        finish()


def write_result():
    try:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as ex:
        unreal.log("[DDCEIL] FAIL could not write result file: %s" % short_exc(ex))


def finish():
    global _done, _handle
    if _done:
        return
    _done = True
    try:
        if _handle is not None:
            unreal.unregister_slate_post_tick_callback(_handle)
    except Exception as ex:
        log("INFO unregister_slate_post_tick_callback not used (%s)" % short_exc(ex))
    _handle = None
    for name, size, note in _st.get("out", []):
        log("S3 SUMMARY %s bytes=%s %s" % (name, size if size is not None else "NOT RUN", note))
    if nr_list:
        log("NOT RUN reads (%d): %s" % (len(nr_list), " | ".join(nr_list)))
    write_result()
    unreal.log("DONE: ceiling diagnostic finished; result file Tests/ceiling_diag_result.txt; NOT RUN reads %d"
               % len(nr_list))


def main():
    global _handle
    before = set(a.get_name() for a in level_actors())
    r = unreal.DDMapLibrary.validate_floor(MAP)
    log("INFO validate_floor(%s) problems=%s" % (MAP, list(r) if r is not None else "returned false"))
    r = unreal.DDMapLibrary.load_floor(MAP)
    log("INFO load_floor(%s) returned %s" % (MAP, "a result" if r is not None else "false"))
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actor = sub.spawn_actor_from_class(unreal.DDFloorMapActor, unreal.Vector(0, 0, 0))
    actor.build_floor()
    log("INFO shell built with DDFloorMapActor.build_floor (same call as style_shots_test.py)")
    ceils = ceiling_pieces(before)
    log("INFO new DDType:ceiling pieces this run: %d (brief expects 16)" % len(ceils))
    run_step("step1 material print", step1, ceils)
    world = get("editor world", get_world)
    run_step("step2 line traces", step2, ceils, world)
    d = pic_dir()
    os.makedirs(d, exist_ok=True)
    log("INFO picture folder (absolute): " + d)
    _st.update(dict(phase="start", t0=time.time(), idx=0, n=0, path="", dir=d, out=[], last=-1, stable=0,
                    t_req=0.0))
    _handle = unreal.register_slate_post_tick_callback(_tick)
    log("INFO per-frame capture registered: %d pictures, first after %.0f s" % (len(PICS), START_DELAY_S))


try:
    main()
except Exception:
    log("FAIL diag run raised: " + traceback.format_exc())
    if not _st.get("phase"):
        finish()
