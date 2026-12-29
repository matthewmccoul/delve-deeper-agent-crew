"""T008 fight view, round 4 (sw-fight-view-4), piece: fights.

Test-only. Starts a warrior, walks into the dungeon, opens the two doors, then fights:
  1. the mess-hall cave crawler, brought to arm's length (110 cm, s.go_to; a labelled teleport if the walk fails)
  2. the nearest ore golem (monster id mon_2), brought to arm's length the same way
For each fight: one swing starts it, the test waits 2 s for the fight-start tilt, logs the pitch and yaw
before and after, logs the hero's focus (prompt text and attach parent) and takes one picture named
fv4_crawler or fv4_golem. Then it keeps swinging until the creature falls or the hero does, checking the
focus after every swing. The 1/8-height walls are a test setting only.
Results: Saved/Screenshots/T008/t008_fight_view4_results.txt (through m.run).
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

GOLEM = "mon_2"
STAND_CM = 110.0
TILT_WAIT_SEC = 2.0


def _golem():
    """The nearest living ore golem in the dungeon, or None."""
    hero = m.pawn()
    best, bd = None, None
    for c in m.find_all("DDSceneCreature"):
        if str(m._monster_id(c)) != GOLEM or m.ret(m.call(c, "is_dead")) is True:
            continue
        if hero is None:
            return c
        d = m.dist2(c.get_actor_location(), hero.get_actor_location())
        if bd is None or d < bd:
            best, bd = c, d
    return best


def _focus_now():
    """The hero's focus object, or None. GetFocus is a UFUNCTION on ADDDemoCharacter."""
    ok, f = m.call(m.pawn(), "GetFocus")
    if not ok:
        return None
    return m._unpack(f)


def _focus_text(f):
    """One line: what the focus is, its prompt, and the actor it is attached to."""
    if f is None:
        return "no focus"
    text = m.ret(m.call(f, "GetPromptText"))
    parent = m.ret(m.call(f, "GetAttachParentActor"))
    pname = parent.get_name() if parent is not None else "no attach parent"
    return "focus %s; prompt '%s'; attach parent %s" % (f.get_name(), text, pname)


def _rot(pc):
    """(pitch, yaw) of the controller, or (None, None)."""
    try:
        r = pc.get_control_rotation()
        return round(r.pitch, 1), round(r.yaw, 1)
    except Exception:  # noqa: BLE001
        return None, None


def _fight(target, label, tag):
    """Walk to the creature, one swing to start, tilt and focus check, one picture, then swing to the end."""
    sv = m.store()
    spot = m.ret(m.call(target, "get_spot_id"))
    yield from s.go_to(target, STAND_CM, label)
    m.call(sv, "heal_character", m.HERO["id"], 200)
    yield 0.4
    pc = m.controller()
    p0, y0 = _rot(pc)
    st = {"seen": set(), "hit": None, "miss": None, "texts": []}
    yield from s.swing_and_watch(target, st)
    yield TILT_WAIT_SEC
    p1, y1 = _rot(pc)
    f = _focus_now()
    m.say("%s tilt" % label, "INFO", "pitch %s -> %s; yaw %s -> %s (tilt sets pitch only)" % (p0, p1, y0, y1))
    held = f is not None
    m.say("%s focus at the tilt" % label, "PASS" if held else "FAIL", _focus_text(f))
    yield from m.shot(tag)

    lost = 0 if held else 1
    for _ in range(40):
        if m.ret(m.call(target, "is_dead")) is True:
            return "fell", lost, st
        if spot is not None and m.ret(m.call(sv, "is_monster_dead", spot)) is True:
            return "fell", lost, st
        h = m._hero_now() or {}
        if h.get("hp") is not None and h["hp"] < 10:
            m.call(sv, "heal_character", m.HERO["id"], 200)
            yield 0.4
        if h.get("hp") is not None and h["hp"] <= 0:
            return "hero fell", lost, st
        yield from s.swing_and_watch(target, st)
        if _focus_now() is None:
            lost += 1
    return "time ran out", lost, st


def _main():
    ok = yield from m.start_hero("warrior", "Kel")
    if not ok:
        return
    down = yield from _safe(m.go_down, "go_down")
    if not down:
        m.say("walk to the dungeon", "FAIL", "could not walk into the dungeon; stopped")
        return
    for eid in ("e02", "e03"):
        opened = yield from s.open_door(eid)
        if not opened:
            m.say("door %s" % eid, "FAIL", "door %s did not open; stopped" % eid)
            return
    knifed = yield from s.knife()
    if not knifed:
        m.say("knife", "FAIL", "could not wear a knife; stopped")
        return

    crawler = s.mess_crawler()
    if crawler is None:
        m.say("mess crawler", "FAIL", "no creature with spot %s" % s.MESS_CRAWLER)
        return
    outcome1, lost1, st1 = yield from _fight(crawler, "fv4 cave crawler", "fv4_crawler")
    m.say("fight 1 cave crawler", "PASS" if outcome1 == "fell" else "FAIL",
          "%s; swings with no focus %d; hit %s; miss %s" % (outcome1, lost1, st1.get("hit"), st1.get("miss")))
    if outcome1 != "fell":
        return

    golem = _golem()
    if golem is None:
        m.say("fight 2 ore golem", "FAIL", "no living creature with monster id %s in the dungeon" % GOLEM)
        return
    outcome2, lost2, st2 = yield from _fight(golem, "fv4 ore golem", "fv4_golem")
    m.say("fight 2 ore golem", "PASS" if outcome2 == "fell" else "FAIL",
          "%s; swings with no focus %d; hit %s; miss %s" % (outcome2, lost2, st2.get("hit"), st2.get("miss")))


def _safe(fn, label):
    """Run one step; a failure is a FAIL row, not a crash."""
    try:
        return (yield from fn())
    except Exception as e:  # noqa: BLE001
        m.say(label, "FAIL", "exception: %s" % e)
        return None


m.run(_main, results="t008_fight_view4_results.txt")
