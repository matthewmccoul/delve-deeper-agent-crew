"""t008_qa_ambush_1_test.py: T008 piece fights (QA, qa-ambush-1). The ambush creature's fight, then a good rest.

Author: development-qa-tester. A test script only; it changes nothing in the game.

One launch. One hero (warrior "Ada") walks from town into the dungeon and is set down in the entry hall the same
way as t008_sw_ambush_test.py: the mine mouth is the start, the entry hall is 2 cells (+Y, 800 cm each) from it.

Phase 1, the ambushed night: heal (test setting, between rests only), press Z, click Yes, until the
"[T008 ambush] ... into hero room" line comes. From that moment the script does NOT heal the hero until the
creatures have struck twice ("T007 creature amb_... strikes" lines).
 A1 placed: the ambush line names the room, and amb_ creatures exist.
 A2 hunts: is_hunting() turns true for an ambush creature.
 A3 reaches: the creature comes within 250 cm of the hero (the hero does not move toward it while watched).
 A4 strikes: a "T007 creature amb_.. strikes" line appears (hit or miss).
 PIC: one picture of the creature at the hero (ambush_at_hero.png).
 A5 the hero strikes back and kills it (dd_moves.fight_until_done, in 20 s pieces). After the first two blows the
    script may heal the hero between pieces if HP is at or below half; each such heal is a row.
 If the creature never comes near: a row with where it stood (start and end), where the hero stood, the distance
 trail, and the log lines about its path (T007 sight, T006 creature, T008 ambush).

Phase 2, a quiet night: set the hero down in the entry hall again, heal to full, then take away half of max HP
(test setting, so the rest has HP to give back), and rest until a night is not ambushed (an ambush on the way is
fought the same way).
 R1 "You wake rested." is said (editor log "chest_message Info You wake rested.").
 R2 HP comes back: rises by min(10 + Con, max - hp).
 R3 fatigue comes back: above 0 before the rest, 0 after.
 R4 the day advances by one.

Run from the crew folder:
    orchestration/unreal_test.sh t008_qa_ambush_1_test.py
Rows go to t008_qa_ambush_1_test_results.txt in the Screenshots/T008 folder.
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

CELL_CM = 800.0
HALL = (0, 2)              # the entry hall, in cells from the mine mouth (as in t008_sw_ambush_test.py)
TAG = "[T008 ambush]"
PLACED = "into hero room"
PREFIX = "amb_"
STRIKE = " strikes "
AMBUSH_TRIES = 20          # rests until a night is ambushed (the chance is a PROPOSAL 25 %)
QUIET_TRIES = 12           # rests until a night is not ambushed
WATCH_S = 30.0             # how long the creature is watched before the hero swings
REACH_CM = 250.0
WAKE = "chest_message Info You wake rested."

BASE = {"loc": None}


def _set_down():
    p = m.pawn()
    if p is None or BASE["loc"] is None:
        return False
    b = BASE["loc"]
    p.set_actor_location(unreal.Vector(b.x + HALL[0] * CELL_CM, b.y + HALL[1] * CELL_CM, b.z), False, False)
    return True


def _char():
    return m.ret(m.call(m.store(), "get_character", m.HERO["id"]))


def _hp():
    c = _char()
    return c.get_editor_property("hit_points") if c is not None else None


def _fatigue():
    c = _char()
    try:
        return c.get_editor_property("fatigue")
    except Exception:  # noqa: BLE001
        return None


def _con():
    c = _char()
    try:
        return c.get_editor_property("stats").get_editor_property("con")
    except Exception:  # noqa: BLE001
        return None


def _day():
    return (m._hero_now() or {}).get("day")


def _ambush_creatures():
    out = []
    for c in m.find_all("DDSceneCreature"):
        sid = str(m.ret(m.call(c, "get_spot_id")) or "")
        if sid.startswith(PREFIX):
            out.append(c)
    return out


def _alive(cs):
    return [c for c in cs if m.ret(m.call(c, "is_dead")) is not True]


def _face(target):
    """Turn the camera toward a creature, so the picture shows it. Test setting only."""
    p = m.pawn()
    c = m.controller()
    if p is None or c is None or target is None:
        return False
    pl = p.get_actor_location()
    tl = target.get_actor_location()
    yaw = math.degrees(math.atan2(tl.y - pl.y, tl.x - pl.x))
    c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    return True


def _xy(v):
    return "(%d, %d)" % (round(v.x), round(v.y))


def _rest_once():
    """Z, Yes. Returns ("ambush", lines) or ("rested", lines) or ("none", lines) and the log offset."""
    off = m._log_offset()
    m.key("Z", 0.2)
    yield 1.0
    m.click("Yes")
    waited = 0.0
    while waited < 4.0:
        yield 0.25
        waited += 0.25
        amb = m._log_since(off, TAG)
        if amb and any(PLACED in s or "no creature" in s or "not in a room" in s for s in amb):
            return "ambush", amb, off
        if m._log_since(off, WAKE):
            return "rested", m._log_since(off, WAKE), off
    rest_lines = m._log_since(off, "rest")
    return "none", rest_lines[-4:], off


def _fight_all(label, off_amb):
    """Watch the ambush creatures come, then fight them. No heal until two strikes have been logged."""
    cs = _ambush_creatures()
    p = m.pawn()
    hero_at = p.get_actor_location() if p is not None else None
    m.say("%s A1 placed" % label, "PASS" if cs else "FAIL",
          "%d amb_ creatures: %s; hero at %s; hp %s"
          % (len(cs), ["%s %s at %s" % (m.ret(m.call(c, "get_spot_id")), m._monster_id(c), _xy(c.get_actor_location()))
                       for c in cs], _xy(hero_at) if hero_at else "?", _hp()))
    if not cs:
        return False
    start = {c.get_name(): c.get_actor_location() for c in cs}
    trail = []
    hunting_at, reach_at, strike_at, pic = None, None, None, False
    min_d = None
    waited = 0.0
    hp0 = _hp()
    while waited < WATCH_S:
        live = _alive(cs)
        if not live:
            break
        pl = m.pawn().get_actor_location()
        near = m.nearest(live, pl)
        d = m.dist2(near.get_actor_location(), pl)
        min_d = d if min_d is None else min(min_d, d)
        if hunting_at is None and any(m.ret(m.call(c, "is_hunting")) is True for c in live):
            hunting_at = waited
        if reach_at is None and d <= REACH_CM:
            reach_at = waited
        strikes = [s for s in m._log_since(off_amb, STRIKE) if "creature " + PREFIX in s]
        if strike_at is None and strikes:
            strike_at = waited
        if int(waited * 2) % 2 == 0:
            trail.append((round(waited), round(d), str(m.ret(m.call(near, "current_clip_name")) or "")[-18:], _hp()))
        if not pic and (reach_at is not None or strike_at is not None):
            _face(near)
            yield 0.2
            pic = yield from m.take_picture("ambush_at_hero")
            waited += 3.0
        if strike_at is not None and pic and len(strikes) >= 2:
            break
        if (_hp() or 0) <= 0:
            break
        yield 0.5
        waited += 0.5
    strikes = [s for s in m._log_since(off_amb, STRIKE) if "creature " + PREFIX in s]
    m.say("%s A2 hunts" % label, "PASS" if hunting_at is not None else "FAIL",
          "is_hunting true after %s s" % hunting_at)
    m.say("%s A3 reaches the hero" % label, "PASS" if reach_at is not None else "FAIL",
          "within %d cm after %s s; nearest seen %s cm; trail (s, cm, clip, hp) %s"
          % (REACH_CM, reach_at, round(min_d) if min_d is not None else None, trail[:16]))
    m.say("%s A4 strikes" % label, "PASS" if strikes else "FAIL",
          "first strike after %s s; hp %s->%s; %d strike lines: %s"
          % (strike_at, hp0, _hp(), len(strikes), strikes[:3]))
    if not pic:
        live = _alive(cs)
        if live:
            _face(m.nearest(live, m.pawn().get_actor_location()))
            yield 0.2
        yield from m.take_picture("ambush_at_hero")
    if reach_at is None:
        # Where it stood, where the hero stood, and what the log says about its path.
        ends = ["%s %s -> %s" % (c.get_name(), _xy(start[c.get_name()]), _xy(c.get_actor_location())) for c in cs]
        sight = m._log_since(off_amb, "T007 sight")
        wander = m._log_since(off_amb, "T006 creature")
        amb = m._log_since(off_amb, TAG)
        m.say("%s creature did not come" % label, "INFO",
              "creature start->end %s; hero at %s; ambush %s; sight %s; wander %s"
              % (ends, _xy(hero_at) if hero_at else "?", amb[-4:], sight[-3:], wander[-3:]))
    if (_hp() or 0) <= 0:
        m.say("%s hero alive after the first blows" % label, "FAIL", "hero hp %s" % _hp())
        return False
    # The hero strikes back.
    killed_all = True
    for c in cs:
        if m.ret(m.call(c, "is_dead")) is True:
            continue
        done = False
        for piece in range(4):
            n = len([s for s in m._log_since(off_amb, STRIKE) if "creature " + PREFIX in s])
            hp, top = _hp(), MAXHP.get("v")
            if n >= 2 and hp is not None and top and hp <= top // 2:
                m.call(m.store(), "heal_character", m.HERO["id"], 999)
                m.say("%s heal (test setting)" % label, "INFO",
                      "after %d strikes, hp %s of %s; healed by script between fight pieces" % (n, hp, top))
                yield 0.3
            done = yield from m.fight_until_done(c, limit=20.0)
            if done or m.ret(m.call(c, "is_dead")) is True:
                done = True
                break
            if (_hp() or 0) <= 0:
                break
        killed_all = killed_all and done
    deaths = m._log_since(off_amb, " dies to ")
    m.say("%s A5 hero kills it" % label, "PASS" if killed_all else "FAIL",
          "all ambush creatures dead=%s; hp now %s; death lines %s; strikes %d"
          % (killed_all, _hp(), deaths[-3:],
             len([s for s in m._log_since(off_amb, STRIKE) if "creature " + PREFIX in s])))
    return killed_all


MAXHP = {"v": None}


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 1.0
    went = yield from m.go_down()
    yield 3.0
    if not went:
        m.say("enter dungeon", "FAIL", "could not walk into the dungeon from town")
        return
    yield from m.read_hero()
    p = m.pawn()
    if p is None:
        m.say("pawn", "FAIL", "no hero pawn in the dungeon")
        return
    BASE["loc"] = p.get_actor_location()
    _set_down()
    yield 1.0

    # ---- Phase 1: rest until a night is ambushed.
    got = None
    for n in range(AMBUSH_TRIES):
        m.call(m.store(), "heal_character", m.HERO["id"], 999)   # between rests only (test setting)
        yield 0.5
        MAXHP["v"] = _hp()
        kind, lines, off = yield from _rest_once()
        if kind == "ambush":
            got = (n + 1, lines, off)
            break
        if kind == "none":
            m.say("phase 1 rest %d" % (n + 1), "INFO", "no ambush and no wake line; rest lines %s" % lines)
        m.click("Continue")
        yield 0.8
    if got is None:
        m.say("phase 1 ambushed night", "FAIL", "no ambush in %d rests" % AMBUSH_TRIES)
        return
    tries, lines, off_amb = got
    m.say("phase 1 ambushed night", "PASS" if any(PLACED in s for s in lines) else "FAIL",
          "rest %d: %s" % (tries, " / ".join(lines[:4])))
    ok1 = yield from _fight_all("night 1", off_amb)
    yield 2.0
    if (_hp() or 0) <= 0:
        m.say("phase 2", "FAIL", "hero died in the ambush fight; no quiet night tried")
        return

    # ---- Phase 2: rest until a night is not ambushed.
    rested = False
    for n in range(QUIET_TRIES):
        _set_down()
        yield 0.8
        m.call(m.store(), "heal_character", m.HERO["id"], 999)
        yield 0.3
        top = _hp()
        MAXHP["v"] = top
        m.call(m.store(), "damage_character", m.HERO["id"], max(1, (top or 2) // 2))  # test setting: HP to give back
        yield 0.3
        hp_b, fat_b, day_b, con = _hp(), _fatigue(), _day(), _con()
        kind, lines, off = yield from _rest_once()
        if kind == "ambush":
            m.say("phase 2 rest %d" % (n + 1), "INFO", "ambushed again: %s" % " / ".join(lines[:3]))
            yield from _fight_all("night %d" % (n + 2), off)
            yield 1.5
            if (_hp() or 0) <= 0:
                m.say("phase 2", "FAIL", "hero died in a later ambush")
                return
            continue
        if kind == "none":
            m.say("phase 2 rest %d" % (n + 1), "FAIL", "neither ambush nor wake line; log %s" % lines)
            m.click("Continue")
            yield 0.8
            continue
        yield 0.5
        hp_a, fat_a, day_a = _hp(), _fatigue(), _day()
        yield from m.shot_ui("rested_page")
        gain = (10 + con) if con is not None else None
        want = min(gain, top - hp_b) if (gain is not None and top is not None) else None
        m.say("R1 'You wake rested.' is said", "PASS", "rest %d: %s" % (n + 1, lines[:1]))
        m.say("R2 HP comes back", "PASS" if (want is not None and hp_a - hp_b == want) else "FAIL",
              "hp %s->%s of max %s; Con %s; expected +min(10+Con, max-hp) = %s" % (hp_b, hp_a, top, con, want))
        m.say("R3 fatigue comes back", "PASS" if (fat_b is not None and fat_b > 0 and fat_a == 0) else "FAIL",
              "fatigue %s->%s" % (fat_b, fat_a))
        m.say("R4 day advances", "PASS" if (day_b is not None and day_a == day_b + 1) else "FAIL",
              "day %s->%s" % (day_b, day_a))
        m.click("Continue")
        yield 0.8
        rested = True
        break
    if not rested:
        m.say("phase 2 quiet night", "FAIL", "no quiet night in %d rests" % QUIET_TRIES)
    m.say("summary", "PASS" if (ok1 and rested) else "FAIL", "ambush fight ok=%s; quiet night=%s" % (ok1, rested))


m.run(main_steps, limit=1200.0, level="/Game/Maps/TownLevel", results="t008_qa_ambush_1_test_results.txt")
