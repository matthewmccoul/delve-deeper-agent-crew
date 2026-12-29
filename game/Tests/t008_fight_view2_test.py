"""T008 fight view, round 2 (sw-fight-view-2), piece: fights.

Test-only. Walks into the dungeon, opens the two doors, fights the mess-hall cave crawler, then the nearest
ore golem (monster id mon_2). After the first swing of each fight that shows a word, takes one picture
named sw_fv2_crawler_word or sw_fv2_golem_word. The 1/8-height walls are a test setting only.
Results: Saved/Screenshots/T008/t008_fight_view2_results.txt (through m.run).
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


def _fight(target, label, shot_label):
    """Walk to the creature, then swing until it falls or the hero does. One picture while a word shows."""
    sv = m.store()
    spot = m.ret(m.call(target, "get_spot_id"))
    yield from s.go_to(target, 300.0, label)
    m.call(sv, "heal_character", m.HERO["id"], 200)
    yield 0.5
    st = {"seen": set(), "hit": None, "miss": None, "texts": []}
    pictured = False
    heals = 0
    for _ in range(40):
        if m.ret(m.call(target, "is_dead")) is True:
            return "fell", heals, st
        if spot is not None and m.ret(m.call(sv, "is_monster_dead", spot)) is True:
            return "fell", heals, st
        h = m._hero_now() or {}
        if h.get("hp") is not None and h["hp"] < 10:
            m.call(sv, "heal_character", m.HERO["id"], 200)
            heals += 1
            yield 0.4
        if h.get("hp") is not None and h["hp"] <= 0:
            return "hero fell", heals, st
        yield from s.swing_and_watch(target, st)
        if not pictured and (st.get("hit") or st.get("miss")):
            pictured = True
            m.say("%s word picture" % label, "INFO",
                  "word seen: hit %s, miss %s" % (st.get("hit"), st.get("miss")))
            yield from m.shot(shot_label)
    return "time ran out", heals, st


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

    crawler = s.mess_crawler()
    if crawler is None:
        m.say("mess crawler", "FAIL", "no creature with spot %s" % s.MESS_CRAWLER)
        return
    outcome1, heals1, st1 = yield from _fight(crawler, "mess crawler", "sw_fv2_crawler_word")
    m.say("fight 1 cave crawler", "PASS" if outcome1 == "fell" else "FAIL",
          "%s; heals %d; hit %s; miss %s" % (outcome1, heals1, st1.get("hit"), st1.get("miss")))
    if outcome1 != "fell":
        return

    golem = _golem()
    if golem is None:
        m.say("fight 2 ore golem", "FAIL", "no living creature with monster id %s in the dungeon" % GOLEM)
        return
    outcome2, heals2, st2 = yield from _fight(golem, "ore golem", "sw_fv2_golem_word")
    m.say("fight 2 ore golem", "PASS" if outcome2 == "fell" else "FAIL",
          "%s; heals %d; hit %s; miss %s" % (outcome2, heals2, st2.get("hit"), st2.get("miss")))


def _safe(fn, label):
    """Run one step; a failure is a FAIL row, not a crash."""
    try:
        return (yield from fn())
    except Exception as e:  # noqa: BLE001
        m.say(label, "FAIL", "exception: %s" % e)
        return None


m.run(_main, results="t008_fight_view2_results.txt")
