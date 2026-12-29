"""t008_toll_hostile_test.py: T008 piece the-win (sw-toll), route HOSTILE.

One warrior, "Ada", starts with her bandit stage at 30 (threatening, band 1; watchers.json bandits start_score 30).
Hostile (band 0, stage 0) is reached by the crew's deeds: each night she goes down, attacks up to two living
bandit crew (not the boss; each attack writes "attacked:bandit", which the nightly judge hears), comes back up,
and rests in town (inn_rest), which runs the daily judging. The loop stops when the stage reads hostile (0) or
after NIGHTS_MAX nights.

Then at hostile the boss offers no toll (TollNow -1, so no "Pay the toll" action), the Descent reads "(barred)"
(BossRoute -> Barred), and the boss attacks on sight: he strikes a hero who stands inside his reach (about 170 cm).
The script stands her at 150 cm, waits for her HP to drop (the hit), takes the "hostile_meet" picture on that
hit, then steps her out of his reach (900 cm) so the death and Wait/Switch flow is not started by this test.

Store route for the stage: the deeds come from real combat (fight_until_done with real swings). The nightly
judge is the stand-in mind (rule-based, no API key), so the stage is read from the store, not assumed.
Walls in this test setting are 1/8 height; the rule is judged at full reference height.
The hostile boss attack is judged from the hero's HP trend and the editor log "T007 sight" lines.

Run from the crew folder:
    orchestration/unreal_test.sh t008_toll_hostile_test.py
Rows go to Saved/Screenshots/T008/t008_toll_hostile_test_results.txt.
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
BANDIT_MONSTER = "bandit"
DESCENT_ID = "descent"
HOSTILE_BAND = 0
NIGHTS_MAX = 5
ATTACKS_PER_NIGHT = 2     # the deed is counted up to 2 a night in watchers.json
TOP_UP = 100              # test setting: the kit (wpn_sword, arm_mail, hlm_iron) from the fought test
KIT = ["wpn_sword", "arm_mail", "hlm_iron"]
REACH_D = 150.0           # inside the boss's ~170 cm reach
OUT_OF_REACH_D = 900.0
SEE_WAIT = 15.0
TOWN_WORD = "TOWN"


def _store():
    return m.store()


def _stage():
    return m.ret(m.call(_store(), "TalkStage", m.HERO["id"], GROUP))


def _hp():
    return (m._hero_now() or {}).get("hp")


def _creatures(monster_id):
    """Live DDSceneCreature actors with this monster id (is_dead False), nearest first."""
    out = []
    for c in m.find_all("DDSceneCreature"):
        mid = m.ret(m.call(c, "GetMonsterId"))
        if mid is None or str(mid) != monster_id:
            continue
        if m.ret(m.call(c, "is_dead")) is True:
            continue
        out.append(c)
    return out


def _boss_creature():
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


def _actions(a):
    ok, v = m.call(a, "GetActionNames")
    if not ok or v is None:
        return []
    try:
        return [str(x) for x in v]
    except TypeError:
        return [str(v)]


def _kit_up():
    """Top up gold, then buy and wear the KIT through the real shop and equip helpers (as the fought test)."""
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


def _heal_up(label):
    """Test setting (temp note t008-test-scripts: heal before each step): HealCharacter to full, store HP."""
    ok, healed = m.call(_store(), "HealCharacter", m.HERO["id"], 999)
    m.say("heal %s" % label, "PASS" if ok else "FAIL", "HealCharacter 999 (test setting); restored %s; hp now %s"
          % (healed, _hp()))


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 1.0
    kit_ok = yield from _kit_up()
    if not kit_ok:
        m.say("kit up", "FAIL", "gold top-up, buy or wear of the kit failed")
        return

    stage0 = _stage()
    m.say("setup", "PASS" if stage0 == 1 else "FAIL",
          "bandit stage %s at start (expect 1, threatening)" % stage0)
    if stage0 != 1:
        return

    for night in range(1, NIGHTS_MAX + 1):
        if _stage() <= HOSTILE_BAND:
            break
        _heal_up("night %d before the walk down" % night)
        went = yield from m.go_down()
        yield 3.0
        if not went:
            m.say("night %d" % night, "FAIL", "could not walk into the dungeon")
            return
        targets = _creatures(BANDIT_MONSTER)[:ATTACKS_PER_NIGHT]
        if not targets:
            m.say("night %d" % night, "FAIL", "no living bandit crew to attack in the dungeon")
            return
        for c in targets:
            _heal_up("night %d before a bandit fight" % night)
            fell = yield from m.fight_until_done(c, limit=60.0)
            if not fell:
                m.say("night %d" % night, "FAIL", "fight with a bandit did not end in its death; hero hp %s" % _hp())
                return
        m.say("attacks night %d" % night, "PASS", "%d bandit(s) attacked and killed; hero hp %s; stage %s"
              % (len(targets), _hp(), _stage()))
        went_up = yield from m.go_up()
        yield 2.0
        if not went_up:
            m.say("night %d" % night, "FAIL", "could not walk back to town")
            return
        rested = yield from m.rest_at_inn()
        if not rested:
            m.say("night %d" % night, "FAIL", "rest_at_inn failed")
            return
        m.say("night %d judged" % night, "PASS", "bandit stage now %s" % _stage())

    stage = _stage()
    reached = stage <= HOSTILE_BAND
    m.say("reach hostile", "PASS" if reached else "FAIL",
          "bandit stage %s after up to %d nights (wanted %d, hostile)" % (stage, NIGHTS_MAX, HOSTILE_BAND))
    if not reached:
        return

    went = yield from m.go_down()
    yield 3.0
    if not went:
        m.say("enter dungeon", "FAIL", "could not walk into the dungeon from town")
        return

    boss = _boss_creature()
    boss_a = _by_id("bandit_boss")
    if boss is None or boss_a is None:
        m.say("find boss", "FAIL", "boss creature %s or interactable missing; classes: %s"
              % (boss, m.class_names()))
        return

    acts = _actions(boss_a)
    no_toll = not any("pay the toll" in a.lower() for a in acts)
    m.say("boss offers no toll", "PASS" if no_toll else "FAIL", "boss actions: %s" % acts)

    desc = _by_id(DESCENT_ID)
    desc_text = _prompt(desc) if desc is not None else "no descent actor"
    barred = "barred" in desc_text.lower()
    m.say("descent barred at hostile", "PASS" if barred else "FAIL", "descent prompt: %s" % desc_text)

    # The boss attacks on sight: stand inside his reach and wait for the first hit.
    _heal_up("before the boss meeting")
    m.stand_at(boss, REACH_D)
    hp_before = _hp()
    waited, hit = 0.0, False
    while waited < SEE_WAIT:
        yield 0.5
        waited += 0.5
        h = _hp()
        if hp_before is not None and h is not None and h < hp_before:
            hit = True
            break
    m.say("boss attacks on sight", "PASS" if hit else "FAIL",
          "hero hp %s -> %s within %.1f s at %d cm" % (hp_before, _hp(), waited, REACH_D))
    if hit:
        yield from m.take_picture("hostile_meet")
    m.stand_at(boss, OUT_OF_REACH_D)
    yield 1.0

    ok = no_toll and barred and hit
    m.say("summary", "PASS" if ok else "FAIL",
          "route HOSTILE: stage %s, no toll offered=%s, descent barred=%s, boss attacked on sight=%s; "
          "hero hp at end %s" % (stage, no_toll, barred, hit, _hp()))


m.run(main_steps, limit=2400.0, level="/Game/Maps/TownLevel", results="t008_toll_hostile_test_results.txt")
