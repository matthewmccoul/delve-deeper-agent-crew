"""t008_qa_town_test.py: T008-qa-town (QA, piece watchers). One short run in town, no walking.

(1) The hero stands in front of the shopkeeper and sells one ordinary thing, no haggle.
    The deed list must hold sold:low = 1; at the next rest the shopkeeper's score must move.
(2) The hero stands in front of Hobb and asks for a rumor twice on one day (same line expected),
    then rests and asks once on each of three more days (another line expected on some day).
Uses dd_moves.py. Rows go to Saved/Screenshots/T008/t008_qa_town_test_results.txt.
Run from the crew folder:  orchestration/unreal_test.sh t008_qa_town_test.py
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

MORE_DAYS = 3


def char():
    return m.ret(m.call(m.store(), "get_character", m.HERO["id"]))


def deeds():
    c = char()
    if c is None:
        return {}
    return {str(d.get_editor_property("id")): int(d.get_editor_property("count"))
            for d in c.get_editor_property("deeds")}


def watcher(wid):
    c = char()
    if c is None:
        return None
    for w in c.get_editor_property("watchers"):
        if str(w.get_editor_property("watcher_id")) == wid:
            return {"score": int(w.get_editor_property("score")),
                    "last_day": int(w.get_editor_property("last_day")),
                    "reason": str(w.get_editor_property("last_reason")),
                    "choice": str(w.get_editor_property("last_choice"))}
    return {"score": 45, "last_day": -1, "reason": "(no record yet)", "choice": ""}


def pack_text():
    c = char()
    if c is None:
        return []
    return [(str(s.get_editor_property("id")), int(s.get_editor_property("count")))
            for s in c.get_editor_property("pack")]


def talker(part):
    cands = m.find_all("DDTalker") + m.find_all("DDTownFigure")
    pick = [t for t in cands if part in str(m.ret(m.call(t, "get_npc_id")) or "").lower()]
    if not pick or m.pawn() is None:
        return None
    return m.nearest(pick, m.pawn().get_actor_location())


def hobb_said():
    tk = talker("hobb")
    return str(m.ret(m.call(tk, "get_last_said")) or "") if tk is not None else ""


def day_now():
    return (m._hero_now() or {}).get("day")


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield from m.read_hero()
    yield 0.5

    # ---- (1) shopkeeper: sell one ordinary thing, no haggle
    sk = talker("shopkeeper")
    if sk is None:
        m.say("stand at shopkeeper", "FAIL", "no shopkeeper talker in TownLevel")
    else:
        m.stand_at(sk, 200.0)
        yield 0.8
        m.say("stand at shopkeeper", "PASS", "at %s" % sk.get_actor_location())
        yield from m.take_picture("qa_town_shopkeeper")
    pack = pack_text()
    m.say("pack before sale", "INFO", str(pack))
    d0 = deeds()
    w0 = watcher("shopkeeper")
    m.say("shopkeeper before", "INFO", "day %s %s; deeds %s" % (day_now(), w0, d0))
    if not pack:
        m.say("sold:low recorded", "FAIL", "nothing in the pack to sell")
    else:
        item = pack[0][0]
        yield from m.sell_item(0)
        d1 = deeds()
        low = d1.get("sold:low", 0) - d0.get("sold:low", 0)
        rare = d1.get("sold:rare", 0) - d0.get("sold:rare", 0)
        m.say("sold:low recorded", "PASS" if low == 1 else "FAIL",
              "sold %s; sold:low %s->%s; sold:rare change %s; deeds now %s"
              % (item, d0.get("sold:low", 0), d1.get("sold:low", 0), rare, d1))
        yield from m.rest_at_inn()
        yield 1.0
        w1 = watcher("shopkeeper")
        moved = w1 is not None and w0 is not None and w1["score"] != w0["score"]
        m.say("shopkeeper score moved at rest", "PASS" if moved else "FAIL",
              "score %s->%s; last_day %s; reason '%s'; choice '%s'"
              % (w0["score"], w1["score"], w1["last_day"], w1["reason"], w1["choice"]))
        m.say("shopkeeper score went up", "PASS" if moved and w1["score"] > w0["score"] else "INFO",
              "score %s->%s" % (w0["score"], w1["score"]))

    # ---- (2) Hobb: two asks on one day, then one ask on each of more days
    hb = talker("hobb")
    m.say("stand at hobb", "PASS" if hb is not None else "FAIL",
          "at %s" % (hb.get_actor_location() if hb is not None else None))
    dA = day_now()
    yield from m.talk("hobb", "Ask for a rumor")
    first = hobb_said()
    yield from m.take_picture("qa_town_hobb_rumor_1")
    yield from m.talk("hobb", "Ask for a rumor")
    second = hobb_said()
    yield from m.take_picture("qa_town_hobb_rumor_2")
    m.say("hobb same day repeats", "PASS" if first and first == second else "FAIL",
          "day %s; hobb %s; ask 1 '%s'; ask 2 '%s'" % (dA, watcher("hobb"), first, second))
    lines = {dA: first}
    for k in range(MORE_DAYS):
        yield from m.rest_at_inn()
        yield 1.0
        yield from m.talk("hobb", "Ask for a rumor")
        lines[day_now()] = hobb_said()
        m.say("hobb day %s" % day_now(), "INFO", "hobb %s; said '%s'" % (watcher("hobb"), lines[day_now()]))
    other = [d for d, t in lines.items() if t and t != first]
    m.say("hobb another day another rumor", "PASS" if other else "FAIL",
          "days with a line other than day %s's: %s; all: %s" % (dA, other, lines))
    yield from m.take_picture("qa_town_hobb_last_day")


m.run(main_steps, limit=900.0, level="/Game/Maps/TownLevel")
