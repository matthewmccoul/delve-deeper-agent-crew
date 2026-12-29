"""t008_look_qa_test (QA Tester, T008-qa-look, 2026-12-27): step 3 of work/T008/design/look-plan.md.
One run, look rule switched on (dd.Look.Legacy 0). Changes no game code and presses E only once, on a noticed floor
plate when nothing is in focus. Never presses E on the Descent, never presses Escape.

For each kind of thing (town, then dungeon):
  aim   - stand ~150 cm from its aim point (GetLookAimPoint), aim the camera at that point: it must take focus.
  yaw15 / pit15 - turn 15 degrees off: focused only when the rule says so (angle less spread-cover <= dd.Look.Angle).
  away  - turn round: it must not be focused; anything focused must be near the dot.
  old   - stand the old tests' way (pitch 0, yaw at the actor root): is it focused? (which old tests may now fail)
  wall  - stand where a wall is between eye and aim: it must not be focused.
Then: pairs (two things close together, up/down), the holder rule, a wide door's edge (MaxRadius 50 vs 0),
a noticed plate with no focus (E disarms), and dd.Look.Legacy 1 (old rule back). Rows go to
Saved/Screenshots/T008/t008_look_qa_test_results.txt."""
import math
import os
import sys
import unreal
try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

ANGLE = 11.0          # dd.Look.Angle default
MAXR = 50.0           # dd.Look.MaxRadius default
STATE = {"eye_dz": 64.0, "floor_off": 90.0, "counts": {}}
CAPS = {"DDDemoInteractable": 99, "DDChest": 3, "DDTorchHolder": 3, "DDLootPile": 3, "DDSearchStone": 4,
        "DDTalker": 6, "DDTownFigure": 4, "DDTorchBarrel": 2, "DDSceneDoor": 2, "DDBodyInteractable": 2}
DOOR_MARKER_CAP = 4
PLATES = [("trap_pit_01", 6500.0, 1400.0, 6500.0, 1580.0), ("trap_dart_01", 4650.0, 2400.0, 4650.0, 2620.0)]


def tally(res):
    STATE["counts"][res] = STATE["counts"].get(res, 0) + 1


def row(name, res, text):
    tally(res)
    m.say(name, res, text)


# ---------------------------------------------------------------- reading the game

def pid(a):
    try:
        return a.get_path_name() if a is not None else None
    except Exception:  # noqa: BLE001
        return None


def same(a, b):
    return a is not None and b is not None and pid(a) == pid(b)


def focus():
    ok, f = m.call(m.pawn(), "GetFocus")
    return m._unpack(f) if ok else None


def cls(a):
    try:
        return a.get_class().get_name()
    except Exception:  # noqa: BLE001
        return "?"


def prompt(a):
    v = m.ret(m.call(a, "GetPromptText"))
    return str(v) if v is not None else ""


def label(a):
    if a is None:
        return "none"
    did = m.ret(m.call(a, "GetDemoId"))
    if not did:
        did = m.ret(m.call(a, "get_npc_id"))
    return "%s[%s]'%s'" % (cls(a), did or a.get_name(), prompt(a).replace("\n", " ")[:60])


def heal():
    if m.HERO["id"]:
        m.call(m.store(), "heal_character", m.HERO["id"], 99)


def cam():
    cm = unreal.GameplayStatics.get_player_camera_manager(m.world(), 0)
    return cm.get_camera_location(), cm.get_camera_rotation()


def interactables():
    w = m.world()
    if w is None:
        return []
    try:
        return list(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.DDDemoInteractable))
    except Exception:  # noqa: BLE001
        return [a for a in m.find_all("DD") if hasattr(a, "get_demo_id")]


def floor_doors():
    return [d for d in m.find_all("DDFloorDoor")]


def sight_target(a):
    """The thing the look rule aims at: the linked door for a door marker (nearest DDFloorDoor within 200 cm)."""
    if cls(a) != "DDDemoInteractable":
        return a
    al = a.get_actor_location()
    best, bd = None, 200.0
    for d in floor_doors():
        dd = m.dist2(d.get_actor_location(), al)
        if dd < bd:
            best, bd = d, dd
    return best or a


def aim_of(a):
    v = m.ret(m.call(m.pawn(), "GetLookAimPoint", a))
    if v is None or (abs(v.x) < 0.01 and abs(v.y) < 0.01 and abs(v.z) < 0.01):
        return None
    return v


def spread_of(a):
    t = sight_target(a)
    for only_colliding in (True, False):
        try:
            _o, e = t.get_actor_bounds(only_colliding)
            if e.x > 0.01 or e.y > 0.01:
                return max(e.x, e.y)
        except Exception:  # noqa: BLE001
            pass
    return 0.0


def reach_of(a):
    return 170.0 if cls(a) == "DDTorchHolder" else 280.0


# ---------------------------------------------------------------- geometry

def vsub(a, b):
    return unreal.Vector(a.x - b.x, a.y - b.y, a.z - b.z)


def vlen(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def rot_to(eye, aim):
    dx, dy, dz = aim.x - eye.x, aim.y - eye.y, aim.z - eye.z
    return math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx))


def dir_of(pitch, yaw):
    p, y = math.radians(pitch), math.radians(yaw)
    return (math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p))


def rule_angle(eye, rot, a):
    """The rule's effective angle for thing a seen from eye along rot: raw 3D angle less atan(min(spread,MaxR)/dist)."""
    aim = aim_of(a)
    if aim is None:
        return None, None
    to = vsub(aim, eye)
    dist = vlen(to) or 1.0
    d = dir_of(rot.pitch, rot.yaw)
    dot = max(-1.0, min(1.0, (d[0] * to.x + d[1] * to.y + d[2] * to.z) / dist))
    raw = math.degrees(math.acos(dot))
    cover = math.degrees(math.atan(min(spread_of(a), MAXR) / dist))
    return max(0.0, raw - cover), raw


def ignore_list():
    p = m.pawn()
    out = [p]
    try:
        out += list(p.get_attached_actors())
    except Exception:  # noqa: BLE001
        pass
    return out


def hit_parts(h):
    if h is None:
        return None
    try:
        t = tuple(h.to_tuple())
    except Exception:  # noqa: BLE001
        try:
            t = tuple(unreal.GameplayStatics.break_hit_result(h))
        except Exception:  # noqa: BLE001
            return None
    acts = [x for x in t if isinstance(x, unreal.Actor)]
    vecs = [x for x in t if isinstance(x, unreal.Vector)]
    return {"actor": acts[0] if acts else None, "impact": vecs[1] if len(vecs) > 1 else None}


def trace(a, b):
    """Returns (blocked, hit actor, impact)."""
    res = unreal.SystemLibrary.line_trace_single(
        world_context_object=m.world(), start=a, end=b,
        trace_channel=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, trace_complex=True,
        actors_to_ignore=ignore_list(), draw_debug_type=unreal.DrawDebugTrace.NONE, ignore_self=True)
    items = res if isinstance(res, tuple) else (res,)
    blocked, hit = False, None
    for x in items:
        if isinstance(x, bool):
            blocked = blocked or x
        else:
            hit = x
    parts = hit_parts(hit) or {"actor": None, "impact": None}
    if parts["actor"] is not None:
        blocked = True
    return blocked, parts["actor"], parts["impact"]


def is_or_attached(a, target):
    cur = a
    for _ in range(8):
        if cur is None or target is None:
            return False
        if same(cur, target):
            return True
        cur = cur.get_attach_parent_actor()
    return False


def clear_to(eye, aim, thing):
    tgt = sight_target(thing)
    blocked, act, imp = trace(eye, aim)
    if not blocked:
        return True, None
    if act is not None and (is_or_attached(act, thing) or is_or_attached(act, tgt)):
        return True, act
    if imp is not None and vlen(vsub(imp, aim)) < 40.0:
        return True, act
    return False, act


def floor_z(x, y, ref_z):
    """Floor height under (x, y) near the current floor, or None."""
    blocked, _act, imp = trace(unreal.Vector(x, y, ref_z + 100.0), unreal.Vector(x, y, ref_z - 400.0))
    if not blocked or imp is None:
        return None
    return imp.z


def roomy(x, y, z):
    """No wall within 50 cm of the stand point at waist height (traces from outside in, so a point inside a wall fails)."""
    for k in range(8):
        a = math.radians(k * 45.0)
        out = unreal.Vector(x + math.cos(a) * 50.0, y + math.sin(a) * 50.0, z)
        blocked, _act, _imp = trace(out, unreal.Vector(x, y, z))
        if blocked:
            return False
    return True


def stand_spots(thing, aim, dists, want_clear=True):
    """Stand points (x, y, z_pawn) around the aim point, d cm away flat, inside reach of the thing."""
    p = m.pawn()
    pz = p.get_actor_location().z
    tl = thing.get_actor_location()
    out = []
    for d in dists:
        for k in range(16):
            a = math.radians(k * 22.5)
            x, y = aim.x + math.cos(a) * d, aim.y + math.sin(a) * d
            if math.hypot(x - tl.x, y - tl.y) >= reach_of(thing) - 15.0:
                continue
            fz = floor_z(x, y, pz - STATE["floor_off"])
            if fz is None or abs(fz - (pz - STATE["floor_off"])) > 120.0:
                continue
            z = fz + STATE["floor_off"]
            if abs(z - tl.z) >= 240.0:
                continue
            if not roomy(x, y, z):
                continue
            eye = unreal.Vector(x, y, z + STATE["eye_dz"])
            ok, _act = clear_to(eye, aim, thing)
            back, _a2, _i2 = trace(aim, eye)
            back_ok = (not back) or (_a2 is not None and is_or_attached(_a2, thing))
            if want_clear and ok and back_ok:
                out.append((x, y, z))
            elif not want_clear and not ok:
                out.append((x, y, z))
        if out:
            return out
    return out


def place(x, y, z):
    m.pawn().set_actor_location(unreal.Vector(x, y, z), False, True)


def look(pitch, yaw):
    m.controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))


def aim_camera_at(pt):
    """Generator: turn so the camera's dot is on pt, from the real camera place."""
    eye, _r = cam()
    pitch, yaw = rot_to(eye, pt)
    look(pitch, yaw)
    yield 0.15
    eye, _r = cam()
    pitch, yaw = rot_to(eye, pt)
    look(pitch, yaw)
    yield 0.5


def read_focus(tag):
    """Focus now, its label and whether it is near the dot by the rule (no prompt with nothing near the dot)."""
    f = focus()
    eye, r = cam()
    if f is None:
        return None, "focus none", True
    ang, raw = rule_angle(eye, r, f)
    near = ang is not None and ang <= ANGLE + 1.0
    return f, "focus %s (rule angle %s, raw %s)" % (
        label(f), "%.1f" % ang if ang is not None else "?", "%.1f" % raw if raw is not None else "?"), near


# ---------------------------------------------------------------- per thing

def kind_key(a):
    c = cls(a)
    if c != "DDDemoInteractable":
        return c
    if sight_target(a) is not a:
        return "DDDemoInteractable:door-marker"
    did = m.ret(m.call(a, "GetDemoId"))
    return "DDDemoInteractable:%s" % (did or a.get_name())


def test_thing(t, where, shots):
    heal()
    lab = label(t)
    key = kind_key(t)
    name = "%s %s" % (where, key)
    if not prompt(t):
        row(name + " aim", "N/A", "%s has no prompt now (hidden or hostile): never a focus candidate" % lab)
        return
    aim = aim_of(t)
    if aim is None:
        row(name + " aim", "BLOCKED", "%s: GetLookAimPoint gave zero" % lab)
        return
    near_d = 120.0 if cls(t) == "DDTorchHolder" else 150.0
    spots = stand_spots(t, aim, [near_d, near_d - 25.0, near_d + 30.0])
    if not spots:
        row(name + " aim", "BLOCKED", "%s: no clear stand 125-180 cm from aim %s" % (lab, aim))
        return
    x, y, z = spots[0]
    place(x, y, z)
    yield 0.3
    yield from aim_camera_at(aim)
    f, ftxt, near = read_focus("aim")
    eye, r = cam()
    dist = vlen(vsub(aim, eye))
    ok = same(f, t)
    row(name + " aim", "PASS" if ok else "FAIL",
        "%s; stand %.0f cm (3D %.0f) pitch %.1f yaw %.1f; %s; spread %.0f"
        % (lab, math.hypot(x - aim.x, y - aim.y), dist, r.pitch, r.yaw, ftxt, spread_of(t)))
    if shots.get(key, 0) < 1 and key in ("DDChest", "DDDemoInteractable:door-marker", "DDTalker", "DDTorchHolder",
                                         "DDLootPile", "DDSceneDoor", "DDTownFigure"):
        shots[key] = 1
        yield from m.shot_ui("look_%s_%s" % (where, key.replace(":", "_")))
    base_p, base_y = r.pitch, r.yaw
    # 15 degrees off in yaw, then in pitch (down)
    for tag, dp, dy in (("yaw15", 0.0, 15.0), ("pit15", -15.0, 0.0)):
        look(base_p + dp, base_y + dy)
        yield 0.5
        eye, r2 = cam()
        ang, raw = rule_angle(eye, r2, t)
        f, ftxt, near = read_focus(tag)
        expect = ang is not None and ang <= ANGLE
        border = ang is not None and abs(ang - ANGLE) < 1.0
        got = same(f, t)
        if got == expect or border:
            res = "PASS"
        elif expect and f is not None and near:
            res = "PASS"  # another thing nearer the dot may win
        else:
            res = "FAIL"
        row(name + " " + tag, res, "rule angle %.1f (raw %.1f) -> expect %s%s; %s; near-dot %s"
            % (ang or 0.0, raw or 0.0, "focused" if expect else "not focused", " (borderline)" if border else "",
               ftxt, near))
    # turned away
    look(0.0, base_y + 180.0)
    yield 0.5
    f, ftxt, near = read_focus("away")
    res = "PASS" if (not same(f, t) and near) else "FAIL"
    row(name + " away", res, "turned round: %s; near-dot %s" % (ftxt, near))
    if shots.get("away", 0) < 1 and f is None:
        shots["away"] = 1
        yield from m.shot_ui("look_%s_away_none" % where)
    # the old tests' stand: pitch 0, yaw at the actor root, same stand point
    tl = t.get_actor_location()
    look(0.0, math.degrees(math.atan2(tl.y - y, tl.x - x)))
    yield 0.5
    f, ftxt, near = read_focus("old")
    row(name + " old-stand", "INFO", "pitch 0 at root from %.0f cm: %s -> %s"
        % (math.hypot(tl.x - x, tl.y - y), ftxt, "still focused" if same(f, t) else "NOT focused (old-style stand fails)"))
    # through a wall
    heal()
    wall = stand_spots(t, aim, [180.0, 230.0, 150.0], want_clear=False)
    if not wall:
        row(name + " wall", "N/A", "no stand found with a wall between eye and aim")
        return
    x, y, z = wall[0]
    place(x, y, z)
    yield 0.3
    yield from aim_camera_at(aim)
    eye, r = cam()
    ok_line, blocker = clear_to(eye, aim, t)
    f, ftxt, near = read_focus("wall")
    if ok_line:
        row(name + " wall", "N/A", "stand moved; line now clear (%s)" % ftxt)
    else:
        row(name + " wall", "FAIL" if same(f, t) else "PASS", "blocked by %s; %s"
            % (blocker.get_name() if blocker is not None else "world geometry", ftxt))


# ---------------------------------------------------------------- pairs, holder, wide door, plate, legacy

def pair_spot(a, b, need_updown):
    pa, pb = aim_of(a), aim_of(b)
    if pa is None or pb is None:
        return None
    mid = unreal.Vector((pa.x + pb.x) / 2, (pa.y + pb.y) / 2, (pa.z + pb.z) / 2)
    pz = m.pawn().get_actor_location().z
    for d in (140.0, 170.0, 120.0, 200.0):
        for k in range(24):
            ang = math.radians(k * 15.0)
            x, y = mid.x + math.cos(ang) * d, mid.y + math.sin(ang) * d
            ok_r = True
            for t in (a, b):
                tl = t.get_actor_location()
                if math.hypot(x - tl.x, y - tl.y) >= reach_of(t) - 20.0:
                    ok_r = False
            if not ok_r:
                continue
            fz = floor_z(x, y, pz - STATE["floor_off"])
            if fz is None or abs(fz - (pz - STATE["floor_off"])) > 120.0:
                continue
            z = fz + STATE["floor_off"]
            if not roomy(x, y, z):
                continue
            eye = unreal.Vector(x, y, z + STATE["eye_dz"])
            if not clear_to(eye, pa, a)[0] or not clear_to(eye, pb, b)[0]:
                continue
            ra, rb = rot_to(eye, pa), rot_to(eye, pb)
            dyaw = abs((ra[1] - rb[1] + 180.0) % 360.0 - 180.0)
            dpit = abs(ra[0] - rb[0])
            if need_updown and not (dyaw < 20.0 and dpit > 12.0):
                continue
            if not need_updown and not (6.0 < math.hypot(dyaw, dpit) < 30.0):
                continue
            return (x, y, z, ra, rb, dyaw, dpit)
    return None


def run_pair(a, b, tag, shot):
    heal()
    for need_updown in (True, False):
        s = pair_spot(a, b, need_updown)
        if s is not None:
            break
    if s is None:
        row("pair %s" % tag, "N/A", "%s / %s: no stand sees both close together" % (label(a), label(b)))
        return
    x, y, z, ra, rb, dyaw, dpit = s
    kind = "up/down" if need_updown else "side by side"
    place(x, y, z)
    yield 0.3
    res = []
    for t in (a, b):
        yield from aim_camera_at(aim_of(t))
        f, ftxt, near = read_focus("pair")
        res.append(same(f, t))
        row("pair %s aim %s" % (tag, label(t)), "PASS" if same(f, t) else "FAIL",
            "%s (yaw apart %.1f, pitch apart %.1f): %s" % (kind, dyaw, dpit, ftxt))
        if shot:
            yield from m.shot_ui("look_pair_%s_%s" % (tag, "a" if t is a else "b"))
    # sweep from a to b and count changes
    yield from aim_camera_at(aim_of(a))
    eye, _r = cam()
    p0, y0 = rot_to(eye, aim_of(a))
    p1, y1 = rot_to(eye, aim_of(b))
    dy = (y1 - y0 + 180.0) % 360.0 - 180.0
    seq = []
    steps = max(6, int(max(abs(p1 - p0), abs(dy)) / 2.0))
    for i in range(steps + 6):
        k = min(1.0, i / float(steps))
        look(p0 + (p1 - p0) * k, y0 + dy * k)
        yield 0.05
        f = focus()
        n = label(f) if f is not None else "none"
        if not seq or seq[-1] != n:
            seq.append(n)
    things = [s_ for s_ in seq if s_ != "none"]
    back = any(things[i] in things[:i] for i in range(len(things)))
    switches = sum(1 for i in range(1, len(things)) if things[i] != things[i - 1])
    row("pair %s sweep" % tag, "PASS" if (switches <= 1 and not back) else "FAIL",
        "%d steps of <=2 deg each 0.05 s; changes: %s" % (steps, " -> ".join(seq)))


def run_holder(holders, others):
    for h in holders:
        if not prompt(h):
            continue
        for o in others:
            if not prompt(o) or m.dist2(h.get_actor_location(), o.get_actor_location()) > 250.0:
                continue
            pa, pb = aim_of(h), aim_of(o)
            if pa is None or pb is None:
                continue
            hl = h.get_actor_location()
            pz = m.pawn().get_actor_location().z
            for k in range(24):
                for d in (110.0, 140.0):
                    ang = math.radians(k * 15.0)
                    x, y = hl.x + math.cos(ang) * d, hl.y + math.sin(ang) * d
                    ol = o.get_actor_location()
                    if math.hypot(x - ol.x, y - ol.y) >= reach_of(o) - 20.0:
                        continue
                    fz = floor_z(x, y, pz - STATE["floor_off"])
                    if fz is None or abs(fz - (pz - STATE["floor_off"])) > 120.0:
                        continue
                    z = fz + STATE["floor_off"]
                    if not roomy(x, y, z):
                        continue
                    eye = unreal.Vector(x, y, z + STATE["eye_dz"])
                    if not clear_to(eye, pa, h)[0] or not clear_to(eye, pb, o)[0]:
                        continue
                    rot = rot_to(eye, pa)
                    ro = unreal.Rotator(roll=0.0, pitch=rot[0], yaw=rot[1])
                    ang_o, _raw = rule_angle(eye, ro, o)
                    if ang_o is None or ang_o > ANGLE - 1.5:
                        continue
                    heal()
                    place(x, y, z)
                    yield 0.3
                    yield from aim_camera_at(pa)
                    f, ftxt, near = read_focus("holder")
                    row("holder gives way", "PASS" if same(f, o) else "FAIL",
                        "dot on holder %s, other %s inside the window (angle %.1f): %s"
                        % (label(h), label(o), ang_o, ftxt))
                    yield from m.shot_ui("look_holder_gives_way")
                    return
    row("holder gives way", "N/A", "no stand found with a holder and another thing both inside the window")


def run_wide(markers):
    for mk in markers:
        door = sight_target(mk)
        if door is mk or not prompt(mk):
            continue
        aim = aim_of(mk)
        if aim is None:
            continue
        sp = spread_of(mk)
        fwd, rgt = door.get_actor_forward_vector(), door.get_actor_right_vector()
        pz = m.pawn().get_actor_location().z
        for nrm, wid in ((fwd, rgt), (rgt, fwd)):
            for s in (1.0, -1.0):
                for w in (1.0, -1.0):
                    x, y = aim.x + nrm.x * 150.0 * s, aim.y + nrm.y * 150.0 * s
                    ml = mk.get_actor_location()
                    if math.hypot(x - ml.x, y - ml.y) >= 265.0:
                        continue
                    fz = floor_z(x, y, pz - STATE["floor_off"])
                    if fz is None or abs(fz - (pz - STATE["floor_off"])) > 120.0:
                        continue
                    z = fz + STATE["floor_off"]
                    if not roomy(x, y, z):
                        continue
                    eye = unreal.Vector(x, y, z + STATE["eye_dz"])
                    if not clear_to(eye, aim, mk)[0]:
                        continue
                    edge = unreal.Vector(aim.x + wid.x * 40.0 * w, aim.y + wid.y * 40.0 * w, aim.z)
                    heal()
                    place(x, y, z)
                    yield 0.3
                    got = {}
                    for mr in (50, 0):
                        m.cmd("dd.Look.MaxRadius %d" % mr)
                        yield 0.2
                        yield from aim_camera_at(edge)
                        f, ftxt, near = read_focus("wide")
                        eye2, r2 = cam()
                        got[mr] = (same(f, mk), ftxt, r2)
                        yield from m.shot_ui("look_wide_door_maxr%d" % mr)
                    m.cmd("dd.Look.MaxRadius 50")
                    yield 0.2
                    ok = got[50][0] and not got[0][0]
                    row("wide door edge", "PASS" if ok else "FAIL",
                        "%s door %s spread %.0f: dot 40 cm off the aim at 150 cm; MaxRadius 50 -> %s; MaxRadius 0 -> %s"
                        % (label(mk), door.get_name(), sp, got[50][1], got[0][1]))
                    return
    row("wide door edge", "N/A", "no clear stand 150 cm in front of a door")


def plate_for(tid, px, py):
    for pl in m.find_all("DDTrapPlate"):
        if str(m.ret(m.call(pl, "GetTrapId")) or "") == tid:
            return pl
    for pl in m.find_all("DDTrapPlate"):
        loc = pl.get_actor_location()
        if math.hypot(loc.x - px, loc.y - py) < 150.0:
            return pl
    return None


def run_plate():
    for tid, px, py, nx, ny in PLATES:
        pl = plate_for(tid, px, py)
        if pl is None:
            row("plate %s" % tid, "N/A", "plate not in level")
            continue
        heal()
        if m.ret(m.call(m.store(), "IsTrapSprung", tid)) or m.ret(m.call(m.store(), "IsTrapDisarmed", tid)):
            row("plate %s" % tid, "N/A", "already sprung or disarmed")
            continue
        pz = m.pawn().get_actor_location().z
        place(nx, ny, pz)
        yield 0.4
        m.stand_at(pl, 300.0)
        yield 0.4
        presses = 0
        while not m.ret(m.call(pl, "IsNoticed")) and presses < 20:
            heal()
            m.key("F", 0.2)
            presses += 1
            yield 1.2
        if not m.ret(m.call(pl, "IsNoticed")):
            row("plate %s noticed" % tid, "N/A", "warrior did not notice it in %d searches; E case not run" % presses)
            continue
        row("plate %s noticed" % tid, "INFO", "noticed after %d searches" % presses)
        heal()
        m.stand_at(pl, 150.0)
        yield 0.3
        yield from aim_camera_at(pl.get_actor_location())
        f, ftxt, near = read_focus("plate")
        yield from m.shot_ui("look_plate_%s" % tid)
        if f is not None:
            row("plate %s E" % tid, "FAIL", "aiming at a noticed plate, something else holds focus, E not pressed: %s"
                % ftxt)
            continue
        m.key("E", 0.2)
        yield 1.5
        dis = m.ret(m.call(m.store(), "IsTrapDisarmed", tid))
        spr = m.ret(m.call(m.store(), "IsTrapSprung", tid))
        heal()
        if dis:
            row("plate %s E" % tid, "PASS", "no focus; E disarmed the plate")
        elif spr:
            row("plate %s E" % tid, "PASS", "no focus; E acted on the plate: ROLL-FAILED, it sprang")
        else:
            row("plate %s E" % tid, "FAIL", "no focus; E pressed; plate neither disarmed nor sprung")
        return
    return


def run_legacy(chest, door_marker):
    m.cmd("dd.Look.Legacy 1")
    yield 0.3
    try:
        heal()
        aim = aim_of(chest)
        spots = stand_spots(chest, aim, [150.0, 125.0, 180.0]) if aim is not None else []
        if not spots:
            row("legacy", "N/A", "no stand at the chest")
            return
        x, y, z = spots[0]
        place(x, y, z)
        yield 0.3
        yield from aim_camera_at(aim)
        f, ftxt, near = read_focus("legacy aim")
        row("legacy 1 chest aim", "PASS" if same(f, chest) else "FAIL", "old rule, dot on chest: %s" % ftxt)
        eye, r = cam()
        look(-40.0, r.yaw)
        yield 0.4
        fd = focus()
        look(30.0, r.yaw)
        yield 0.4
        fu = focus()
        row("legacy 1 pitch ignored", "PASS" if same(fd, fu) else "FAIL",
            "old rule looks only at yaw: down -> %s, up -> %s" % (label(fd), label(fu)))
        look(0.0, r.yaw + 180.0)
        yield 0.4
        fa = focus()
        row("legacy 1 turned away", "PASS" if fa is not None else "FAIL",
            "old rule falls back to the nearest in reach: %s (new rule gives none)" % label(fa))
    finally:
        m.cmd("dd.Look.Legacy 0")
        yield 0.3


# ---------------------------------------------------------------- main

def measure():
    p = m.pawn()
    pl = p.get_actor_location()
    eye, _r = cam()
    STATE["eye_dz"] = eye.z - pl.z
    blocked, _a, imp = trace(pl, unreal.Vector(pl.x, pl.y, pl.z - 400.0))
    if blocked and imp is not None:
        STATE["floor_off"] = pl.z - imp.z
    row("measure", "INFO", "eye %.0f cm above pawn origin, pawn origin %.0f above floor"
        % (STATE["eye_dz"], STATE["floor_off"]))


def pick_things(where):
    things = interactables()
    groups = {}
    for t in things:
        k = kind_key(t)
        groups.setdefault(k, []).append(t)
    chosen = []
    for k in sorted(groups):
        cap = DOOR_MARKER_CAP if k == "DDDemoInteractable:door-marker" else CAPS.get(k.split(":")[0], 3)
        lst = groups[k]
        withp = [t for t in lst if prompt(t)] + [t for t in lst if not prompt(t)]
        chosen += withp[:cap]
    row("%s things" % where, "INFO", "%d interactables; kinds: %s"
        % (len(things), ", ".join("%s x%d" % (k, len(groups[k])) for k in sorted(groups))))
    # hostile talkers last
    chosen.sort(key=lambda t: 1 if cls(t) == "DDTalker" and where == "dungeon" else 0)
    return chosen


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 2.0
    m.cmd("dd.Look.Legacy 0")
    m.cmd("dd.Look.Angle 11")
    m.cmd("dd.Look.MaxRadius 50")
    m.cmd("dd.Look.Hold 0.15")
    yield 0.5
    measure()
    shots = {}
    for t in pick_things("town"):
        try:
            yield from test_thing(t, "town", shots)
        except Exception as e:  # noqa: BLE001
            row("town %s" % kind_key(t), "ERROR", "%s: %s" % (label(t), e))
    yield from m.go_down()
    waited = 0.0
    while waited < 15.0 and not (m.find_all("DDChest") and m.find_all("DDFloorDoor")):
        yield 0.5
        waited += 0.5
    yield 1.5
    m.cmd("dd.Look.Legacy 0")
    yield 0.5
    measure()
    shots = {}
    dungeon = pick_things("dungeon")
    for t in dungeon:
        try:
            yield from test_thing(t, "dungeon", shots)
        except Exception as e:  # noqa: BLE001
            row("dungeon %s" % kind_key(t), "ERROR", "%s: %s" % (label(t), e))
    every = interactables()
    chests = [c for c in every if cls(c) == "DDChest" and prompt(c)]
    markers = [c for c in every if kind_key(c) == "DDDemoInteractable:door-marker" and prompt(c)]
    holders = [c for c in every if cls(c) == "DDTorchHolder"]
    small = [c for c in every if cls(c) in ("DDChest", "DDLootPile", "DDDemoInteractable") and prompt(c)]
    # pairs: chest_01 first, then other chest/loot next to a door marker
    pairs = []
    for c in sorted(chests + [c for c in every if cls(c) == "DDLootPile" and prompt(c)],
                    key=lambda a: 0 if m.ret(m.call(a, "GetDemoId")) == "chest_01" else 1):
        near_m = [mk for mk in markers if m.dist2(mk.get_actor_location(), c.get_actor_location()) < 260.0]
        if near_m:
            pairs.append((c, m.nearest(near_m, c.get_actor_location())))
    if not pairs:
        for i, a in enumerate(small):
            for b in small[i + 1:]:
                if m.dist2(a.get_actor_location(), b.get_actor_location()) < 220.0:
                    pairs.append((a, b))
    for i, (a, b) in enumerate(pairs[:3]):
        try:
            yield from run_pair(a, b, str(i + 1), i == 0)
        except Exception as e:  # noqa: BLE001
            row("pair %d" % (i + 1), "ERROR", str(e))
    if not pairs:
        row("pair", "N/A", "no two things within 260 cm")
    bodies = [c for c in every if cls(c) == "DDBodyInteractable"]
    row("body in doorway", "NOT RUN", "no body in this run (%d DDBodyInteractable)" % len(bodies))
    try:
        yield from run_holder(holders, [c for c in every if cls(c) != "DDTorchHolder"])
    except Exception as e:  # noqa: BLE001
        row("holder gives way", "ERROR", str(e))
    try:
        yield from run_wide(markers)
    except Exception as e:  # noqa: BLE001
        m.cmd("dd.Look.MaxRadius 50")
        row("wide door edge", "ERROR", str(e))
    if chests:
        try:
            yield from run_legacy(chests[0], markers[0] if markers else None)
        except Exception as e:  # noqa: BLE001
            m.cmd("dd.Look.Legacy 0")
            row("legacy", "ERROR", str(e))
    try:
        yield from run_plate()
    except Exception as e:  # noqa: BLE001
        row("plate", "ERROR", str(e))
    c = STATE["counts"]
    m.say("SUMMARY", "INFO", ", ".join("%s %d" % (k, c[k]) for k in sorted(c)))


m.run(main_steps, hold=240, limit=1500.0, level="/Game/Maps/TownLevel")
