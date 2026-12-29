"""t008_talk_core_test.py: the rules of talking to creatures (DDTalk.cpp, design/talk-rules.md version 4).

Store calls only, in town: no creature, no page. Gifts and their one-a-day limit, the day's cap, the five choices opening
by stage, a failure that closes a choice, the bandits sharing the crew's score, saving, and a struck kind turning hostile.
Rows: dd_moves results for this script, in Screenshots/T008.
"""
import os
import sys
import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

C = unreal.DDTalkChoice
NONE = unreal.Name("None")


def talk(fn, group, choice, item=None, gold=0):
    args = [m.HERO["id"], group, choice] + ([item or NONE, gold] if fn == "talk_do" else [])
    r = m.ret(m.call(m.store(), fn, *args))
    keys = ("possible", "why", "rolled", "roll", "chance", "success", "score_before", "score_after", "xp", "line_kind", "item_id", "gold", "hint_kind", "hint_direction")
    out = {}
    for k in keys:
        try:
            out[k] = r.get_editor_property(k)
        except Exception:
            out[k] = r.get_editor_property("b_" + k)
    return out


def check(name, ok, detail):
    m.say(name, "PASS" if ok else "FAIL", str(detail)[:300])


def new_day():
    m.call(m.store(), "advance_day", 1, "test")


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 0.5
    s, hero = m.store(), m.HERO["id"]
    m.call(s, "add_gold", hero, 500)
    m.call(s, "add_item", hero, "con_potion", 6)
    score = lambda g: m.ret(m.call(s, "talk_score", hero, g))
    check("starts", score("mon_1") == 10 and score("bandit") == 30 and score("bandit_boss") == 30, "crawler %s, bandits %s" % (score("mon_1"), score("bandit")))
    r = talk("talk_can", "mon_1", C.ASK_FOR_PEACE)
    check("hostile: no peace", not r["possible"], r["why"])
    r = talk("talk_do", "mon_2", C.GIVE_GIFT, None, 2)
    check("a trifle", str(r["line_kind"]) == "gift_trifle" and r["score_after"] == 10, r)
    r = talk("talk_do", "mon_1", C.GIVE_GIFT, "con_potion")
    check("a potion for a crawler", r["score_after"] == 25 and r["xp"] == 10, r)
    r = talk("talk_do", "mon_1", C.GIVE_GIFT, "con_potion")
    check("one gift a day", not r["possible"], r["why"])
    # Peace until it fails once: the choice closes, and a new day alone does not open it.
    for day in range(8):
        r = talk("talk_do", "bandit", C.ASK_FOR_PEACE)
        m.say("peace %d" % day, "INFO", r)
        if r["rolled"] and not r["success"]:
            r2 = talk("talk_can", "bandit", C.ASK_FOR_PEACE)
            check("a failure closes it", not r2["possible"] and str(r2["why"]) in ("closed", "not_in_stage"), r2["why"])
            break
    # Five more days of potions: the crawlers become allied, never more than one stage a day.
    last = 1
    for day in range(6):
        new_day()
        yield 0.2
        r = talk("talk_do", "mon_1", C.GIVE_GIFT, "con_potion")
        stage = m.ret(m.call(s, "talk_stage", hero, "mon_1"))
        check("day %d gift" % (day + 2), r["possible"] and stage <= last + 1, "%s, stage %s, %s" % (r["score_after"], stage, r["line_kind"]))
        last = stage
        if stage >= 3:
            break
    r = talk("talk_do", "mon_1", C.BUY)
    check("buy", r["possible"] and r["gold"] < 0, r)
    r = talk("talk_do", "mon_1", C.ASK_DUNGEON)
    check("a hint is asked", r["rolled"], r)
    for _ in range(10):
        r = talk("talk_do", "mon_1", C.ASK_FOR_LOOT)
        if r["success"] or not r["possible"]:
            break
    m.say("loot", "INFO", r)
    yield from m.save_game(1)
    a = (score("mon_1"), score("bandit"), m.ret(m.call(s, "talk_loot_taken", hero, "mon_1")))
    yield from m.load_game(1)
    yield 1.5
    b = (score("mon_1"), score("bandit"), m.ret(m.call(s, "talk_loot_taken", hero, "mon_1")))
    check("save and load", a == b, "%s | %s" % (a, b))
    m.call(s, "talk_struck", hero, "mon_1")
    check("struck: hostile again", m.ret(m.call(s, "talk_stage", hero, "mon_1")) == 0, score("mon_1"))


m.run(main_steps, limit=300.0, level="/Game/Maps/TownLevel")
