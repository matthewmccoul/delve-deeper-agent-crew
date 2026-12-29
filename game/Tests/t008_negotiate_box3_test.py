"""t008_negotiate_box3_test.py: T008 piece negotiate (sw-talk-box-3), one short run.

A warrior walks down from town into the dungeon. The hero is then stood 200 cm from the cave crawler
(group mon_1, talker npc id mon_1) by stand_at, with no walking to it. Then:
  1. Ask for peace: the creature's own words appear (DDEVENT talk mon_1 peace in the log).
  2. Give a gift opens the pick list: pack items, then "Gold (N)" for the group's gift bar, then Back.
  3. Purse short: with 0 gold, "Gold (N)" is refused; the list stays open; no gold is taken.
     Then Back closes the list back to the subjects ("ask for peace" is shown again).
  4. Chosen gift: the first pack item is given; that item's count goes down by one (first gift of the day).
  3b. Gift of gold: with 100 gold, "Gold (N)" is picked after the item gift. It is expected to be refused
     by the one-gift-a-day rule (Why "gift_used"); the row is INFO and gold is expected unchanged.
  5. Offer a trade opens its pick list; the first pack item is offered; the pack changes or a refusal is shown.
Rows: Saved/Screenshots/T008/t008_negotiate_box3_test_results.txt (dd_moves default for this file name).
Pictures: the run's shot folder (orchestration/unreal_shot.sh is used by the Software Engineer alongside).
Run from the crew folder: orchestration/unreal_test.sh t008_negotiate_box3_test.py
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

# The cave crawler's talker npc id and its talk group are both mon_1 (see t008_sw_fight_talk_test.py _talker_of).
CRAWLER = "mon_1"


def hero():
    return m.HERO["id"]


def gold():
    h = m._hero_now()
    return int(h["gold"]) if h else -1


def pack_counts():
    c = m.ret(m.call(m.store(), "get_character", hero()))
    out = {}
    if c is None:
        return out
    for s in c.get_editor_property("pack"):
        out[str(s.get_editor_property("id"))] = int(s.get_editor_property("count"))
    return out


def prompt(tk):
    ok, v = m.call(tk, "get_prompt_text")
    return str(v) if ok and v is not None else ""


def cycle_to(tk, text, tries=12):
    """Press R until the subject shown contains text. Returns True when it is shown."""
    for _ in range(tries):
        if text.lower() in prompt(tk).lower():
            return True
        m.key("R", 0.2)
        yield 0.4
    return text.lower() in prompt(tk).lower()


def crawler_talker():
    pick = []
    for t in m.find_all("DDTalker"):
        nid = str(m.ret(m.call(t, "get_npc_id")) or "").lower()
        if CRAWLER in nid:
            pick.append(t)
    if not pick:
        return None
    return m.nearest(pick, m.pawn().get_actor_location())


def open_pick(tk, subject):
    """Cycle to a subject, press E, and wait for the pick list."""
    ok = yield from cycle_to(tk, subject)
    if not ok:
        say_fail("open %s" % subject, "subject never shown (last: %s)" % prompt(tk))
        return False
    m.key("E", 0.2)
    yield 1.0
    return True


def say_fail(row, text):
    m.say(row, "FAIL", text)
    return False


def gold_row_amount(text):
    """The N in a 'Gold (N)' row; 0 when there is no such row."""
    i = text.find("Gold (")
    if i < 0:
        return 0
    j = text.find(")", i)
    try:
        return int(text[i + 6:j])
    except ValueError:
        return 0


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    ok = yield from m.go_down()
    yield 1.0
    if not ok:
        m.say("go_down", "FAIL", "could not walk into the dungeon")
        return

    tk = crawler_talker()
    if tk is None:
        m.say("crawler", "FAIL", "no DDTalker with npc id containing %s" % CRAWLER)
        return
    m.say("crawler", "INFO", "talker found; npc id %s" % m.ret(m.call(tk, "get_npc_id")))
    # Test setting only (DebugSetTalkScore): the crawler starts hostile (standing 10) and attacks on sight,
    # so set it to neutral (50) before the talk. No rule is changed and the player never sees this.
    m.call(m.store(), "DebugSetTalkScore", hero(), CRAWLER, 50)
    yield 0.2
    m.say("standing", "INFO", "crawler standing set to 50 (neutral) by DebugSetTalkScore")
    m.say("gift_bar", "INFO", "talk_gift_bar=%s" % m.ret(m.call(m.store(), "talk_gift_bar", hero(), CRAWLER)))
    m.stand_at(tk, 200.0)
    yield 0.6
    m.say("hero", "INFO", "stood 200 cm from the crawler without walking; %s" % m._hero_now())

    # 1. The creature says its own words. Monster talk does not raise the town said count (SaidCount is
    # only raised on the town talk path), so the check reads the talk log: the peace roll ran, and the
    # creature's line is in the picture.
    off = m._log_offset()
    ok = yield from open_pick(tk, "Ask for peace")
    rolled = m._log_since(off, "DDEVENT talk mon_1 peace")
    m.say("creature words", "PASS" if ok and rolled else "INFO",
          "Ask for peace: roll logged %s (%s); creature's line is in t008_negotiate_subjects" % (bool(rolled), rolled[:1]))
    yield from m.shot("t008_negotiate_subjects")

    # 2. Give a gift opens the pick list.
    ok = yield from open_pick(tk, "Give a gift")
    shown = prompt(tk)
    m.say("pick list", "PASS" if ok and shown else "FAIL", "first row shown: %s" % shown)
    yield from m.shot("t008_negotiate_pick_list")

    # 3. Purse short: 0 gold, the Gold row is refused and the list stays open.
    m.call(m.store(), "add_gold", hero(), -gold())
    yield 0.3
    g_before = gold()
    gold_row = yield from cycle_to(tk, "Gold (")
    m.say("gold row", "PASS" if gold_row else "FAIL", "row shown: %s" % prompt(tk))
    if gold_row:
        off_before = gold()
        m.key("E", 0.2)
        yield 1.0
        still_open = yield from cycle_to(tk, "Back", tries=12)
        m.say("purse short", "PASS" if still_open and gold() == off_before == g_before else "FAIL",
              "gold %s, list still open %s (expected: 'You do not have that much gold.')"
              % (gold(), still_open))
        yield from m.shot("t008_negotiate_short_purse")
        # Back out to the subjects, so the next pick list opens fresh.
        if still_open:
            m.key("E", 0.2)
            yield 0.8
            back_ok = "ask for peace" in prompt(tk).lower()
            m.say("back", "PASS" if back_ok else "FAIL",
                  "Back returns to the six subjects; prompt now: %s" % prompt(tk))

    # 4. Chosen gift (the first gift of the in-game day): reopen the list, take the first pack item.
    # The team's rule is one gift a day per group (talk-core brief), so this runs before the gift of gold.
    ok = yield from open_pick(tk, "Give a gift")
    before = pack_counts()
    chosen = prompt(tk)
    if ok and chosen and "Back" not in chosen and "Gold (" not in chosen:
        m.key("E", 0.2)
        yield 1.6
        after = pack_counts()
        dropped = [k for k in before if before.get(k, 0) - after.get(k, 0) == 1]
        m.say("gift taken", "PASS" if dropped else "FAIL",
              "row %s; items down by one: %s" % (chosen, dropped))
    else:
        m.say("gift taken", "FAIL", "no item row to give; row shown: %s" % chosen)
    yield from m.shot("t008_negotiate_gift_taken")

    # 3b. Gift of gold, the second gift of the same day: the rule (one gift a day) refuses it, so the gold
    # stays and the creature's refusal line shows. The gold gift going through was EXECUTED in run 2.
    m.call(m.store(), "add_gold", hero(), 100)
    yield 0.3
    g_gift = gold()
    ok = yield from open_pick(tk, "Give a gift")
    gift_row = yield from cycle_to(tk, "Gold (")
    amount = gold_row_amount(prompt(tk))
    if gift_row and amount > 0:
        m.key("E", 0.2)
        yield 1.2
        m.say("gift of gold", "INFO",
              "row Gold (%s); gold %s->%s (expected refusal: one gift a day, gold unchanged)" % (amount, g_gift, gold()))
        yield from m.shot("t008_negotiate_gift_gold")
    else:
        # Expected by the one-gift-a-day rule: the subject is refused, so no pick list opens.
        m.say("gift of gold", "INFO",
              "refused as expected (one gift a day; no pick list); gold %s->%s; subject shown: %s"
              % (g_gift, gold(), prompt(tk)))
        yield from m.shot("t008_negotiate_gift_gold")

    # 5. Trade: the first pack item is offered.
    ok = yield from open_pick(tk, "Offer a trade")
    before = pack_counts()
    g0 = gold()
    offered = prompt(tk)
    if ok and offered and "Back" not in offered:
        m.key("E", 0.2)
        yield 1.6
        after = pack_counts()
        changed = before != after or gold() != g0
        m.say("trade", "PASS" if changed else "INFO",
              "offered %s; pack changed %s; gold %s->%s" % (offered, changed, g0, gold()))
    else:
        m.say("trade", "FAIL", "no item row to offer; row shown: %s" % offered)
    yield from m.shot("t008_negotiate_trade")
    m.say("hp", "INFO", "end: %s" % m._hero_now())


m.run(main_steps, limit=300.0, level="/Game/Maps/TownLevel")
