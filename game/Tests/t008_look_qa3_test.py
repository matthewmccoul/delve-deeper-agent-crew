"""t008_look_qa3_test (QA Tester, T008-qa-look-3, 2026-12-27): the two door questions left from qa-look-2.
(1) A magic key opens the storeroom door e08: give the hero one, aim at the door, choose it with R, press E;
    the door opens and the key is gone.
(2) A dead hero's body can be focused and taken up (E: Carry home). The body actor is searched for afresh after
    go_down and before every use; no actor is held across a wait (qa-look-2 failed on a stale object).
The hero is healed in every wait. Never presses E on the Descent, never presses Escape.
Rows go to Saved/Screenshots/T008/t008_look_qa3_test_results.txt."""
import math
import os
import sys
import traceback
import unreal
try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

STATE = {"eye_dz": 64.0, "floor_off": 90.0, "counts": {}}


def row(name, res, text):
    STATE["counts"][res] = STATE["counts"].get(res, 0) + 1
    m.say(name, res, text)


def err(name, e):
    row(name, "ERROR", "%s | %s" % (e, traceback.format_exc().replace("\n", " / ")[-900:]))


# ---------------------------------------------------------------- reading the game (from t008_look_qa2_test)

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
    try:
        v = m.ret(m.call(a, "GetPromptText"))
    except Exception:  # noqa: BLE001
        return ""
    return str(v) if v is not None else ""


def label(a):
    if a is None:
        return "none"
    try:
        did = m.ret(m.call(a, "GetDemoId"))
        return "%s[%s]'%s'" % (cls(a), did or a.get_name(), prompt(a).replace("\n", " ")[:70])
    except Exception:  # noqa: BLE001
        return "stale actor"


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


def cam():
    cm = unreal.GameplayStatics.get_player_camera_manager(m.world(), 0)
    return cm.get_camera_location(), cm.get_camera_rotation()


def actors_of(name):
    """All actors of class unreal.<name>, read afresh; falls back to m.find_all if the class is not exposed."""
    try:
        uclass = getattr(unreal, name, None)
        if uclass is not None:
            return list(unreal.GameplayStatics.get_all_actors_of_class(m.world(), uclass))
        return list(m.find_all(name))
    except Exception:  # noqa: BLE001
        return []


def aim_of(a):
    v = m.ret(m.call(m.pawn(), "GetLookAimPoint", a))
    if v is None or (abs(v.x) < 0.01 and abs(v.y) < 0.01 and abs(v.z) < 0.01):
        return None
    return v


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


def stand_spots(thing, aim, dists, door=None, reach=280.0):
    p = m.pawn()
    pz = p.get_actor_location().z
    tl = thing.get_actor_location()
    out = []
    for d in dists:
        for k in range(16):
            a = math.radians(k * 22.5)
            x, y = aim.x + math.cos(a) * d, aim.y + math.sin(a) * d
            if math.hypot(x - tl.x, y - tl.y) >= reach - 15.0:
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


def measure():
    p = m.pawn()
    pl = p.get_actor_location()
    eye, _r = cam()
    STATE["eye_dz"] = eye.z - pl.z
    blocked, _a, imp = trace(pl, unreal.Vector(pl.x, pl.y, pl.z - 400.0))
    if blocked and imp is not None:
        STATE["floor_off"] = pl.z - imp.z
    row("measure", "INFO", "eye %.0f cm above pawn origin, origin %.0f above floor" % (STATE["eye_dz"], STATE["floor_off"]))


def wait_dungeon(tag):
    """go_down PASSes when the store says Dungeon; wait until the dungeon level itself is up."""
    waited = 0.0
    while waited < 25.0:
        w = m.world()
        name = w.get_name() if w is not None else ""
        if w is not None and "Town" not in name and actors_of("DDFloorDoor"):
            break
        yield from hold(0.5)
        waited += 0.5
    yield from hold(2.0)
    w = m.world()
    row("%s level up" % tag, "INFO", "world %s after %.1f s; %d doors" % (w.get_name() if w else None, waited,
                                                                        len(actors_of("DDFloorDoor"))))


# ---------------------------------------------------------------- the hero's pack and the store

def key_count(cid):
    c = m.ret(m.call(m.store(), "get_character", cid))
    if c is None:
        return None
    n = 0
    for st in c.get_editor_property("pack"):
        if str(st.get_editor_property("id")) == "con_key":
            n += int(st.get_editor_property("count"))
    return n


def door_open(did):
    return bool(m.ret(m.call(m.store(), "is_door_open", did)))


def body_state(cid):
    g = m.ret(m.call(m.store(), "get_current_game"))
    if g is None:
        return "no game"
    for b in g.get_editor_property("bodies"):
        if str(b.get_editor_property("character_id")) == cid:
            return "%s/%s" % (b.get_editor_property("state"), b.get_editor_property("place"))
    return "no body record"


# ---------------------------------------------------------------- 1. the magic key on e08

def e08_pair():
    mk, door = None, None
    for a in actors_of("DDDemoInteractable"):
        if str(m.ret(m.call(a, "GetDemoId")) or "") == "e08":
            mk = a
    for d in actors_of("DDFloorDoor"):
        if str(m.ret(m.call(d, "GetDoorId")) or "") == "e08":
            door = d
    return mk, door


def run_key():
    cid = str(m.HERO["id"])
    open0 = door_open("e08")
    m.call(m.store(), "add_item", cid, "con_key", 1)
    yield 0.5
    k0 = key_count(cid)
    row("1 key setup", "PASS" if (k0 == 1 and not open0) else "FAIL",
        "add_item con_key x1: hero holds %s; e08 open in store before: %s" % (k0, open0))
    mk, door = e08_pair()
    if mk is None:
        row("1 e08", "FAIL", "no e08 marker (door found %s)" % (door is not None))
        return
    heal()
    aim = aim_of(mk)
    spots = stand_spots(mk, aim, [150.0, 130.0, 180.0], door) if aim is not None else []
    if spots:
        place(*spots[0])
        yield 0.3
    else:
        yield from m.stand_in_front(mk, 150.0)
    mk, door = e08_pair()
    aim = aim_of(mk)
    if aim is None:
        row("1 e08 stand", "FAIL", "GetLookAimPoint gave nothing for e08")
        return
    yield from aim_camera_at(aim)
    yield from hold(0.5)
    mk, door = e08_pair()
    pl = m.pawn().get_actor_location()
    row("1 e08 stand", "INFO", "%s; pawn %.0f cm (2D) from door e08"
        % ("stand_spots" if spots else "stand_in_front", m.dist2(pl, door.get_actor_location()) if door else -1))
    f = focus()
    t0 = prompt(mk)
    row("1 e08 focus with key", "PASS" if same(f, mk) else "FAIL", "focus %s" % label(f))
    row("1 e08 prompt offers the key", "PASS" if ("magic key" in t0.lower() or "of 3" in t0) else "FAIL",
        "prompt '%s'" % t0.replace("\n", " / "))
    yield from m.shot_ui("qa3_e08_key_offered")
    if not same(f, mk):
        return
    presses = 0
    while "magic key" not in prompt(mk).split("      R  ", 1)[0].lower() and presses < 3:
        m.key("R", 0.2)
        presses += 1
        yield from hold(0.6)
        mk, door = e08_pair()
    t1 = prompt(mk)
    f = focus()
    chosen = "magic key" in t1.split("      R  ", 1)[0].lower()
    row("2 key chosen with R", "PASS" if (chosen and same(f, mk)) else "FAIL",
        "%d R presses; prompt '%s'; focus %s" % (presses, t1.replace("\n", " / "), label(f)))
    yield from m.shot_ui("qa3_e08_key_chosen")
    if not (chosen and same(f, mk)):
        return
    m.key("E", 0.2)
    yield from hold(2.0)
    mk, door = e08_pair()
    k1 = key_count(cid)
    open1 = door_open("e08")
    t2 = prompt(mk) if mk is not None else "(marker gone)"
    f2 = focus()
    ok = open1 and k0 == 1 and k1 == 0
    row("3 E opens e08, key used up", "PASS" if ok else "FAIL",
        "store is_door_open e08 %s -> %s; con_key %s -> %s; prompt after '%s'; focus after %s"
        % (open0, open1, k0, k1, t2.replace("\n", " / "), label(f2)))
    yield from m.shot_ui("qa3_e08_after_key")


# ---------------------------------------------------------------- 2. the body

def find_body(name):
    """Search afresh; return (body or None, list of what was seen). Nothing is kept across waits."""
    seen, body = [], None
    for a in actors_of("DDBodyInteractable"):
        try:
            p = prompt(a)
            seen.append("%s'%s'" % (cls(a), p.replace("\n", " ")[:50]))
            if name.lower() in p.lower():
                body = a
        except Exception:  # noqa: BLE001
            seen.append("stale")
    return body, seen


def run_body(pip, cole):
    heal()
    if "Town" in m.world().get_name():
        yield from m.go_down()
        yield from wait_dungeon("pre-death")
    m.call(m.store(), "damage_character", m.HERO["id"], 999)
    yield 5.0
    row("4 death", "INFO", "Pip hp now %s; body record %s" % (hp(), body_state(pip)))
    yield from m.shot_ui("qa3_death_menu")
    m.click("Switch")
    yield 1.5
    m.click("Cole")
    yield 5.0
    m.HERO["id"] = cole
    m.HERO["name"] = "Cole"
    act = str(m.ret(m.call(m.store(), "get_active_character_id")))
    row("4 Cole active", "PASS" if act == cole else "FAIL", "active %s (Cole %s); world %s"
        % (act, cole, m.world().get_name()))
    if act != cole:
        return
    if "Town" in m.world().get_name():
        yield from m.go_down()
    yield from wait_dungeon("Cole")
    body, seen = None, []
    waited = 0.0
    while waited < 20.0:
        body, seen = find_body("Pip")
        if body is not None:
            break
        yield from hold(0.5)
        waited += 0.5
    row("4 bodies seen", "INFO", "%s (after %.1f s); body record %s" % ("; ".join(seen) or "none", waited, body_state(pip)))
    if body is None:
        row("5 body focus", "FAIL", "no body actor naming Pip on the floor")
        return
    aim = aim_of(body)
    spots = stand_spots(body, aim, [150.0, 130.0, 180.0]) if aim is not None else []
    if spots:
        place(*spots[0])
        yield 0.3
    else:
        yield from m.stand_in_front(body, 150.0)
    body, _s = find_body("Pip")
    aim = aim_of(body) if body is not None else None
    if aim is None:
        row("5 body stand", "FAIL", "body gone or no aim point after standing (found %s)" % (body is not None))
        return
    yield from aim_camera_at(aim)
    yield from hold(0.5)
    body, _s = find_body("Pip")
    f = focus()
    t = prompt(body) if body is not None else ""
    row("5 body focus", "PASS" if same(f, body) else "FAIL", "aim at Pip's body (%s): focus %s"
        % ("stand_spots" if spots else "stand_in_front", label(f)))
    row("5 body prompt", "PASS" if (same(f, body) and "carry pip" in t.lower()) else "FAIL", "prompt '%s'" % t)
    yield from m.shot_ui("qa3_body_focus")
    if not same(f, body):
        return
    m.key("E", 0.2)
    yield from hold(2.5)
    body2, seen2 = find_body("Pip")
    st = body_state(pip)
    f2 = focus()
    ok = body2 is None and "HOME" in str(st).upper().split("/", 1)[0]
    row("6 E takes the body up", "PASS" if ok else "FAIL",
        "body record %s; body actors naming Pip now %s; seen %s; focus after %s"
        % (st, body2 is not None, "; ".join(seen2) or "none", label(f2)))
    yield from m.shot_ui("qa3_body_after")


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
    yield from wait_dungeon("first")
    measure()
    try:
        yield from run_key()
    except Exception as e:  # noqa: BLE001
        err("key", e)
    heal()
    if cole:
        try:
            yield from run_body(pip, cole)
        except Exception as e:  # noqa: BLE001
            err("body", e)
    c = STATE["counts"]
    m.say("SUMMARY", "INFO", ", ".join("%s %d" % (k, c[k]) for k in sorted(c)))


m.run(main_steps, hold=240, limit=900.0, level="/Game/Maps/TownLevel", results="t008_look_qa3_test_results.txt")
