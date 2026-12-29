"""t008_qa_spell_talk_test (QA Tester, T008 qa-spell-talk): one run, report only, mends nothing.

Rows (brief work/T008/briefs/T008-qa-spell-talk.md):
  A  Human Warrior, STR 12, other stats 6 (WIS 6): mana 4 at start; hurt by 3, key One (Mend): HP up, mana -4.
  C  Same Warrior: gift a healing potion (liked) to the cave crawlers (group mon_1), hostile -> threatening: XP +120.
     Standing set back to 10 (DebugSetTalkScore), rest at the inn (new day), same gift again: XP +0.
  B  Elf Thief, DEX 12, other stats 5 (WIS 5): mana 3 at start; in the dungeon at locked door e45, key One (Unlock):
     mana -3, opened or not.
Each row prints its numbers before and after. Rows: t008_qa_spell_talk_test_results.txt in the run's shot folder.
"""
import os
import sys

import unreal
try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

CRAWLERS = "mon_1"
POTION = "con_potion"
DOOR_ID = "e45"


def _field(obj, *names):
    for n in names:
        try:
            return getattr(obj, n)
        except Exception:  # noqa: BLE001
            pass
        try:
            return obj.get_editor_property(n)
        except Exception:  # noqa: BLE001
            pass
    return None


def hero():
    return m.ret(m.call(m.store(), "get_character", m.HERO["id"]))


def nums():
    """(hp, mana, xp of the selected class, spells) of the active hero."""
    c = hero()
    if c is None:
        return None, None, None, []
    hp = _field(c, "hit_points")
    mp = _field(c, "mana")
    sel = str(_field(c, "selected_class"))
    xp = None
    for k in (_field(c, "classes") or []):
        if str(_field(k, "class_id")) == sel or xp is None:
            xp = _field(k, "xp")
    spells = [str(s) for s in (_field(c, "spells") or [])]
    return hp, mp, xp, spells


def make_hero(name, cls, race, main_stat, low):
    s = None
    waited = 0.0
    while waited < 20.0:
        s = m.store()
        if s is not None:
            break
        yield 0.2
        waited += 0.2
    if s is None:
        m.say("make " + name, "FAIL", "no DDGameStore")
        return False
    stats = unreal.DDStats()
    for k in ("str", "dex", "con", "int", "wis", "cha"):
        stats.set_editor_property(k, low)
    stats.set_editor_property(main_stat, 12)
    ok_c, raw_c = m.call(s, "new_character", name, "f", m._look(), unreal.DDAlign.NEUTRAL, cls, stats, race)
    yield 0.6
    ok_a, act = m.call(s, "get_active_character_id")
    cid = str(m._unpack(act)) if ok_a else ""
    if not cid or cid == "None" or cid == m.HERO.get("id"):
        m.say("make " + name, "FAIL", "new_character %r; active id %r" % (raw_c, act))
        return False
    m.HERO["id"], m.HERO["name"] = cid, name
    yield 0.4
    placed, pmsg = m.apply_active()
    yield 0.8
    hp, mp, xp, spells = nums()
    m.say("make " + name, "PASS" if placed else "FAIL",
          "%s %s %s=12 others %d id=%s; hp=%s mana=%s xp=%s spells=%s; placed=%s" %
          (race, cls, main_stat, low, cid, hp, mp, xp, spells, pmsg))
    return bool(placed)


def gift(label):
    s = m.store()
    choice = unreal.DDTalkChoice.GIVE_GIFT
    m.call(s, "AddItem", m.HERO["id"], POTION, 1)
    sc0 = m.ret(m.call(s, "TalkScore", m.HERO["id"], CRAWLERS))
    st0 = m.ret(m.call(s, "TalkStage", m.HERO["id"], CRAWLERS))
    _, _, xp0, _ = nums()
    off = m._log_offset()
    ok, res = m.call(s, "TalkDo", m.HERO["id"], CRAWLERS, choice, POTION, 0)
    yield 0.5
    _, _, xp1, _ = nums()
    st1 = m.ret(m.call(s, "TalkStage", m.HERO["id"], CRAWLERS))
    logl = m._log_since(off, "DDEVENT talk")
    txt = ("possible=%s why=%s success=%s score %s->%s stage %s->%s; result Xp=%s; class xp %s->%s; log=%s" %
           (_field(res, "b_possible", "bPossible"), _field(res, "why", "Why"), _field(res, "b_success", "bSuccess"),
            _field(res, "score_before", "ScoreBefore") if ok else sc0, _field(res, "score_after", "ScoreAfter"),
            st0, st1, _field(res, "xp", "Xp"), xp0, xp1, logl[:1]))
    return xp0, xp1, txt


def main_steps():
    s = None
    while s is None:
        s = m.store()
        yield 0.2
    m.call(s, "new_game", "T008 qa spell talk")
    m.call(s, "set_seed", 7004)

    # Row A: the Warrior's Mend.
    ok = yield from make_hero("Brann", "warrior", "human", "str", 6)
    if ok:
        hp0, mp0, _, _ = nums()
        m.say("A mana at start", "PASS" if mp0 == 4 else "FAIL", "mana %s (expect 4)" % mp0)
        m.call(s, "damage_character", m.HERO["id"], 3)
        yield 0.5
        hp1, mp1, _, _ = nums()
        m.key("One", 0.1)
        yield 0.3
        yield from m.shot_ui("A_mend_cast")
        yield 2.0
        hp2, mp2, _, _ = nums()
        good = hp2 is not None and hp1 is not None and hp2 > hp1 and mp1 is not None and mp2 == mp1 - 4
        m.say("A Mend by key One", "PASS" if good else "FAIL",
              "hp full %s, hurt %s, after cast %s; mana %s -> %s (expect -4)" % (hp0, hp1, hp2, mp1, mp2))

        # Row C: talk XP, the same Warrior.
        x0, x1, txt = yield from gift("C1")
        good1 = x0 is not None and x1 is not None and x1 - x0 == 120
        m.say("C1 gift hostile->threatening", "PASS" if good1 else "FAIL", "%s (expect xp +120)" % txt)
        m.call(s, "DebugSetTalkScore", m.HERO["id"], CRAWLERS, 10)
        yield 0.3
        sc = m.ret(m.call(s, "TalkScore", m.HERO["id"], CRAWLERS))
        m.say("C reset", "INFO", "DebugSetTalkScore 10 -> score now %s" % sc)
        yield from m.rest_at_inn()
        x2, x3, txt2 = yield from gift("C2")
        good2 = x2 is not None and x3 is not None and x3 == x2
        m.say("C2 same stage again", "PASS" if good2 else "FAIL", "%s (expect xp +0)" % txt2)
    else:
        m.say("A/C", "NOT RUN", "warrior not made")

    # Row B: the Thief's Unlock, same game, made in town.
    ok = yield from make_hero("Wren", "thief", "elf", "dex", 5)
    if not ok:
        m.say("B", "NOT RUN", "thief not made")
        return
    _, mpa, _, _ = nums()
    m.say("B mana at start", "PASS" if mpa == 3 else "FAIL", "mana %s (expect 3)" % mpa)
    down = yield from m.go_down()
    door = None
    waited = 0.0
    while door is None and waited < 30.0:
        for d in m.find_all("DDFloorDoor"):
            try:
                if any(str(t) == "DDId:" + DOOR_ID for t in d.tags):
                    door = d
            except Exception:  # noqa: BLE001
                pass
        if door is None:
            yield 0.5
            waited += 0.5
    if door is None:
        m.say("B Unlock", "NOT RUN", "go_down=%s; door %s not found" % (down, DOOR_ID))
        return
    yield from m.stand_in_front(door, 130.0)
    m.call(s, "heal_character", m.HERO["id"], 99)
    yield 0.5
    _, mp1, _, _ = nums()
    unl0 = m.ret(m.call(door, "is_unlocked"))
    off = m._log_offset()
    m.key("One", 0.1)
    yield 0.3
    yield from m.shot_ui("B_unlock_cast")
    yield 2.0
    _, mp2, _, _ = nums()
    unl1 = m.ret(m.call(door, "is_unlocked"))
    ev = m._log_since(off, "DDEVENT door")
    good = mp1 is not None and mp2 == mp1 - 3
    m.say("B Unlock by key One", "PASS" if good else "FAIL",
          "mana %s -> %s (expect -3); unlocked %s -> %s; log=%s" % (mp1, mp2, unl0, unl1, ev[:1]))
    yield 0.5


m.run(main_steps, hold=240, limit=900.0, level="/Game/Maps/TownLevel", results="t008_qa_spell_talk_test_results.txt")
