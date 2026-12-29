# T008 sw-purse-taken: focused check that a taken gold purse stays taken after the dungeon reloads.
# Steps: new warrior (Ada) -> go_down -> take the gold purse -> go_up -> go_down -> purse must be absent, gold kept.
# Script moves (stand_at teleports the pawn beside the purse) are labelled SCRIPT MOVE in the results.
import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

RESULTS = "t008_purse_save_test_results.txt"
STATE = {}


def _std_stats():
    s = unreal.DDStats()
    for k, v in (("str", 13), ("dex", 9), ("con", 14), ("int", 9), ("wis", 9), ("cha", 9)):
        s.set_editor_property(k, v)
    return s


def _purse():
    for a in m.find_all("DDDemoInteractable"):
        ok, v = m.call(a, "get_demo_id")
        if ok and str(v) == "gold_purse":
            return a
    return None


def _gold():
    return (m._hero_now() or {}).get("gold")


def _new_hero():
    s = None
    w = 0.0
    while w < 20.0 and s is None:
        s = m.store()
        if s is None:
            yield 0.2
            w += 0.2
    if s is None:
        m.say("new hero", "FAIL", "no DDGameStore after 20 s")
        return False
    m.call(s, "new_game", "T008 purse save")
    m.call(s, "set_seed", 7004)
    ok, raw = m.call(s, "new_character", "Ada", "f", m._look(), unreal.DDAlign.NEUTRAL, "warrior",
                     _std_stats(), "human")
    ada = m._unpack(raw) if ok else None
    if not m._valid_id(ada):
        m.say("new hero Ada", "FAIL", "new_character Ada: %r" % (ada,))
        return False
    m.call(s, "switch_character", ada)
    m.HERO["id"], m.HERO["name"] = ada, "Ada"
    m.apply_active()
    m.say("SETUP hero Ada", "NOT RUN", "human warrior made through the store; id %s" % ada)
    yield 1.0
    return True


def main_steps():
    ok = yield from _new_hero()
    if not ok:
        return
    yield from m.go_down()
    yield 2.0
    purse = _purse()
    if purse is None:
        m.say("gold purse present on first dungeon load", "FAIL", "no gold_purse interactable found")
        return
    m.say("gold purse present on first dungeon load", "PASS", "gold_purse interactable found")
    before = _gold()
    m.stand_at(purse, 140.0)  # SCRIPT MOVE: teleport beside the purse
    yield 0.5
    m.key("E", 0.5)
    yield 1.0
    after = _gold()
    took = before is not None and after is not None and after - before == 100
    m.say("take purse adds 100 gold", "PASS" if took else "FAIL",
          "gold before %s, after %s (SCRIPT MOVE stand_at, E key)" % (before, after))
    yield from m.go_up()
    yield 1.0
    yield from m.go_down()
    yield 2.0
    again = _purse()
    m.say("taken purse stays gone after dungeon reload", "PASS" if again is None else "FAIL",
          "gold_purse present after reload: %s; gold now %s" % (again is not None, _gold()))
    kept = _gold() == after
    m.say("gold kept after reload", "PASS" if kept else "FAIL", "gold %s (expected %s)" % (_gold(), after))


m.run(main_steps, hold=240, limit=900.0, level="/Game/Maps/TownLevel", results=RESULTS)
