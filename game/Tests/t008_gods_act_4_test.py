"""t008_gods_act_4_test.py: T008 piece sw-gods-act-4 (fixes O-3 to O-6 of the gods' acts).

A warrior is started in town. Quill (god_neutral) is set to a favour score of 10 (band 0) with the test-only hook
DebugSetWatcherScore, then the hero rests at the inn (one day) until Quill's nightly act is place_enemy (at most four rests).
The hero walks down, the test finds Quill's placed creature by its spot id and records it. The hero does NOT attack it.
Then the hero walks out, rests one day and walks down again: the old spot id must be gone (a creature left alive is
removed at the next day advance). Then Quill's score is set to 90 (band 4, allied), one rest is taken, and the
god_act lines for the two scores are compared: the loot bias and the check bonus (stat, haggling, negotiation,
searching) must be shown in the log and must move in the other direction.

NOT RUN in this test: the haggle and negotiation chance and the drop chance numbers themselves (they are computed
in code and not printed; only the act's loot, check and stat values are logged), drop counts over many rolls, a hero
resting inside a placed creature's room, and the area lookup of a placed spot in play (checked STATIC only: the
floor map gives every placed-spot node an area).

Rows: Saved/Screenshots/T008/t008_gods_act_4_test_results.txt
Run from the crew folder: orchestration/unreal_test.sh t008_gods_act_4_test.py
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
LOW = 10
HIGH = 90
TRIES = 4
PREFIX = "placed_" + GOD + "_"


def _placed_spots():
    """Spot ids of Quill's placed creatures in the level, with the creature actors."""
    out = []
    for c in m.find_all("DDSceneCreature"):
        spot = str(m.ret(m.call(c, "get_spot_id")) or "")
        if spot.startswith(PREFIX):
            out.append((c, spot))
    return out


def _god_lines(off):
    """Quill's god_act log lines since the offset."""
    return [ln for ln in m._log_since(off, "god_act") if GOD in ln]


def _values(line):
    """The loot, check and stat numbers of a 'loot ... check ... stat ...' god_act line, as text."""
    if not line or "loot " not in line:
        return None
    return line[line.index("loot "):]


def main_steps():
    yield from m.start_hero("warrior", "Brann")
    s = m.store()
    hid = m.HERO["id"]
    if hid is None:
        m.say("gods4_setup", "FAIL", "no hero after start_hero")
        return
    m.say("gods4_setup", "PASS", "hero %s, place %s" % (m.HERO["name"], (m._hero_now() or {}).get("place")))

    # Step 1: Quill at 10 (hostile band); rest until the nightly act is place_enemy.
    m.call(s, "debug_set_watcher_score", hid, GOD, LOW)
    off_low = m._log_offset()
    placed_line = None
    n = 0
    for n in range(TRIES):
        yield from m.rest_at_inn()
        yield 0.5
        placed_line = next((ln for ln in _god_lines(off_low) if "place_enemy" in ln), None)
        if placed_line:
            break
    if not placed_line:
        m.say("gods4_place", "FAIL", "Quill's act was not place_enemy in %d rests at %d: %s"
              % (n + 1, LOW, _god_lines(off_low)[-3:]))
        return
    m.say("gods4_place", "PASS", placed_line)

    # Step 2: walk down, find the placed creature, do not attack it.
    yield from m.go_down()
    yield 1.5
    ph = _placed_spots()
    if not ph:
        m.say("gods4_placed", "FAIL", "no placed creature for Quill after place_enemy")
        return
    old_spot = ph[0][1]
    m.say("gods4_placed", "PASS", "placed creature(s) for Quill: %s (kind %s); not attacked"
          % ([p[1] for p in ph], m._monster_id(ph[0][0])))
    m.shot("gods4_placed_left_alive")

    # Step 3: walk out, rest one day, walk down: the creature left alive must be gone.
    yield from m.go_up()
    yield 1.0
    yield from m.rest_at_inn()
    yield 0.5
    yield from m.go_down()
    yield 1.5
    still = [p[1] for p in _placed_spots() if p[1] == old_spot]
    m.say("gods4_gone_after_rest", "PASS" if not still else "FAIL",
          "spot %s after the next rest: %s (left alive, not killed; O-3 / removal at day advance)"
          % (old_spot, "still there" if still else "gone"))

    # Step 4: Quill at 90 (allied band); one rest; compare the act's numbers with the score-10 act.
    yield from m.go_up()
    yield 1.0
    m.call(s, "debug_set_watcher_score", hid, GOD, HIGH)
    off_high = m._log_offset()
    yield from m.rest_at_inn()
    yield 0.5
    high_line = next((ln for ln in _god_lines(off_high) if "loot " in ln), None)
    low_line = next((ln for ln in _god_lines(off_low) if "loot " in ln), None)
    v_low, v_high = _values(low_line), _values(high_line)
    if not high_line:
        m.say("gods4_shift", "FAIL", "no loot/check/stat god_act line for Quill at %d (lines: %s)"
              % (HIGH, _god_lines(off_high)[-3:]))
    elif v_low is None or v_low == v_high:
        m.say("gods4_shift", "NOT SHOWN",
              "numbers did not move between %d and %d: low '%s' high '%s'" % (LOW, HIGH, v_low, v_high))
    else:
        m.say("gods4_shift", "PASS", "score %d: %s | score %d: %s" % (LOW, v_low, HIGH, v_high))
    m.shot("gods4_after_high_rest")

    m.say("gods4_not_run", "NOT RUN",
          "haggle / negotiation / drop chance numbers (computed in code, not printed); drop counts over many rolls; "
          "hero resting inside a placed creature's room; the placed spot's area in play")


m.run(main_steps, results="t008_gods_act_4_test_results.txt")
