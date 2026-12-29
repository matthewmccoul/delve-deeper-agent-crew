"""t008_toll_paid_test.py: T008 piece the-win (sw-toll), route PAID.

One warrior, "Ada", is taken from town into the dungeon. Her bandit stage starts at 30 (threatening, band 1; watchers.json bandits start_score 30),
so the boss's toll is 100 gold (faction_stages.json threatening toll_gold 100; talk_rules.json boss_toll).
The script tops up gold with the store's AddGold (test setup only), stands her 200 cm from the boss
(a test placement, not a walk), reads the boss's action list (GetActionNames), presses Q to pay the toll,
checks the gold and the action list, takes one picture, then goes to the Descent, presses E, and checks
the win. Then E returns her to town.

Checks: stage 1 before paying; gold falls by exactly 100; the boss offers "Pay the toll" before and not after;
the Descent prompt goes empty after the win (ADDDemoDirector::PromptFor, bDemoOver branch). IsDemoOver is
C++ only (not reflected to Python), so the empty descent prompt is the Python-visible proxy for the win; the
on-screen win page is checked by the picture.

Not covered: the walk to the boss (placed, not walked); the boss talk line text. Walls in this test setting
are 1/8 height; the rule is judged at full reference height. The win page text is PROPOSAL (Narrative review).

Run from the crew folder:
    orchestration/unreal_test.sh t008_toll_paid_test.py
Rows go to Saved/Screenshots/T008/t008_toll_paid_test_results.txt.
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

GROUP = "bandits"
BOSS_ID = "bandit_boss"
DESCENT_ID = "descent"
THREATENING_BAND = 1      # start score 30 (watchers.json bandits) -> band 1 (threatening); DDWatchers BandOf
TOLL = 100                # faction_stages.json threatening toll_gold
GOLD_TOP = 200            # test setup: spare gold on top of the toll
MEET_D = 200.0            # cm from the boss when she speaks and pays (test placement)
WIN_WAIT = 15.0
TOWN_WORD = "TOWN"


def _store():
    return m.store()


def _stage():
    return m.ret(m.call(_store(), "TalkStage", m.HERO["id"], GROUP))


def _gold():
    return (m._hero_now() or {}).get("gold")


def _by_id(demo_id):
    """The DDDemoInteractable whose GetDemoId() is demo_id, or None."""
    for a in m.find_all("DDDemoInteractable"):
        ok, v = m.call(a, "GetDemoId")
        if ok and str(v) == demo_id:
            return a
    return None


def _actions(a):
    """All action labels the interactable offers (GetActionNames), as one string."""
    ok, v = m.call(a, "GetActionNames")
    if not ok:
        return "no action list (%s)" % v
    try:
        return " | ".join(str(x) for x in v)
    except TypeError:
        return str(v)


def _prompt(a):
    ok, v = m.call(a, "GetPromptText")
    return str(v) if ok else "no prompt (%s)" % v


def _face(target_loc):
    """Turn the camera from the pawn toward target_loc (test setting only, so the picture shows the target)."""
    p = m.pawn()
    c = m.controller()
    if p is None or c is None:
        return False
    pl = p.get_actor_location()
    yaw = math.degrees(math.atan2(target_loc.y - pl.y, target_loc.x - pl.x))
    c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    return True


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 1.0
    went = yield from m.go_down()
    yield 3.0
    if not went:
        m.say("enter dungeon", "FAIL", "could not walk into the dungeon from town")
        return

    # Setup: top up gold (AddGold is the existing store call; test setup only).
    m.call(_store(), "AddGold", m.HERO["id"], GOLD_TOP)
    yield 0.6
    gold0 = _gold()
    stage0 = _stage()
    setup_ok = stage0 == THREATENING_BAND and gold0 is not None and gold0 >= TOLL
    m.say("setup", "PASS" if setup_ok else "FAIL",
          "bandit stage %s (expect %d, threatening); gold %s (toll %d)" % (stage0, THREATENING_BAND, gold0, TOLL))
    if not setup_ok:
        return

    boss = _by_id(BOSS_ID)
    if boss is None:
        m.say("find boss", "FAIL", "no DDDemoInteractable with id %s; classes: %s" % (BOSS_ID, m.class_names()))
        return
    actions0 = _actions(boss)
    offers_pay = "pay the toll" in actions0.lower()
    m.say("boss actions before paying", "PASS" if offers_pay else "FAIL",
          "actions: %s (stage %s)" % (actions0, stage0))

    # Stand 200 cm from the boss, facing him (placement, not a walk).
    m.stand_at(boss, MEET_D)
    yield 0.5
    _face(boss.get_actor_location())
    yield 0.8

    # Q is the boss's alt action (DDDemoCharacter maps AltAction to Q; HandleInteract Boss bAlt pays the toll).
    m.key("Q", 0.2)
    yield 1.5
    gold1 = _gold()
    paid_ok = gold1 is not None and gold0 is not None and gold1 == gold0 - TOLL
    m.say("toll paid", "PASS" if paid_ok else "FAIL", "gold %s -> %s (toll %d)" % (gold0, gold1, TOLL))

    actions1 = _actions(boss)
    after_ok = "pay the toll" not in actions1.lower()
    m.say("boss actions after paying", "PASS" if after_ok else "FAIL", "actions: %s" % actions1)
    yield from m.take_picture("paid_meet")

    # Go to the Descent and press E; the descent prompt goes empty once the win is set (proxy for IsDemoOver).
    desc = _by_id(DESCENT_ID)
    if desc is None:
        m.say("find descent", "FAIL", "no DDDemoInteractable with id %s; classes: %s" % (DESCENT_ID, m.class_names()))
        return
    desc_before = _prompt(desc)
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
    yield from m.take_picture("paid_win")

    # Return to town: E, after the win page's 1.5 s delay.
    m.key("E", 0.2)
    yield 6.0
    place = str((m._hero_now() or {}).get("place", ""))
    back = TOWN_WORD in place.upper()
    m.say("return to town", "PASS" if back else "FAIL", "place after E: %s" % place)

    ok = paid_ok and offers_pay and after_ok and won and back
    m.say("summary", "PASS" if ok else "FAIL",
          "route PAID: stage %s, toll %d paid=%s, boss pay offer gone=%s, win=%s, back in town=%s; "
          "walk to boss NOT RUN (placed); win page text PROPOSAL"
          % (stage0, TOLL, paid_ok, after_ok, won, back))


m.run(main_steps, limit=900.0, level="/Game/Maps/TownLevel", results="t008_toll_paid_test_results.txt")
