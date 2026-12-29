"""t008_sw_flee_2_test.py: T008 piece sw-flee-2 (fights: hold, swing, flee).

A warrior walks down into the dungeon and is healed. The script finds the nearest creature, puts the hero
150 cm from it (turned to face it), and waits for the creature to notice. The hero is held: W does not move
them while the fight is on. The hero swings and the log shows a hit or a miss by the hero. Then X is pressed:
exactly one free attack is logged, the summary says so, the hero can walk again, the creature goes home
(stops hunting and moves away), and the class XP goes up by 5 (rules.json xp_events.flee).

Rows: Saved/Screenshots/T008/t008_sw_flee_2_test_results.txt
Run from the crew folder: orchestration/unreal_test.sh t008_sw_flee_2_test.py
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

HOLD_TOL_CM = 5.0
WALK_MIN_CM = 50.0
HOME_MIN_CM = 20.0
FLEE_XP = 5
STAND_CM = 120.0


def _xp_total():
    """Sum of the XP of every class the hero has (FDDClassProgress.xp)."""
    c = m.ret(m.call(m.store(), "get_character", m.HERO["id"]))
    if c is None:
        return None
    total = 0
    for cp in c.get_editor_property("classes"):
        total += int(cp.get_editor_property("xp"))
    return total


def _loc(a):
    v = a.get_actor_location()
    return (v.x, v.y, v.z)


def _dist(a, b):
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)


def _hero_lines(off, verbs):
    """DDEVENT lines since off that mention the hero's name and one of the verbs."""
    name = m.HERO["name"]
    out = []
    for ln in m._log_since(off, "DDEVENT"):
        if name in ln and any(v in ln for v in verbs):
            out.append(ln)
    return out


def _hunters():
    return [c for c in m.find_all("DDSceneCreature") if m.ret(m.call(c, "is_hunting")) is True]


def main_steps():
    yield from m.start_hero("warrior", "Brann")
    yield from m.go_down()
    yield 1.0

    s = m.store()
    p = m.pawn()
    if p is None or m.HERO["id"] is None:
        m.say("flee2_setup", "FAIL", "no pawn or no hero after go_down")
        return

    # Heal, so the fight does not end in a death.
    m.call(s, "HealCharacter", m.HERO["id"], 999)
    yield 0.6
    h = m._hero_now() or {}
    m.say("flee2_heal", "PASS" if (h.get("hp") or 0) > 0 else "FAIL", "hp %s before the fight" % h.get("hp"))

    # Place the hero near one creature, turned to face it.
    creatures = m.find_all("DDSceneCreature")
    if not creatures:
        m.say("flee2_creature", "FAIL", "no DDSceneCreature in the dungeon")
        return
    cr = m.nearest(creatures, p.get_actor_location())
    mid = m._monster_id(cr)
    cr_pre = _loc(cr)  # where the creature stood before the fight (its home, if it had not wandered)
    m.stand_at(cr, STAND_CM)
    yield 0.6
    # Turning check: the control yaw points at the creature (within 20 degrees).
    try:
        cl = m.controller()
        rot = cl.get_control_rotation()
        cz = _loc(cr)
        hz = _loc(p)
        want = math.degrees(math.atan2(cz[1] - hz[1], cz[0] - hz[0]))
        diff = abs((rot.yaw - want + 180.0) % 360.0 - 180.0)
        m.say("flee2_turn", "PASS" if diff <= 20.0 else "FAIL",
              "creature %s; control yaw %.1f, toward creature %.1f (off by %.1f deg)" % (mid, rot.yaw, want, diff))
    except Exception as e:  # noqa: BLE001
        m.say("flee2_turn", "FAIL", "could not read control rotation: %s" % e)

    # Wait for the creature to notice the hero (fight starts).
    waited = 0.0
    while waited < 8.0 and not m.ret(m.call(cr, "is_hunting")) is True:
        yield 0.5
        waited += 0.5
    noticed = m.ret(m.call(cr, "is_hunting")) is True
    m.say("flee2_notice", "PASS" if noticed else "FAIL",
          "creature %s hunting=%s after %.1f s" % (mid, noticed, waited))
    if not noticed:
        return

    # Held: W must not move the hero while the fight is on.
    before_hold = _loc(p)
    m.key("W", 1.0)
    yield 1.2
    moved = _dist(before_hold, _loc(p))
    m.say("flee2_held", "PASS" if moved <= HOLD_TOL_CM else "FAIL",
          "W held for 1 s in the fight: moved %.1f cm (wanted <= %.0f)" % (moved, HOLD_TOL_CM))

    # Swing: the log must show a hit or a miss by the hero.
    # The fight must still be on when X is pressed: stop swinging once the hero has landed a blow
    # (a kill ends the fight, so X would have no hunter to flee from).
    off_swing = m._log_offset()
    for _ in range(4):
        if m.ret(m.call(cr, "is_dead")) is True:
            break
        m.stand_at(cr, STAND_CM)
        m.key("LeftMouseButton", 0.3)
        yield 0.8
        landed = [ln for ln in _hero_lines(off_swing, ["hits "]) if (m.HERO["name"] + " hits") in ln]
        if landed:
            break
    swings = _hero_lines(off_swing, ["hits ", "swings at "])
    m.say("flee2_swing", "PASS" if swings else "FAIL",
          "hero swings logged: %d; last %s" % (len(swings), swings[-2:]))
    alive_at_x = m.ret(m.call(cr, "is_dead")) is not True
    m.say("flee2_alive", "PASS" if alive_at_x else "FAIL",
          "creature %s alive before X: %s (dead=%s)" % (mid, alive_at_x, not alive_at_x))

    # Flee: heal back up first (not part of the rule), then record the state, then press X.
    m.call(s, "HealCharacter", m.HERO["id"], 999)
    yield 0.6
    hunters_before = len(_hunters())
    xp_before = _xp_total()
    creature_at_x = _loc(cr)
    off_x = m._log_offset()
    m.key("X", 0.1)
    yield 1.5

    summary = m._log_since(off_x, "You flee!")
    attacks_logged = _hero_lines(off_x, ["hits " + m.HERO["name"], "misses " + m.HERO["name"]])
    n_summary = None
    if summary:
        mt = re.search(r"You flee! (\d+) free attack", summary[-1])
        if mt:
            n_summary = int(mt.group(1))
    exactly_one = (n_summary == 1 and len(attacks_logged) == 1)
    m.say("flee2_one_free_attack", "PASS" if exactly_one else "FAIL",
          "summary %s; logged monster attacks on hero %d (hunters before X: %d); lines %s"
          % (summary[-1] if summary else "none", len(attacks_logged), hunters_before, attacks_logged[-2:]))
    m.say("flee2_fight_over", "PASS" if m._log_since(off_x, "The fight is over.") else "FAIL",
          "fight-over message logged after X")

    # XP: flee is worth 5 (rules.json xp_events.flee), once.
    xp_after = _xp_total()
    gained = (xp_after - xp_before) if (xp_after is not None and xp_before is not None) else None
    m.say("flee2_xp", "PASS" if gained == FLEE_XP else "FAIL",
          "class XP %s -> %s (gained %s, wanted %d)" % (xp_before, xp_after, gained, FLEE_XP))

    # The creature goes home: no longer hunting, and it has moved away from where it stood.
    yield 3.0
    hunting_now = m.ret(m.call(cr, "is_hunting")) is True
    moved_cr = _dist(creature_at_x, _loc(cr))
    # Goes home: stops hunting, and ends at its pre-fight spot. If it never left that spot (it did not
    # chase far), it is already home at X and moved 0 cm; that counts as home.
    away_now = _dist(cr_pre, _loc(cr))
    went_home = (not hunting_now) and (moved_cr >= HOME_MIN_CM or away_now <= HOME_MIN_CM)
    m.say("flee2_home", "PASS" if went_home else "FAIL",
          "creature %s hunting=%s; at X %.1f cm from its pre-fight spot; moved %.1f cm in 3 s; now %.1f cm from it "
          "(wanted hunting False and either moved >= %.0f cm or within %.0f cm of the pre-fight spot)"
          % (mid, hunting_now, _dist(cr_pre, creature_at_x), moved_cr, away_now, HOME_MIN_CM, HOME_MIN_CM))

    # The hero can walk again.
    before_walk = _loc(p)
    m.key("W", 1.0)
    yield 1.2
    walked = _dist(before_walk, _loc(p))
    m.say("flee2_walk", "PASS" if walked >= WALK_MIN_CM else "FAIL",
          "W after the flee moved the hero %.1f cm (wanted >= %.0f)" % (walked, WALK_MIN_CM))


m.run(main_steps, results="t008_sw_flee_2_test_results.txt")
