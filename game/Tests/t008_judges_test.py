"""t008_judges_test.py: the seven watchers judge each night (DDWatchers.cpp JudgeOne, DDWatchersAll.cpp).

Talks to the store only, in town. First night: a coin and a purchase, and all seven have a score for the hero.
Bandits start at 30 (threatening) and drop when one of theirs is attacked. Then ten nights with a coin each:
Brannoc, the Good god, follows Hobb up until he does the hero a favour. Save and load keep every score.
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

IDS = ["hobb", "shopkeeper", "mysterious_figure", "god_good", "god_neutral", "god_evil", "bandits"]


def scores():
    c = m.ret(m.call(m.store(), "get_character", m.HERO["id"]))
    out = {}
    for w in c.get_editor_property("watchers"):
        out[str(w.get_editor_property("watcher_id"))] = (
            int(w.get_editor_property("score")), str(w.get_editor_property("action_id")),
            str(w.get_editor_property("check_name")), int(w.get_editor_property("check_bonus")),
            str(w.get_editor_property("last_reason")))
    return out


def show(when, s):
    for k in IDS:
        m.say(when + " " + k, "INFO", s.get(k, "no record"))


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 0.5
    yield from m.talk("hobb", "Talk to Hobb")
    yield from m.talk("hobb", "Give him a coin")
    m.call(m.store(), "shop_buy", m.HERO["id"], "torch")
    yield 0.3
    yield from m.rest_at_inn()
    yield 1.0
    a = scores()
    show("night 1", a)
    m.say("all seven judge", "PASS" if all(k in a for k in IDS) else "FAIL", sorted(a))
    m.say("hobb heard", "PASS" if a.get("hobb", (0,))[0] == 49 else "FAIL", "45 -> %s, expected 49" % (a.get("hobb"),))
    m.say("bandits start threatening", "PASS" if a.get("bandits", (0,))[0] in (29, 30) else "FAIL", a.get("bandits"))
    m.say("good god heard of the coin", "PASS" if a.get("god_good", (0,))[0] > 45 else "FAIL", a.get("god_good"))
    for d in range(10):
        yield from m.talk("hobb", "Talk to Hobb")
        yield from m.talk("hobb", "Give him a coin")
        yield from m.rest_at_inn()
        yield 0.8
        s = scores()
        m.say("night %d" % (d + 2), "INFO", "hobb %s, god_good %s" % (s["hobb"][0], s["god_good"][:4]))
    b = scores()
    show("night 11", b)
    m.say("a friendly god acts", "PASS" if b["god_good"][0] >= 60 and b["god_good"][1] else "FAIL", b["god_good"])
    yield from m.save_game(1)
    yield from m.load_game(1)
    yield 1.5
    c = scores()
    m.say("save and load", "PASS" if c == b else "FAIL", "same" if c == b else "%s | %s" % (b, c))


m.run(main_steps, limit=900.0, level="/Game/Maps/TownLevel")
