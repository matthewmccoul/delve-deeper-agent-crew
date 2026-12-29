"""t008_olddoor_e08_test (mended by QA Tester, T008-qa-old-door-1, 2026-12-27; first written by the Software Engineer).
The storeroom door e08 goes through AttemptDoor like every other door. Stand and aim as t008_look_qa3_test.py does
(stand_spots + GetLookAimPoint) and press no key until the door's prompt is there. One run, three fresh games:
  1. A warrior breaks e08 (R to "Break it down", then E), again and again until it opens: each try is a strength
     roll in the log (DDEVENT door ... method=break result=failed|opened); the deeds then hold door:break.
  2. A fresh game, a warrior with one magic key (R to "Use the magic key", then E): the door opens at once,
     the key is used up, the deeds hold door:key.
  3. A fresh game, a thief picks (R to "Pick the lock", then E, then stand still past the pick time): a roll in
     the log; on success the deeds hold door:pick.
The hero is healed in every wait. Never presses Escape. Opened is judged by the store (is_door_open), not by
the marker going away (a new e08 marker is put up when the door opens).
Rows go to the run folder: t008_olddoor_e08_test_results.txt."""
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

STATE = {"eye_dz": 64.0, "floor_off": 90.0, "counts": {}, "measured": False}
SEP = "      R  "


def row(name, res, text):
    STATE["counts"][res] = STATE["counts"].get(res, 0) + 1
    m.say(name, res, text)


def err(name, e):
    row(name, "ERROR", "%s | %s" % (e, traceback.format_exc().replace("\n", " / ")[-900:]))


# ---------------------------------------------------------------- reading the game (from t008_look_qa3_test)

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


def current(a):
    """The action E would run now: the prompt's part before the R part."""
    return prompt(a).split(SEP, 1)[0].lower()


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


def cam():
    cm = unreal.GameplayStatics.get_player_camera_manager(m.world(), 0)
    return cm.get_camera_location(), cm.get_camera_rotation()


def actors_of(name):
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


def wait_town(tag):
    waited = 0.0
    while waited < 20.0:
        w = m.world()
        if w is not None and "Town" in w.get_name():
            break
        yield from hold(0.5)
        waited += 0.5
    yield from hold(1.5)
    w = m.world()
    row("%s town" % tag, "INFO", "world %s after %.1f s" % (w.get_name() if w else None, waited))


def wait_dungeon(tag):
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


# ---------------------------------------------------------------- the hero and the store

def key_count(cid):
    c = m.ret(m.call(m.store(), "get_character", cid))
    if c is None:
        return None
    n = 0
    for st in c.get_editor_property("pack"):
        if str(st.get_editor_property("id")) == "con_key":
            n += int(st.get_editor_property("count"))
    return n


def deeds(cid):
    c = m.ret(m.call(m.store(), "get_character", cid))
    out = {}
    if c is None:
        return out
    for d in c.get_editor_property("deeds"):
        out[str(d.get_editor_property("id"))] = int(d.get_editor_property("count"))
    return out


def door_deeds(cid):
    return dict((k, v) for k, v in deeds(cid).items() if k.startswith("door:"))


def door_open(did):
    return bool(m.ret(m.call(m.store(), "is_door_open", did)))


def e08_pair():
    """The closed storeroom-door marker (GetDemoId e08, prompt saying Locked first if there are several) and the floor door."""
    mk, door = None, None
    for a in actors_of("DDDemoInteractable"):
        if str(m.ret(m.call(a, "GetDemoId")) or "") == "e08":
            if mk is None or prompt(a).lower().startswith("locked"):
                mk = a
    for d in actors_of("DDFloorDoor"):
        if str(m.ret(m.call(d, "GetDoorId")) or "") == "e08":
            door = d
    return mk, door


# ---------------------------------------------------------------- standing at e08 and waiting for its prompt

def stand_at_e08(tag):
    """Stand and aim as qa3 does; then wait (re-aiming) until focus is the e08 marker and its prompt is up.
    Returns the marker through STATE['mk'] or None."""
    STATE["mk"] = None
    mk, door = e08_pair()
    if mk is None:
        row("%s e08" % tag, "FAIL", "no e08 marker (floor door found %s)" % (door is not None))
        return
    heal()
    aim = aim_of(mk)
    spots = stand_spots(mk, aim, [150.0, 130.0, 180.0], door) if aim is not None else []
    if spots:
        place(*spots[0])
        yield 0.3
    else:
        yield from m.stand_in_front(mk, 150.0)
    f, t, tries = None, "", 0
    while tries < 8:
        mk, door = e08_pair()
        aim = aim_of(mk) if mk is not None else None
        if aim is not None:
            yield from aim_camera_at(aim)
        yield from hold(0.5)
        mk, door = e08_pair()
        f = focus()
        t = prompt(mk) if mk is not None else ""
        if same(f, mk) and t.strip():
            break
        tries += 1
    pl = m.pawn().get_actor_location()
    ok = same(f, mk) and bool(t.strip())
    row("%s stand and prompt" % tag, "PASS" if ok else "FAIL",
        "%s; pawn %.0f cm (2D) from door e08; %d re-aims; focus %s; prompt '%s'"
        % ("stand_spots" if spots else "stand_in_front", m.dist2(pl, door.get_actor_location()) if door else -1,
           tries, label(f), t.replace("\n", " / ")))
    if ok:
        STATE["mk"] = mk


def choose(tag, word):
    """Press R until the current action names `word`, the prompt being there before every press."""
    mk = STATE["mk"]
    presses = 0
    while word not in current(mk) and presses < 4:
        if not same(focus(), mk) or not prompt(mk).strip():
            break
        m.key("R", 0.2)
        presses += 1
        yield from hold(0.6)
        mk, _d = e08_pair()
    STATE["mk"] = mk
    ok = mk is not None and word in current(mk) and same(focus(), mk)
    row("%s choose '%s'" % (tag, word), "PASS" if ok else "FAIL",
        "%d R presses; prompt '%s'; focus %s" % (presses, prompt(mk).replace("\n", " / ") if mk else "", label(focus())))
    return ok


def new_phase(cls_name, name, seed, tag):
    yield from m.start_hero(cls_name, name)
    m.call(m.store(), "set_seed", seed)
    yield from wait_town(tag)
    yield from m.go_down()
    yield from wait_dungeon(tag)
    if not STATE["measured"]:
        measure()
        STATE["measured"] = True


# ---------------------------------------------------------------- 1. a warrior breaks e08

def run_break():
    tag = "1 break"
    yield from new_phase("warrior", "Ada", 8101, tag)
    cid = str(m.HERO["id"])
    open0 = door_open("e08")
    row("1 break setup", "PASS" if not open0 else "FAIL", "fresh game; e08 open in store before: %s; door deeds %s"
        % (open0, door_deeds(cid)))
    yield from stand_at_e08(tag)
    if STATE["mk"] is None:
        return
    yield from m.shot_ui("olddoor_break_prompt")
    ok = yield from choose(tag, "break")
    if not ok:
        return
    lines, tries, no_line = [], 0, 0
    while tries < 40 and not door_open("e08"):
        mk, _d = e08_pair()
        if not same(focus(), mk) or "break" not in current(mk):
            STATE["mk"] = mk
            yield from stand_at_e08("1 break re-stand")
            if STATE["mk"] is None:
                break
            ok = yield from choose("1 break re-stand", "break")
            if not ok:
                break
        heal()
        off = m._log_offset()
        m.key("E", 0.2)
        tries += 1
        yield from hold(1.2)
        got = m._log_since(off, "DDEVENT door")
        if not got:
            no_line += 1
        lines += got
    brk = [ln for ln in lines if "method=break" in ln]
    failed = sum(1 for ln in brk if "result=failed" in ln)
    opened = sum(1 for ln in brk if "result=opened" in ln)
    open1 = door_open("e08")
    row("1 break rolls in the log", "PASS" if (brk and len(brk) == tries - no_line and opened <= 1) else "FAIL",
        "%d E presses, %d door lines (%d break: %d failed, %d opened), %d presses with no line; first %s; last %s"
        % (tries, len(lines), len(brk), failed, opened, no_line, brk[:1], brk[-1:]))
    row("1 break opens in the end", "PASS" if (open1 and opened == 1) else "FAIL",
        "store is_door_open e08 %s -> %s after %d tries" % (open0, open1, tries))
    yield from hold(1.0)
    dd = door_deeds(cid)
    row("1 deeds hold door:break", "PASS" if dd.get("door:break", 0) >= 1 else "FAIL", "door deeds %s" % dd)
    yield from m.shot_ui("olddoor_break_after")


# ---------------------------------------------------------------- 2. the magic key

def run_key():
    tag = "2 key"
    yield from new_phase("warrior", "Bryn", 8202, tag)
    cid = str(m.HERO["id"])
    open0 = door_open("e08")
    m.call(m.store(), "add_item", cid, "con_key", 1)
    yield from hold(0.5)
    k0 = key_count(cid)
    row("2 key setup", "PASS" if (k0 == 1 and not open0) else "FAIL",
        "fresh game; add_item con_key x1: hero holds %s; e08 open in store before: %s; door deeds %s"
        % (k0, open0, door_deeds(cid)))
    yield from stand_at_e08(tag)
    if STATE["mk"] is None:
        return
    ok = yield from choose(tag, "magic key")
    yield from m.shot_ui("olddoor_key_chosen")
    if not ok:
        return
    off = m._log_offset()
    m.key("E", 0.2)
    yield from hold(0.5)
    open_fast = door_open("e08")
    yield from hold(1.5)
    lines = m._log_since(off, "DDEVENT door")
    k1 = key_count(cid)
    open1 = door_open("e08")
    keyl = [ln for ln in lines if "method=key" in ln and "result=opened" in ln]
    row("2 key opens at once, key used up", "PASS" if (open_fast and open1 and k0 == 1 and k1 == 0 and keyl) else "FAIL",
        "open 0.5 s after E: %s; is_door_open %s -> %s; con_key %s -> %s; log %s" % (open_fast, open0, open1, k0, k1, lines[-3:]))
    dd = door_deeds(cid)
    row("2 deeds hold door:key", "PASS" if dd.get("door:key", 0) >= 1 else "FAIL", "door deeds %s" % dd)
    yield from m.shot_ui("olddoor_key_after")


# ---------------------------------------------------------------- 3. a thief picks

def run_pick():
    tag = "3 pick"
    yield from new_phase("thief", "Cass", 8303, tag)
    cid = str(m.HERO["id"])
    open0 = door_open("e08")
    row("3 pick setup", "PASS" if not open0 else "FAIL", "fresh game; e08 open in store before: %s; door deeds %s"
        % (open0, door_deeds(cid)))
    yield from stand_at_e08(tag)
    if STATE["mk"] is None:
        return
    ok = yield from choose(tag, "pick")
    yield from m.shot_ui("olddoor_pick_chosen")
    if not ok:
        return
    lines, tries, no_line = [], 0, 0
    while tries < 12 and not door_open("e08"):
        mk, _d = e08_pair()
        if not same(focus(), mk) or "pick" not in current(mk):
            STATE["mk"] = mk
            yield from stand_at_e08("3 pick re-stand")
            if STATE["mk"] is None:
                break
            ok = yield from choose("3 pick re-stand", "pick")
            if not ok:
                break
        heal()
        off = m._log_offset()
        m.key("E", 0.2)
        tries += 1
        yield from hold(4.5)   # pick_attempt_s is 3 s by default; the hero does not move
        got = m._log_since(off, "DDEVENT door")
        if not got:
            no_line += 1
        lines += got
    pk = [ln for ln in lines if "method=pick" in ln]
    opened = sum(1 for ln in pk if "result=opened" in ln)
    open1 = door_open("e08")
    row("3 pick rolls in the log", "PASS" if pk else "FAIL",
        "%d E presses, %d pick lines (%d opened), %d presses with no line; first %s; last %s"
        % (tries, len(pk), opened, no_line, pk[:1], pk[-1:]))
    dd = door_deeds(cid)
    if open1 and opened == 1:
        row("3 deeds hold door:pick", "PASS" if dd.get("door:pick", 0) >= 1 else "FAIL",
            "is_door_open %s -> %s; door deeds %s" % (open0, open1, dd))
    else:
        row("3 deeds hold door:pick", "INFO", "no successful pick in %d tries (is_door_open %s); door deeds %s"
            % (tries, open1, dd))
    yield from m.shot_ui("olddoor_pick_after")


# ---------------------------------------------------------------- final step (T008 level-game mend)

def _current_game_id():
    g = m.ret(m.call(m.store(), "get_current_game"))
    return str(g.get_editor_property("id")) if g is not None else ""


def save_first_game():
    """Save game 1 into its own slot 1 while it runs, so the final step can load it back by its id."""
    gid = _current_game_id()
    STATE["gid1"] = gid
    ok, msg = m.call(m.store(), "debug_save", 1)
    row("1 save for the final step", "PASS" if (ok and gid) else "FAIL",
        "game %s; debug_save 1: %s; e08 open %s" % (gid, msg, door_open("e08")))
    yield 0.8


def final_check():
    """Last step: game 3 is running. Save it, load game 1 and read its e08 (expected open), then load game 3
    back and read its e08 (expected as it was left before the switch)."""
    gid3 = _current_game_id()
    third_before = door_open("e08")
    ok3, msg3 = m.call(m.store(), "debug_save", 1)
    yield 0.8
    gid1 = STATE.get("gid1", "")
    if not gid1:
        row("final: game 1 e08", "FAIL", "no game 1 id was saved; cannot load game 1")
        return
    ok, msg = m.call(m.store(), "debug_load", gid1, 1)
    ok = bool(ok and m._flag(msg))
    yield 1.5
    if ok:
        placed, pmsg = m.apply_active()
        yield 8.0
    first = door_open("e08")
    row("final: game 1 e08 after load", "PASS" if (ok and first) else "FAIL",
        "debug_load game1 %s: %s; e08 open %s (expected open)" % (gid1, msg, first))
    if not gid3:
        row("final: game 3 e08 as left", "FAIL", "game 3 id was not read; cannot load it back")
        return
    ok, msg = m.call(m.store(), "debug_load", gid3, 1)
    ok = bool(ok and m._flag(msg))
    yield 1.5
    if ok:
        placed, pmsg = m.apply_active()
        yield 8.0
    third_after = door_open("e08")
    row("final: game 3 e08 as left", "PASS" if (ok and third_after == third_before) else "FAIL",
        "before switch %s; after loading game 3 back %s (debug_load: %s)" % (third_before, third_after, msg))


# ---------------------------------------------------------------- main

# QA (T008-qa-old-door-1): run 115956Z did all three in one editor session; phases 2 and 3 got no e08 prompt,
# because UDDSceneCarry keeps the first game's puzzle stash ("open via pick_lock") into each new game (bHasStash
# is never cleared). Until that is mended, run one phase per editor session: set PHASES to ("key",) or ("pick",)
# and run again (runs 120707Z key, 120918Z pick both passed that way). Left at all three: once the stash is mended,
# one run of all three is the check that it is.
PHASES = ("break", "key", "pick")

def main_steps():
    m.cmd("dd.Look.Legacy 0")
    m.cmd("dd.Look.Angle 11")
    m.cmd("dd.Look.MaxRadius 50")
    m.cmd("dd.Look.Hold 0.15")
    for name, fn in (("break", run_break), ("key", run_key), ("pick", run_pick)):
        if name not in PHASES:
            continue
        try:
            yield from fn()
        except Exception as e:  # noqa: BLE001
            err(name, e)
        if name == "break":
            try:
                yield from save_first_game()
            except Exception as e:  # noqa: BLE001
                err("save first game", e)
        heal()
    try:
        yield from final_check()
    except Exception as e:  # noqa: BLE001
        err("final check", e)
    c = STATE["counts"]
    m.say("SUMMARY", "INFO", ", ".join("%s %d" % (k, c[k]) for k in sorted(c)))


m.run(main_steps, hold=240, limit=1500.0, level="/Game/Maps/TownLevel", results="t008_olddoor_e08_test_results.txt")
