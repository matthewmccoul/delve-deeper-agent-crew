"""dd_traps_test.py: T008 piece search-and-traps (sw-traps).

Warrior: steps on the pit plate (trap_pit_01) and the dart plate (trap_dart_01) and sees each one
go off (IsTrapSprung). Thief, a new hero: searches (F) near each plate until the plate is noticed,
then steps back to 150 cm and disarms it (E); IsTrapDisarmed is checked. One picture per trap.
Diagnostic rows (diag-*) print both traps' sprung and disarmed flags at each step, so a trap
that is already sprung before the thief's search is visible in the rows.
Not in this script: the lock pick (Warrior and Thief at chest_03). See the report.
Heals the hero before each step (monsters). Rows: Saved/Screenshots/T008/dd_traps_test_results.txt.
Run from the crew folder: orchestration/unreal_test.sh dd_traps_test.py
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
SEARCH_TRIES = 45
SAFE = {}  # where the hero stood on arriving below
RES = []   # (row, status) of every row this script wrote


def say(row, status, text):
    RES.append((row, status))
    m.say(row, status, text)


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
    # Returns (bool or None, text). On a failed store call the reason is kept in the text.
    r = m.call(m.store(), fn, tid)
    if not r[0]:
        return None, "call-failed(%s)" % (r[1],)
    return bool(r[1]), str(r[1])


def diag(label):
    parts = []
    for tid in PLATES:
        s = trap_flag("IsTrapSprung", tid)[1]
        d = trap_flag("IsTrapDisarmed", tid)[1]
        parts.append("%s sprung=%s disarmed=%s" % (tid, s, d))
    say("diag-" + label, "INFO", "; ".join(parts))


def set_off(tid):
    if plate_for(tid) is None:
        say("set-off-" + tid, "NOT RUN", "plate not found in the level")
        return
    yield from heal_now()
    m.stand_at_point(PLATES[tid], d=0.0)
    yield 2.0
    sprung, txt = trap_flag("IsTrapSprung", tid)
    say("set-off-" + tid, "PASS" if sprung else "FAIL", "IsTrapSprung=%s" % txt)
    yield from m.take_picture("sprung_" + tid)


def find_and_disarm(tid):
    p = plate_for(tid)
    if p is None:
        say("find-" + tid, "NOT RUN", "plate not found in the level")
        return
    diag("before-find-" + tid)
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
    say("find-" + tid, "PASS" if found else "FAIL",
        "IsNoticed=%s after %d search press(es)" % (found, tries))
    yield from m.take_picture("found_" + tid)
    if not found:
        return
    yield from heal_now()
    m.stand_at(p, 150.0)
    yield 0.5
    m.key("E")
    yield 1.5
    dis, txt = trap_flag("IsTrapDisarmed", tid)
    say("disarm-" + tid, "PASS" if dis else "FAIL", "IsTrapDisarmed=%s" % txt)
    yield from m.take_picture("disarmed_" + tid)


def wait_plates():
    # The dungeon's things may arrive a little after the doorway (t008 note): wait up to 15 s.
    for _ in range(15):
        if plate_for("trap_pit_01") is not None:
            break
        yield 1.0
    say("plates", "INFO", "DDTrapPlate actors found=%d" % len(m.find_all("DDTrapPlate")))


def part_warrior():
    yield from m.start_hero("warrior")
    yield from m.go_down()
    SAFE["at"] = m.pawn().get_actor_location()
    yield from wait_plates()
    diag("warrior-start")
    for tid in PLATES:
        yield from set_off(tid)
    diag("warrior-end")


def part_thief():
    # A new game opened in the dungeon: no second go_down (the first run's go_down failed for that reason).
    # Leave the dart plate first: the next hero starts where this one stands, and would set it off.
    m.stand_at_point(SAFE["at"], d=0.0)
    yield 0.5
    yield from m.start_hero("thief")
    yield from wait_plates()
    diag("thief-start")
    for tid in PLATES:
        yield from find_and_disarm(tid)
    diag("thief-end")


def lock_step():
    # Not written yet: no chest-action helper in dd_moves.py (R cycles the action, E runs it).
    say("lock-warrior", "NOT RUN", "lock step not written in this script (see report)")
    say("lock-thief", "NOT RUN", "lock step not written in this script (see report)")
    yield 0.0


def main_steps():
    yield from part_warrior()
    yield from part_thief()
    yield from lock_step()
    fails = [r for r, s in RES if s == "FAIL"]
    not_run = [r for r, s in RES if s == "NOT RUN"]
    say("summary", "FAIL" if fails else "PASS",
        "FAIL rows=%s; NOT RUN rows=%s" % (fails, not_run))


m.run(main_steps, limit=900.0, level="/Game/Maps/TownLevel")
