"""t008_sw6_sun_trace.py: T008 piece hands, job sw-hand-7 (the sw-hand-6.1 analyst's PROPOSAL 1 and 2).
Changes no game code and no town light. Fresh start: Ada (thief, skin tone 0, the light hero)
stands beside the shopkeeper exactly as in beside_shopkeeper_light_hero.png (sw-hand-5).

It does five things:
  0. Logs the light: the DirectionalLight's intensity, colour, temperature and use-temperature flag;
     the SkyLight's intensity and colour; the hand's material slots and their BaseColorFactor (MID).
  1. CONTROLS (must come out the way stated, or the row says FAIL): a trace from the hand straight
     down must hit the ground; a trace across the ore shed's west wall must be blocked; a trace up
     from inside the ore shed must be blocked by its roof. Each is run with trace_complex off and on.
     If complex-off misses what complex-on hits, the building meshes lack simple collision, and the
     sun traces of the earlier job (sw-hand-6) are void.
  2. Traces a line from the light hero's hand and from the shopkeeper's head toward the sun (the
     reverse of the DirectionalLight's forward direction), with complex off and on. Logs clear or
     blocked and what blocks it. The hero's own body is ignored for the hand.
  3. Takes the shade picture: sw5_1_shade_light_hero.png (same placement as sw-hand-5).
  4. Finds the nearest spot a few metres away, still facing the same way with the shopkeeper's head
     inside the view, where the hand's sun trace is clear in both modes. Moves the hero there (a test
     placement, not a fix), traces again from the hand's real position, and takes
     sw5_1_open_sun_light_hero.png. If no spot is clear, it says so and takes no second picture.

Run from the crew folder:
    orchestration/unreal_test.sh t008_sw6_sun_trace.py
Uses the moves in dd_moves.py. Pictures land in the run's shots folder.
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

# Shopkeeper DDTalker_1 at (-1750, 1250); the hero stands at (-1450, 1250) facing 180 (toward -x).
SHOP_X, SHOP_Y = -1750.0, 1250.0
VIEW_X, VIEW_Y = -1450.0, 1250.0
LABEL_SHADE = "sw5_1_shade_light_hero"
LABEL_SUN = "sw5_1_open_sun_light_hero"
SUN_RANGE = 200000.0  # cm: 2 km toward the sun
MAX_OFF_CENTRE_DEG = 35.0  # the shopkeeper's head must stay inside the view (a 90 degree lens is +/-45)
MAX_DIST_CM = 1200.0
HEAD_HEIGHT_CM = 160.0  # fixed height above the shopkeeper's actor origin (no bounds lookup)
# Offsets (cm) from the shade spot, nearest first. Only east and small lateral moves keep the shopkeeper in view.
CANDIDATES = [(200, 0), (300, 0), (300, 300), (300, -300), (400, 0), (500, 0), (500, 300), (500, -300), (600, 0)]
# Control building: the ore shed (town_layout.json: pos 1000, 8000, yaw 90, 900 x 700 x 500, no door).
SHED_X, SHED_Y = 1000.0, 8000.0
VARIANTS = ((False, "complex-off"), (True, "complex-on"))


def _prop(obj, name):
    """A UPROPERTY read that says so when it fails, instead of a default."""
    try:
        return obj.get_editor_property(name)
    except Exception as ex:  # noqa: BLE001
        return "NOT READABLE (%s)" % ex


def _sun_light():
    w = m.world()
    best = None
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.DirectionalLight):
        c = a.get_component_by_class(unreal.DirectionalLightComponent)
        if c is None:
            m.say("SUN light", "FAIL", "DirectionalLight %s has no DirectionalLightComponent" % a.get_name())
            continue
        inten = _prop(c, "intensity")
        m.say("SUN light", "INFO", "DirectionalLight %s intensity=%s" % (a.get_name(), inten))
        if best is None or (isinstance(inten, float) and inten > best[1]):
            best = (a, inten)
    return best[0] if best else None


def _sun_dir():
    """Unit vector from a point toward the sun, or None if no sun is up."""
    sun = _sun_light()
    if sun is None:
        m.say("SUN", "FAIL", "no DirectionalLight in the level")
        return None
    f = sun.get_actor_forward_vector()  # the light's direction of travel
    up = unreal.Vector(-f.x, -f.y, -f.z)
    m.say("SUN dir", "INFO", "toward the sun = (%.3f, %.3f, %.3f)" % (up.x, up.y, up.z))
    if up.z <= 0.0:
        m.say("SUN dir", "FAIL", "the sun is below the horizon (light points upward); traces mean nothing")
        return None
    return up


def light_readout():
    """PROPOSAL 1(c): the light and the hand's material, read at runtime. Logs only; changes nothing."""
    w = m.world()
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.DirectionalLight):
        c = a.get_component_by_class(unreal.DirectionalLightComponent)
        if c is None:
            m.say("LIGHT sun", "FAIL", "%s has no DirectionalLightComponent" % a.get_name())
            continue
        m.say("LIGHT sun", "INFO", "%s intensity=%s colour=%s temperature=%s use_temperature=%s" % (
            a.get_name(), _prop(c, "intensity"), _prop(c, "light_color"),
            _prop(c, "temperature"), _prop(c, "use_temperature")))
    skies = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SkyLight)
    if not skies:
        m.say("LIGHT sky", "FAIL", "no SkyLight actor in the level")
    for s in skies:
        c = s.get_component_by_class(unreal.SkyLightComponent)
        if c is None:
            m.say("LIGHT sky", "FAIL", "%s has no SkyLightComponent" % s.get_name())
            continue
        m.say("LIGHT sky", "INFO", "%s intensity=%s colour=%s" % (
            s.get_name(), _prop(c, "intensity"), _prop(c, "light_color")))
    hand = _hand()
    if hand is None:
        m.say("LIGHT hand", "FAIL", "no DDRightHand component on the pawn")
        return
    for i in range(hand.get_num_materials()):
        mat = hand.get_material(i)
        if mat is None:
            m.say("LIGHT hand", "FAIL", "slot %d has no material" % i)
            continue
        cls = mat.get_class().get_name()
        text = "slot %d: %s (%s)" % (i, mat.get_name(), cls)
        if cls == "MaterialInstanceDynamic":
            try:
                text += ", BaseColorFactor=%s" % mat.get_vector_parameter_value("BaseColorFactor")
            except Exception as ex:  # noqa: BLE001
                text += ", BaseColorFactor NOT READABLE (%s)" % ex
        m.say("LIGHT hand", "INFO", text)


def _hit_text(res):
    if isinstance(res, tuple):
        ok = bool(res[0])
        hit = res[1] if len(res) > 1 else None
    else:
        ok = bool(res)
        hit = None
    if not ok:
        return "clear", "no hit"
    who = "unknown"
    try:
        act = hit.get_actor()
        comp = hit.get_component()
        who = "actor %s, component %s" % (act.get_name() if act else "none",
                                           comp.get_name() if comp else "none")
        pt = hit.impact_point
        who += ", at (%.0f, %.0f, %.0f)" % (pt.x, pt.y, pt.z)
    except Exception as ex:  # noqa: BLE001 - report what could be read
        who += " (hit details not readable: %s)" % ex
    return "blocked", who


def _trace_to(start, end, ignore, complex_on):
    """One line trace on the Visibility channel. Returns (status, text); status is clear, blocked or NOT RUN."""
    w = m.world()
    try:
        res = unreal.SystemLibrary.line_trace_single(
            world_context_object=w, start=start, end=end,
            trace_channel=unreal.TraceTypeQuery.ECC_VISIBILITY,
            trace_complex=complex_on, actors_to_ignore=ignore, ignore_self=True,
            draw_debug_type=unreal.DrawDebugTrace.NONE)
    except Exception as ex:  # noqa: BLE001
        return "NOT RUN", "line_trace_single failed (%s)" % ex
    return _hit_text(res)


def _trace(start, up, ignore, complex_on):
    """Trace from start toward the sun."""
    end = unreal.Vector(start.x + up.x * SUN_RANGE, start.y + up.y * SUN_RANGE, start.z + up.z * SUN_RANGE)
    return _trace_to(start, end, ignore, complex_on)


def _hand():
    p = m.pawn()
    if p is None:
        return None
    for c in p.get_components_by_class(unreal.StaticMeshComponent):
        if c.get_name() == "DDRightHand":
            return c
    return None


def _hand_point():
    h = _hand()
    return h.get_world_location() if h is not None else None


def _shop_actor():
    best = None
    for t in m.find_all("DDTalker"):
        loc = t.get_actor_location()
        d = math.hypot(loc.x - SHOP_X, loc.y - SHOP_Y)
        if best is None or d < best[0]:
            best = (d, t)
    if best is None or best[0] > 300.0:
        return None
    return best[1]


def _head(shop):
    """The shopkeeper's head: his actor location plus a fixed height (no bounds lookup, so no silent zero)."""
    loc = shop.get_actor_location()
    return unreal.Vector(loc.x, loc.y, loc.z + HEAD_HEIGHT_CM)


def _angle_from_view(view_x, view_y, point):
    """Degrees between the view direction (yaw 180, toward -x) and the point, and the distance in cm."""
    vx, vy = point.x - view_x, point.y - view_y
    n = math.hypot(vx, vy) or 1.0
    cos_a = max(-1.0, min(1.0, -vx / n))
    return math.degrees(math.acos(cos_a)), n


def _want(row, want, st, txt):
    """A control row: PASS only if the trace came out the way it must."""
    if st == want:
        m.say(row, "PASS", "%s, as it must be: %s" % (st, txt))
        return True
    m.say(row, "FAIL", "%s, but it must be %s: %s" % (st, want, txt))
    return False


def controls(hand_point):
    """PROPOSAL 1(a) and 2: traces that must hit, and must be blocked, each in both collision modes."""
    p = m.pawn()
    if hand_point is None:
        m.say("CTRL", "FAIL", "no hand point; controls not run")
        return False
    cases = (
        # (name, start, end, ignore, the answer it must give)
        ("ground below hand", hand_point,
         unreal.Vector(hand_point.x, hand_point.y, hand_point.z - 1000.0), [p], "blocked"),
        ("shed west wall", unreal.Vector(400.0, SHED_Y, 200.0),
         unreal.Vector(1000.0, SHED_Y, 200.0), [], "blocked"),
        ("shed roof from inside", unreal.Vector(SHED_X, SHED_Y, 150.0),
         unreal.Vector(SHED_X, SHED_Y, 100150.0), [], "blocked"),
        # PROPOSAL 2 negative control: open sky above the town must come out CLEAR.
        # If every trace reads blocked, this row fails.
        ("open sky (must be clear)", unreal.Vector(0.0, 0.0, 20000.0),
         unreal.Vector(0.0, 0.0, 30000.0), [], "clear"),
    )
    all_ok = True
    for name, a, b, ign, want in cases:
        got = {}
        for cx, label in VARIANTS:
            st, txt = _trace_to(a, b, ign, cx)
            got[cx] = st
            all_ok = _want("CTRL %s %s" % (name, label), want, st, txt) and all_ok
        if want == "blocked" and got[False] == "clear" and got[True] == "blocked":
            m.say("CTRL %s collision" % name, "FAIL",
                  "complex-off misses what complex-on hits: the mesh lacks simple collision; "
                  "sw-hand-6 sun results are void")
            all_ok = False
    return all_ok


def sun_check(tag, up, hp):
    """Trace the hand and the shopkeeper's head toward the sun, both collision modes. Rows are readings."""
    p = m.pawn()
    shop = _shop_actor()
    if hp is None:
        m.say("SUN %s hand" % tag, "FAIL", "no DDRightHand component on the pawn")
    else:
        for cx, label in VARIANTS:
            st, txt = _trace(hp, up, [p], cx)
            m.say("SUN %s hand %s" % (tag, label), "FAIL" if st == "NOT RUN" else "INFO",
                  "%s: hand at (%.0f, %.0f, %.0f): %s" % (st, hp.x, hp.y, hp.z, txt))
    if shop is None:
        m.say("SUN %s shopkeeper" % tag, "FAIL", "no DDTalker near the shopkeeper spot")
        return
    head = _head(shop)
    for cx, label in VARIANTS:
        st, txt = _trace(head, up, [p, shop], cx)
        m.say("SUN %s shopkeeper hero-ignored %s" % (tag, label), "FAIL" if st == "NOT RUN" else "INFO",
              "%s: head at (%.0f, %.0f, %.0f) [hero ignored]: %s" % (st, head.x, head.y, head.z, txt))
        st2, txt2 = _trace(head, up, [shop], cx)
        m.say("SUN %s shopkeeper hero-counted %s" % (tag, label), "FAIL" if st2 == "NOT RUN" else "INFO",
              "%s: head at (%.0f, %.0f, %.0f) [hero counted]: %s" % (st2, head.x, head.y, head.z, txt2))


def find_open_sun(hand_point, up):
    """The nearest candidate spot where the hand's sun trace is clear in both modes and the shopkeeper stays in view."""
    p = m.pawn()
    shop = _shop_actor()
    if shop is None or hand_point is None:
        return None
    head = _head(shop)
    for dx, dy in CANDIDATES:
        ang, dist = _angle_from_view(VIEW_X + dx, VIEW_Y + dy, head)
        hp = unreal.Vector(hand_point.x + dx, hand_point.y + dy, hand_point.z)
        st_off, txt_off = _trace(hp, up, [p], False)
        st_on, txt_on = _trace(hp, up, [p], True)
        ok = (st_off == "clear" and st_on == "clear"
              and ang <= MAX_OFF_CENTRE_DEG and dist <= MAX_DIST_CM)
        m.say("SUNSPOT (%d,%d)" % (dx, dy), "INFO",
              "hand complex-off %s (%s), complex-on %s (%s); shopkeeper %.0f deg off centre, %.0f cm away; %s" % (
                  st_off, txt_off, st_on, txt_on, ang, dist, "CHOSEN" if ok else "not used"))
        if ok:
            return dx, dy
    return None


def place_view():
    """Set the pawn beside the shopkeeper and face him (teleport, no walking). Same as sw-hand-5."""
    p = m.pawn()
    c = m.controller()
    if p is None or c is None:
        m.say("place_view", "FAIL", "no pawn or controller")
        return False
    z = p.get_actor_location().z
    p.set_actor_location(unreal.Vector(VIEW_X, VIEW_Y, z), False, False)
    c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=180.0))
    m.say("place_view", "PASS", "pawn at x=%s y=%s facing 180 (shopkeeper at x=%s)" % (VIEW_X, VIEW_Y, SHOP_X))
    yield 0.6
    return True


def move_to_sun(dx, dy):
    """Test placement only: the same facing, moved (dx, dy) cm. Not a change to the hand or to the light."""
    p = m.pawn()
    c = m.controller()
    if p is None or c is None:
        m.say("move_to_sun", "FAIL", "no pawn or controller")
        return False
    z = p.get_actor_location().z
    p.set_actor_location(unreal.Vector(VIEW_X + dx, VIEW_Y + dy, z), False, False)
    c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=180.0))
    m.say("move_to_sun", "PASS", "pawn moved to x=%s y=%s facing 180 (offset %d, %d cm)" % (
        VIEW_X + dx, VIEW_Y + dy, dx, dy))
    yield 1.0
    return True


def main_steps():
    yield from m.start_hero("thief", "Ada")  # skin tone 0, the light hero
    yield 1.0
    yield from place_view()
    yield 1.0
    up = _sun_dir()
    if up is None:
        return
    light_readout()
    hand_point = _hand_point()
    controls(hand_point)
    sun_check("shade", up, hand_point)
    yield from m.take_picture(LABEL_SHADE)
    spot = find_open_sun(hand_point, up)
    if spot is None:
        m.say("OPEN_SUN", "FAIL", "no candidate spot had a clear sun trace from the hand in both modes; no second picture")
        return
    dx, dy = spot
    ok = yield from move_to_sun(dx, dy)
    if not ok:
        return
    yield 0.5
    sun_check("open sun", up, _hand_point())
    yield from m.take_picture(LABEL_SUN)


m.run(main_steps, level="/Game/Maps/TownLevel")
