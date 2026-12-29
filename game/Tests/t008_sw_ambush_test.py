"""t008_sw_ambush_test.py: T008 piece fights (sw-ambush). An ambushed dungeon rest brings a creature that fights.

One hero (warrior "Ada") walks from town into the dungeon. The mine mouth is the start. The entry hall is
ROOM_STEP_CM (16 m, +Y) from it, as in t008_rest_test.py. The script moves the hero to a few stops (entry hall,
then other spots a few cells away), heals and rests (Z, then Yes) at each stop until an ambush comes, up to
ATTEMPTS rests per stop. The room is named by the ambush log line itself ("into hero room <id>"), so a room
counts only when the log names it. The script stops when two different rooms have been ambushed.

Checks:
 1. Placed: the DDAmbush.cpp line "into hero room" appears, with no "no creature placed" line with it.
    The "placed by tier" line says which search tier found each spot (ring, near, or next:<room>).
 2. Refusals: any "no free spot" line is printed as a row, with its refusal counts.
Not checked here: that the creature hunts or attacks the hero (NOT RUN; t008_rest_test.py looks at that).
Rule notes: the walls in the test setting are 1/8 height; the rule is checked at full reference height.

Run from the crew folder:
    orchestration/unreal_test.sh t008_sw_ambush_test.py
Rows go to t008_sw_ambush_test_results.txt in the Screenshots/T008 folder.
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

ATTEMPTS = 8             # dungeon rests tried at each stop until an ambush (the chance is a PROPOSAL 25 %)
ROOM_STEP_CM = 2 * 800.0  # the mine mouth to the entry hall, the same step as t008_rest_test.py
CELL_CM = 800.0          # one map cell, for the other stops
TAG = "[T008 ambush]"
PLACED = "into hero room"
NONE_PLACED = "no creature placed"
NO_SPOT = "no free spot"
TIER = "placed by tier"
# stops in cells from the mine mouth: the entry hall first, then the nearby cells
STOPS = [(0, 2), (-2, 2), (2, 2), (0, 4), (0, 0)]
WANT_ROOMS = 2


def _room_of(line):
    """The room id named by an 'into hero room <id>' line."""
    return line.split(PLACED, 1)[1].strip()


def _move_to(cells_x, cells_y):
    p = m.pawn()
    if p is None:
        return False
    # Start point: the mine mouth, which is where the hero stood after go_down. Moves are measured from the
    # first location read, so repeated stops do not drift.
    base = _move_to.base
    p.set_actor_location(unreal.Vector(base.x + cells_x * CELL_CM, base.y + cells_y * CELL_CM, base.z), False, False)
    return True


_move_to.base = None


def _rest_here(stop):
    """Rest at this stop until an ambush (up to ATTEMPTS). Returns the ambush log lines, or []."""
    for n in range(ATTEMPTS):
        m.call(m.store(), "heal_character", m.HERO["id"], 999)
        yield 0.5
        off = m._log_offset()
        m.key("Z", 0.2)
        yield 1.0
        m.click("Yes")
        lines = []
        waited = 0.0
        while waited < 3.0:
            yield 0.25
            waited += 0.25
            lines = m._log_since(off, TAG)
            if lines:
                break
        if lines:
            return lines
        m.click("Continue")
        yield 0.8
    return []


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 1.0
    went = yield from m.go_down()
    yield 3.0
    if not went:
        m.say("enter dungeon", "FAIL", "could not walk into the dungeon from town")
        return
    yield from m.read_hero()
    p = m.pawn()
    if p is None:
        m.say("pawn", "FAIL", "no hero pawn in the dungeon")
        return
    _move_to.base = p.get_actor_location()
    rooms_seen = []
    for cx, cy in STOPS:
        if len(rooms_seen) >= WANT_ROOMS:
            break
        # The first stop is the entry hall (2 cells from the mine mouth, as in t008_rest_test.py).
        _move_to(cx, cy)
        yield 1.0
        lines = yield from _rest_here((cx, cy))
        if not lines:
            m.say("stop %d,%d: ambush" % (cx, cy), "FAIL",
                  "no ambush in %d rests here (25 %% chance each); not a placement failure" % ATTEMPTS)
            continue
        placed = [s for s in lines if PLACED in s]
        none = [s for s in lines if NONE_PLACED in s]
        tiers = [s for s in lines if TIER in s]
        spots = [s for s in lines if NO_SPOT in s]
        room = _room_of(placed[0]) if placed else "(none)"
        new_room = room not in rooms_seen and bool(placed)
        if new_room:
            rooms_seen.append(room)
        info = "room %s | %s | tiers: %s | refusals: %s" % (
            room, " / ".join(placed) or "(none)", " / ".join(tiers) or "(none)", " / ".join(spots) or "(none)")
        ok = bool(placed) and not none
        m.say("stop %d,%d: ambushed rest places a creature" % (cx, cy), "PASS" if ok else "FAIL", info)
        yield 3.0
    m.say("two rooms ambushed", "PASS" if len(rooms_seen) >= WANT_ROOMS else "FAIL",
          "rooms with a placed creature: %s" % ", ".join(rooms_seen) if rooms_seen else "no room")


m.run(main_steps, limit=900.0, level="/Game/Maps/TownLevel", results="t008_sw_ambush_test_results.txt")
