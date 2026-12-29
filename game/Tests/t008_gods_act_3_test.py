"""t008_gods_act_3_test.py: T008 piece sw-gods-act-3 (a god's placed enemy: stays when hit, drops when killed, gone after the next rest).

A warrior is started in town. Quill (god_neutral) is set to a favour score of 10 (band 0, hostile) with the test-only hook
DebugSetWatcherScore, then the hero rests at the inn (one day) until the nightly act is place_enemy (at most four rests).
The hero goes down and the test finds the placed creature by its spot id (placed_god_neutral_<node>): exactly one.
The hero stands beside it in its own room (stand_at: no walk through the level). One swing: the creature must stay.
Then it is fought to its kill line: the kill must show in the log, and the drop is the ground pile at its spot (SHOWN, or
NOT SHOWN when the random roll came up empty: that is a result, not a failure).
Then the hero walks back out, rests at the inn (one day) and walks down again: no placed creature for Quill may remain.

NOT RUN in this test: drop counts over many rolls (scripted separately, SIMULATED), a hero resting in the dungeon inside
the placed creature's room (the hero-node skip in PickPlaceNode), and the removal at rest of a creature that was NOT killed.

Rows: Saved/Screenshots/T008/t008_gods_act_3_test_results.txt
Run from the crew folder: orchestration/unreal_test.sh t008_gods_act_3_test.py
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
PREFIX = "placed_" + GOD + "_"


def _placed():
    """DDSceneCreature actors whose spot id says Quill placed them: (actor, spot id) pairs."""
    out = []
    for c in m.find_all("DDSceneCreature"):
        spot = str(m.ret(m.call(c, "get_spot_id")) or "")
        if spot.startswith(PREFIX):
            out.append((c, spot))
    return out


def _with_spot(spot):
    """DDSceneCreature actors whose spot id is exactly this spot (alive or dead bodies still in the level)."""
    out = []
    for c in m.find_all("DDSceneCreature"):
        if str(m.ret(m.call(c, "get_spot_id")) or "") == spot:
            out.append(c)
    return out


def _fight_to_kill(creature, kind, limit=60.0):
    """Swing at the creature until its kill line shows in the log. A placed spot never gets a death record
    (ResolveMonsterKill clears the god's node instead), so IsMonsterDead cannot show the kill. Returns (killed, lines)."""
    m.stand_at(creature, 120.0)
    yield 0.4
    off = m._log_offset()
    waited = 0.0
    swings = 0
    while waited < limit:
        lines = [ln for ln in m._log_since(off, "DDEVENT") if ("kill %s slain" % kind) in ln]
        if lines:
            return True, lines
        h = m._hero_now() or {}
        if h.get("hp") is not None and h.get("hp") <= 0:
            return False, ["hero fell after %d swings" % swings]
        m.key("LeftMouseButton", 0.3)
        swings += 1
        yield 0.8
        waited += 1.1
    return False, ["still standing after %.0f s, %d swings" % (limit, swings)]


def _gold_pack():
    h = m._hero_now() or {}
    return h.get("gold"), h.get("pack")


def main_steps():
    yield from m.start_hero("warrior", "Brann")
    s = m.store()
    hid = m.HERO["id"]
    if hid is None:
        m.say("gods3_setup", "FAIL", "no hero after start_hero")
        return
    m.say("gods3_setup", "PASS", "hero %s, place %s" % (m.HERO["name"], (m._hero_now() or {}).get("place")))

    off_all = m._log_offset()
    placed_line = None
    n = 0
    for n in range(TRIES):
        ok, msg = m.call(s, "debug_set_watcher_score", hid, GOD, SCORE)
        m.say("gods3_set_%d" % (n + 1), "PASS" if ok else "FAIL",
              "debug_set_watcher_score %s = %d: %s" % (GOD, SCORE, msg))
        yield from m.rest_at_inn()
        yield 0.5
        acts = [ln for ln in m._log_since(off_all, "god_act") if GOD in ln]
        placed_line = next((ln for ln in acts if "place_enemy" in ln), None)
        if placed_line:
            break

    if not placed_line:
        m.say("gods3_place", "FAIL",
              "Quill's act was not place_enemy in %d rests (band 0); god_act lines: %s"
              % (n + 1, [ln for ln in m._log_since(off_all, "god_act") if GOD in ln][-4:]))
        return
    m.say("gods3_place_log", "PASS", placed_line)

    # Walk down (the dungeon doorway from town) and find the placed creature.
    yield from m.go_down()
    yield 1.5
    ph = _placed()
    if len(ph) != 1 or str(m._monster_id(ph[0][0])) != KIND:
        m.say("gods3_placed", "FAIL", "placed creatures for Quill: %d %s (wanted one of kind %s)"
              % (len(ph), [p[1] for p in ph], KIND))
        return
    creature, spot = ph[0]
    m.say("gods3_placed", "PASS", "one placed creature %s, kind %s" % (spot, m._monster_id(creature)))

    # Stand beside it in its own room (no walk through the level), then one swing: it must stay.
    m.stand_at(creature, 120.0)
    yield 0.6
    m.shot("gods3_in_room")
    m.key("LeftMouseButton", 0.3)
    yield 1.2
    alive_after_hit = m.ret(m.call(creature, "is_dead")) is not True
    stays = alive_after_hit and len(_with_spot(spot)) >= 1
    h = m._hero_now() or {}
    m.say("gods3_hit_stays", "PASS" if stays else "FAIL",
          "after one swing: creature alive %s, still in level %s, hero hp %s"
          % (alive_after_hit, len(_with_spot(spot)) >= 1, h.get("hp")))

    # Fight to its kill line; then the drop is whatever lies on the ground at its spot.
    gold0, pack0 = _gold_pack()
    killed, kill_lines = yield from _fight_to_kill(creature, KIND, 60.0)
    gold1, pack1 = _gold_pack()
    ground = m.ret(m.call(s, "ground_at", spot))
    m.say("gods3_kill", "PASS" if killed else "FAIL",
          "%s; gold %s->%s; pack %s->%s" % (kill_lines[-1], gold0, gold1, pack0, pack1))
    dropped = bool(ground)
    m.say("gods3_drop", "PASS" if dropped else "NOT SHOWN",
          "ground at %s: %s (random roll; kill line says %s)" % (spot, ground, kill_lines[-1]))
    m.shot("gods3_after_kill")

    # Gone after the next rest: walk out, rest one day at the inn, walk down, look again.
    yield from m.go_up()
    yield 1.0
    yield from m.rest_at_inn()
    yield 0.5
    yield from m.go_down()
    yield 1.5
    left = _placed()
    m.say("gods3_gone_after_rest", "PASS" if not left else "FAIL",
          "placed creatures for Quill after the kill and the next rest: %d %s (the kill cleared it; "
          "removal of a creature left alive is NOT RUN)" % (len(left), [p[1] for p in left]))

    m.say("gods3_not_run", "NOT RUN",
          "drop counts over many rolls (scripted, SIMULATED); hero resting inside the placed creature's room; "
          "removal at rest of a creature that was not killed")


m.run(main_steps, results="t008_gods_act_3_test_results.txt")
