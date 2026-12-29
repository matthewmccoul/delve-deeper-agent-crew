"""T008 whole game, third play (brief T008-qa-wholegame-3): one careful player from the first step to the stairs.

Uses Tests/dd_moves.py for the game's own moves. Script-local helpers (declared in the report):
- _new_hero: Ada, a warrior with the usual starting numbers (STR 13 DEX 9 CON 14 INT 9 WIS 9 CHA 9, human: 16 HP),
  plus a spare, Cole, made at setup for the Switch after a death. Ada is made active and apply_active is called
  (CTP item a).
- _walk_to / _walk_pt: a walk on foot (W, the controller turned to the target). A stall is a FAIL row (CTP item c).
  A walk stops at once when the hero's health is 0.
- _through: after a door, walk on into the next room's middle (grid cell x 800 cm, floor1_map_16.json).
- _careful_fight: walk up, swing (left mouse), drink the potion (hotbar key Two) at 6 HP or less.
- _fell: the death page as a player meets it (CTP item b): Wait, Continue, pick Cole from the list, have the healer
  bring Ada back, switch to Ada again, go down and walk back to the last place she was alive. Each restart is a row.
- _boss_part: Q at the boss with the real toll; a labelled SETUP gold top-up when short.
Rows: Saved/Screenshots/T008/t008_whole_game_results.txt. Pictures: Saved/Screenshots/T008/<label>.png.
"""
import math
import os
import re
import sys

import unreal

try:
    import dd_moves as m
except ImportError:  # the editor's Python may not have Tests/ on its path
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

RESULTS = "t008_whole_game_results.txt"
SPINE = ["e02", "e04", "e10", "e11", "e12", "e14"]   # entry hall, gallery, ore lift, barracks, toll hall, boss room
SPINE_ALL = SPINE + ["e15", "e03"]
PAIRS = {
    "e02": ("town_entrance", "entry_hall"),
    "e03": ("entry_hall", "mess_hall"),
    "e04": ("entry_hall", "collapsed_gallery"),
    "e10": ("collapsed_gallery", "ore_lift"),
    "e11": ("ore_lift", "barracks"),
    "e12": ("barracks", "toll_hall"),
    "e14": ("toll_hall", "boss_room"),
    "e15": ("boss_room", "descent"),
    # qa-wholegame-3 run 2: the way round the ore lift's two mine wraiths (floor1_map_16.json edges, all plain)
    "e63": ("collapsed_gallery", "c_9_2"),
    "e170": ("c_9_2", "c_9_3"),
    "e108": ("c_9_3", "c_9_4"),
    "e22": ("c_9_4", "room_9_5"),
    "e18": ("room_9_5", "toll_hall"),
}
# The careful player's road: run 1 showed two mine wraiths (18 HP, 3-6 a hit) in the ore lift kill a level-1
# warrior four times out of four, so the walk goes round them on the east side, as a player who had died there would.
ROUTE = ["e02", "e04", "e63", "e170", "e108", "e22", "e18", "e14"]
# Room middles: floor1_map_16.json grid cell (x, y, span_y) times 800 cm (checked against the town doorway at x 5600,
# the boss near x 6399 and the descent near y 5600).
ROOMS = {"entry_hall": (7, 1, 2), "mess_hall": (6, 2, 1), "collapsed_gallery": (8, 2, 1), "ore_lift": (8, 3, 1),
         "barracks": (8, 4, 1), "toll_hall": (8, 5, 1), "boss_room": (8, 6, 1), "descent": (8, 7, 1),
         "c_9_2": (9, 2, 1), "c_9_3": (9, 3, 1), "c_9_4": (9, 4, 1), "room_9_5": (9, 5, 1)}
TALKS = [
    ("hobb", "Talk to Hobb", "talk_hobb"),
    ("shopkeeper", "Talk to the shopkeeper", "talk_shopkeeper"),
    ("innkeeper", "Talk to the innkeeper", "talk_innkeeper"),
    ("healer_npc", "Talk to the healer", "talk_healer"),
    ("seer_npc", "Talk to the seer", "talk_seer"),
    ("townfigure", "Talk to the figure", "talk_figure"),
]
LOW_HP = 6
MAX_FALLS = 3
STATE = {"ada": None, "cole": None, "falls": 0, "potion_used": False, "stopped": False, "died_at": None,
         "in_fight": False}
_CLOSED = {}  # door id -> leaf turn seen before any press (so a second E is not sent to an open door)


# ---------------------------------------------------------------- small helpers

def _step(label, fn, pic=None):
    """Run one step. A Python error inside it becomes a FAIL row, and the play goes on."""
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


def _run(fn):
    r = fn()
    if hasattr(r, "send"):
        r = yield from r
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


def _day():
    h = m._hero_now()
    return h["day"] if h else None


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
    return "Town" in m.world().get_name()


def _door_for(eid):
    pat = re.compile(r"(?<![0-9A-Za-z])%s(?![0-9])" % eid)
    pair = PAIRS.get(eid)
    for d in m.find_all("DDFloorDoor"):
        i = _door_id(d)
        if pat.search(i) or (pair and all(p in i.lower() for p in pair)):
            return d
    return None


def _find_again(key):
    for d in m.find_all("DDFloorDoor"):
        if _door_id(d) == key or d.get_name() == key:
            return d
    return None


def _face_pt(t):
    p = m.pawn().get_actor_location()
    yaw = math.degrees(math.atan2(t.y - p.y, t.x - p.x))
    m.controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))


def _interactable(demo_id):
    hits = []
    for a in m.find_all("DDDemoInteractable"):
        ok, v = m.call(a, "get_demo_id")
        hits.append(str(v) if ok else "?")
        if ok and str(v) == demo_id:
            return a
    unreal.log("[T008] interactables seen: %s" % ", ".join(hits))
    return None


def _wait_doors():
    w = 0.0
    while w < 8.0 and not m.find_all("DDFloorDoor"):
        yield 0.5
        w += 0.5


def _log_doors():
    doors = m.find_all("DDFloorDoor")
    ids = [_door_id(d) for d in doors]
    for d, i in zip(doors, ids):
        unreal.log("[T008] floor door id=%s name=%s at %s" % (i, d.get_name(), d.get_actor_location()))
    m.say("log door ids", "PASS" if doors and any(ids) else "FAIL",
          "%d floor doors; ids: %s" % (len(doors), ", ".join(ids[:12]) or "none"))


def _room_mid(room):
    x, y, span = ROOMS[room]
    z = m.pawn().get_actor_location().z
    return unreal.Vector(x * 800.0, (y + (span - 1) / 2.0) * 800.0, z)


def _golem_note(where):
    gs = [c for c in _alive_creatures() if _mon_id(c) == "mon_2"]
    p = m.pawn().get_actor_location()
    near = sorted(int(m.dist2(p, g.get_actor_location())) for g in gs)
    hunting = [g for g in gs if m.ret(m.call(g, "is_hunting"))]
    m.say("golem kept away (%s)" % where, "PASS" if not hunting else "FAIL",
          "careful player walks round the ore golems (30 HP, hits 4-8): %d alive, distances %s cm, hunting the hero: %d"
          % (len(gs), near, len(hunting)))


# ---------------------------------------------------------------- walking on foot

def _walk_pt(get_t, stop):
    """Walk on foot toward get_t() until within stop cm (xy). Returns (ok, text). Stops at once at 0 HP."""
    stalls = 0
    d = -1.0
    last_hp = _hp()
    fights = 0
    for _ in range(90):
        h = m._hero_now()
        if h is not None and h["hp"] <= 0:
            return False, "hero hp 0 on the way"
        # run 1: a wraith hit the hero 4 times while the walk side-stepped. A player struck on the way strikes back.
        hp_now = h["hp"] if h else None
        if (not STATE["in_fight"] and fights < 3 and hp_now is not None and last_hp is not None
                and hp_now < last_hp):
            p0 = m.pawn().get_actor_location()
            near = [c for c in _alive_creatures() if _mon_id(c) != "mon_2"
                    and m.dist2(p0, c.get_actor_location()) <= 400.0]
            if near:
                fights += 1
                foe = m.nearest(near, p0)
                STATE["in_fight"] = True
                yield from _careful_fight("Fightback on the way (%s)" % _mon_id(foe), target=foe)
                STATE["in_fight"] = False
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


def _go_to(obj, stop, label):
    ok, msg = yield from _walk_to(obj, stop)
    if ok:
        _face_pt(obj.get_actor_location())
        m.say(label + " on foot", "PASS", msg)
        return True
    m.say(label + " on foot", "FAIL", "FAIL ON FOOT: %s" % msg)
    if "hp 0" in msg:
        return False
    m.stand_at(obj, max(stop - 30.0, 120.0))
    m.say(label + " by teleport", "NOT RUN", "teleported beside it so the play goes on; a script move, not a game check")
    yield 0.5
    return False


def _through(eid):
    """After a door: walk to it, then on into the middle of the next room."""
    door = _door_for(eid)
    room = PAIRS[eid][1]
    if door is None or room not in ROOMS:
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
    return ok2


def _open_by_e(door, label):
    m.stand_at(door, 150.0)
    yield 0.6
    _face_pt(door.get_actor_location())
    yield 0.4
    t0 = m._door_turn(door)
    m.key("E", 0.2)
    yield 1.6
    opened = m._door_turn(door) != t0
    m.say(label + " by E after a teleport", "PASS" if opened else "FAIL",
          "NOT a walk: the leaf %s" % ("turned" if opened else "did not turn"))
    yield from m.take_picture("open_" + label.split()[-1])
    return opened


def _spine_door(eid):
    """Open the door on foot (E), then walk on through it into the next room."""
    label = "door %s" % eid
    door = _door_for(eid)
    if door is None and eid in ("e170", "e108"):
        # corridor-to-corridor edges: no door actor was logged for these in run 1, so walk the open way
        room = PAIRS[eid][1]
        mid = _room_mid(room)
        ok, msg = yield from _walk_pt(lambda: mid, 200.0)
        m.say("open way %s into %s on foot" % (eid, room), "PASS" if ok else "FAIL",
              "no door actor for %s; %s" % (eid, msg))
        if not ok and "hp 0" not in msg:
            _teleport(mid, "into %s" % room)
            yield 0.6
        return ok
    if door is None:
        m.say(label, "FAIL", "no floor door matches %s (ids logged in 'log door ids')" % eid)
        return False
    if eid not in _CLOSED:
        _CLOSED[eid] = m._door_turn(door)
    if m._door_turn(door) != _CLOSED[eid]:
        m.say(label, "PASS", "already open from an earlier walk; not pressed again (E would shut it)")
        return (yield from _through(eid))
    ok, msg = yield from _walk_to(door, 180.0)
    opened = False
    if ok:
        _face_pt(door.get_actor_location())
        yield 0.4
        t0 = m._door_turn(door)
        m.key("E", 0.2)
        yield 1.6
        if m._door_turn(door) == t0:
            m.key("E", 0.2)
            yield 1.6
        opened = m._door_turn(door) != t0
        m.say(label + " on foot", "PASS" if opened else "FAIL",
              "walk %s; E %s" % (msg, "turned the door" if opened else "did not turn the door"))
        yield from m.take_picture("walk_" + eid)
    else:
        m.say(label + " on foot", "FAIL", "FAIL ON FOOT: %s" % msg)
        if "hp 0" in msg:
            return False
        yield from m.take_picture("walk_fail_" + eid)
    if not opened:
        opened = yield from _open_by_e(door, label)
    if opened:
        return (yield from _through(eid))
    return False


# ---------------------------------------------------------------- the hero and the careful fight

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
    m.call(s, "new_game", "T008 whole game 3")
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
    m.say("SETUP spare hero Cole", "NOT RUN" if m._valid_id(ids["Cole"]) else "FAIL",
          "a second warrior made through the store at setup, for the Switch after a death; id=%s" % ids["Cole"])
    ok_s, sw = m.call(s, "switch_character", ids["Ada"])
    m.HERO["id"], m.HERO["name"] = ids["Ada"], "Ada"
    ok_a, a = m.apply_active()
    yield 1.0
    act = str(m.ret(m.call(s, "get_active_character_id")))
    m.say("Ada active (switch + apply_active)", "PASS" if act == str(ids["Ada"]) else "FAIL",
          "switch ok=%s ret=%s; apply_active ok=%s ret=%s; active id now %s" % (ok_s, sw, ok_a, a, act))
    hp = _hp()
    m.say("Ada: usual starting numbers", "PASS" if hp == 16 else "FAIL",
          "warrior STR13 DEX9 CON14 INT9 WIS9 CHA9 human; hp %s (expected 16)" % hp)
    return True


def _potion_count():
    """How many healing potions the hero carries (they stack in one slot)."""
    c = m.ret(m.call(m.store(), "get_character", m.HERO["id"]))
    if c is None:
        return None
    return sum(int(s.get_editor_property("count")) for s in c.get_editor_property("pack")
               if str(s.get_editor_property("id")) == "con_potion")


def _buy_spare_potion():
    """Buy one more potion; PASS when gold drops and the potion count rises."""
    g0, n0 = _gold(), _potion_count()
    ok, msg = m.call(m.store(), "shop_buy", m.HERO["id"], "con_potion")
    yield 0.6
    g1, n1 = _gold(), _potion_count()
    good = bool(ok and (g1 or 0) < (g0 or 0) and (n1 or 0) > (n0 or 0))
    m.say("buy_item con_potion (spare, counted)", "PASS" if good else "FAIL",
          "gold %s->%s potions %s->%s (%s)" % (g0, g1, n0, n1, msg))
    return good


def _buy_and_wear(item, pic):
    g0 = _gold()
    yield from _step("buy %s" % item, lambda: m.buy_item(item), pic="buy_" + pic)
    idx = m.pack_index_of(item)
    if idx is None:
        m.say("wear %s" % item, "FAIL", "%s not in the pack after buying (gold %s -> %s)" % (item, g0, _gold()))
        return
    yield from _step("wear %s" % item, lambda: m.wear_item(idx), pic="wear_" + pic)


def _drink():
    """The careful player's potion: hotbar key Two; the store call only if the key did nothing (labelled)."""
    hp0 = _hp()
    m.key("Two", 0.1)
    yield 1.0
    hp1 = _hp()
    STATE["potion_used"] = True
    if hp1 is not None and hp0 is not None and hp1 > hp0:
        m.say("drink the potion (key Two)", "PASS", "hp %s -> %s" % (hp0, hp1))
        return
    idx = m.pack_index_of("con_potion")
    if idx is None:
        m.say("drink the potion (key Two)", "FAIL", "hp %s -> %s and no con_potion in the pack" % (hp0, hp1))
        return
    ok, v = m.call(m.store(), "use_item", m.HERO["id"], idx)
    yield 0.6
    m.say("drink the potion (key Two)", "FAIL",
          "key Two left hp %s -> %s; store use_item (script fallback) ok=%s ret=%s, hp now %s" % (hp0, hp1, ok, v, _hp()))


def _pick_target(spot=None):
    cs = [c for c in _alive_creatures() if _mon_id(c) != "mon_2"]
    if spot:
        named = [c for c in cs if _spot_id(c) == spot]
        if named:
            return named[0]
    return m.nearest(cs, m.pawn().get_actor_location()) if cs else None


def _careful_fight(tag, spot=None, target=None):
    """Walk up and swing; potion at LOW_HP. Returns the monster, or None."""
    mon = target or _pick_target(spot)
    if mon is None:
        m.say(tag, "FAIL", "no living monster (other than an ore golem) to fight")
        return None
    mid, sid = _mon_id(mon), _spot_id(mon)
    hp0 = _hp()
    swings = 0
    drinks = 0
    t = 0.0
    while t < 70.0:
        hp = _hp()
        if hp is None or hp <= 0:
            break
        if _is_dead(mon):
            break
        if hp <= LOW_HP and m.pack_index_of("con_potion") is not None and drinks < 2:
            drinks += 1
            yield from _drink()
            continue
        p = m.pawn().get_actor_location()
        q = mon.get_actor_location()
        _face_pt(q)
        if m.dist2(p, q) > 160.0:
            m.key("W", 0.3)
            yield 0.4
            t += 0.4
            continue
        m.key("LeftMouseButton", 0.3)
        swings += 1
        yield 0.8
        t += 0.8
        unreal.log("[T008] fight %s t=%.1f hp=%s mon_dead=%s" % (tag, t, _hp(), _is_dead(mon)))
    hp1 = _hp()
    won = _is_dead(mon)
    m.say(tag, "PASS" if won and (hp1 or 0) > 0 else "FAIL",
          "%s (spot %s): %s; hero hp %s -> %s; %d swings; %.0f s; potions drunk in this fight %d"
          % (mid, sid, "monster dead" if won else ("hero fell" if (hp1 or 0) <= 0 else "time out"),
             hp0, hp1, swings, t, drinks))
    yield from m.take_picture("fight_" + tag.split()[0].lower() + "_end")
    return mon


# ---------------------------------------------------------------- after a death: Wait or Switch, as a player

def _wait_town(secs):
    w = 0.0
    while w < secs and not _in_town():
        yield 1.0
        w += 1.0
    return _in_town()


def _fell(where, target=None):
    """The hero's health is 0 (at `where`). Meet the death page, get a living hero back to town, revive Ada,
    walk back to `target` (the step being tried; defaults to where)."""
    STATE["falls"] += 1
    n = STATE["falls"]
    m.say("FELL %d at %s" % (n, where), "FAIL", "hero %s hp %s; the walk stops here" % (m.HERO["name"], _hp()))
    w = 0.0
    while w < 8.0 and not (_menu() and _menu().is_open()):
        yield 0.5
        w += 0.5
    yield from m.take_picture("death_%d_page" % n)
    m.say("death %d: page opens" % n, "PASS" if (_menu() and _menu().is_open()) else "FAIL", _menu_text())
    if n > MAX_FALLS:
        m.say("whole game", "FAIL", "more than %d falls; the play stops" % MAX_FALLS)
        STATE["stopped"] = True
        return False
    dead = m.HERO["id"]
    m.click("Wait")
    yield 4.0
    yield from m.take_picture("death_%d_wait" % n)
    m.click("Continue")
    yield 3.0
    alive = (_char_hp(dead) or 0) > 0
    m.say("death %d: Wait, Continue" % n, "PASS", "%s; %s hp now %s" % (_menu_text(), m.HERO["name"], _char_hp(dead)))
    other = STATE["cole"] if str(dead) == str(STATE["ada"]) else STATE["ada"]
    oname = "Cole" if other == STATE["cole"] else "Ada"
    if not alive:
        m.click(oname)
        yield 3.0
        m.HERO["id"], m.HERO["name"] = other, oname
        if _menu() and _menu().is_open():
            _menu().close()
            m.apply_active()
            m.say("death %d: pick %s from the list" % (n, oname), "FAIL",
                  "the page stayed open after the click; closed it and called apply_active (script move)")
        town = yield from _wait_town(60.0)
        m.say("death %d: switch to %s" % (n, oname), "PASS" if town and (_hp() or 0) > 0 else "FAIL",
              "in town %s; %s hp %s" % (town, oname, _hp()))
        yield from m.take_picture("death_%d_switch" % n)
        # the living hero asks the healer to bring the body back (fee from the dead hero's purse)
        g_dead = _char(dead).get_editor_property("gold") if _char(dead) else "?"
        yield from _step("death %d: healer, Bring back a body" % n, lambda: m.talk("healer", "Bring back a body"),
                         pic="death_%d_revive" % n)
        yield 2.0
        if _menu() and _menu().is_open():
            _menu().close()
        rev = (_char_hp(dead) or 0) > 0
        g_after = _char(dead).get_editor_property("gold") if _char(dead) else "?"
        m.say("death %d: revive %s" % (n, "Ada" if dead == STATE["ada"] else "Cole"), "PASS" if rev else "FAIL",
              "hp %s; dead hero's gold %s -> %s (fee 10)" % (_char_hp(dead), g_dead, g_after))
        if rev:
            ok, v = m.call(m.store(), "switch_character", dead)
            m.HERO["id"], m.HERO["name"] = dead, ("Ada" if dead == STATE["ada"] else "Cole")
            m.apply_active()
            yield 2.0
            yield from _wait_town(30.0)
            m.say("death %d: back to %s" % (n, m.HERO["name"]), "NOT RUN",
                  "store switch_character + apply_active (script move; the town's own switch is not walked); hp %s"
                  % _hp())
        else:
            yield from _buy_and_wear("wpn_hatchet", "hatchet_%s" % oname.lower())
    else:
        town = yield from _wait_town(60.0)
        m.say("death %d: back in town" % n, "PASS" if town else "FAIL", "in town %s; hp %s" % (town, _hp()))
    if (_hp() or 0) <= 0:
        m.say("whole game", "FAIL", "no living hero after the death page; the play stops (finding)")
        STATE["stopped"] = True
        return False
    STATE["potion_used"] = m.pack_index_of("con_potion") is None
    yield from _resume(target or where, n)
    return (_hp() or 0) > 0


def _resume(where, n):
    """Go down again and walk on foot to the last place the hero was alive."""
    route = {"entry_hall": [], "mess_hall": ["e02", "e03"]}.get(where)
    if route is None:
        # the careful player's road (ROUTE), up to the door where the hero was last alive.
        # The door itself is walked again by the caller's retry, so stop before it.
        k = ROUTE.index(where) if where in ROUTE else len(ROUTE)
        route = ROUTE[:k]
    yield from _step("restart %d: go down" % n, m.go_down)
    yield 2.0
    yield from _wait_doors()
    walked = []
    for eid in route:
        yield from _step("restart %d: door %s" % (n, eid), lambda e=eid: _spine_door(e))
        walked.append(eid)
        if (_hp() or 0) <= 0:
            STATE["died_at"] = eid
            break
    m.say("RESTART %d" % n, "PASS" if (_hp() or 0) > 0 else "FAIL",
          "started again toward %s as %s (hp %s), walked back through %s%s"
          % (where, m.HERO["name"], _hp(), walked,
             "" if (_hp() or 0) > 0 else "; fell again at %s" % STATE["died_at"]))


def _guarded(label, where, fn, pic=None, retry=True):
    """Run a step. Whenever the hero's health is 0, take the death route (labelled with the place the hero
    really fell), and try the step again from the last place the hero was alive. A dead hero never walks on."""
    tried = False
    while not STATE["stopped"]:
        if (_hp() or 0) <= 0:
            at = STATE.get("died_at") or where
            STATE["died_at"] = None
            yield from _fell(at, target=where)
            continue
        if tried and not retry:
            return None
        r = yield from _step(label, fn, pic=pic)
        tried = True
        if (_hp() or 0) > 0:
            return r
        STATE["died_at"] = STATE.get("died_at") or where
    return None


# ---------------------------------------------------------------- rest, map, clerk, boss

def _dungeon_rest():
    before = set(c.get_name() for c in _alive_creatures())
    d0 = _day()
    off = m._log_offset()
    m.key("Z", 0.2)
    yield 1.5
    yield from m.take_picture("rest_dungeon_ask")
    refused = m._log_since(off, "cannot rest")
    if refused:
        m.say("dungeon rest", "FAIL", "refused: %s" % refused[0][:140])
        return
    m.click("Yes")
    yield 4.0
    amb = m._log_since(off, "finds you in your sleep")
    new = [c for c in _alive_creatures() if c.get_name() not in before]
    d1 = _day()
    yield from m.take_picture("rest_dungeon_after")
    if amb:
        m.say("dungeon rest: ambushed", "PASS" if d1 == (d0 or 0) + 1 else "FAIL",
              "day %s -> %s; new creatures %s; hp %s" % (d0, d1, [(_mon_id(c), c.get_name()) for c in new], _hp()))
        if new:
            yield from _step("ambush fight", lambda: _careful_fight("Ambush fight", target=m.nearest(
                new, m.pawn().get_actor_location())))
        return
    m.click("Continue")
    yield 1.5
    m.say("dungeon rest: slept", "PASS" if d1 == (d0 or 0) + 1 else "FAIL", "day %s -> %s; hp %s; %s"
          % (d0, d1, _hp(), _menu_text()))


def _map_check():
    h0 = m._hero_now()
    yield from _run(lambda: m.save_game(1))
    yield 1.0
    others = [d for d in m.find_all("DDFloorDoor") if not any(k in _door_id(d) for k in SPINE_ALL)]
    if not others:
        m.say("map: explore another room", "FAIL", "no door outside the route to explore")
        return
    other = m.nearest(others, m.pawn().get_actor_location())
    okey = _door_id(other) or other.get_name()
    t0 = m._door_turn(other)
    ok, msg = yield from _walk_to(other, 180.0)
    if ok:
        _face_pt(other.get_actor_location())
        yield 0.4
        m.key("E", 0.2)
        yield 1.6
    changed = m._door_turn(other) != t0
    m.say("map: open another door (after save)", "PASS" if changed else "FAIL",
          "door %s; walk %s; its leaf %s" % (okey, msg, "turned" if changed else "did not turn"))
    yield from _run(lambda: m.load_game(1))
    yield 4.0
    h1 = m._hero_now()
    d2 = _find_again(okey)
    door_back = d2 is not None and m._door_turn(d2) == t0
    stats_ok = bool(h0 and h1 and h0["gold"] == h1["gold"] and h0["pack"] == h1["pack"])
    m.say("map: after load", "PASS" if (door_back and stats_ok) else "FAIL",
          "door back to its saved state %s; gold %s -> %s; pack same %s"
          % (door_back, h0["gold"] if h0 else "?", h1["gold"] if h1 else "?", stats_ok))
    yield from m.take_picture("map_after_load")


def _clerk():
    p = m.pawn().get_actor_location()
    m.pawn().set_actor_location(unreal.Vector(-3300.0, 2900.0, p.z), False, True)
    m.controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0))
    yield 0.8
    m.say("clerk: stand at the desk by teleport", "NOT RUN", "script move")
    yield from _step("clerk: talk, Make a new character", lambda: m.talk("hall_desk", "Make a new character"),
                     pic="clerk_talk")
    yield 1.0
    m.say("clerk: page", "PASS" if (_menu() and _menu().is_open()) else "FAIL", _menu_text())
    yield from _step("clerk: click Back", lambda: m.click("Back"), pic="clerk_closed")
    yield 1.0
    if _menu() and _menu().is_open():
        m.say("clerk: closed", "FAIL", "still open after Back: %s; closed by script" % _menu_text())
        _menu().close()


def _boss_facing(tag):
    boss = _interactable("bandit_boss")
    if boss is None:
        return
    bl = boss.get_actor_location()
    p = m.pawn().get_actor_location()
    bearing = math.degrees(math.atan2(p.y - bl.y, p.x - bl.x))
    yaw = boss.get_actor_rotation().yaw
    diff = (yaw - bearing + 180.0) % 360.0 - 180.0
    cr = [c for c in m.find_all("DDSceneCreature") if "boss" in _mon_id(c).lower() or "boss" in _spot_id(c).lower()]
    cyaw = cr[0].get_actor_rotation().yaw if cr else None
    m.say("boss faces the hero (%s)" % tag, "PASS" if abs(diff) <= 45.0 else "FAIL",
          "boss at (%d, %d) yaw %.0f; bearing boss->hero %.0f; off by %.0f deg; boss creature yaw %s"
          % (bl.x, bl.y, yaw, bearing, diff, cyaw))


def _boss_part():
    boss = _interactable("bandit_boss")
    if boss is None:
        m.say("find the boss", "FAIL", "no interactable with demo id bandit_boss")
        return
    _boss_facing("hero in the doorway")
    yield from m.take_picture("boss_room_enter")
    yield from _step("walk to the boss", lambda: _go_to(boss, 170.0, "boss"), pic="boss_reached")
    _boss_facing("hero beside him")
    ok_n, names = m.call(boss, "get_action_names")
    ok_p, prompt = m.call(boss, "get_prompt_text")
    mt = re.search(r"\((\d+) gold\)", str(names))
    toll = int(mt.group(1)) if mt else 100
    m.say("boss prompt", "PASS" if (ok_n and ok_p) else "FAIL",
          "prompt: %s; actions: %s; toll read as %d" % (prompt, names, toll))
    g0 = _gold()
    if g0 is not None and g0 < toll:
        m.key("Q", 0.2)
        yield 1.5
        g1 = _gold()
        m.say("boss: Q while short", "PASS" if g1 == g0 else "FAIL",
              "gold %s -> %s; toll %d; the boss must refuse" % (g0, g1, toll))
        yield from m.take_picture("boss_q_short")
        need = toll - (g1 or 0)
        ok_a, took = m.call(m.store(), "add_gold", m.HERO["id"], need)
        yield 0.8
        g0 = _gold()
        m.say("SETUP gold top-up", "NOT RUN", "add_gold +%d returned %s/%s; gold now %s; setup, not a game check"
              % (need, ok_a, took, g0))
    m.key("Q", 0.2)
    yield 1.5
    g1 = _gold()
    paid = g0 is not None and g1 is not None and g1 == g0 - toll
    m.say("boss: Q pays the toll", "PASS" if paid else "FAIL", "gold %s -> %s; toll %d" % (g0, g1, toll))
    yield from m.take_picture("boss_paid")
    yield from _step("door e15", lambda: _spine_door("e15"))
    desc = _interactable("descent")
    if desc is None:
        m.say("find the descent", "FAIL", "no interactable with demo id descent")
        return
    yield from _step("walk to the descent", lambda: _go_to(desc, 170.0, "descent"), pic="descent_near")
    off = m._log_offset()
    m.key("E", 0.2)
    yield 3.0
    hits = m._log_since(off, "YOU WIN")
    m.say("go down his stairs (E at the descent)", "PASS" if hits else "FAIL",
          ("log: " + hits[0][:160]) if hits else "no YOU WIN line in the log; judge descent_win.png")
    yield from m.take_picture("descent_win")


def _loot_after(mon):
    if mon is None or not _is_dead(mon):
        return None
    piles = m.find_all("DDLootPile")
    if not piles:
        m.say("loot", "FAIL", "no loot pile in the dungeon after the fight")
        return None
    pile = m.nearest(piles, mon.get_actor_location())
    d = m.dist2(pile.get_actor_location(), mon.get_actor_location())
    if d > 400.0:
        m.say("loot", "FAIL", "nearest loot pile is %d cm from the monster" % d)
        return None
    ok, msg = yield from _walk_to(pile, 120.0)
    m.say("loot: walk to the pile", "PASS" if ok else "FAIL", msg)
    return (yield from _step("loot: pick up", lambda: m.pick_up(pile), pic="loot"))


def _chest_step():
    chests = m.find_all("DDChest")
    if not chests:
        m.say("open chest", "FAIL", "no chest in the dungeon")
        return None
    ch = m.nearest(chests, m.pawn().get_actor_location())
    ok, msg = yield from _walk_to(ch, 200.0)
    m.say("chest: walk to the nearest chest", "PASS" if ok else "FAIL",
          "%s at (%d, %d): %s" % (ch.get_name(), ch.get_actor_location().x, ch.get_actor_location().y, msg))
    return (yield from _step("open chest", lambda: m.open_chest(ch), pic="chest"))


def _summary():
    rows = [r for r in m.ROWS if r.count(" | ") >= 2]
    fails = [r for r in rows if " | FAIL | " in r]
    m.say("SUMMARY", "PASS" if not fails else "FAIL",
          "%d rows; %d FAIL; %d falls; first FAIL: %s"
          % (len(rows), len(fails), STATE["falls"], fails[0][:160] if fails else "none"))


# ---------------------------------------------------------------- the play

def main_steps():
    ok = yield from _step("new hero Ada (warrior)", _new_hero, pic="01_town_start")
    if not ok:
        m.say("whole game", "FAIL", "no hero to play; stopped")
        _summary()
        return
    yield from _step("Ada: read", m.read_hero)
    for name, line, pic in TALKS:
        yield from _step("talk %s: %s" % (name, line), lambda n=name, l=line: m.talk(n, l), pic=pic)
        if _menu() and _menu().is_open():
            m.click("Back")
            yield 0.5
    yield from _buy_and_wear("wpn_hatchet", "hatchet")
    yield from _buy_and_wear("hlm_cap", "cap")
    m.say("Ada: kit", "PASS", "gold %s (keep 10 for a revival); gear %s; hp %s" % (_gold(), m._gear_text(), _hp()))
    yield from _step("go down (1)", m.go_down)
    yield 2.0
    yield from _wait_doors()
    yield from _step("log door ids", _log_doors, pic="02_dungeon_arrive")
    yield from _guarded("door e02", "entry_hall", lambda: _spine_door("e02"))
    yield from _guarded("door e03", "mess_hall", lambda: _spine_door("e03"))
    _golem_note("before the fight")
    mon = yield from _guarded("careful fight", "mess_hall", lambda: _careful_fight("Crawler fight", spot="fig_enc_mess_1_1"),
                              pic="fight_done")
    if STATE["stopped"]:
        _summary()
        return
    yield from _step("loot", lambda: _loot_after(mon))
    yield from _guarded("chest", "mess_hall", _chest_step, retry=False)
    yield from _step("map after load", _map_check)
    yield from _guarded("rest in the dungeon", "mess_hall", _dungeon_rest, retry=False)
    if STATE["stopped"]:
        _summary()
        return
    yield from _step("go up (1)", m.go_up, pic="03_town_after_dungeon")
    yield from _step("rest at the inn", m.rest_at_inn, pic="04_after_inn")
    yield from _step("clerk: new-hero page", _clerk)
    # a careful player buys a second potion for the long walk, keeping 10 gold for a revival
    if (_gold() or 0) >= 13 and m.pack_index_of("con_potion") is None:
        yield from _step("buy con_potion (for the long walk)", lambda: m.buy_item("con_potion"), pic="buy_potion_2")
    elif (_gold() or 0) >= 13:
        # potions stack in one pack slot, so dd_moves.buy_item (which counts slots) would
        # report FAIL on a good buy; count the potions themselves here instead
        yield from _step("buy con_potion (a spare)", _buy_spare_potion, pic="buy_potion_2")
    m.say("Ada: before the long walk", "PASS", "gold %s; potion in pack %s; hp %s"
          % (_gold(), m.pack_index_of("con_potion") is not None, _hp()))
    yield from _step("go down (2)", m.go_down)
    yield 2.0
    yield from _wait_doors()
    for eid in ROUTE:
        yield from _guarded("door %s (walk)" % eid, eid, lambda e=eid: _spine_door(e), retry=True)
        if STATE["stopped"] or (_hp() or 0) <= 0:
            break
        if eid == "e04":
            _golem_note("after the gallery (the road turns east, round the ore lift)")
    if not STATE["stopped"] and (_hp() or 0) > 0:
        yield from _guarded("boss and descent", "boss_room", _boss_part, retry=True)
    elif not STATE["stopped"]:
        m.say("boss and descent", "NOT RUN", "no living hero reached the boss room")
    _summary()


m.run(main_steps, limit=5400.0, level="/Game/Maps/TownLevel", results=RESULTS)
