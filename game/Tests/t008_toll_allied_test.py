"""t008_toll_allied_test.py: T008 piece the-win (sw-toll), route ALLIED.

One warrior, "Ada", starts with her bandit stage at 30 (threatening, band 1; watchers.json bandits start_score 30).
Allied (band 4, stage 4) is the only way to be let through for nothing. Each in-game day she gives the bandit
crew one gold gift through the talk rules (UDDGameStore TalkCan then TalkDo with GiveGift; the gift is at least the
stage's bar, GiftBar 5/15/30/45/60, and only one gift per group per day). Each night she rests in town (inn_rest),
which runs the daily judging. The loop stops when the stage reads allied (4) or after DAYS_MAX days.

Then she goes down. At allied the boss offers no toll (TollNow 0, so no "Pay the toll" action) and the Descent
must not read "(barred)" (BossRoute -> Free). E goes down; the win page is up and the Descent prompt goes empty
(proxy for IsDemoOver, which is C++ only). E returns her to town.

Checks: the stage reaches allied within DAYS_MAX days; the boss offers no pay action; the Descent is open; the
descent prompt goes empty after E (the win); E returns to town.

Store route, not a player-UI route: the gift is given through UDDGameStore.TalkDo from Python (dd_moves has no
gift move). The gift is shown as one row per day with the stage before and after, from TalkDo's own result.
The gift amount (50) is the test setting: the hero is topped up with TOP_UP gold first.
Walls in this test setting are 1/8 height; the rule is judged at full reference height. The win page text is
PROPOSAL (Narrative review). Walk to the boss is a placement.

Run from the crew folder:
    orchestration/unreal_test.sh t008_toll_allied_test.py
Rows go to Saved/Screenshots/T008/t008_toll_allied_test_results.txt.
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
ALLIED_BAND = 4
DAYS_MAX = 20
GIFT_GOLD = 50            # test setting: above every GiftBar up to stage 3 (45)
GIVE_GIFT_RAW = 1         # EDDTalkChoice::GiveGift as a uint8 (AskForPeace=0, GiveGift=1); used when the enum is not exposed
TOP_UP = 800              # test setting: enough gold for the gifts
MEET_D = 200.0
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


def _actions(a):
    ok, v = m.call(a, "GetActionNames")
    if not ok or v is None:
        return []
    try:
        return [str(x) for x in v]
    except TypeError:
        return [str(v)]


def _field(obj, *names):
    """Read one field of a returned struct, trying each spelling. None if none works."""
    for n in names:
        try:
            return getattr(obj, n)
        except Exception:  # noqa: BLE001 - try the next spelling
            pass
        try:
            return obj.get_editor_property(n)
        except Exception:  # noqa: BLE001
            pass
    return None


def _give_gift_choice():
    """The EDDTalkChoice value for GiveGift, found by name (Python spelling varies)."""
    # Probe run t008_enum_probe_test 20261226T121159Z: the C++ enum EDDTalkChoice is exposed to Python as
    # unreal.DDTalkChoice, and DDTalkChoice.GIVE_GIFT is accepted by TalkCan (the raw int and strings are refused).
    enum = getattr(unreal, "DDTalkChoice", None)
    if enum is not None and hasattr(enum, "GIVE_GIFT"):
        return enum.GIVE_GIFT, "unreal.DDTalkChoice.GIVE_GIFT"
    enum = getattr(unreal, "EDDTalkChoice", None)
    if enum is None:
        # Not exposed to Python (confirmed in run 1). The C++ parameter is the uint8 UENUM EDDTalkChoice
        # (DDTalk.h: AskForPeace=0, GiveGift=1), so the raw value 1 is passed and the row says so.
        return GIVE_GIFT_RAW, "raw uint8 %d (GiveGift, DDTalk.h order)" % GIVE_GIFT_RAW
    for name in dir(enum):
        if name.replace("_", "").lower() == "givegift":
            return getattr(enum, name), name
    return None, "no GiveGift entry in unreal.EDDTalkChoice: %s" % [n for n in dir(enum) if not n.startswith("_")]


def _top_up():
    ok, _ = m.call(_store(), "AddGold", m.HERO["id"], TOP_UP)
    m.say("gold top-up", "PASS" if ok else "FAIL", "AddGold %d (test setting)" % TOP_UP)
    return ok


def _gift_today(day):
    """One gold gift to the bandit crew through TalkCan then TalkDo. Returns True when the gift was given."""
    s = _store()
    choice, cname = _give_gift_choice()
    if choice is None:
        m.say("gift day %d" % day, "FAIL", cname)
        return False
    stage_before = _stage()
    gold_before = (m._hero_now() or {}).get("gold")
    ok, can = m.call(s, "TalkCan", m.HERO["id"], GROUP, choice)
    if not ok or not _field(can, "bPossible", "b_possible"):
        why = _field(can, "Why", "why") if ok else can
        m.say("gift day %d" % day, "FAIL", "TalkCan refused (%s), stage %s" % (why, stage_before))
        return False
    ok, res = m.call(s, "TalkDo", m.HERO["id"], GROUP, choice, "", GIFT_GOLD)
    if not ok:
        m.say("gift day %d" % day, "FAIL", "TalkDo failed: %s" % res)
        return False
    success = _field(res, "bSuccess", "b_success")
    after = _field(res, "ScoreAfter", "score_after")
    before = _field(res, "ScoreBefore", "score_before")
    gold_after = (m._hero_now() or {}).get("gold")
    m.say("gift day %d" % day, "PASS" if success else "FAIL",
          "%s; gift %d gold; score %s -> %s; stage %s -> %s; gold %s -> %s"
          % (cname, GIFT_GOLD, before, after, stage_before, _stage(), gold_before, gold_after))
    return bool(success)


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 1.0
    if not _top_up():
        return

    stage0 = _stage()
    m.say("setup", "PASS" if stage0 == 1 else "FAIL",
          "bandit stage %s at start (expect 1, threatening)" % stage0)
    if stage0 != 1:
        return

    for day in range(1, DAYS_MAX + 1):
        if _stage() >= ALLIED_BAND:
            break
        if not _gift_today(day):
            m.say("allied route", "FAIL", "gift on day %d not given; stage %s" % (day, _stage()))
            return
        yield 0.5
        rested = yield from m.rest_at_inn()
        if not rested:
            m.say("allied route", "FAIL", "rest_at_inn failed on day %d" % day)
            return
        m.say("night %d" % day, "PASS", "judged; bandit stage now %s" % _stage())

    stage = _stage()
    reached = stage >= ALLIED_BAND
    m.say("reach allied", "PASS" if reached else "FAIL",
          "bandit stage %s after up to %d days (wanted %d, allied)" % (stage, DAYS_MAX, ALLIED_BAND))
    if not reached:
        return

    went = yield from m.go_down()
    yield 3.0
    if not went:
        m.say("enter dungeon", "FAIL", "could not walk into the dungeon from town")
        return

    boss = _boss_creature()
    if boss is None:
        m.say("find boss creature", "FAIL", "no DDSceneCreature with monster id %s; classes: %s"
              % (BOSS_MONSTER, m.class_names()))
        return
    m.say("find boss creature", "PASS", "monster %s, spot %s"
          % (BOSS_MONSTER, m.ret(m.call(boss, "GetSpotId"))))

    boss_a = _by_id("bandit_boss")
    if boss_a is None:
        m.say("find boss", "FAIL", "no DDDemoInteractable with id bandit_boss")
        return
    acts = _actions(boss_a)
    no_toll = not any("pay the toll" in a.lower() for a in acts)
    m.say("boss offers no toll", "PASS" if no_toll else "FAIL", "boss actions: %s" % acts)

    m.stand_at(boss, MEET_D)
    yield 1.0
    yield from m.take_picture("allied_meet")

    desc = _by_id(DESCENT_ID)
    if desc is None:
        m.say("find descent", "FAIL", "no DDDemoInteractable with id %s; classes: %s" % (DESCENT_ID, m.class_names()))
        return
    desc_before = _prompt(desc)
    route_ok = "barred" not in desc_before.lower()
    m.say("descent open at allied", "PASS" if route_ok else "FAIL", "descent prompt: %s" % desc_before)
    if not (no_toll and route_ok):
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
    yield from m.take_picture("allied_win")

    m.key("E", 0.2)
    yield 6.0
    place = str((m._hero_now() or {}).get("place", ""))
    back = TOWN_WORD in place.upper()
    m.say("return to town", "PASS" if back else "FAIL", "place after E: %s" % place)

    ok = no_toll and route_ok and won and back
    m.say("summary", "PASS" if ok else "FAIL",
          "route ALLIED: stage %s, no toll offered=%s, descent open=%s, win=%s, back in town=%s; "
          "win page text PROPOSAL" % (stage, no_toll, route_ok, won, back))


m.run(main_steps, limit=1800.0, level="/Game/Maps/TownLevel", results="t008_toll_allied_test_results.txt")
