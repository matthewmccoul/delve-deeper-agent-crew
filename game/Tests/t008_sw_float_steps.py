"""Helpers for t008_sw_float_test.py (T008 sw-float-1, Software Engineer).

Copied from t008_fights_crawler_test.py, which runs its own test when imported and so cannot be reused.
These are SETUP and WATCHING helpers. The checks are written as rows by t008_sw_float_test.py.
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

MESS_CRAWLER = "fig_enc_mess_1_1"
PAIRS = {"e02": ("town_entrance", "entry_hall"), "e03": ("entry_hall", "mess_hall")}
STANDARD_HP = 16
TEXT_CLASS = getattr(unreal, "TextRenderComponent", None)


def stats_standard():
    """Legal point-buy (27 points) that gives a warrior 16 HP. Same buy as t008_fights_crawler_test.py."""
    s = unreal.DDStats()
    for k, v in (("str", 13), ("dex", 9), ("con", 14), ("int", 9), ("wis", 9), ("cha", 9)):
        s.set_editor_property(k, v)
    return s


def _door_id(d):
    ok, v = m.call(d, "get_door_id")
    return str(v) if ok and v is not None else ""


def _door_for(eid):
    pat = re.compile(r"(?<![0-9A-Za-z])%s(?![0-9])" % eid)
    pair = PAIRS.get(eid)
    for d in m.find_all("DDFloorDoor"):
        i = _door_id(d)
        if pat.search(i) or (pair and all(p in i.lower() for p in pair)):
            return d
    return None


def _face(t):
    p = m.pawn().get_actor_location()
    yaw = math.degrees(math.atan2(t.y - p.y, t.x - p.x))
    m.controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))


def _walk_to(obj, stop):
    """Walk on foot toward obj until it is within stop cm (xy). Returns (ok, text)."""
    stalls = 0
    d = -1.0
    for _ in range(90):
        p = m.pawn().get_actor_location()
        t = obj.get_actor_location()
        d = m.dist2(p, t)
        if d <= stop:
            return True, "arrived %d cm" % d
        h = m._hero_now()
        if h is not None and h["hp"] <= 0:
            return False, "hero hp 0 on the way"
        _face(t)
        m.key("W", 0.6)
        yield 0.9
        p2 = m.pawn().get_actor_location()
        if m.dist2(p, p2) < 25.0:
            stalls += 1
            if stalls >= 6:
                return False, "stalled at (%d, %d)" % (p2.x, p2.y)
            m.key("A" if stalls % 2 else "D", 0.5)
            yield 0.7
        else:
            stalls = 0
    return False, "gave up after 90 steps, %d cm from target" % d


def go_to(obj, stop, label):
    """On foot first; if the walk fails, a labelled teleport so the play goes on (NOT RUN for that walk)."""
    ok, msg = yield from _walk_to(obj, stop)
    if ok:
        _face(obj.get_actor_location())
        m.say(label + " on foot", "PASS", msg)
        return True
    m.say(label + " on foot", "FAIL", "FAIL ON FOOT: %s" % msg)
    m.stand_at(obj, max(stop - 30.0, 120.0))
    m.say(label + " by teleport", "NOT RUN", "teleported beside it so the play goes on; a script move")
    yield 0.5
    return False


def open_door(eid):
    """Walk to the floor door with this id and press E until its leaf turns. Returns True when it opened."""
    label = "door " + eid
    door = _door_for(eid)
    waited = 0.0
    while door is None and waited < 8.0:
        yield 0.5
        waited += 0.5
        door = _door_for(eid)
    if door is None:
        m.say(label, "FAIL", "no floor door matches %s" % eid)
        return False
    ok, msg = yield from _walk_to(door, 180.0)
    if not ok:
        m.say(label + " on foot", "FAIL", "FAIL ON FOOT: %s" % msg)
        m.stand_at(door, 150.0)
        yield 0.6
        m.say(label + " by teleport", "NOT RUN", "teleported beside the door; a script move")
    _face(door.get_actor_location())
    yield 0.4
    t0 = m._door_turn(door)
    m.key("E", 0.2)
    yield 1.6
    if m._door_turn(door) == t0:
        m.key("E", 0.2)
        yield 1.6
    opened = m._door_turn(door) != t0
    m.say(label, "PASS" if opened else "FAIL", "E %s" % ("turned the door" if opened else "did not turn the door"))
    return opened


def mess_crawler():
    for c in m.find_all("DDSceneCreature"):
        if str(m.ret(m.call(c, "get_spot_id"))) == MESS_CRAWLER:
            return c
    return None


def start(n):
    """A new game and a new warrior with the standard buy, in town. Returns True when the hero exists."""
    s = None
    waited = 0.0
    while waited < 20.0:
        s = m.store()
        if s is not None:
            break
        yield 0.2
        waited += 0.2
    tag = "start float run %d" % n
    if s is None:
        m.say(tag, "FAIL", "no DDGameStore after 20 s")
        return False
    ok_g, gid = m.call(s, "new_game", "T008 sw-float %d" % n)
    ok_c, cid = m.call(s, "new_character", "Kel", "f", m._look(),
                       unreal.DDAlign.NEUTRAL, "warrior", stats_standard())
    why = cid
    cid = m._unpack(cid) if ok_c else None
    yield 0.6
    if not ok_c or not m._valid_id(cid):
        m.say(tag, "FAIL", "new_character: %s" % why)
        return False
    m.HERO["id"], m.HERO["name"] = cid, "Kel"
    yield 0.4
    placed, pmsg = m.apply_active()
    yield 0.6
    if not placed:
        m.say(tag, "FAIL", "debug_apply_active_character: %s" % pmsg)
        return False
    m.say(tag, "PASS", "warrior Kel id=%s game=%s standard buy" % (cid, gid))
    yield 1.0
    return True


def knife():
    """The knife is in the start kit and worn; otherwise buy one and wear it."""
    if "'weapon': 'wpn_knife'" in m._gear_text():
        m.say("knife", "PASS", "knife already worn from the start kit")
        return True
    idx = m.pack_index_of("wpn_knife")
    if idx is None:
        ok = yield from m.buy_item("wpn_knife")
        if not ok:
            return False
        idx = m.pack_index_of("wpn_knife")
    if idx is None:
        m.say("knife", "FAIL", "no knife in the pack")
        return False
    ok = yield from m.wear_item(idx)
    return ok


def _name(a):
    try:
        return a.get_name()
    except Exception:  # noqa: BLE001 - a float that has already gone
        return ""


def floats():
    """(actor, text) for every TextRender component in the level: the float texts ("hit 3", "miss")."""
    out = []
    w = m.world()
    if w is None:
        return out
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        try:
            comps = a.get_components_by_class(TEXT_CLASS or unreal.SceneComponent) or []
        except Exception:  # noqa: BLE001
            continue
        for c in comps:
            try:
                if TEXT_CLASS is None and "TextRender" not in c.get_class().get_name():
                    continue
                out.append((a, str(c.get_editor_property("text"))))
            except Exception:  # noqa: BLE001
                pass
    return out


def _z(a):
    try:
        return round(a.get_actor_location().z, 1)
    except Exception:  # noqa: BLE001
        return None


def capture(kind, a, text, side):
    """One picture of a float as it lands. slomo 0.1 for the picture, then slomo 1 (test only).
    Records the float height before and after, and whether the float is still there after the picture."""
    z0 = _z(a)
    m.cmd("slomo 0.1")
    ok = yield from m.shot("sw_float_%s" % kind)
    m.cmd("slomo 1")
    z1 = _z(a)
    alive = z1 is not None
    m.say("float %s picture" % kind, "PASS" if ok else "FAIL",
          "text '%s' side=%s; slomo 0.1 during the picture then slomo 1; float z %s->%s; "
          "float still in the level after the picture: %s" % (text, side, z0, z1, alive))
    return ok


def side_of(a, crawler, hero):
    """'crawler' when the float sits nearer the crawler than the hero, else 'hero'."""
    try:
        p = a.get_actor_location()
        return "crawler" if m.dist2(p, crawler.get_actor_location()) < m.dist2(p, hero) else "hero"
    except Exception:  # noqa: BLE001
        return "?"


def swing_and_watch(crawler, st):
    """One swing, then watch about 0.9 s for new float texts. The first hit and the first miss on the
    crawler's side each get one picture (capture). st keeps seen names, texts and the captures."""
    m.key("LeftMouseButton", 0.3)
    for _ in range(9):
        yield 0.1
        hero = m.pawn()
        if hero is None:
            return
        hp = hero.get_actor_location()
        for a, text in floats():
            name = _name(a)
            if not name or name in st["seen"]:
                continue
            st["seen"].add(name)
            kind = "hit" if text.startswith("hit") else ("miss" if text.startswith("miss") else None)
            side = side_of(a, crawler, hp)
            st["texts"].append("%s:%s" % (side, text))
            if kind is None or side != "crawler" or st[kind] is not None:
                continue
            st[kind] = text
            yield from capture(kind, a, text, side)
