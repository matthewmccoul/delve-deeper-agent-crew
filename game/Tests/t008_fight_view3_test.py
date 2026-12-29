"""T008 fight view, round 3 (sw-fight-view-3), piece: fights.

Test-only. Starts a warrior, walks into the dungeon, then takes three pictures, each with its frame:
  fv3_plate     a noticed trap plate near the hero's feet (no frame cut for plates)
  fv3_door      the entry door up close (no frame cut for doors)
  fv3_creature  the nearest living creature at arm's length (creature frame cut to the free space, always kept)
Stand-offs use m.stand_at / s.go_to; s.go_to falls back to a labelled teleport when the walk fails.
The 1/8-height walls are a test setting only.
Results: Saved/Screenshots/T008/t008_fight_view3_results.txt (through m.run).
"""
import os
import sys

import unreal

try:
    import dd_moves as m
    import t008_sw_float_steps as s
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m
    import t008_sw_float_steps as s

PLATE_STAND_CM = 120.0    # close to the plate, but not on it
PLATE_WAIT_SEC = 40.0     # the notice roll is once a second in reach
PLATE_TRIES = 3           # nearest armed plates to try
DOOR_STAND_CM = 150.0
CREATURE_STAND_CM = 110.0


def _heal():
    m.call(m.store(), "heal_character", m.HERO["id"], 200)


def _safe(fn, label):
    """Run one step; a failure is a FAIL row, not a crash."""
    try:
        return (yield from fn())
    except Exception as e:  # noqa: BLE001
        m.say(label, "FAIL", "exception: %s" % e)
        return None


def _nearest_armed_plates(n):
    """The n nearest plates that can still be triggered, nearest first."""
    hero = m.pawn()
    rows = []
    for p in m.find_all("TrapPlate"):
        if m.ret(m.call(p, "IsArmed")) is not True:
            continue
        d = m.dist2(p.get_actor_location(), hero.get_actor_location()) if hero else 0.0
        rows.append((d, p))
    rows.sort(key=lambda r: r[0])
    return [p for _, p in rows[:n]]


def _nearest_creature():
    """The nearest living creature in the dungeon, or None."""
    hero = m.pawn()
    best, bd = None, None
    for c in m.find_all("DDSceneCreature"):
        if m.ret(m.call(c, "is_dead")) is True:
            continue
        if hero is None:
            return c
        d = m.dist2(c.get_actor_location(), hero.get_actor_location())
        if bd is None or d < bd:
            best, bd = c, d
    return best


def _wait_noticed(plate):
    """Stand still beside the plate, healing, until it is noticed or the wait runs out."""
    waited = 0.0
    while waited < PLATE_WAIT_SEC:
        if m.ret(m.call(plate, "IsNoticed")) is True:
            return True
        _heal()
        yield 1.0
        waited += 1.0
    return m.ret(m.call(plate, "IsNoticed")) is True


def _plate_picture():
    """Find a noticed plate near the hero, then take its picture."""
    for plate in _nearest_armed_plates(PLATE_TRIES):
        m.stand_at(plate, PLATE_STAND_CM)
        yield 0.5
        noticed = yield from _wait_noticed(plate)
        if noticed:
            m.say("fv3 plate noticed", "PASS", "%s noticed at %d cm" % (plate.get_name(), PLATE_STAND_CM))
            yield 0.4
            yield from m.shot("fv3_plate")
            return True
        m.say("fv3 plate noticed", "FAIL", "%s not noticed in %d s; trying the next" % (plate.get_name(), PLATE_WAIT_SEC))
    m.say("fv3 plate picture", "FAIL", "no armed plate was noticed; no plate picture")
    return False


def _main():
    ok = yield from m.start_hero("warrior", "Kel")
    if not ok:
        return
    down = yield from _safe(m.go_down, "go_down")
    if not down:
        m.say("walk to the dungeon", "FAIL", "could not walk into the dungeon; stopped")
        return
    yield 1.0

    # 1. a noticed trap plate near the hero's feet
    yield from _plate_picture()

    # 2. the entry door, up close
    door = s._door_for("e02")
    if door is None:
        m.say("fv3 door", "FAIL", "no floor door matches e02; no door picture")
    else:
        yield from s.go_to(door, DOOR_STAND_CM, "fv3 door")
        _heal()
        yield 0.6
        yield from m.shot("fv3_door")

    # 3. a creature at arm's length
    creature = _nearest_creature()
    if creature is None:
        m.say("fv3 creature", "FAIL", "no living creature in the dungeon; no creature picture")
        return
    yield from s.go_to(creature, CREATURE_STAND_CM, "fv3 creature")
    _heal()
    yield 0.4
    yield from m.shot("fv3_creature")


m.run(_main, results="t008_fight_view3_results.txt")
