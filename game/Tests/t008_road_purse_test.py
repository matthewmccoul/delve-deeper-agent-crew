"""T008 road and purse (brief T008-qa-road-purse): what a level-1 warrior can already do, in one run.

No gold and no healing by test settings. The only store calls are the shop's own buy (shop_buy, labelled as a
store route) and the new-game / new-character setup.
Q3: can the ore-lift wraiths on the direct road be beaten with potions bought with the starting 20 gold?
Q1: can the hero reach the 100-gold purse in the barracks, and by which road?
Q2: does the secret route (e09, then the stuck door e13) work?
Helpers are copied from t008_whole_game.py (its m.run runs at import, so it cannot be imported).
Rows: Saved/Screenshots/T008/t008_road_purse_results.txt.
"""
import math
import os
import re
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

RESULTS = "t008_road_purse_results.txt"
PAIRS = {
    "e02": ("town_entrance", "entry_hall"),
    "e03": ("entry_hall", "mess_hall"),
    "e04": ("entry_hall", "collapsed_gallery"),
    "e06": ("mess_hall", "slag_passage"),
    "e07": ("slag_passage", "smelter_hall"),
    "e09": ("smelter_hall", "new_room"),
    "e16": ("new_room", "hidden_cache"),
    "e13": ("hidden_cache", "toll_hall"),
    "e10": ("collapsed_gallery", "ore_lift"),
    "e11": ("ore_lift", "barracks"),
    "e12": ("toll_hall", "barracks"),   # walked from the toll hall side on the secret road
    "e63": ("collapsed_gallery", "c_9_2"),   # detour (floor1_map_16.json), no door actor on e170/e108
    "e22": ("c_9_4", "room_9_5"),
    "e18": ("room_9_5", "toll_hall"),
}
ROOMS = {"entry_hall": (7, 1, 2), "mess_hall": (6, 2, 1), "collapsed_gallery": (8, 2, 1), "ore_lift": (8, 3, 1),
         "barracks": (8, 4, 1), "toll_hall": (8, 5, 1), "slag_passage": (6, 3, 1), "smelter_hall": (6, 4, 1),
         "new_room": (6, 5, 1), "hidden_cache": (7, 5, 1), "c_9_2": (9, 2, 1), "c_9_3": (9, 3, 1),
         "c_9_4": (9, 4, 1), "room_9_5": (9, 5, 1)}
STATE = {"ada": None, "cole": None, "in_fight": False, "drinks": 0, "purse_a": None, "purse_road": None}


# ---------------------------------------------------------------- small helpers

def _step(label, fn, pic=None):
    r = None
    try:
        r = fn()
        if hasattr(r, "send"):
            r = yield from r
    except Exception as e:  # noqa: BLE001
        m.say(label, "FAIL", "script error: %s" % e)
        r = None
    if pic:
        yield from m.take_picture(pic)
    return r


def _std_stats():
    s = unreal.DDStats()
    for k, v in (("str", 13), ("dex", 9), ("con", 14), ("int", 9), ("wis", 9), ("cha", 9)):
        s.set_editor_property(k, v)
    return s


def _door_id(d):
    ok, v = m.call(d, "get_door_id")
    return str(v) if ok and v is not None else ""


def _is_dead(c):
    ok, v = m.call(c, "is_dead")
    return bool(ok and v)


def _mon_id(c):
    ok, v = m.call(c, "get_monster_id")
    return str(v) if ok else "?"


def _spot_id(c):
    ok, v = m.call(c, "get_spot_id")
    return str(v) if ok else "?"


def _alive_creatures():
    return [c for c in m.find_all("DDSceneCreature") if not _is_dead(c)]


def _gold():
    h = m._hero_now()
    return h["gold"] if h else None


def _hp():
    h = m._hero_now()
    return h["hp"] if h else None


def _char(cid):
    return m.ret(m.call(m.store(), "get_character", cid))


def _char_hp(cid):
    c = _char(cid)
    return c.get_editor_property("hit_points") if c is not None else None


def _menu():
    for x in unreal.ObjectIterator(unreal.DDMenu):
        if not x.get_name().startswith("Default__"):
            return x
    return None


def _menu_text():
    mu = _menu()
    if mu is None:
        return "no DDMenu"
    return "open=%s page=%s" % (mu.is_open(), mu.current_page())


def _in_town():
    w = m.world()
    return w is not None and "Town" in w.get_name()


def _door_for(eid):
    pat = re.compile(r"(?<![0-9A-Za-z])%s(?![0-9])" % eid)
    pair = PAIRS.get(eid)
    for d in m.find_all("DDFloorDoor"):
        i = _door_id(d)
        if pat.search(i) or (pair and all(p in i.lower() for p in pair)):
            return d
    return None


def _face_pt(t, pitch=0.0):
    p = m.pawn().get_actor_location()
    yaw = math.degrees(math.atan2(t.y - p.y, t.x - p.x))
    m.controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))


def _interactable(demo_id):
    hits = []
    for a in m.find_all("DDDemoInteractable"):
        ok, v = m.call(a, "get_demo_id")
        hits.append(str(v) if ok else "?")
        if ok and str(v) == demo_id:
            return a
    unreal.log("[T008 road] interactables seen: %s" % ", ".join(hits))
    return None


def _wait_doors():
    w = 0.0
    while w < 8.0 and not m.find_all("DDFloorDoor"):
        yield 0.5
        w += 0.5
    yield 1.0


def _log_doors():
    doors = m.find_all("DDFloorDoor")
    ids = [_door_id(d) for d in doors]
    m.say("log door ids", "PASS" if doors and any(ids) else "FAIL",
          "%d floor doors; ids: %s" % (len(doors), ", ".join(ids) or "none"))


def _room_mid(room):
    x, y, span = ROOMS[room]
    z = m.pawn().get_actor_location().z
    return unreal.Vector(x * 800.0, (y + (span - 1) / 2.0) * 800.0, z)


def _door_open(d):
    ok, v = m.call(d, "is_target_open")
    return bool(ok and v)


def _focus_name():
    ok, v = m.call(m.pawn(), "GetFocus")
    v = m._unpack(v) if ok else None
    try:
        return v.get_name() if v is not None else "none"
    except Exception:  # noqa: BLE001
        return str(v)


def _strikes(off):
    """Monster strike lines since off: (lines, hits, damage)."""
    lines = m._log_since(off, "strikes")
    hits, dmg = 0, 0
    for ln in lines:
        mh = re.search(r"hit=(\d+)\s+damage=(\d+)", ln)
        if mh and int(mh.group(1)):
            hits += 1
            dmg += int(mh.group(2))
    return len(lines), hits, dmg


def _golem_text():
    gs = [c for c in _alive_creatures() if _mon_id(c) == "mon_2"]
    p = m.pawn().get_actor_location()
    hunting = [g for g in gs if m.ret(m.call(g, "is_hunting"))]
    return "golems alive %d at %s cm, hunting the hero %d" % (
        len(gs), sorted(int(m.dist2(p, g.get_actor_location())) for g in gs), len(hunting))


# ---------------------------------------------------------------- walking on foot

def _walk_pt(get_t, stop):
    stalls = 0
    d = -1.0
    last_hp = _hp()
    fights = 0
    for _ in range(90):
        h = m._hero_now()
        if h is not None and h["hp"] <= 0:
            return False, "hero hp 0 on the way"
        hp_now = h["hp"] if h else None
        if (not STATE["in_fight"] and fights < 4 and hp_now is not None and last_hp is not None
                and hp_now < last_hp):
            p0 = m.pawn().get_actor_location()
            near = [c for c in _alive_creatures() if _mon_id(c) != "mon_2"
                    and m.dist2(p0, c.get_actor_location()) <= 450.0]
            if near:
                fights += 1
                foe = m.nearest(near, p0)
                yield from _careful_fight("Fightback on the way (%s %s)" % (_mon_id(foe), _spot_id(foe)), target=foe)
                h = m._hero_now()
                if h is not None and h["hp"] <= 0:
                    return False, "hero hp 0 on the way (fell fighting back)"
                hp_now = h["hp"] if h else None
        last_hp = hp_now
        p = m.pawn().get_actor_location()
        t = get_t()
        d = m.dist2(p, t)
        if d <= stop:
            return True, "arrived %d cm" % d
        _face_pt(t)
        m.key("W", 0.6)
        yield 0.9
        p2 = m.pawn().get_actor_location()
        if m.dist2(p, p2) < 25.0:
            stalls += 1
            if stalls >= 6:
                return False, "STALL at (%d, %d), %d cm from target" % (p2.x, p2.y, m.dist2(p2, t))
            m.key("A" if stalls % 2 else "D", 0.5)
            yield 0.7
        else:
            stalls = 0
    return False, "gave up after 90 steps, %d cm from target" % d


def _walk_to(obj, stop):
    return (yield from _walk_pt(lambda: obj.get_actor_location(), stop))


def _teleport(v, label):
    m.pawn().set_actor_location(v, False, True)
    m.say(label + " by teleport", "NOT RUN", "teleported to (%d, %d) so the play goes on; a script move, not a game check"
          % (v.x, v.y))


def _through(eid, room=None):
    door = _door_for(eid)
    room = room or PAIRS[eid][1]
    if door is None:
        return False
    ok1, msg1 = yield from _walk_to(door, 70.0)
    if not ok1 and "hp 0" in msg1:
        m.say("through %s" % eid, "FAIL", "hero fell on the way: %s" % msg1)
        return False
    mid = _room_mid(room)
    ok2, msg2 = yield from _walk_pt(lambda: mid, 200.0)
    m.say("through %s into %s on foot" % (eid, room), "PASS" if (ok1 and ok2) else "FAIL",
          "to the doorway: %s; on to the room's middle: %s" % (msg1, msg2))
    if not ok2 and "hp 0" not in msg2:
        _teleport(mid, "into %s" % room)
        yield 0.6
        return True
    return ok2


def _spine_door(eid, room=None):
    """Open a plain (or found secret) door on foot with E, then walk through (into room, default PAIRS[eid][1])."""
    label = "door %s" % eid
    door = _door_for(eid)
    if door is None:
        m.say(label, "FAIL", "no floor door matches %s" % eid)
        return False
    if _door_open(door):
        m.say(label, "PASS", "already open (is_target_open); not pressed again, E would shut it")
        return (yield from _through(eid, room))
    ok, msg = yield from _walk_to(door, 180.0)
    if not ok:
        m.say(label + " on foot", "FAIL", "FAIL ON FOOT: %s" % msg)
        if "hp 0" in msg:
            return False
        m.stand_at(door, 150.0)
        m.say(label + " stand by teleport", "NOT RUN", "teleported 150 cm from the door; a script move")
        yield 0.6
    _face_pt(door.get_actor_location())
    yield 0.4
    t0 = m._door_turn(door)
    m.key("E", 0.2)
    yield 1.6
    if not _door_open(door) and m._door_turn(door) == t0:
        m.key("E", 0.2)
        yield 1.6
    opened = _door_open(door) or m._door_turn(door) != t0
    m.say(label + " by E", "PASS" if opened else "FAIL", "walk %s; is_target_open=%s; focus %s"
          % (msg, _door_open(door), _focus_name()))
    yield from m.take_picture("walk_" + eid)
    if opened:
        return (yield from _through(eid, room))
    return False


# ---------------------------------------------------------------- hero, potions, fights

def _new_hero():
    s = None
    w = 0.0
    while w < 20.0 and s is None:
        s = m.store()
        if s is None:
            yield 0.2
            w += 0.2
    if s is None:
        m.say("new hero", "FAIL", "no DDGameStore after 20 s")
        return False
    m.call(s, "new_game", "T008 road purse")
    m.call(s, "set_seed", 7004)
    ids = {}
    for name in ("Ada", "Cole"):
        ok, raw = m.call(s, "new_character", name, "f", m._look(), unreal.DDAlign.NEUTRAL, "warrior",
                         _std_stats(), "human")
        ids[name] = m._unpack(raw) if ok else None
        yield 0.4
    STATE["ada"], STATE["cole"] = ids["Ada"], ids["Cole"]
    if not m._valid_id(ids["Ada"]):
        m.say("new hero Ada", "FAIL", "new_character Ada: %r" % (ids["Ada"],))
        return False
    m.say("SETUP heroes Ada and Cole", "NOT RUN",
          "two human warriors (STR13 DEX9 CON14 INT9 WIS9 CHA9) made through the store; Cole is the spare for a Switch; "
          "ids %s %s" % (ids["Ada"], ids["Cole"]))
    m.call(s, "switch_character", ids["Ada"])
    m.HERO["id"], m.HERO["name"] = ids["Ada"], "Ada"
    m.apply_active()
    yield 1.0
    act = str(m.ret(m.call(s, "get_active_character_id")))
    m.say("Ada active", "PASS" if act == str(ids["Ada"]) else "FAIL",
          "active id %s; hp %s (expected 16); gold %s; %s" % (act, _hp(), _gold(), m._gear_text()))
    return True


def _potion_count():
    c = _char(m.HERO["id"])
    if c is None:
        return None
    return sum(int(s.get_editor_property("count")) for s in c.get_editor_property("pack")
               if str(s.get_editor_property("id")) == "con_potion")


def _buy_potions():
    """Spend the starting gold on healing potions (3 gold each) through the shop's own buy."""
    g0, n0 = _gold(), _potion_count()
    bought = 0
    while (_gold() or 0) >= 3 and bought < 10:
        g, n = _gold(), _potion_count()
        ok, msg = m.call(m.store(), "shop_buy", m.HERO["id"], "con_potion")
        yield 0.4
        if not ((_gold() or 0) < (g or 0) and (_potion_count() or 0) > (n or 0)):
            m.say("buy con_potion %d" % (bought + 1), "FAIL", "gold %s->%s potions %s->%s (%s)"
                  % (g, _gold(), n, _potion_count(), msg))
            break
        bought += 1
    m.say("%s buys potions with the starting gold (store shop_buy route, not the shop page)" % m.HERO["name"],
          "PASS" if bought > 0 else "FAIL",
          "bought %d; gold %s->%s; potions %s->%s; %s" % (bought, g0, _gold(), n0, _potion_count(), m._gear_text()))


def _drink():
    hp0, n0 = _hp(), _potion_count()
    m.key("Two", 0.1)
    yield 1.0
    hp1, n1 = _hp(), _potion_count()
    STATE["drinks"] += 1
    if hp1 is not None and hp0 is not None and (hp1 > hp0 or (n1 or 0) < (n0 or 0)):
        m.say("drink a potion (key Two)", "PASS", "hp %s -> %s; potions %s -> %s" % (hp0, hp1, n0, n1))
        return True
    m.say("drink a potion (key Two)", "FAIL", "hp %s -> %s; potions %s -> %s; key Two did nothing" % (hp0, hp1, n0, n1))
    return False


def _careful_fight(tag, target):
    """Walk up and swing (knife 0.6 s); drink at hp <= 10 with two foes close, else at hp <= 7."""
    mon = target
    if mon is None:
        m.say(tag, "FAIL", "no target")
        return None
    STATE["in_fight"] = True
    mid, sid = _mon_id(mon), _spot_id(mon)
    hp0, n0 = _hp(), _potion_count()
    off = m._log_offset()
    swings, drinks, dead_key = 0, 0, 0
    t = 0.0
    while t < 150.0:
        hp = _hp()
        if hp is None or hp <= 0 or _is_dead(mon):
            break
        p = m.pawn().get_actor_location()
        foes = [c for c in _alive_creatures() if _mon_id(c) != "mon_2"
                and m.dist2(p, c.get_actor_location()) <= 600.0]
        low = 10 if len(foes) >= 2 else 7
        if hp <= low and (_potion_count() or 0) > 0 and dead_key < 2:
            ok = yield from _drink()
            drinks += 1
            if not ok:
                dead_key += 1
            t += 1.0
            continue
        q = mon.get_actor_location()
        _face_pt(q)
        if m.dist2(p, q) > 160.0:
            m.key("W", 0.3)
            yield 0.4
            t += 0.4
            continue
        m.key("LeftMouseButton", 0.1)
        swings += 1
        yield 0.65
        t += 0.65
    hp1 = _hp()
    won = _is_dead(mon)
    n_lines, n_hits, dmg = _strikes(off)
    STATE["in_fight"] = False
    m.say(tag, "PASS" if won and (hp1 or 0) > 0 else "FAIL",
          "%s (spot %s): %s; hero hp %s -> %s; %d swings; %.0f s; potions %s -> %s (drunk %d); monster strikes %d, "
          "hits %d, damage %d"
          % (mid, sid, "monster dead" if won else ("hero fell" if (hp1 or 0) <= 0 else "time out"),
             hp0, hp1, swings, t, n0, _potion_count(), drinks, n_lines, n_hits, dmg))
    yield from m.take_picture("fight_%s_%s_end" % (mid, sid))
    return mon


def _death_page(where):
    """The hero fell. Meet the death page as a player: Wait, Continue; if the body is not back, Switch to the spare."""
    dead = m.HERO["id"]
    m.say("FELL at %s" % where, "FAIL", "%s hp %s; gold on the body %s" % (m.HERO["name"], _hp(),
          _char(dead).get_editor_property("gold") if _char(dead) else "?"))
    w = 0.0
    while w < 8.0 and not (_menu() and _menu().is_open()):
        yield 0.5
        w += 0.5
    yield from m.take_picture("death_page_%s" % m.HERO["name"].lower())
    m.click("Wait")
    yield 4.0
    yield from m.take_picture("death_wait_%s" % m.HERO["name"].lower())
    m.click("Continue")
    yield 3.0
    if (_char_hp(dead) or 0) > 0:
        yield from _wait_town(60.0)
        m.say("death: Wait brought %s back" % m.HERO["name"], "PASS", "%s; hp %s; in town %s"
              % (_menu_text(), _hp(), _in_town()))
        return True
    other = STATE["cole"] if str(dead) == str(STATE["ada"]) else None
    if other is None:
        m.say("death: no spare left", "FAIL", "both heroes have fallen; the play stops")
        return False
    m.click("Cole")
    yield 3.0
    m.HERO["id"], m.HERO["name"] = other, "Cole"
    if _menu() and _menu().is_open():
        _menu().close()
        m.apply_active()
        m.say("death: pick Cole from the list", "FAIL", "the page stayed open after the click; closed it and called "
              "apply_active (script move)")
    town = yield from _wait_town(60.0)
    m.say("death: Switch to Cole", "PASS" if town and (_hp() or 0) > 0 else "FAIL",
          "in town %s; Cole hp %s; Ada hp %s, gold on her body %s (a revival costs 10)"
          % (town, _hp(), _char_hp(dead), _char(dead).get_editor_property("gold") if _char(dead) else "?"))
    return (_hp() or 0) > 0


def _wait_town(secs):
    w = 0.0
    while w < secs and not _in_town():
        yield 1.0
        w += 1.0
    yield 1.0
    return _in_town()


# ---------------------------------------------------------------- the questions

def _take_purse(road):
    purse = _interactable("gold_purse")
    if purse is None:
        m.say("Q1 purse by the %s road" % road, "FAIL", "no gold_purse interactable in the barracks (taken: %s)"
              % STATE["purse_a"])
        return False
    ok, msg = yield from _walk_to(purse, 140.0)
    if not ok:
        m.say("walk to the purse (%s road)" % road, "FAIL", msg)
        if "hp 0" in msg:
            return False
        m.stand_at(purse, 140.0)
        m.say("stand at the purse by teleport", "NOT RUN", "a script move")
        yield 0.5
    _face_pt(purse.get_actor_location(), pitch=-20.0)
    yield 0.6
    ok_p, prompt = m.call(purse, "get_prompt_text")
    focus = _focus_name()
    g0 = _gold()
    off = m._log_offset()
    yield from m.take_picture("purse_before_%s" % road)
    m.key("E", 0.2)
    yield 1.5
    g1 = _gold()
    took = m._log_since(off, "You take")
    good = g0 is not None and g1 == g0 + 100
    m.say("Q1 purse by the %s road" % road, "PASS" if good else "FAIL",
          "%s took it: gold %s -> %s; prompt %r; focus %s; log %s"
          % (m.HERO["name"], g0, g1, prompt if ok_p else None, focus, took[:1]))
    yield from m.take_picture("purse_after_%s" % road)
    return good


def _wraiths(tag, hp0, n0, off):
    """Fight every live wraith (mon_3) in the ore lift; one Q3 row. Returns True if the hero lives."""
    centre = _room_mid("ore_lift")
    for _ in range(6):
        if (_hp() or 0) <= 0:
            break
        ws = [c for c in _alive_creatures() if _mon_id(c) == "mon_3"
              and m.dist2(centre, c.get_actor_location()) <= 1200.0]
        if not ws:
            break
        foe = m.nearest(ws, m.pawn().get_actor_location())
        yield from _step("ore-lift wraith fight", lambda f=foe: _careful_fight("Wraith fight (%s)" % _spot_id(f), f))
    left = [c for c in _alive_creatures() if _mon_id(c) == "mon_3"
            and m.dist2(centre, c.get_actor_location()) <= 1200.0]
    n_lines, n_hits, dmg = _strikes(off)
    alive = (_hp() or 0) > 0
    m.say("%s: ore-lift wraiths beaten with potions bought from the starting gold?" % tag,
          "PASS" if alive and not left else "FAIL",
          "%s %s; hp %s -> %s; potions %s -> %s; wraiths left alive %d; monster strikes %d, hits %d, damage %d "
          "(all creatures, from the log); %s"
          % (m.HERO["name"], "alive" if alive else "FELL", hp0, _hp(), n0, _potion_count(), len(left), n_lines,
             n_hits, dmg, _golem_text()))
    yield from m.take_picture("%s_ore_lift_after" % tag.lower())
    return alive


def _back(eid, room):
    """Walk back through a door that is already open, into room (the side it was entered from)."""
    door = _door_for(eid)
    if door is None:
        m.say("back through %s" % eid, "FAIL", "no floor door %s" % eid)
        return False
    if not _door_open(door):
        m.say("back through %s" % eid, "FAIL", "door shut again (is_target_open False); not pressed")
    return (yield from _through(eid, room))


def _detour():
    """The detour road (floor1_map_16.json): e04, e63, c_9_3 (e170), c_9_4 (e108), e22, e18, e12, purse."""
    for eid in ("e04", "e63"):
        ok = yield from _step("detour door %s" % eid, lambda e=eid: _spine_door(e))
        if (_hp() or 0) <= 0:
            return "fell on the detour at %s" % eid
    for room, edge in (("c_9_3", "e170"), ("c_9_4", "e108")):
        mid = _room_mid(room)
        ok, msg = yield from _walk_pt(lambda v=mid: v, 200.0)
        m.say("detour: walk into %s (%s, an opening with no door actor)" % (room, edge), "PASS" if ok else "FAIL", msg)
        if (_hp() or 0) <= 0:
            return "fell on the detour in %s" % room
        if not ok:
            _teleport(mid, "into %s" % room)
            yield 0.6
    yield from m.take_picture("detour_c_9_4")
    for eid, room in (("e22", "room_9_5"), ("e18", "toll_hall"), ("e12", "barracks")):
        ok = yield from _step("detour door %s" % eid, lambda e=eid, r=room: _spine_door(e, r))
        if (_hp() or 0) <= 0:
            return "fell on the detour at %s" % eid
    got = yield from _take_purse("detour")
    if got:
        STATE["purse_road"] = "detour"
    return "purse taken by the detour road" if got else "detour reached the barracks; purse not taken"


def _phase_a():
    """The direct road: e02 e04 e10, the ore-lift wraiths (Q3), then e11 and the purse (Q1)."""
    yield from _step("go down (A)", m.go_down)
    yield 2.0
    yield from _wait_doors()
    yield from _step("log door ids", _log_doors, pic="a_dungeon_arrive")
    for eid in ("e02", "e04"):
        yield from _step("door %s" % eid, lambda e=eid: _spine_door(e))
        if (_hp() or 0) <= 0:
            return "fell before the ore lift"
    hp0, n0, off = _hp(), _potion_count(), m._log_offset()
    yield from _step("door e10 into the ore lift", lambda: _spine_door("e10"))
    yield from m.take_picture("a_ore_lift_in")
    alive = yield from _wraiths("Q3", hp0, n0, off)
    if not alive:
        return "fell in the ore lift"
    yield from _step("door e11 into the barracks", lambda: _spine_door("e11"))
    if (_hp() or 0) <= 0:
        return "fell between the ore lift and the barracks"
    got = yield from _take_purse("direct")
    STATE["purse_a"] = bool(got)
    return "purse taken by the direct road" if got else "reached the barracks; purse not taken"


def _search_e09():
    door = _door_for("e09")
    tgt = door.get_actor_location() if door is not None else _room_mid("smelter_hall")
    if door is None:
        tgt = unreal.Vector(4800.0, 3600.0, tgt.z)
    ok, msg = yield from _walk_pt(lambda: tgt, 220.0)
    m.say("walk to the smelter hall's south wall", "PASS" if ok else "FAIL",
          "%s; floor door e09 actor %s; revealed before %s; kind %s"
          % (msg, door.get_name() if door else None, m.ret(m.call(door, "is_revealed")),
             m.ret(m.call(door, "get_kind_text"))))
    if not ok and "hp 0" in msg:
        return False
    _face_pt(tgt)
    yield from m.take_picture("b_e09_before_search")
    off = m._log_offset()
    found = False
    presses = 0
    for _ in range(20):
        presses += 1
        m.key("F", 0.2)
        yield 4.0
        if m._log_since(off, "door=e09 found=true") or (door is not None and m.ret(m.call(door, "is_revealed"))):
            found = True
            break
    lines = m._log_since(off, "search character=")
    store_found = m.ret(m.call(m.store(), "is_secret_door_found", "e09"))
    m.say("Q2a: search (F) finds the secret door e09", "PASS" if found else "NOT RUN",
          "%d presses; found %s; store is_secret_door_found %s; kind now %s; search lines %d, last %s%s"
          % (presses, found, store_found, m.ret(m.call(door, "get_kind_text")), len(lines), lines[-1:] if lines else "-",
             "" if found else "; a miss is not a fail: the search formula is TBD in the GDD (STATIC: rules.json gives "
             "this warrior 6% a press: 20 - 5 WIS - 4 INT - 5 difficulty)"))
    yield from m.take_picture("b_e09_after_search")
    return found


def _break_e13():
    door = _door_for("e13")
    marker = _interactable("e13")
    if door is None:
        m.say("Q2c: break the stuck door e13", "FAIL", "no floor door e13")
        return False
    ok, msg = yield from _walk_to(door, 150.0)
    if not ok and "hp 0" in msg:
        return False
    _face_pt((marker or door).get_actor_location())
    yield 0.5
    ok_p, prompt = m.call(marker, "get_prompt_text")
    focus = _focus_name()
    yield from m.take_picture("b_e13_before")
    off = m._log_offset()
    blows = 0
    for _ in range(10):
        if _door_open(door) or m.ret(m.call(door, "is_broken")) or m.ret(m.call(door, "is_forced")):
            break
        blows += 1
        m.key("E", 0.2)
        yield 2.5
    opened = bool(_door_open(door) or m.ret(m.call(door, "is_broken")) or m.ret(m.call(door, "is_forced")))
    log = m._log_since(off, "e13")
    m.say("Q2c: break the stuck door e13 (E)", "PASS" if opened else "FAIL",
          "walk %s; prompt %r; focus %s; %d blows; open %s broken %s forced %s; log lines %d %s"
          % (msg, prompt if ok_p else None, focus, blows, _door_open(door), m.ret(m.call(door, "is_broken")),
             m.ret(m.call(door, "is_forced")), len(log), log[-1:] if log else "-"))
    yield from m.take_picture("b_e13_after")
    return opened


def _phase_b():
    """The secret road: e02 e03 e06 e07, search e09, e16, break e13, then e12 into the barracks."""
    yield from _step("go down (B)", m.go_down)
    yield 2.0
    yield from _wait_doors()
    for eid in ("e02", "e03"):
        yield from _step("door %s" % eid, lambda e=eid: _spine_door(e))
        if (_hp() or 0) <= 0:
            return "fell on the way to the mess hall"
    crawler = [c for c in _alive_creatures() if _mon_id(c) != "mon_2"
               and m.dist2(_room_mid("mess_hall"), c.get_actor_location()) <= 700.0]
    for c in crawler:
        yield from _step("mess hall fight", lambda f=c: _careful_fight("Mess hall fight (%s)" % _spot_id(f), f))
        if (_hp() or 0) <= 0:
            return "fell in the mess hall"
    for eid in ("e06", "e07"):
        yield from _step("door %s" % eid, lambda e=eid: _spine_door(e))
        if (_hp() or 0) <= 0:
            return "fell on the way to the smelter hall"
    yield from m.take_picture("b_smelter_hall")
    found = yield from _step("search e09", _search_e09)
    if not found:
        if (_hp() or 0) <= 0:
            return "fell at e09"
        for eid, room in (("e07", "slag_passage"), ("e06", "mess_hall"), ("e03", "entry_hall")):
            yield from _step("back through %s" % eid, lambda e=eid, r=room: _back(e, r))
            if (_hp() or 0) <= 0:
                return "secret door e09 not found; fell walking back at %s" % eid
        d = yield from _step("detour road", _detour)
        return "secret door e09 not found; %s" % d
    ok = yield from _step("door e09 (found secret door)", lambda: _spine_door("e09"))
    m.say("Q2b: open the found secret door e09 and walk into the new room", "PASS" if ok else "FAIL",
          "hp %s; is_target_open %s" % (_hp(), _door_open(_door_for("e09")) if _door_for("e09") else None))
    if not ok:
        return "e09 found but not walked through"
    ok = yield from _step("door e16", lambda: _spine_door("e16"))
    if not ok:
        return "stopped at e16"
    yield from m.take_picture("b_hidden_cache")
    broke = yield from _step("break e13", _break_e13)
    if not broke:
        return "stuck door e13 not broken"
    ok = yield from _step("through e13", lambda: _through("e13"))
    if (_hp() or 0) <= 0:
        return "fell after e13"
    yield from m.take_picture("b_toll_hall")
    ok = yield from _step("door e12 into the barracks", lambda: _spine_door("e12"))
    if (_hp() or 0) <= 0:
        return "fell in the toll hall"
    purse = _interactable("gold_purse")
    if purse is None:
        m.say("purse after the secret road", "PASS" if STATE["purse_a"] else "FAIL",
              "no purse in the barracks (taken by the direct road earlier: %s)" % STATE["purse_a"])
        return "reached the barracks by the secret road; no purse there"
    if STATE["purse_a"]:
        m.say("purse back after a level reload", "FAIL",
              "the purse taken on the direct road is in the barracks again after go_up/go_down (bPurseTaken lives only "
              "on the director); taking it again")
    got = yield from _take_purse("secret")
    if got:
        STATE["purse_road"] = "secret"
    return "purse taken by the secret road" if got else "reached the barracks by the secret road; purse not taken"


def _summary(a, b):
    rows = [r for r in m.ROWS if r.count(" | ") >= 2]
    fails = [r for r in rows if " | FAIL | " in r]
    m.say("SUMMARY", "PASS" if not fails else "FAIL",
          "ore lift from the barracks: %s; secret road / detour: %s; purse road %s; %d rows; %d FAIL; potions drunk %d; "
          "first FAIL: %s"
          % (a, b, STATE["purse_road"], len(rows), len(fails), STATE["drinks"], fails[0][:160] if fails else "none"))


def main_steps():
    ok = yield from _step("new heroes", _new_hero, pic="01_town_start")
    if not ok:
        _summary("not run", "not run")
        return
    yield from _step("Ada buys potions", _buy_potions, pic="02_potions")
    m.say("RUN 2 order", "NOT RUN",
          "re-run with the test script mended: run 1 spent every potion on the direct road before trying the secret "
          "road, and had no detour road; run 2 tries the secret road first, falls back to the detour (e04 e63 e22 e18 "
          "e12), then fights the ore-lift wraiths from the barracks side with what is left")
    b = yield from _step("phase B: secret road, detour if e09 is not found", _phase_b)
    if (_hp() or 0) <= 0:
        m.say("phase B", "FAIL", "%s fell: %s" % (m.HERO["name"], b))
        alive = yield from _step("death page", lambda: _death_page("phase B (%s)" % b))
        if not alive:
            _summary("not run", b)
            return
        b2 = yield from _step("phase B again (after death)", _phase_b)
        b = "%s; second try: %s" % (b, b2)
    a = "not tried"
    if STATE["purse_road"] and (_hp() or 0) > 0 and not _in_town():
        hp0, n0, off = _hp(), _potion_count(), m._log_offset()
        yield from _step("door e11 from the barracks into the ore lift",
                         lambda: _spine_door("e11", "ore_lift"))
        alive = yield from _wraiths("Q3b", hp0, n0, off)
        a = "wraiths beaten from the barracks side" if alive else "fell to the wraiths from the barracks side"
    if (_hp() or 0) <= 0:
        alive = yield from _step("death page", lambda: _death_page("ore lift (%s)" % a))
        if not alive:
            _summary(a, b)
            return
    elif not _in_town():
        yield from _step("go up (teleport to the doorway inside go_up)", m.go_up)
        m.say("go up", "NOT RUN", "go_up puts the hero on the town doorway; a script move, not a walk back")
        yield 2.0
    if STATE["purse_road"]:
        yield from _step("go down to look for the purse again", m.go_down)
        m.say("go down", "NOT RUN", "go_down puts the hero on the dungeon doorway; a script move")
        yield 2.0
        yield from _wait_doors()
        purse = _interactable("gold_purse")
        m.say("purse taken stays taken after the dungeon is loaded again", "PASS" if purse is None else "FAIL",
              "gold_purse interactable %s after go_up/go_down; %s gold now %s"
              % ("absent" if purse is None else "PRESENT AGAIN", m.HERO["name"], _gold()))
    _summary(a, b)


m.run(main_steps, limit=5400.0, level="/Game/Maps/TownLevel", results=RESULTS)
