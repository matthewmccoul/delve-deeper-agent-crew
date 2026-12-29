"""t008_look_qa2_test (QA Tester, T008-qa-look-2, 2026-12-27): second look at the look rule, after sw-look-3.
Only what is left from qa-look: a torch holder is focused and takes a torch (D1); the storeroom door e08 is focused with
its prompt; a noticed trap plate with a thief (focus and E); the old rule back with dd.Look.Legacy 1 (and gone with 0);
a body can be focused. The hero is healed in every wait (T4). Never presses E on the Descent, never presses Escape.
Rows go to Saved/Screenshots/T008/t008_look_qa2_test_results.txt."""
import math
import os
import sys
import unreal
try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

ANGLE = 11.0
MAXR = 50.0
STATE = {"eye_dz": 64.0, "floor_off": 90.0, "counts": {}}
# Run 2 (after the first run passed holder, e08 and legacy): only the plate and the body are run again.
ONLY = ("plate",)
PLATES = [("trap_pit_01", 6500.0, 1400.0, 6500.0, 1580.0), ("trap_dart_01", 4650.0, 2400.0, 4650.0, 2620.0)]


def row(name, res, text):
    STATE["counts"][res] = STATE["counts"].get(res, 0) + 1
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
    return "%s[%s]'%s'" % (cls(a), did or a.get_name(), prompt(a).replace("\n", " ")[:60])


def heal():
    if m.HERO["id"]:
        m.call(m.store(), "heal_character", m.HERO["id"], 99)


def hold(secs):
    t = 0.0
    while t < secs:
        heal()
        yield 0.25
        t += 0.25


def hp():
    h = m._hero_now() or {}
    return h.get("hp")


def alive(tag):
    v = hp()
    if v is not None and v <= 0:
        row("alive %s" % tag, "FAIL", "hero hp %s: dead (test fault, T4)" % v)
        return False
    return True


def cam():
    cm = unreal.GameplayStatics.get_player_camera_manager(m.world(), 0)
    return cm.get_camera_location(), cm.get_camera_rotation()


def interactables():
    try:
        return list(unreal.GameplayStatics.get_all_actors_of_class(m.world(), unreal.DDDemoInteractable))
    except Exception:  # noqa: BLE001
        return []


def aim_of(a):
    v = m.ret(m.call(m.pawn(), "GetLookAimPoint", a))
    if v is None or (abs(v.x) < 0.01 and abs(v.y) < 0.01 and abs(v.z) < 0.01):
        return None
    return v


def reach_of(a):
    return 170.0 if cls(a) == "DDTorchHolder" else 280.0


def bag():
    try:
        return unreal.DDTorchBag.get_bag(m.world())
    except Exception:  # noqa: BLE001
        return None


# ---------------------------------------------------------------- geometry

def vsub(a, b):
    return unreal.Vector(a.x - b.x, a.y - b.y, a.z - b.z)


def vlen(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def rot_to(eye, aim):
    dx, dy, dz = aim.x - eye.x, aim.y - eye.y, aim.z - eye.z
    return math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx))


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


def clear_to(eye, aim, thing, door=None):
    blocked, act, imp = trace(eye, aim)
    if not blocked:
        return True
    if act is not None and (is_or_attached(act, thing) or (door is not None and is_or_attached(act, door))):
        return True
    return imp is not None and vlen(vsub(imp, aim)) < 40.0


def floor_z(x, y, ref_z):
    blocked, _act, imp = trace(unreal.Vector(x, y, ref_z + 100.0), unreal.Vector(x, y, ref_z - 400.0))
    if not blocked or imp is None:
        return None
    return imp.z


def roomy(x, y, z):
    for k in range(8):
        a = math.radians(k * 45.0)
        out = unreal.Vector(x + math.cos(a) * 50.0, y + math.sin(a) * 50.0, z)
        blocked, _act, _imp = trace(out, unreal.Vector(x, y, z))
        if blocked:
            return False
    return True


def stand_spots(thing, aim, dists, door=None):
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
            if abs(z - tl.z) >= 240.0 or not roomy(x, y, z):
                continue
            eye = unreal.Vector(x, y, z + STATE["eye_dz"])
            if clear_to(eye, aim, thing, door):
                out.append((x, y, z))
        if out:
            return out
    return out


def place(x, y, z):
    m.pawn().set_actor_location(unreal.Vector(x, y, z), False, True)


def look(pitch, yaw):
    m.controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))


def aim_camera_at(pt):
    eye, _r = cam()
    pitch, yaw = rot_to(eye, pt)
    look(pitch, yaw)
    yield 0.15
    eye, _r = cam()
    pitch, yaw = rot_to(eye, pt)
    look(pitch, yaw)
    heal()
    yield 0.5


def go_to(thing, dists, door=None, tag=""):
    """Stand near thing (clear line to its aim point) and aim the camera at the aim point. Returns the aim or None."""
    aim = aim_of(thing)
    spots = stand_spots(thing, aim, dists, door) if aim is not None else []
    if spots:
        place(*spots[0])
        yield 0.3
        how = "stand_spots %.0f cm" % dists[0]
    else:
        yield from m.stand_in_front(thing, dists[0])
        how = "stand_in_front %.0f cm (no clear stand found)" % dists[0]
    aim = aim_of(thing)
    if aim is None:
        row("%s stand" % tag, "FAIL", "GetLookAimPoint gave nothing for %s" % label(thing))
        return None
    yield from aim_camera_at(aim)
    eye, _r = cam()
    row("%s stand" % tag, "INFO", "%s; eye-to-aim %.0f cm; aim (%.0f, %.0f, %.0f)"
        % (how, vlen(vsub(aim, eye)), aim.x, aim.y, aim.z))
    return aim


def measure():
    p = m.pawn()
    pl = p.get_actor_location()
    eye, _r = cam()
    STATE["eye_dz"] = eye.z - pl.z
    blocked, _a, imp = trace(pl, unreal.Vector(pl.x, pl.y, pl.z - 400.0))
    if blocked and imp is not None:
        STATE["floor_off"] = pl.z - imp.z
    row("measure", "INFO", "eye %.0f cm above pawn origin, origin %.0f above floor" % (STATE["eye_dz"], STATE["floor_off"]))


# ---------------------------------------------------------------- 1. holder takes a torch (D1)

def run_holder():
    b = bag()
    if b is None:
        row("holder", "FAIL", "no DDTorchBag")
        return
    holders = [h for h in m.find_all("DDTorchHolder") if "Take the torch" not in prompt(h)]
    row("holder count", "INFO", "%d empty holders, bag carried %s, placed %s"
        % (len(holders), b.carried(), b.placed_count()))
    if b.carried() < 1:
        b.take_one()
        yield 0.3
        row("holder setup", "INFO", "hero carried no torch; bag.take_one() -> carried %s" % b.carried())
    p = m.pawn().get_actor_location()
    holders.sort(key=lambda h: m.dist2(h.get_actor_location(), p))
    for h in holders[:6]:
        heal()
        aim = yield from go_to(h, [120.0, 140.0, 100.0], None, "holder")
        if aim is None:
            continue
        f = focus()
        p0, c0, t0 = b.placed_count(), b.carried(), prompt(h)
        row("1 holder focus", "PASS" if same(f, h) else "FAIL",
            "aim at %s: focus %s" % (label(h), label(f)))
        yield from m.shot_ui("qa2_holder_focus")
        if not same(f, h):
            continue
        m.key("E", 0.2)
        yield from hold(1.0)
        p1, c1, t1 = b.placed_count(), b.carried(), prompt(h)
        ok = p1 == p0 + 1 and c1 == c0 - 1 and "Take the torch" in t1
        row("1 holder takes a torch", "PASS" if ok else "FAIL",
            "E: placed %s->%s, carried %s->%s, prompt '%s' -> '%s'" % (p0, p1, c0, c1, t0, t1))
        yield from aim_camera_at(aim_of(h))
        yield from m.shot_ui("qa2_holder_lit")
        f2 = focus()
        m.key("E", 0.2)
        yield from hold(1.0)
        p2, c2, t2 = b.placed_count(), b.carried(), prompt(h)
        row("1 holder gives it back", "PASS" if (same(f2, h) and p2 == p1 - 1 and c2 == c1 + 1) else "FAIL",
            "focus before E %s; E again: placed %s->%s, carried %s->%s, prompt '%s'" % (label(f2), p1, p2, c1, c2, t2))
        return
    row("1 holder focus", "FAIL", "no empty holder took focus (tried %d)" % min(6, len(holders)))


# ---------------------------------------------------------------- 2. e08

def run_e08():
    mk = None
    for a in interactables():
        if str(m.ret(m.call(a, "GetDemoId")) or "") == "e08":
            mk = a
    door = None
    for d in m.find_all("DDFloorDoor"):
        if str(m.ret(m.call(d, "GetDoorId")) or "") == "e08":
            door = d
    if mk is None:
        row("2 e08", "FAIL", "no e08 marker in the level (door found %s)" % (door is not None))
        return
    if door is not None:
        row("2 e08 marker place", "INFO", "marker %.0f cm from door e08, dz %.0f"
            % (m.dist2(mk.get_actor_location(), door.get_actor_location()),
               mk.get_actor_location().z - door.get_actor_location().z))
    heal()
    aim = yield from go_to(mk, [150.0, 130.0, 180.0], door, "e08")
    if aim is None:
        return
    f = focus()
    txt = prompt(mk)
    row("2 e08 focus", "PASS" if same(f, mk) else "FAIL", "aim at e08: focus %s" % label(f))
    row("2 e08 prompt", "PASS" if (same(f, mk) and txt.strip()) else "FAIL", "prompt '%s'" % txt.replace("\n", " / "))
    yield from m.shot_ui("qa2_e08_focus")


# ---------------------------------------------------------------- 3. plate with a thief

def plate_for(tid, px, py):
    for pl in m.find_all("DDTrapPlate"):
        if str(m.ret(m.call(pl, "GetTrapId")) or "") == tid:
            return pl
    for pl in m.find_all("DDTrapPlate"):
        loc = pl.get_actor_location()
        if math.hypot(loc.x - px, loc.y - py) < 150.0:
            return pl
    return None


def trap_state(tid):
    dis = m.ret(m.call(m.store(), "IsTrapDisarmed", tid))
    spr = m.ret(m.call(m.store(), "IsTrapSprung", tid))
    return bool(dis), bool(spr)


def run_plate():
    for tid, px, py, nx, ny in PLATES:
        pl = plate_for(tid, px, py)
        if pl is None:
            row("3 plate %s" % tid, "N/A", "plate not in level")
            continue
        dis, spr = trap_state(tid)
        if dis or spr:
            row("3 plate %s" % tid, "N/A", "already disarmed=%s sprung=%s" % (dis, spr))
            continue
        heal()
        place(nx, ny, m.pawn().get_actor_location().z)
        yield 0.4
        m.stand_at(pl, 250.0)
        yield 0.4
        presses = 0
        while not m.ret(m.call(pl, "IsNoticed")) and presses < 30:
            heal()
            if presses and presses % 6 == 0:
                m.call(m.store(), "set_seed", 7100 + presses)
            m.key("F", 0.2)
            presses += 1
            yield from hold(1.25)
        if not m.ret(m.call(pl, "IsNoticed")):
            row("3 plate %s noticed" % tid, "N/A", "thief did not notice it in %d searches" % presses)
            continue
        row("3 plate %s noticed" % tid, "INFO", "thief noticed it after %d searches" % presses)
        heal()
        m.stand_at(pl, 150.0)
        yield 0.3
        aim = aim_of(pl) or pl.get_actor_location()
        yield from aim_camera_at(aim)
        f = focus()
        row("3 plate %s focus" % tid, "INFO",
            "aim at the noticed plate (aim %.0f,%.0f,%.0f): focus %s (plates are not a focus kind in look-rules; E with no "
            "focus disarms a noticed plate near)" % (aim.x, aim.y, aim.z, label(f)))
        yield from m.shot_ui("qa2_plate_%s" % tid)
        if f is not None and not same(f, pl):
            row("3 plate %s E" % tid, "FAIL", "aiming at a noticed plate, %s holds focus; E would go to it, not pressed"
                % label(f))
            continue
        m.key("E", 0.2)
        yield from hold(2.0)
        dis, spr = trap_state(tid)
        if dis:
            row("3 plate %s E" % tid, "PASS", "E disarmed the plate (IsTrapDisarmed true)")
        elif spr:
            row("3 plate %s E" % tid, "PASS", "E acted on the plate: the disarm roll failed and it sprang")
        else:
            row("3 plate %s E" % tid, "FAIL", "E pressed; plate neither disarmed nor sprung")
        yield from m.shot_ui("qa2_plate_after_%s" % tid)
        alive("plate")
        heal()
        if dis:
            return
        m.call(m.store(), "set_seed", 7301)  # rerun: try the next plate for a successful disarm


# ---------------------------------------------------------------- 4. legacy switch

def run_legacy():
    chests = [c for c in interactables() if cls(c) == "DDChest" and prompt(c)]
    if not chests:
        row("4 legacy", "N/A", "no chest with a prompt")
        return
    p = m.pawn().get_actor_location()
    chest = m.nearest(chests, p)
    heal()
    m.cmd("dd.Look.Legacy 0")
    aim = yield from go_to(chest, [150.0, 125.0, 180.0], None, "legacy")
    if aim is None:
        return
    eye, r = cam()
    look(0.0, r.yaw + 180.0)
    yield from hold(0.5)
    f0 = focus()
    row("4 legacy 0 turned away", "PASS" if f0 is None else "FAIL", "new rule, back to the chest: focus %s" % label(f0))
    m.cmd("dd.Look.Legacy 1")
    yield from hold(0.5)
    try:
        yield from aim_camera_at(aim)
        f = focus()
        row("4 legacy 1 chest aim", "PASS" if same(f, chest) else "FAIL", "old rule, dot on chest: %s" % label(f))
        eye, r = cam()
        look(-40.0, r.yaw)
        yield from hold(0.5)
        fd = focus()
        look(30.0, r.yaw)
        yield from hold(0.5)
        fu = focus()
        row("4 legacy 1 pitch ignored", "PASS" if (fd is not None and same(fd, fu)) else "FAIL",
            "old rule looks at yaw only: down -> %s, up -> %s" % (label(fd), label(fu)))
        look(0.0, r.yaw + 180.0)
        yield from hold(0.5)
        fa = focus()
        row("4 legacy 1 turned away", "PASS" if fa is not None else "FAIL",
            "old rule falls back to the nearest in reach: %s" % label(fa))
        yield from m.shot_ui("qa2_legacy1_away")
    finally:
        m.cmd("dd.Look.Legacy 0")
        yield 0.5
    fb = focus()
    row("4 legacy back to 0", "PASS" if fb is None else "FAIL", "switch off, still turned away: focus %s" % label(fb))


# ---------------------------------------------------------------- 5. body

def run_body(pip_name, cole):
    heal()
    if "Town" in m.world().get_name():
        yield from m.go_down()
        yield 2.0
    m.call(m.store(), "damage_character", m.HERO["id"], 999)
    yield 5.0
    row("5 death", "INFO", "%s hp now %s" % (pip_name, hp()))
    m.click("Switch")
    yield 1.5
    m.click("Cole")
    yield 5.0
    m.HERO["id"] = cole
    m.HERO["name"] = "Cole"
    act = str(m.ret(m.call(m.store(), "get_active_character_id")))
    row("5 Cole active", "INFO", "active %s (Cole %s)" % (act, cole))
    if "Town" in m.world().get_name():
        yield from m.go_down()
    yield from hold(3.0)
    waited = 0.0
    body = None
    seen = []
    while waited < 20.0 and body is None:
        seen = []
        for a in m.find_all("DDBodyInteractable"):
            try:
                if not isinstance(a, unreal.Actor):
                    continue
                p = prompt(a)
                seen.append("%s'%s'" % (cls(a), p.replace("\n", " ")[:50]))
                if pip_name.lower() in p.lower():
                    body = a
            except Exception:  # noqa: BLE001 - an actor gone in the level change: skip it
                continue
        if body is None:
            yield from hold(0.5)
            waited += 0.5
    row("5 bodies seen", "INFO", "; ".join(seen) or "none")
    if body is None:
        row("5 body focus", "FAIL", "no body actor naming %s on the floor (%d seen)" % (pip_name, len(seen)))
        return
    yield from hold(1.0)
    aim = yield from go_to(body, [150.0, 130.0, 180.0], None, "body")
    if aim is None:
        return
    f = focus()
    row("5 body focus", "PASS" if same(f, body) else "FAIL", "aim at the body: focus %s" % label(f))
    row("5 body prompt", "PASS" if (same(f, body) and "Carry" in prompt(body)) else "FAIL", "prompt '%s'" % prompt(body))
    yield from m.shot_ui("qa2_body_focus")


# ---------------------------------------------------------------- main

def main_steps():
    yield from m.start_hero("thief", "Pip")
    pip = str(m.HERO["id"])
    ok, out = m.call(m.store(), "new_character", "Cole", "m", m._look(), unreal.DDAlign.NEUTRAL, "warrior",
                     m._stats("warrior"), "human")
    cole = str(m._unpack(out)) if ok else None
    m.call(m.store(), "switch_character", pip)
    yield 0.5
    m.apply_active()
    yield 0.5
    act = str(m.ret(m.call(m.store(), "get_active_character_id")))
    row("two heroes", "PASS" if (cole and act == pip) else "FAIL", "pip=%s cole=%s active=%s" % (pip, cole, act))
    m.cmd("dd.Look.Legacy 0")
    m.cmd("dd.Look.Angle 11")
    m.cmd("dd.Look.MaxRadius 50")
    m.cmd("dd.Look.Hold 0.15")
    yield from m.go_down()
    waited = 0.0
    while waited < 15.0 and not (m.find_all("DDChest") and m.find_all("DDFloorDoor") and m.find_all("DDTorchHolder")):
        yield from hold(0.5)
        waited += 0.5
    yield from hold(1.5)
    measure()
    for name, step in (("holder", run_holder), ("e08", run_e08), ("plate", run_plate), ("legacy", run_legacy)):
        if name not in ONLY:
            continue
        if not alive("before %s" % name):
            break
        try:
            yield from step()
        except Exception as e:  # noqa: BLE001
            m.cmd("dd.Look.Legacy 0")
            row(name, "ERROR", str(e))
        heal()
    if cole and alive("before body"):
        try:
            yield from run_body("Pip", cole)
        except Exception as e:  # noqa: BLE001
            row("body", "ERROR", str(e))
    c = STATE["counts"]
    m.say("SUMMARY", "INFO", ", ".join("%s %d" % (k, c[k]) for k in sorted(c)))


m.run(main_steps, hold=240, limit=1500.0, level="/Game/Maps/TownLevel", results="t008_look_qa2_test_results.txt")
