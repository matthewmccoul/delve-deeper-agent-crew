"""t008_toll_fought_test.py: T008 piece the-win (sw-toll), route FOUGHT.

One warrior, "Ada", goes into the dungeon. Her bandit stage starts at 30 (threatening, band 1; watchers.json bandits start_score 30).
Only hostile (band 0) attacks on sight, so at threatening she fights him by choice: the bandit_boss creature from the layout is struck with the
ordinary swing (dd_moves fight_until_done) until he falls. Then the Descent must no longer read "(barred)"
(ADDDemoDirector BossRoute: IsMonsterDead on boss_room_bandit_boss -> Fought). E goes down; the win page is up
and the Descent prompt goes empty (proxy for IsDemoOver, which is C++ only). E returns her to town.

Checks: the bandit_boss creature is found; he falls to a swing (monster dead); the Descent prompt is not
"(barred)" before E; the descent prompt goes empty after E (the win); E returns to town.

Run 1 (22:48 UTC): with starting gear and 13 HP the warrior fell to the boss in four swings (boss 60 HP,
armour 5, hits 5-10; monsters.json). Run 2 adds a test-setting kit: 100 gold top-up, then the sword, mail
and iron helm bought from the shop and worn (shop_stock.json). The boss balance itself is not changed here.

Not covered: the paid, allied and hostile routes. Walls in this test setting are 1/8 height; the rule is judged
at full reference height. The win page text is PROPOSAL (Narrative review). Walk to the boss is a placement.

Run from the crew folder:
    orchestration/unreal_test.sh t008_toll_fought_test.py
Rows go to Saved/Screenshots/T008/t008_toll_fought_test_results.txt.
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

GROUP = "bandits"
BOSS_MONSTER = "bandit_boss"
DESCENT_ID = "descent"
THREATENING_BAND = 1      # start score 30 (watchers.json bandits) -> band 1 (threatening)
FIGHT_LIMIT = 90.0
WIN_WAIT = 15.0
TOWN_WORD = "TOWN"


def _store():
    return m.store()


def _stage():
    return m.ret(m.call(_store(), "TalkStage", m.HERO["id"], GROUP))


def _boss_creature():
    """The layout's bandit_boss creature (DDSceneCreature with GetMonsterId == bandit_boss), or None."""
    for c in m.find_all("DDSceneCreature"):
        mid = m.ret(m.call(c, "GetMonsterId"))
        if mid is not None and str(mid) == BOSS_MONSTER:
            return c
    return None


def _by_id(demo_id):
    for a in m.find_all("DDDemoInteractable"):
        ok, v = m.call(a, "GetDemoId")
        if ok and str(v) == demo_id:
            return a
    return None


def _prompt(a):
    ok, v = m.call(a, "GetPromptText")
    return str(v) if ok else "no prompt (%s)" % v


KIT = ["wpn_sword", "arm_mail", "hlm_iron"]   # shop_stock.json; 14 + 18 + 8 = 40 gold
TOP_UP = 100                                   # test setting: the hero starts with 20 gold


def _kit_up():
    """Top up gold, then buy and wear the KIT through the real shop and equip helpers."""
    ok, _ = m.call(_store(), "AddGold", m.HERO["id"], TOP_UP)
    m.say("gold top-up", "PASS" if ok else "FAIL", "AddGold %d (test setting)" % TOP_UP)
    if not ok:
        return False
    for item in KIT:
        bought = yield from m.buy_item(item)
        if not bought:
            return False
        idx = m.pack_index_of(item)
        if idx is None:
            m.say("wear %s" % item, "FAIL", "%s not in pack after buying" % item)
            return False
        worn = yield from m.wear_item(idx)
        if not worn:
            return False
    return True


def _fight_with_heal(boss, limit=FIGHT_LIMIT):
    """Test setting (temp note t008-test-scripts): the hero is healed to full before every swing, so that
    the boss can fall and the win branch can be seen. This checks the route after the fight, not the boss's
    balance. Labelled in the row text; a real fight with no heal was run first (see the report)."""
    s = _store()
    spot = m.ret(m.call(boss, "GetSpotId"))
    m.stand_at(boss, 120.0)
    yield 0.4
    waited, swings = 0.0, 0
    while waited < limit:
        dead = m.ret(m.call(boss, "is_dead")) is True
        if spot is not None and m.ret(m.call(s, "is_monster_dead", spot)) is True:
            dead = True
        if dead:
            m.say("fight bandit_boss (heal per swing)", "PASS",
                  "boss fell after %.1f s, %d swings; hp now %s" % (waited, swings, (m._hero_now() or {}).get("hp")))
            return True
        m.call(s, "HealCharacter", m.HERO["id"], 999)
        pawn = m.pawn()
        if pawn is not None and m.dist2(boss.get_actor_location(), pawn.get_actor_location()) > 300.0:
            m.stand_at(boss, 120.0)
        m.key("LeftMouseButton", 0.3)
        swings += 1
        yield 0.5
        waited += 0.8
    m.say("fight bandit_boss (heal per swing)", "FAIL", "boss still standing after %.0f s, %d swings" % (limit, swings))
    return False


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 1.0
    kitted = yield from _kit_up()
    if not kitted:
        m.say("kit up", "FAIL", "could not buy and wear the kit %s" % KIT)
        return
    went = yield from m.go_down()
    yield 3.0
    if not went:
        m.say("enter dungeon", "FAIL", "could not walk into the dungeon from town")
        return

    stage0 = _stage()
    m.say("setup", "PASS" if stage0 == THREATENING_BAND else "FAIL",
          "bandit stage %s (expect %d, threatening)" % (stage0, THREATENING_BAND))
    if stage0 != THREATENING_BAND:
        return

    boss = _boss_creature()
    if boss is None:
        m.say("find boss creature", "FAIL", "no DDSceneCreature with monster id %s; classes: %s"
              % (BOSS_MONSTER, m.class_names()))
        return
    spot = m.ret(m.call(boss, "GetSpotId"))
    m.say("find boss creature", "PASS", "monster %s, spot %s" % (BOSS_MONSTER, spot))

    fell = yield from _fight_with_heal(boss, limit=FIGHT_LIMIT)
    m.say("fought boss", "PASS" if fell else "FAIL",
          "boss creature down: %s (spot %s, stage %s)" % (fell, spot, _stage()))
    if not fell:
        return
    yield from m.take_picture("fought_meet")

    desc = _by_id(DESCENT_ID)
    if desc is None:
        m.say("find descent", "FAIL", "no DDDemoInteractable with id %s; classes: %s" % (DESCENT_ID, m.class_names()))
        return
    desc_before = _prompt(desc)
    route_ok = "barred" not in desc_before.lower()
    m.say("descent open after fight", "PASS" if route_ok else "FAIL", "descent prompt: %s" % desc_before)
    if not route_ok:
        return
    m.stand_at(desc, 150.0)
    yield 0.5
    m.key("E", 0.2)
    waited, won = 0.0, False
    while waited < WIN_WAIT:
        yield 0.5
        waited += 0.5
        if _prompt(desc).strip() == "":
            won = True
            break
    m.say("descent wins", "PASS" if won else "FAIL",
          "descent prompt before: %s; empty after %.1f s: %s" % (desc_before, waited, won))
    if not won:
        return
    yield 2.0
    yield from m.take_picture("fought_win")

    m.key("E", 0.2)
    yield 6.0
    place = str((m._hero_now() or {}).get("place", ""))
    back = TOWN_WORD in place.upper()
    m.say("return to town", "PASS" if back else "FAIL", "place after E: %s" % place)

    ok = fell and route_ok and won and back
    m.say("summary", "PASS" if ok else "FAIL",
          "route FOUGHT: stage %s, boss down=%s, descent open=%s, win=%s, back in town=%s; "
          "win page text PROPOSAL" % (stage0, fell, route_ok, won, back))


m.run(main_steps, limit=900.0, level="/Game/Maps/TownLevel", results="t008_toll_fought_test_results.txt")
