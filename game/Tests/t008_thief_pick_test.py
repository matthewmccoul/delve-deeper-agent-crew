"""T008 sw-chest-lock-5: a thief picks the locked chest (chest_03), from a fresh start in town.

One row:
  2. Thief at the locked chest (chest_03, the nearest locked DDChest to 950,5295 in room_1_7)
     tries E on the default action (Pick the lock) until the log says the lock gives way.
     A failed try ("pick slips") is repeated; each try heals the hero first.
     PASS when the lock gives way and the chest then offers "Open the chest".

Walls are a temporary test setting (1/8th height); they are treated as full height.
Never press Escape here: it ends the play session.

Copied helpers (not imported from t008_locks_test.py, because importing that file runs its
m.run(...) at import time).
"""
import math
import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

PICK_OK = "lock gives way"
PICK_FAIL = "pick slips"
REFUSAL = "not been trained to pick locks"
JOB_STOPPED = "chest_job_stopped"
TRIES = 12
CHEST_NEAR = (950.0, 5295.0)  # chest_03 (chests.json, room_1_7), per the t008 notes
ROOM_CENTRE = (800.0, 5600.0)  # room_1_7 centre
HERO_STAND_Z = 100.0  # standing height on the room slab (top at +10)


def heal_now():
    m.call(m.store(), "heal_character", m.HERO["id"], 99)
    yield 0.3


def _names(obj):
    ok, value = m.call(obj, "get_action_names")
    return [str(x) for x in value] if ok and value else []


def _has_action(obj, text):
    return any(text in n for n in _names(obj))


def _kind(obj):
    ok, value = m.call(obj, "get_current_action_kind")
    return value if ok else None


def _locked_chest_near(point):
    """The locked DDChest nearest to point (chest_03 is the one at 950,5295)."""
    best = None
    best_d = None
    px, py = point
    for c in m.find_all("DDChest"):
        if not _has_action(c, "Pick the lock"):
            continue
        loc = c.get_actor_location()
        d = math.hypot(loc.x - px, loc.y - py)
        if best_d is None or d < best_d:
            best, best_d = c, d
    return best, best_d


def stand_inside_room(chest, d=150.0):
    """Put the hero d cm from the chest on the room-centre side, facing it, at standing height."""
    p = m.pawn()
    c = m.controller()
    if p is None or chest is None:
        return False
    ol = chest.get_actor_location()
    vx, vy = ROOM_CENTRE[0] - ol.x, ROOM_CENTRE[1] - ol.y
    n = math.hypot(vx, vy) or 1.0
    tx, ty = ol.x + vx / n * d, ol.y + vy / n * d
    p.set_actor_location(unreal.Vector(tx, ty, HERO_STAND_Z), False, False)
    yaw = math.degrees(math.atan2(ol.y - ty, ol.x - tx))
    if c is not None:
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    m.say("stand_inside_room", "PASS",
          "chest at %.1f,%.1f hero at %.1f,%.1f" % (ol.x, ol.y, tx, ty))
    return True


def _wait_for_chest(timeout_s=30.0):
    """Poll until a locked chest is registered on the new floor (the floor can finish a few
    seconds after go_down)."""
    waited = 0.0
    while waited < timeout_s:
        if _locked_chest_near(CHEST_NEAR)[0] is not None:
            break
        yield 0.5
        waited += 0.5
    chest, dist = _locked_chest_near(CHEST_NEAR)
    m.say("wait for chest", "PASS" if chest is not None else "FAIL",
          "waited %.1f s; nearest locked chest %s cm from 950,5295" % (
              waited, "%.1f" % dist if dist is not None else "none"))


def row_chest_thief(chest):
    """Row 2: the thief picks the locked chest; failed tries are repeated."""
    picked_on = 0
    fails = 0
    stopped = 0
    refused = False
    n = 0
    kind_before = _kind(chest)
    stand_inside_room(chest, 150.0)
    yield 0.4
    yield from m.shot("row2_chest_thief_before")
    for n in range(1, TRIES + 1):
        yield from heal_now()
        off = m._log_offset()
        m.key("E")
        for _ in range(24):
            yield 0.5
            if m._log_since(off, PICK_OK) or m._log_since(off, PICK_FAIL):
                break
            if m._log_since(off, REFUSAL) or m._log_since(off, JOB_STOPPED):
                break
        if m._log_since(off, REFUSAL):
            refused = True
            break
        if m._log_since(off, JOB_STOPPED):
            stopped += 1
        if m._log_since(off, PICK_OK):
            picked_on = n
            break
        if m._log_since(off, PICK_FAIL):
            fails += 1
    yield 0.5
    opened = _has_action(chest, "Open the chest")
    ok = bool(picked_on) and opened and not refused
    m.say("2 thief, locked chest chest_03", "PASS" if ok else "FAIL",
          "tries=%d failed_tries=%d job_stopped=%d refused=%s picked_on_try=%d "
          "open_action=%s action_kind_before=%s" % (
              n, fails, stopped, refused, picked_on, opened, kind_before))
    yield from m.shot("row2_chest_thief_after")


def main_steps():
    yield from m.start_hero("thief")
    m.call(m.store(), "set_seed", 7400)
    yield from m.go_down()
    yield from _wait_for_chest()
    chest, _dist = _locked_chest_near(CHEST_NEAR)
    if chest is None:
        m.say("2 thief, locked chest chest_03", "FAIL", "no locked DDChest found on the floor")
        return
    yield from row_chest_thief(chest)


m.run(main_steps, limit=1500.0, level="/Game/Maps/TownLevel",
      results="t008_thief_pick_results.txt")
