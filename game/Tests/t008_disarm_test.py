"""t008_disarm_test.py: T008 piece search-and-traps (sw-trap-looks).

Warrior: steps on the pit plate (trap_pit_01) and the dart plate (trap_dart_01) and sees each one
go off (IsTrapSprung). Then a new Thief: searches (F) near each plate until the plate is noticed,
then steps back to 150 cm and disarms it (E); IsTrapDisarmed is checked. One picture per step.
The new Thief also shows whether the warrior's sprung traps carried over (they must not).
Not in this script: the lock pick (Warrior and Thief at chest_03). See the report.
Heals the hero before each step (monsters). Rows: Saved/Screenshots/T008/dd_traps_test_results.txt.
Run from the crew folder: orchestration/unreal_test.sh t008_disarm_test.py
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

PLATES = {
    "trap_pit_01": unreal.Vector(6500.0, 1400.0, 0.0),
    "trap_dart_01": unreal.Vector(4650.0, 2400.0, 0.0),
}
SEARCH_TRIES = 30
SAFE = {}  # where the hero stood on arriving below


def plate_for(tid):
    # Match by the trap id, or else by the plate's place in traps.json (the id call may not reach Python).
    for p in m.find_all("DDTrapPlate"):
        if str(m.ret(m.call(p, "GetTrapId"))) == tid:
            return p
        if m.dist2(p.get_actor_location(), PLATES[tid]) < 150.0:
            return p
    return None


def heal_now():
    m.call(m.store(), "heal_character", m.HERO["id"], 99)
    yield 0.3


def trap_flag(fn, tid):
    return m.ret(m.call(m.store(), fn, tid))


def set_off(tid):
    if plate_for(tid) is None:
        m.say("set-off-" + tid, "NOT RUN", "plate not found in the level")
        return
    yield from heal_now()
    m.stand_at_point(PLATES[tid], d=0.0)
    yield 2.0
    sprung = trap_flag("IsTrapSprung", tid)
    m.say("set-off-" + tid, "PASS" if sprung else "FAIL", "IsTrapSprung=%s" % sprung)
    yield from m.take_picture("sprung_" + tid)


def find_and_disarm(tid):
    p = plate_for(tid)
    if p is None:
        m.say("find-" + tid, "NOT RUN", "plate not found in the level")
        return
    sprung = trap_flag("IsTrapSprung", tid)
    disarmed = trap_flag("IsTrapDisarmed", tid)
    # Searching cannot find a trap that is no longer armed: the notice roll returns early (T008 analyst, 2026-12-26).
    # So a search on a sprung or disarmed trap is NOT RUN with the reason, not a FAIL of the search.
    if sprung is not False or disarmed is not False:
        m.say("find-" + tid, "NOT RUN", "trap not armed before search: IsTrapSprung=%s IsTrapDisarmed=%s"
              % (sprung, disarmed))
        return
    m.say("pre-" + tid, "INFO", "armed before search: IsTrapSprung=%s IsTrapDisarmed=%s" % (sprung, disarmed))
    yield from heal_now()
    m.stand_at(p, 300.0)
    yield 0.5
    found = False
    tries = 0
    for tries in range(1, SEARCH_TRIES + 1):
        m.call(m.store(), "heal_character", m.HERO["id"], 99)  # monsters live here: keep the searcher alive
        m.key("F")
        yield 1.2
        if m.ret(m.call(p, "IsNoticed")):
            found = True
            break
    m.say("find-" + tid, "PASS" if found else "FAIL",
          "IsNoticed=%s after %d search press(es)" % (found, tries))
    yield from m.take_picture("found_" + tid)
    if not found:
        return
    yield from heal_now()
    m.stand_at(p, 150.0)
    yield 0.5
    # T008 gate: a disarm try needs an armed trap at the moment of the try (not sprung, not disarmed).
    sprung = trap_flag("IsTrapSprung", tid)
    disarmed = trap_flag("IsTrapDisarmed", tid)
    if sprung is not False or disarmed is not False:
        m.say("try-" + tid, "NOT RUN", "trap not armed before the disarm try: IsTrapSprung=%s IsTrapDisarmed=%s"
              % (sprung, disarmed))
        return
    m.key("E")
    yield 1.5
    # One row per try. A failed roll springs the trap (the game's rule), so it is a ROLL-FAILED row, not a defect.
    # The chance and Dex mod of this try are in the DDEVENT trap line of the editor log (result=disarmed or disarm_failed).
    dis = trap_flag("IsTrapDisarmed", tid)
    spr = trap_flag("IsTrapSprung", tid)
    m.say("try-" + tid, "PASS" if dis else "ROLL-FAILED",
          "one disarm try: IsTrapDisarmed=%s IsTrapSprung=%s (armed before the try)" % (dis, spr))
    yield from m.take_picture("disarmed_" + tid)


def wait_plates():
    # The dungeon's things may arrive a little after the doorway (t008 note): wait up to 15 s.
    for _ in range(15):
        if plate_for("trap_pit_01") is not None:
            break
        yield 1.0
    m.say("plates", "INFO", "DDTrapPlate actors found=%d" % len(m.find_all("DDTrapPlate")))


def part_warrior():
    yield from m.start_hero("warrior")
    yield from m.go_down()
    SAFE["at"] = m.pawn().get_actor_location()
    yield from wait_plates()
    for tid in PLATES:
        yield from set_off(tid)
    # T008 PROPOSAL 1: the warrior steps off the dart plate before the thief starts. A pawn left on the plate
    # during the next hero's first seconds springs it on the new hero (analyst report, 2026-12-27).
    m.stand_at_point(NEAR["trap_dart_01"], d=0.0)
    yield 0.5


NEAR = {  # beside each plate, off it: a new hero starts where the last one stood
    "trap_pit_01": unreal.Vector(6500.0, 1580.0, 0.0),
    "trap_dart_01": unreal.Vector(4650.0, 2620.0, 0.0),
}


def part_thief():
    # A failed disarm is a fair roll (35 percent and a bit) and uses the trap up, so take a new thief for each try.
    left = ["trap_dart_01", "trap_pit_01"]
    for game in range(8):
        if not left:
            break
        tid = left[game % len(left)]
        yield from m.start_hero("thief")  # a new thief starts in town
        m.call(m.store(), "set_seed", 7100 + 37 * game)  # start_hero sets one fixed seed: without this every thief has the same luck
        ok = yield from m.go_down()  # T008 fix 2026-12-26: the thief never went into the dungeon before
        if not ok:
            m.say("find-" + tid, "NOT RUN", "thief did not reach the dungeon; no find step")
            continue
        yield from wait_plates()
        m.stand_at_point(NEAR[tid], d=0.0)  # fresh place beside this plate, after entering the dungeon
        yield 0.5
        yield from find_and_disarm(tid)
        if trap_flag("IsTrapDisarmed", tid):
            left.remove(tid)
    m.say("disarmed-both", "PASS" if not left else "FAIL", "still to disarm: %s" % left)


def main_steps():
    yield from part_warrior()
    yield from part_thief()


m.run(main_steps, limit=900.0, level="/Game/Maps/TownLevel")
