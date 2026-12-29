"""t008_sw_talk_pictures_test.py: T008 piece sw-talk-names, one short picture run by a crawler, no walking.

A warrior walks down from town into the dungeon (go_down), then is stood 150 cm from the cave crawler
(group mon_1, talker npc id mon_1) by stand_at. No walking to it. Then:
  1. Give a gift: the first gift of the in-game day (first pack item). Picture: the gift's words in the box.
  2. Swings: the hero swings (LeftMouseButton) until the log shows a hit and a miss. Each is pictured
     as soon as its DDEVENT line appears (the float text is still on screen then).
Setup, not a game check: the hero's HP is topped up before each swing (heal_character 99), so the
hero stays up while the pictures are taken. The crawler's standing is set neutral (DebugSetTalkScore,
a test-only setter; no rule changes).
Pictures: whole-window UI shots (dd.shot via dd_moves.shot_ui) into the run's shot folder.
Rows: Saved/Screenshots/T008/t008_sw_talk_pictures_test_results.txt.
Run from the crew folder: orchestration/unreal_test.sh t008_sw_talk_pictures_test.py
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

CRAWLER = "mon_1"
HERO_NAME = "Ada"
MAX_SWINGS = 12


def hero():
    return m.HERO["id"]


def _hp():
    h = m._hero_now()
    return h["hp"] if h else None


def _heal():
    """SETUP only: keep the hero up for the pictures."""
    m.call(m.store(), "heal_character", hero(), 99)


def prompt(tk):
    ok, v = m.call(tk, "get_prompt_text")
    return str(v) if ok and v is not None else ""


def cycle_to(tk, text, tries=12):
    for _ in range(tries):
        if text.lower() in prompt(tk).lower():
            return True
        m.key("R", 0.2)
        yield 0.4
    return text.lower() in prompt(tk).lower()


def open_pick(tk, subject):
    ok = yield from cycle_to(tk, subject)
    if not ok:
        m.say("open %s" % subject, "FAIL", "subject never shown (last: %s)" % prompt(tk))
        return False
    m.key("E", 0.2)
    yield 1.0
    return True


def crawler_talker():
    pick = []
    for t in m.find_all("DDTalker"):
        nid = str(m.ret(m.call(t, "get_npc_id")) or "").lower()
        if CRAWLER in nid:
            pick.append(t)
    if not pick:
        return None
    return m.nearest(pick, m.pawn().get_actor_location())


def pack_counts():
    c = m.ret(m.call(m.store(), "get_character", hero()))
    out = {}
    if c is None:
        return out
    for s in c.get_editor_property("pack"):
        out[str(s.get_editor_property("id"))] = int(s.get_editor_property("count"))
    return out


def main_steps():
    yield from m.start_hero("warrior", HERO_NAME)
    ok = yield from m.go_down()
    yield 1.0
    if not ok:
        m.say("go_down", "FAIL", "could not walk into the dungeon")
        return

    tk = crawler_talker()
    if tk is None:
        m.say("crawler", "FAIL", "no DDTalker with npc id containing %s" % CRAWLER)
        return
    m.call(m.store(), "DebugSetTalkScore", hero(), CRAWLER, 50)
    yield 0.2
    m.say("standing", "INFO", "crawler standing set to 50 (neutral) by DebugSetTalkScore (test setting)")
    m.stand_at(tk, 150.0)
    yield 0.6
    m.say("hero", "INFO", "stood 150 cm from the crawler without walking; %s" % m._hero_now())

    # 1. Gift: the first gift of the day, the first pack item.
    ok = yield from open_pick(tk, "Give a gift")
    chosen = prompt(tk)
    before = pack_counts()
    if ok and chosen and "Back" not in chosen and "Gold (" not in chosen:
        m.key("E", 0.2)
        yield 1.6
        after = pack_counts()
        dropped = [k for k in before if before.get(k, 0) - after.get(k, 0) == 1]
        m.say("gift taken", "PASS" if dropped else "FAIL",
              "row %s; items down by one: %s" % (chosen, dropped))
    else:
        m.say("gift taken", "FAIL", "no item row to give; row shown: %s" % chosen)
    yield from m.shot_ui("t008_pic_gift_words")

    # 2. Swings until a hit and a miss are both in the log. Each is pictured when it appears.
    pic_hit = pic_miss = False
    swings = 0
    for _ in range(MAX_SWINGS):
        if pic_hit and pic_miss:
            break
        if _hp() is None or _hp() <= 0:
            break
        _heal()
        off = m._log_offset()
        m.key("LeftMouseButton", 0.3)
        swings += 1
        # Wait up to about 3 s for this swing's hit or miss line; picture it as soon as it shows.
        for _ in range(20):
            yield 0.15
            lines = m._log_since(off, "DDEVENT")
            got_hit = any("DDEVENT hit %s hits" % HERO_NAME in x for x in lines)
            got_miss = any("DDEVENT miss %s swings at" % HERO_NAME in x for x in lines)
            if got_hit and not pic_hit:
                pic_hit = True
                yield from m.shot_ui("t008_pic_hit")
            if got_miss and not pic_miss:
                pic_miss = True
                yield from m.shot_ui("t008_pic_miss")
            if got_hit or got_miss:
                break
        yield 1.1

    m.say("hit and miss", "PASS" if pic_hit and pic_miss else "FAIL",
          "%d swings; hit picture %s, miss picture %s; hp %s"
          % (swings, pic_hit, pic_miss, _hp()))
    m.say("end", "INFO", "%s; pack %s" % (m._hero_now(), pack_counts()))


m.run(main_steps, limit=300.0, level="/Game/Maps/TownLevel")
