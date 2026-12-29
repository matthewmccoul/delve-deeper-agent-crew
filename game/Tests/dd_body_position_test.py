"""dd_body_position_test.py: T008 piece sw-body-position (whole-game).

A warrior walks down into the dungeon, is moved 400 cm from the arrival doorway, is healed, and takes a
killing blow where they stand. The body must lie where the hero fell (within 5 cm of the pawn's foot position,
which is the pawn's location less 100 cm of height), and not at the arrival doorway.
Rows: Saved/Screenshots/T008/dd_body_position_test_results.txt
Run from the crew folder: orchestration/unreal_test.sh dd_body_position_test.py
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

TOL_CM = 5.0
AWAY_CM = 400.0


def _body_for(cid):
    """The body record for this hero in the current game, or None."""
    s = m.store()
    g = m.ret(m.call(s, "get_current_game"))
    if g is None:
        return None
    for b in g.get_editor_property("bodies"):
        if str(b.get_editor_property("character_id")) == str(cid):
            return b
    return None


def main_steps():
    yield from m.start_hero("warrior", "Brann")
    yield from m.go_down()
    yield 1.0

    p = m.pawn()
    if p is None or m.HERO["id"] is None:
        m.say("body_setup", "FAIL", "no pawn or no hero after go_down")
        return
    arrival = p.get_actor_location()
    m.say("body_setup", "PASS", "arrival doorway at x=%.0f y=%.0f z=%.0f" % (arrival.x, arrival.y, arrival.z))

    # Move the hero 400 cm away from the doorway, so the old saved place and the fall point are far apart.
    p.set_actor_location(unreal.Vector(arrival.x + AWAY_CM, arrival.y, arrival.z), False, False)
    yield 0.6
    fell = p.get_actor_location()
    m.say("body_moved", "PASS", "hero now at x=%.0f y=%.0f z=%.0f (%.0f cm from the doorway)"
          % (fell.x, fell.y, fell.z, AWAY_CM))

    # Heal before the blow, so the blow is the one that kills.
    s = m.store()
    m.call(s, "HealCharacter", m.HERO["id"], 999)
    yield 0.6
    h = m._hero_now() or {}
    if h.get("hp") is None or h.get("hp") <= 0:
        m.say("body_heal", "FAIL", "hero not healed: hp %s" % h.get("hp"))
        return
    m.say("body_heal", "PASS", "hp %s before the blow" % h.get("hp"))

    # The killing blow. DamageCharacter sets HitPoints to 0 and the death path runs.
    ok, msg = m.call(s, "DamageCharacter", m.HERO["id"], 999)
    yield 2.0
    h = m._hero_now() or {}
    died = h.get("hp") is not None and h.get("hp") <= 0
    m.say("body_death", "PASS" if (ok and died) else "FAIL",
          "DamageCharacter ok=%s msg=%s hp now %s" % (ok, msg, h.get("hp")))
    if not died:
        return

    b = _body_for(m.HERO["id"])
    if b is None:
        m.say("body_record", "FAIL", "no body record for the hero after death")
        return
    bp = b.get_editor_property("position")
    place = str(b.get_editor_property("place"))
    # The store keeps the foot position: pawn location less 100 cm of height (same as SaveHeroPlace).
    ex, ey = fell.x, fell.y
    off_fell = math.hypot(bp.x - ex, bp.y - ey)
    off_door = math.hypot(bp.x - arrival.x, bp.y - arrival.y)
    m.say("body_record", "PASS" if place.upper().find("DUNGEON") >= 0 else "FAIL",
          "body place %s" % place)
    lies_at_fall = off_fell <= TOL_CM
    m.say("body_where", "PASS" if lies_at_fall else "FAIL",
          "body at x=%.0f y=%.0f z=%.0f; fell at x=%.0f y=%.0f (distance %.1f cm, wanted <= %.0f)"
          % (bp.x, bp.y, bp.z, ex, ey, off_fell, TOL_CM))
    m.say("body_not_doorway", "PASS" if off_door > 200.0 else "FAIL",
          "body is %.1f cm from the arrival doorway (wanted > 200)" % off_door)


m.run(main_steps, results="dd_body_position_test_results.txt")
