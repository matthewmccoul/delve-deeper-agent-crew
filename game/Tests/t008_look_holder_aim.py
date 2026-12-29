"""t008_look_holder_aim.py: T008 piece look, job sw-look-3 (the analyst's Proposal B).

For each torch holder in the dungeon (and the town Mysterious Figure, and the trap plates as readings only):
  - describes the actor: its static-mesh components, their mesh, collision and visibility;
  - logs the OLD aim as an approximation of the pre-fix DDLookAimOf (the colliding components' box centre,
    Z at least the root +25 cm) and what one visibility line from the eye hits on the way to it;
  - logs the NEW aim (the game's GetLookAimPoint on the pawn) and what the same line hits;
  - stands the hero 150 cm from it, facing it, and reads the game's own focus.
PASS: the new line is clear, or hits the target itself (the game's sight rule); the focus is the target.
FAIL: the new line is blocked by something else (a wall in the way), or the target is not in focus.
Plates: INFO only (a trap plate is not a focus candidate).

The eye is the pawn's location plus EYE_CM (the camera sits at z 64 on the capsule), not the game's own view point.
Pictures: one for the first holder, in focus, in the run's shots folder.
Run from the crew folder:  orchestration/unreal_test.sh t008_look_holder_aim.py
"""

import math
import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

EYE_CM = 64.0        # camera height above the pawn's location (DDDemoCharacter: Camera at z 64)
STAND_CM = 150.0     # the hero stands this far from the target
FOCUS_WAIT = 0.8     # the focus is set on the hero's tick; give it a few frames
MAX_HOLDERS = 8
MAX_PLATES = 6
RES = []             # status of every row this script wrote


def rec(row, status, text):
    RES.append(status)
    return m.say(row, status, text)


def _prop(obj, name):
    try:
        return obj.get_editor_property(name)
    except Exception as ex:  # noqa: BLE001
        return "NOT READABLE (%s)" % ex


def _name(v):
    if v is None:
        return "none"
    return v.get_name() if hasattr(v, "get_name") else str(v)


def _is_zero(v):
    return v is None or (abs(v.x) + abs(v.y) + abs(v.z)) < 1.0


def _hit_info(res):
    """(status, text, actor name) from a line_trace_single result."""
    if isinstance(res, tuple):
        ok = bool(res[0])
        hit = res[1] if len(res) > 1 else None
    else:
        ok = bool(res)
        hit = None
    if not ok:
        return "clear", "no hit", ""
    act = "unknown"
    text = "hit"
    try:
        a = hit.get_actor()
        comp = hit.get_component()
        act = _name(a)
        pt = hit.impact_point
        text = "hit actor %s, component %s, at (%.0f, %.0f, %.0f)" % (
            act, _name(comp), pt.x, pt.y, pt.z)
    except Exception as ex:  # noqa: BLE001
        text = "hit (details not readable: %s)" % ex
    return "blocked", text, act


def sight(eye, aim, ignore, complex_on=False):
    """One visibility line from eye to aim, the viewer ignored. Returns (status, text, actor name)."""
    w = m.world()
    try:
        res = unreal.SystemLibrary.line_trace_single(
            world_context_object=w, start=eye, end=aim,
            trace_channel=unreal.TraceTypeQuery.ECC_VISIBILITY,
            trace_complex=complex_on, actors_to_ignore=ignore, ignore_self=True,
            draw_debug_type=unreal.DrawDebugTrace.NONE)
    except Exception as ex:  # noqa: BLE001
        return "NOT RUN", "line_trace_single failed (%s)" % ex, ""
    return _hit_info(res)


def describe(t):
    loc = t.get_actor_location()
    parts = []
    for c in t.get_components_by_class(unreal.StaticMeshComponent):
        mesh = _prop(c, "static_mesh")
        try:
            col = c.get_collision_enabled()
        except Exception as ex:  # noqa: BLE001
            col = "NOT READABLE (%s)" % ex
        parts.append("%s[mesh=%s, collision=%s, visible=%s]" % (
            c.get_name(), _name(mesh) if not isinstance(mesh, str) else mesh, col, _prop(c, "visible")))
    return "%s at (%.0f, %.0f, %.0f); static meshes: %s" % (
        t.get_name(), loc.x, loc.y, loc.z, "; ".join(parts) if parts else "none")


def bounds_text(t):
    out = []
    for label, flag in (("colliding-only", True), ("all components", False)):
        try:
            o, e = t.get_actor_bounds(flag)
            out.append("%s origin (%.0f, %.0f, %.0f) extent (%.0f, %.0f, %.0f)" % (
                label, o.x, o.y, o.z, e.x, e.y, e.z))
        except Exception as ex:  # noqa: BLE001
            out.append("%s NOT READABLE (%s)" % (label, ex))
    return "; ".join(out)


def old_aim(t):
    """APPROXIMATION of the pre-fix aim: the colliding components' box centre, Z at least root +25 cm.
    The C++ function is no longer in the build; this reproduces its rule from Python for the log."""
    root = t.get_actor_location()
    try:
        origin, _e = t.get_actor_bounds(True)
    except Exception:  # noqa: BLE001
        origin = root
    return unreal.Vector(origin.x, origin.y, max(origin.z, root.z + 25.0))


def focus_name():
    ok, v = m.call(m.pawn(), "GetFocus")
    if not ok:
        return False, str(v)
    if v is None or str(v) in ("", "None", "nullptr"):
        return True, ""
    return True, _name(v)


def wait_for(suffix, secs=15):
    for _ in range(secs):
        if m.find_all(suffix):
            break
        yield 1.0
    return len(m.find_all(suffix))


def check_target(label, t, picture):
    """Stand 150 cm from t, read the old and new aim and their sight lines, and the focus."""
    yield from m.stand_in_front(t, STAND_CM)
    yield FOCUS_WAIT
    p = m.pawn()
    pl = p.get_actor_location()
    eye = unreal.Vector(pl.x, pl.y, pl.z + EYE_CM)
    ignore = [p]
    rec(label + " describe", "INFO", describe(t))
    rec(label + " bounds", "INFO", bounds_text(t))

    old = old_aim(t)
    st_o, txt_o, act_o = sight(eye, old, ignore)
    rec(label + " old-aim (approx)", "INFO", "aim (%.0f, %.0f, %.0f): %s %s" % (
        old.x, old.y, old.z, st_o, txt_o))

    ok_aim, new = m.call(p, "GetLookAimPoint", t)
    new = m.ret((ok_aim, new)) if ok_aim else None
    if _is_zero(new):
        rec(label + " new-aim", "FAIL", "GetLookAimPoint gave no point (%s)" % (new,))
        seen = False
    else:
        st_n, txt_n, act_n = sight(eye, new, ignore)
        st_c, txt_c, act_c = sight(eye, new, ignore, complex_on=True)
        seen = st_n == "clear" or act_n == t.get_name()
        rec(label + " new-aim", "PASS" if seen else "FAIL",
            "eye (%.0f, %.0f, %.0f) aim (%.0f, %.0f, %.0f): simple %s (%s); complex %s (%s); target %s" % (
                eye.x, eye.y, eye.z, new.x, new.y, new.z, st_n, txt_n, st_c, txt_c, t.get_name()))

    ok_f, name = focus_name()
    in_focus = ok_f and name == t.get_name()
    rec(label + " focus", "PASS" if in_focus else "FAIL",
        "focus=%s, expected %s; stand %s cm, facing it" % (name or "None", t.get_name(), STAND_CM))
    if picture:
        yield from m.take_picture("look_" + label.replace(" ", "_"))


def check_plate(label, t):
    """Readings only: a trap plate is not a focus candidate. Logs the new aim and its sight line."""
    yield from m.stand_in_front(t, STAND_CM)
    yield FOCUS_WAIT
    p = m.pawn()
    pl = p.get_actor_location()
    eye = unreal.Vector(pl.x, pl.y, pl.z + EYE_CM)
    ok_aim, new = m.call(p, "GetLookAimPoint", t)
    new = m.ret((ok_aim, new)) if ok_aim else None
    if _is_zero(new):
        rec(label, "INFO", "%s: GetLookAimPoint gave no point (%s)" % (t.get_name(), new))
        return
    st, txt, act = sight(eye, new, [p])
    rec(label, "INFO", "%s: aim (%.0f, %.0f, %.0f): %s (%s)" % (
        t.get_name(), new.x, new.y, new.z, st, txt))


def main_steps():
    # The town Figure first: the town level is where the game starts.
    yield from m.start_hero("warrior", "Ada")
    yield from wait_for("DDTownFigure")
    figs = m.find_all("DDTownFigure")
    if figs:
        yield from check_target("figure", figs[0], False)
    else:
        rec("figure", "FAIL", "no DDTownFigure in town")

    yield from m.go_down()
    yield from wait_for("DDTorchHolder")
    m.key("T", 0.2)
    yield 0.5
    holders = m.find_all("DDTorchHolder")
    rec("holders", "INFO", "%d DDTorchHolder in the dungeon" % len(holders))
    for i, h in enumerate(holders[:MAX_HOLDERS]):
        yield from check_target("holder %d" % (i + 1), h, i == 0)

    for i, pl_ in enumerate(m.find_all("DDTrapPlate")[:MAX_PLATES]):
        yield from check_plate("plate %d" % (i + 1), pl_)

    fails = len([s for s in RES if s == "FAIL"])
    rec("summary", "FAIL" if fails else "PASS",
        "%d FAIL rows; readings are INFO; pictures are judged from the PNG files" % fails)


m.run(main_steps, limit=900.0, level="/Game/Maps/TownLevel", results="t008_look_holder_aim_results.txt")
