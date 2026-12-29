"""t008_gods_act_2_test.py: T008 piece sw-gods-act-2 (the gods' nightly act, no walking to the god).

A warrior is started in town. Quill (god_neutral, the Tally-Keeper) is set to a favour score of 10 (band 0, hostile)
with the test-only hook DebugSetWatcherScore, then the hero rests at the inn (one day). The nightly act is read from
the log (god_act lines). If Quill's act is place_enemy, the hero goes down and the test finds the placed creature by
its spot id (placed_god_neutral_<node>): exactly one, of kind mon_1, at one of the six nodes. The game is saved and
loaded, and the placed creature must still be exactly one.

NOT RUN in this test (needs a fight or walking): a kill of the placed creature (XP, deed, removal), drops from a kill
(the loot line shows the bias that is applied; the drop counts are not measured), the removal at the next rest, and
the hostile hunt on sight.

Rows: Saved/Screenshots/T008/t008_gods_act_2_test_results.txt
Run from the crew folder: orchestration/unreal_test.sh t008_gods_act_2_test.py
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

GOD = "god_neutral"
KIND = "mon_1"
SCORE = 10
TRIES = 4
NODES = ("mess_hall", "collapsed_gallery", "slag_passage", "ore_lift", "smelter_hall", "storeroom")


def _placed():
    """DDSceneCreature actors whose spot id says Quill placed them: (actor, spot id) pairs."""
    out = []
    for c in m.find_all("DDSceneCreature"):
        spot = str(m.ret(m.call(c, "get_spot_id")) or "")
        if spot.startswith("placed_" + GOD + "_"):
            out.append((c, spot))
    return out


def main_steps():
    yield from m.start_hero("warrior", "Brann")
    s = m.store()
    hid = m.HERO["id"]
    if hid is None:
        m.say("gods2_setup", "FAIL", "no hero after start_hero")
        return
    m.say("gods2_setup", "PASS", "hero %s, place %s" % (m.HERO["name"], (m._hero_now() or {}).get("place")))

    off_all = m._log_offset()
    placed_line = None
    for n in range(TRIES):
        ok, msg = m.call(s, "debug_set_watcher_score", hid, GOD, SCORE)
        m.say("gods2_set_%d" % (n + 1), "PASS" if ok else "FAIL",
              "debug_set_watcher_score %s = %d: %s" % (GOD, SCORE, msg))
        yield from m.rest_at_inn()
        yield 0.5
        acts = [ln for ln in m._log_since(off_all, "god_act") if GOD in ln]
        placed_line = next((ln for ln in acts if "place_enemy" in ln), None)
        if placed_line:
            break

    acts = [ln for ln in m._log_since(off_all, "god_act") if GOD in ln]
    m.say("gods2_act", "PASS" if acts else "FAIL",
          "god_act lines for %s over %d rest(s): %s" % (GOD, n + 1, acts[-4:]))
    loot = [ln for ln in acts if "loot" in ln and "stat" in ln]
    m.say("gods2_loot_stat", "PASS" if loot else "FAIL",
          "loot bias / check / stat line (values shown in the line): %s" % (loot[-1:] or "none"))

    if not placed_line:
        m.say("gods2_place", "FAIL",
              "Quill's act was not place_enemy in %d rests (band 0); see god_act lines above" % (n + 1))
        return
    m.say("gods2_place_log", "PASS", placed_line)

    # Walk down (the dungeon doorway from town, not a walk to the god) and look for the placed creature.
    yield from m.go_down()
    yield 1.5
    ph = _placed()
    one = len(ph) == 1
    kind_ok = one and str(m._monster_id(ph[0][0])) == KIND
    node_ok = one and ph[0][1][len("placed_" + GOD + "_"):] in NODES
    m.say("gods2_placed_one", "PASS" if one else "FAIL",
          "placed creatures for Quill in the dungeon: %d %s" % (len(ph), [p[1] for p in ph]))
    m.say("gods2_placed_kind", "PASS" if kind_ok else "FAIL",
          "placed creature kind %s (wanted %s)" % (m._monster_id(ph[0][0]) if one else None, KIND))
    m.say("gods2_placed_node", "PASS" if node_ok else "FAIL",
          "placed at node %s (wanted one of %s)" % (ph[0][1] if one else None, ", ".join(NODES)))

    # Save, then load: the reload must keep exactly one placed creature.
    yield from m.save_game(1)
    yield from m.load_game(1)
    yield 2.0
    ph2 = _placed()
    m.say("gods2_reload_one", "PASS" if len(ph2) == 1 else "FAIL",
          "after save and load: placed creatures for Quill %d %s" % (len(ph2), [p[1] for p in ph2]))

    m.say("gods2_not_run", "NOT RUN",
          "kill of the placed creature, drops from a kill, removal at the next rest, hostile hunt on sight")


m.run(main_steps, results="t008_gods_act_2_test_results.txt")
