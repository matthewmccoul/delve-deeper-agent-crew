"""t008_death_page_test.py: the three ways on from death, by mouse, as a player does it (December 25, 2026).

A. A hero who can pay: Wait, Continue, awake in town and able to walk.
B. A hero with no gold: Wait, Continue, and the page stays with the list of who can go on; a click on Cole plays Cole.
C. Switch: Cole dies; Switch, then a click on Dara plays Dara.
"""
import os
import sys
import unreal
sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
import dd_moves as m


def active():
    return str(m.ret(m.call(m.store(), "get_active_character_id")))


def new_hero(name):
    ok, out = m.call(m.store(), "new_character", name, "m", m._look(), unreal.DDAlign.NEUTRAL, "warrior", m._stats("warrior"))
    return str(m._unpack(out)) if ok else None


def level():
    return m.world().get_name()


def die():
    """Down into the mine, and dead: the page opens about 2.6 s later."""
    if "Town" in level():
        yield from m.go_down()
        yield 2.0
    m.call(m.store(), "damage_character", m.HERO["id"], 999)
    yield 5.0
    h = m._hero_now() or {}
    m.say("dead", "PASS" if (h.get("hp") or 0) <= 0 else "FAIL", "hero %s hp=%s level=%s" % (m.HERO["id"], h.get("hp"), level()))


def walks():
    p0 = m.pawn().get_actor_location()
    m.key("W", 1.0)
    yield 1.3
    d = m.dist2(p0, m.pawn().get_actor_location())
    if d < 50:                       # facing a wall: try backwards
        m.key("S", 1.0)
        yield 1.3
        d = m.dist2(p0, m.pawn().get_actor_location())
    return d


def in_play(row, who):
    d = yield from walks()
    ok = active() == who and "Town" in level() and d > 50
    m.say(row, "PASS" if ok else "FAIL", "active=%s (wanted %s) level=%s walked %.0f cm" % (active(), who, level(), d))


def main_steps():
    yield from m.start_hero("warrior", "Brann")
    brann = str(m.HERO["id"])
    cole, dara = new_hero("Cole"), new_hero("Dara")
    m.call(m.store(), "switch_character", brann)
    yield 0.5
    m.say("three heroes", "PASS" if cole and dara and active() == brann else "FAIL", "%s %s %s" % (brann, cole, dara))

    # A
    yield from die()
    day0 = (m._hero_now() or {}).get("day")
    m.click("Wait")
    yield 2.0
    h = m._hero_now() or {}
    m.say("A Wait", "PASS" if h.get("day", 0) > day0 else "FAIL", "day %s->%s gold=%s hp=%s; %s" % (
        day0, h.get("day"), h.get("gold"), h.get("hp"), m.ret(m.call(m.store(), "get_last_wait_note"))))
    m.click("Continue")
    yield 5.0
    yield from in_play("A awake in town", brann)

    # B
    gold = (m._hero_now() or {}).get("gold") or 0
    m.call(m.store(), "add_gold", brann, -int(gold))
    yield from die()
    m.click("Wait")
    yield 2.0
    m.say("B body waits", "PASS" if ((m._hero_now() or {}).get("hp") or 0) <= 0 else "FAIL",
          str(m.ret(m.call(m.store(), "get_last_wait_note"))))
    m.click("Continue")
    yield 1.5
    yield 32.0   # the runner saves a picture of the window every 30 seconds; a picture from the game leaves the page out
    m.click("Cole")
    yield 5.0
    m.HERO["id"] = cole
    yield from in_play("B Cole goes on", cole)

    # C
    yield from die()
    m.click("Switch")
    yield 1.5
    m.click("Dara")
    yield 5.0
    m.HERO["id"] = dara
    yield from in_play("C Dara goes on", dara)


m.run(main_steps, limit=600.0, level="/Game/Maps/TownLevel", results="t008_death_page_test_results.txt")
