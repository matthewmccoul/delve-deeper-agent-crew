"""T008 look-2: the storeroom door e08 is in focus by hand, shows its prompt, and a magic key opens it.

Run: orchestration/unreal_test.sh t008_look_e08_test.py (the editor window is visible; never hidden).
Steps: start a warrior, go down, light the torch, give the active character one con_key (the item the
magic key is), stand 150 cm in front of the closed e08 marker, read the focus and its prompt, press M,
read the marker and the pack after the press.
"""
import sys
sys.path.insert(0, "C:/src/a8_freeform_unreal/DelveDeeperTest/Tests")
import math
import unreal
import dd_moves as m

EYE_ABOVE_CAPSULE = 50.0  # same assumption as t008_chest_look.py
LOOK_ANGLE = 11.0         # dd.Look.Angle (default)
LOOK_KEEP = 13.0          # dd.Look.Keep (default)
LOOK_MAX_RADIUS = 50.0    # dd.Look.MaxRadius (default)
FOCUS_REACH = 280.0       # ADDDemoInteractable::FocusReach base value


def e08_marker():
    """The storeroom door marker (GetDemoId 'e08'), found among the level's actors."""
    # The game runs in the PIE world, so search the game world, not the editor level.
    for a in m.find_all("DDDemoInteractable"):
        try:
            if m.ret(m.call(a, "GetDemoId")) == "e08":
                return a
        except Exception:
            continue
    return None


def aim_at(obj):
    """Turn the camera to the marker and tilt it so the marker is in the picture."""
    p = m.pawn()
    c = m.controller()
    cl = obj.get_actor_location()
    pl = p.get_actor_location()
    dx, dy = cl.x - pl.x, cl.y - pl.y
    d = math.hypot(dx, dy) or 1.0
    yaw = math.degrees(math.atan2(dy, dx))
    eye_z = pl.z + EYE_ABOVE_CAPSULE
    pitch = math.degrees(math.atan2((cl.z + 20.0) - eye_z, d))
    c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    return pitch, yaw


def focus_is(marker):
    """Read the game's own focus (GetFocus). Returns (is_e08, prompt text of the focus)."""
    p = m.pawn()
    ok, f = m.call(p, "GetFocus")
    if not ok or f is None:
        m.say("focus e08", "FAIL", "nothing in focus (GetFocus=%s); e08 prompt %r" % (f, m._prompt_of(marker)))
        return False, ""
    cls = f.get_class().get_name()
    fid_ok, fid = m.call(f, "GetDemoId")
    if not fid_ok:
        m.say("focus e08", "FAIL", "focus is %s, not an interactable (GetDemoId failed: %s)" % (cls, fid))
        return False, ""
    prompt = m._prompt_of(f)
    m.say("focus e08", "PASS" if str(fid) == "e08" else "FAIL",
          "focus demo id %r (class %s): %s" % (str(fid), cls, prompt))
    return str(fid) == "e08", prompt


def seg_hits_box(s, e, o, ext):
    """True when the segment s->e passes through the box centred at o with half-size ext (slab test)."""
    t0, t1 = 0.0, 1.0
    for ax in ("x", "y", "z"):
        p0, p1 = getattr(s, ax), getattr(e, ax)
        lo = getattr(o, ax) - getattr(ext, ax)
        hi = getattr(o, ax) + getattr(ext, ax)
        d = p1 - p0
        if abs(d) < 1e-9:
            if p0 < lo or p0 > hi:
                return False
            continue
        ta, tb = (lo - p0) / d, (hi - p0) / d
        if ta > tb:
            ta, tb = tb, ta
        t0 = max(t0, ta)
        t1 = min(t1, tb)
        if t0 > t1:
            return False
    return True


def crossing_actors(loc, aim, skip):
    """Actors (not in skip) whose bounds the eye->aim line passes through. Diagnostic only."""
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(m.world(), unreal.Actor):
        if any(a == s for s in skip):
            continue
        try:
            o, ext = a.get_actor_bounds(False)
        except Exception:
            continue
        if ext.x < 1.0 and ext.y < 1.0 and ext.z < 1.0:
            continue
        if seg_hits_box(loc, aim, o, ext):
            out.append(a)
    return out


def actors_with_tag(tag):
    """Actors with a static-mesh component carrying this tag (layout pieces are tagged by piece id)."""
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(m.world(), unreal.Actor):
        try:
            for c in a.get_components_by_class(unreal.StaticMeshComponent):
                if tag in [str(t) for t in c.component_tags]:
                    out.append(a)
                    break
        except Exception:
            continue
    return out


def probe(loc, aim, ignore):
    """One sight trace, eye to aim, ignoring the given actors. Returns True when something is hit."""
    r = unreal.SystemLibrary.line_trace_single(
        world_context_object=m.world(), start=loc, end=aim,
        trace_channel=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, trace_complex=False,
        actors_to_ignore=ignore, draw_debug_type=unreal.DrawDebugTrace.NONE, ignore_self=True)
    return bool(r[0]) if isinstance(r, tuple) else bool(r)


def nearest_floor_door(marker):
    """The floor door nearest the marker (e08's linked door when the link is set)."""
    cl = marker.get_actor_location()
    best = None
    for dr in m.find_all("DDFloorDoor"):
        dl = dr.get_actor_location()
        dist = math.dist((dl.x, dl.y, dl.z), (cl.x, cl.y, cl.z))
        if best is None or dist < best[0]:
            best = (dist, dr)
    return (best[1], best[0]) if best else (None, None)


def focus_diag(marker):
    """Diagnostic only: repeat the game's focus numbers for the marker in Python, to see which gate rejects it.
    The game's gates: reach (280), height (250), prompt, sight, then the angle (11 to enter, 13 to keep).
    The angle uses the same aim point as the game (the centre of the linked floor door's bounds, never
    below 25 cm above its root) and the same spread cover (capped at dd.Look.MaxRadius)."""
    p = m.pawn()
    c = m.controller()
    pl = p.get_actor_location()
    ml = marker.get_actor_location()
    D = math.hypot(pl.x - ml.x, pl.y - ml.y)
    dz = abs(pl.z - ml.z)
    prompt_ok = bool(m._prompt_of(marker))
    m.say("focus gates", "INFO", "reach %.0f cm (limit %.0f): %s; height diff %.0f (limit 250): %s; prompt: %s"
          % (D, FOCUS_REACH, "ok" if D < FOCUS_REACH else "REJECTS", dz,
             "ok" if dz < 250 else "REJECTS", "present" if prompt_ok else "EMPTY"))
    try:
        loc, rot = c.get_player_view_point()
    except Exception:
        loc = unreal.Vector(pl.x, pl.y, pl.z + EYE_ABOVE_CAPSULE)
        rot = c.get_control_rotation()
    line = unreal.MathLibrary.get_forward_vector(rot)
    door, _dd = nearest_floor_door(marker)
    if door is None:
        m.say("focus gates", "INFO", "no floor door found; angle not computed")
        return
    origin, ext = door.get_actor_bounds(False)
    root = door.get_actor_location()
    aim = unreal.Vector(origin.x, origin.y, max(origin.z, root.z + 25.0))
    to = unreal.Vector(aim.x - loc.x, aim.y - loc.y, aim.z - loc.z)
    dist = math.sqrt(to.x * to.x + to.y * to.y + to.z * to.z)
    if dist < 1.0:
        m.say("focus gates", "INFO", "aim point at the eye; angle not computed")
        return
    dot = (line.x * to.x + line.y * to.y + line.z * to.z) / dist
    dot = max(-1.0, min(1.0, dot))
    raw = math.degrees(math.acos(dot))
    spread = max(ext.x, ext.y)
    covered = math.degrees(math.atan(min(spread, LOOK_MAX_RADIUS) / dist))
    angle = max(0.0, raw - covered)
    verdict = "inside 11" if angle <= LOOK_ANGLE else ("inside keep 13 only" if angle <= LOOK_KEEP else "OUTSIDE both")
    m.say("focus gates", "INFO",
          "angle to %s aim: raw %.1f deg, spread %.0f cm covers %.1f deg -> effective %.1f deg (%s); "
          "view pitch %.1f yaw %.1f"
          % (door.get_name(), raw, spread, covered, angle, verdict,
             rot.pitch, rot.yaw))
    # Sight, as the game checks it: the line from the eye to the aim point. The game counts a hit on the goal
    # door (or anything attached to it) as clear, so probe with the pawn ignored, then with the door ignored too.
    w = m.world()
    attached = []
    try:
        attached = list(door.get_attached_actors())
    except Exception:
        pass
    m.say("focus gates", "INFO", "goal door %s has %d attached actor(s): %s"
          % (door.get_name(), len(attached), ", ".join(a.get_name() for a in attached) or "none"))
    for label, ignore in (("pawn ignored", [p]),
                          ("pawn and door ignored", [p, door]),
                          ("pawn, door and its attached ignored", [p, door] + attached)):
        try:
            r = unreal.SystemLibrary.line_trace_single(
                world_context_object=w, start=loc, end=aim,
                trace_channel=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, trace_complex=False,
                actors_to_ignore=ignore, draw_debug_type=unreal.DrawDebugTrace.NONE, ignore_self=True)
            hit_flag = bool(r[0]) if isinstance(r, tuple) else bool(r)
            m.say("focus gates", "INFO", "sight probe, %s: hit=%s" % (label, hit_flag))
        except Exception as ex:
            m.say("focus gates", "INFO", "sight probe %s failed: %s" % (label, ex))


def blocker_diag(marker):
    """Diagnostic only: find what blocks the eye->door-aim line. Ignores the pawn, the goal door and its
    attached actors (as the game does), then names each actor the line still crosses and tests whether
    ignoring that one actor clears the trace. Also tests the owners of the storeroom seal piece."""
    p = m.pawn()
    c = m.controller()
    door, _dd = nearest_floor_door(marker)
    if door is None:
        m.say("blocker", "INFO", "no floor door; nothing to probe")
        return
    try:
        loc, rot = c.get_player_view_point()
    except Exception:
        pl = p.get_actor_location()
        loc = unreal.Vector(pl.x, pl.y, pl.z + EYE_ABOVE_CAPSULE)
    origin, ext = door.get_actor_bounds(False)
    root = door.get_actor_location()
    aim = unreal.Vector(origin.x, origin.y, max(origin.z, root.z + 25.0))
    try:
        attached = list(door.get_attached_actors())
    except Exception:
        attached = []
    base = [p, door, marker] + attached
    clear_now = not probe(loc, aim, base)
    m.say("blocker", "INFO", "with pawn, door, marker and attached ignored: blocked=%s" % (not clear_now))
    if clear_now:
        return
    seal = actors_with_tag("storeroom_storeroom_seal_2")
    m.say("blocker", "INFO", "owners of tag storeroom_storeroom_seal_2: %s"
          % (", ".join("%s (%s)" % (a.get_name(), a.get_class().get_name()) for a in seal) or "none"))
    if seal and not probe(loc, aim, base + seal):
        m.say("blocker", "INFO", "ignoring the seal owner(s) clears the line: the seal BLOCKS the sight line")
    crossing = crossing_actors(loc, aim, base)
    m.say("blocker", "INFO", "actors whose bounds the line crosses (%d): %s"
          % (len(crossing), ", ".join("%s (%s)" % (a.get_name(), a.get_class().get_name()) for a in crossing[:20]) or "none"))
    for a in crossing[:20]:
        if not probe(loc, aim, base + [a]):
            m.say("blocker", "INFO", "removing %s (%s) clears the line: it is the blocker"
                  % (a.get_name(), a.get_class().get_name()))


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 1.0
    yield from m.go_down()
    yield 1.0
    m.key("T", 0.2)  # torch, for the pictures
    yield 1.5

    st = m.store()
    cid = m.ret(m.call(st, "GetActiveCharacterId"))
    ok, r = m.call(st, "AddItem", cid, "con_key", 1)
    m.say("give con_key", "PASS" if (ok and r) else "FAIL", "AddItem con_key to %s -> %s" % (cid, r))
    yield 0.5

    marker = None
    waited = 0.0
    while marker is None and waited < 12.0:
        marker = e08_marker()
        if marker is None:
            yield 0.5
            waited += 0.5
    if marker is None:
        m.say("find e08", "FAIL", "no e08 marker in the level")
        return
    m.say("find e08", "PASS", "marker %s" % marker.get_name())

    yield from m.stand_in_front(marker, 150.0)
    yield 0.3
    pitch, yaw = aim_at(marker)
    m.say("aim", "PASS", "pitch %.1f yaw %.1f" % (pitch, yaw))
    yield 1.5
    focus_diag(marker)
    blocker_diag(marker)

    in_focus, prompt = focus_is(marker)
    has_break = "Break it" in prompt
    m.say("prompt e08", "PASS" if (in_focus and has_break) else "FAIL",
          "'Break it' in prompt: %s; prompt: %s" % (has_break, prompt))
    yield from m.take_picture("e08_focus_prompt")

    h0 = m._hero_now() or {}
    m.key("M", 0.2)  # magic key on the focused storeroom door
    yield 1.5
    yield from m.take_picture("e08_after_magic")
    yield 1.0

    gone = e08_marker() is None
    h1 = m._hero_now() or {}
    m.say("magic key e08", "PASS" if gone else "FAIL",
          "marker gone=%s; pack %s->%s; gold %s->%s"
          % (gone, h0.get("pack", 0), h1.get("pack", 0), h0.get("gold", 0), h1.get("gold", 0)))


m.run(main_steps, hold=240, limit=900.0)
