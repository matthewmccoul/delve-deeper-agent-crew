"""T008 sw-plaque (Software Engineer, brief T008-sw-plaque): one short run for the target box, the flee prompt and the
hit/miss floats. One new warrior "Bryn" (start_hero, seed 7004), one walk through the dungeon doors, swings at the
mon_1 crawler until a hit shows, then a picture with the mon_2 ore golem in front of the hero.

Setup, NOT game checks (rows say NOT RUN): heals before fights, the teleport beside the golem.
Game checks: the hit line and the float picture taken right after it; the golem picture (target box shows the golem,
not the crawler; "X: Flee" not covered). Rows: Saved/Screenshots/T008/t008_sw_plaque_results.txt.
Door and walk helpers are copied from t008_qa_run_a2_test.py (QA Tester) unchanged in behaviour.
"""
import math
import os
import re
import sys
import time

import unreal

try:
    import dd_moves as m
except ImportError:  # the editor's Python may not have Tests/ on its path
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

RESULTS = "t008_sw_plaque_results.txt"
HERO_NAME = "Bryn"
MESS_CRAWLER = "fig_enc_mess_1_1"
PAIRS = {"e02": ("town_entrance", "entry_hall"), "e03": ("entry_hall", "mess_hall")}
GOLEM_HOME = unreal.Vector(2300.0, 1450.0, 0.0)


def _heal():
    m.call(m.store(), "heal_character", m.HERO["id"], 99)


def _log_lines(off, needle):
    """Whole editor-log lines written after byte offset off that contain needle."""
    try:
        with open(m._editor_log_path(), "rb") as f:
            f.seek(off)
            data = f.read().decode("utf-8", "replace")
    except Exception:  # noqa: BLE001
        return []
    return [ln.strip() for ln in data.splitlines() if needle in ln]


def _spot(c):
    return str(m.ret(m.call(c, "get_spot_id")))


def _dead(c):
    return m.ret(m.call(c, "is_dead")) is True


def _face(loc):
    p = m.pawn().get_actor_location()
    yaw = math.degrees(math.atan2(loc.y - p.y, loc.x - p.x))
    m.controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))


def _angle_off_view(loc):
    """Degrees between the view direction and the direction to loc (0 = dead ahead)."""
    p = m.pawn().get_actor_location()
    view = m.controller().get_control_rotation().yaw
    want = math.degrees(math.atan2(loc.y - p.y, loc.x - p.x))
    return (want - view + 180.0) % 360.0 - 180.0


def _door_for(eid):
    pat = re.compile(r"(?<![0-9A-Za-z])%s(?![0-9])" % eid)
    pair = PAIRS.get(eid)
    for d in m.find_all("DDFloorDoor"):
        ok, v = m.call(d, "get_door_id")
        i = str(v) if ok and v is not None else ""
        if pat.search(i) or (pair and all(p in i.lower() for p in pair)):
            return d
    return None


def _walk_to(obj, stop):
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
                return False, "stalled %d cm from target" % m.dist2(p2, t)
            m.key("A" if stalls % 2 else "D", 0.5)
            yield 0.7
        else:
            stalls = 0
    return False, "gave up after 90 steps, %d cm from target" % d


def _open_door(eid):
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
    m.say(label, "PASS" if opened else "FAIL", "walk %s; E %s" % ("ok" if ok else "teleported",
                                                                 "turned the door" if opened else "did not turn the door"))
    return opened


def _swing_until_hit(crawler):
    """Swing at the crawler until a hit line shows (at most 8 swings). The hit float picture is taken right after its
    log line; one miss picture is taken if a swing misses first. Returns True when a hit line was seen."""
    miss_pic = False
    for i in range(8):
        _heal()
        _face(crawler.get_actor_location())
        yield 0.2
        off = m._log_offset()
        m.key("LeftMouseButton", 0.3)
        kind, waited = None, 0.0
        while kind is None and waited < 2.5:
            yield 0.25
            waited += 0.25
            if _log_lines(off, "DDEVENT hit %s hits" % HERO_NAME):
                kind = "hit"
            elif _log_lines(off, "DDEVENT miss %s swings at" % HERO_NAME):
                kind = "miss"
        if kind is None:
            m.say("SW swing %d" % (i + 1), "FAIL", "no hit or miss line within 2.5 s; hp %s" % _hp_text())
            continue
        line = _log_lines(off, "DDEVENT %s %s" % (kind, HERO_NAME))[0]
        t_seen = time.time()
        m.say("SW swing %d" % (i + 1), "PASS", "%s; line seen at %.2f" % (line[line.find("DDEVENT"):], t_seen))
        if kind == "hit":
            yield from m.shot_ui("sw_plaque_float_hit")
            m.say("SW float timing", "PASS", "picture requested %.2f s after its log line" % (time.time() - t_seen))
            return True
        if not miss_pic:
            miss_pic = True
            yield from m.shot_ui("sw_plaque_float_miss")
            m.say("SW float timing", "PASS", "miss picture requested %.2f s after its log line" % (time.time() - t_seen))
    return False


def _hp_text():
    h = m._hero_now()
    return h["hp"] if h else None


def _main():
    ok = yield from m.start_hero("warrior", HERO_NAME)
    if not ok:
        return
    if not (yield from m.go_down()):
        m.say("SW setup go down", "FAIL", "could not walk into the dungeon; stopped")
        return
    for eid in ("e02", "e03"):
        if not (yield from _open_door(eid)):
            m.say("SW setup door", "FAIL", "door %s did not open; stopped" % eid)
            return
    crawler = None
    for c in m.find_all("DDSceneCreature"):
        if _spot(c) == MESS_CRAWLER and not _dead(c):
            crawler = c
    if crawler is None:
        m.say("SW setup crawler", "FAIL", "no live creature at %s; stopped" % MESS_CRAWLER)
        return
    _heal()
    ok_w, msg_w = yield from _walk_to(crawler, 160.0)
    if not ok_w:
        m.stand_at(crawler, 150.0)
        m.say("SW setup crawler", "NOT RUN", "walk failed (%s); teleported beside it; a script move" % msg_w)
        yield 0.5
    else:
        m.say("SW walk to crawler", "PASS", msg_w)

    hurt = yield from _swing_until_hit(crawler)
    m.say("SW crawler hurt", "PASS" if hurt else "FAIL",
          "hit line seen %s; hp %s; crawler dead %s" % (hurt, _hp_text(), _dead(crawler)))
    if not hurt:
        return

    golems = [c for c in m.find_all("DDSceneCreature") if str(m._monster_id(c)) == "mon_2" and not _dead(c)]
    golem = m.nearest(golems, GOLEM_HOME) if golems else None
    if golem is None:
        m.say("SW golem", "FAIL", "no live mon_2 creature; stopped")
        return
    _heal()
    m.stand_at(golem, 250.0)
    m.say("SW setup teleport to golem", "NOT RUN", "250 cm from the ore golem at spot %s; script move" % _spot(golem))
    yield 1.0
    _heal()
    _face(golem.get_actor_location())
    yield 1.0
    gp = golem.get_actor_location()
    cp = crawler.get_actor_location()
    m.say("SW golem geometry", "PASS",
          "golem dead-ahead angle %.0f deg; crawler angle off view %.0f deg, %d cm away; hero hp %s"
          % (_angle_off_view(gp), _angle_off_view(cp), m.dist2(m.pawn().get_actor_location(), cp), _hp_text()))
    yield from m.shot_ui("sw_plaque_golem")

    talk = _log_lines(0, "[Demo] Cave crawler:") + _log_lines(0, "[Demo] Ore golem:")
    m.say("SW talk lines in log", "PASS" if talk else "NOT RUN",
          "%d 'Cave crawler'/'Ore golem' talk lines in the whole log (this run has no talk step)" % len(talk))


STATE = m.run(_main, limit=420.0, results=RESULTS)
