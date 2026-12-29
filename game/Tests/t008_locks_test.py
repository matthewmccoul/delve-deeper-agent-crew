"""T008 sw-locks: locked chest, locked door and stuck door, played in the editor.

Rows:
  1. Warrior at a locked chest (chest_03) is told he has not been trained to pick
     locks; the chest stays shut and no pick job starts.
  1b. Warrior breaks the same chest: R chooses Break, then E, one rolled blow at a time.
  2. Thief at the same chest tries until the lock gives way; a failed try is repeated.
  3. Warrior at a locked door (e45) is refused the same way and the door stays shut;
     Thief at the same door picks it until it opens.
  4. Stuck door (e13) is forced: a failed blow can be repeated, and it breaks in the end.

Walls are a temporary test setting (1/8th height); they are treated as full height.
Never press Escape here: it ends the play session.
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

REFUSAL = "not been trained to pick locks"
PICK_OK = "lock gives way"
PICK_FAIL = "pick slips"
TRIES = 12


def heal_now():
    m.call(m.store(), "heal_character", m.HERO["id"], 99)
    yield 0.3


def _names(obj):
    ok, value = m.call(obj, "get_action_names")
    return [str(x) for x in value] if ok and value else []


def _has_action(obj, text):
    return any(text in n for n in _names(obj))


def _locked_chest():
    for c in m.find_all("DDChest"):
        if _has_action(c, "Pick the lock"):
            return c
    return None


def _door_by_id(door_id):
    want = "DDId:" + door_id
    for d in m.find_all("DDFloorDoor"):
        try:
            if any(str(t) == want for t in d.tags):
                return d
        except Exception:
            pass
    return None


# chest_03 now stands at (950,5295) inside room_1_7 (footprint x 450-1150, y 5250-5950), turned
# to face the room (chests.json, Producer). ROOM_CENTRE is the room's centre, so the hero stands
# inside the room on the chest's front side, 150 cm away, facing it.
ROOM_CENTRE = (800.0, 5600.0)  # room_1_7 centre
HERO_STAND_Z = 100.0  # standing height on the room slab (top at +10)


def stand_inside_room(chest, d=150.0):
    """Put the hero d cm from the chest on the room-centre side, inside room_1_7, facing it.

    dd_moves.stand_in_front keeps the hero's current side; the hero spawns outside the
    room, so that placed him in the void (sw-locks-2 diagnosis). This places him explicitly.
    """
    p = m.pawn()
    c = m.controller()
    if p is None or chest is None:
        return False
    ol = chest.get_actor_location()
    vx, vy = ROOM_CENTRE[0] - ol.x, ROOM_CENTRE[1] - ol.y
    n = math.hypot(vx, vy) or 1.0
    tx, ty = ol.x + vx / n * d, ol.y + vy / n * d
    # Standing height (the hero spawns at Z 100). Not the chest's Z: a capsule at Z 0 sinks into
    # the room slab (sw-chest-lock-4: hero fell to Z -49 and below, so chest focus failed).
    p.set_actor_location(unreal.Vector(tx, ty, HERO_STAND_Z), False, False)
    yaw = math.degrees(math.atan2(ol.y - ty, ol.x - tx))
    if c is not None:
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    m.say("stand_inside_room", "PASS",
          "chest at %.1f,%.1f hero at %.1f,%.1f" % (ol.x, ol.y, tx, ty))
    return True


def _unlocked(door):
    ok, value = m.call(door, "is_unlocked")
    return bool(ok and value)


def _broken(door):
    ok, value = m.call(door, "is_broken")
    return bool(ok and value)


def row_chest_warrior(chest):
    """Row 1: the warrior is refused at the locked chest."""
    yield from heal_now()
    off = m._log_offset()
    stand_inside_room(chest, 150.0)
    yield 0.4
    yield from m.shot("row1_chest_warrior")
    m.key("E")
    yield 1.5
    refused = m._log_since(off, REFUSAL)
    still_locked = _has_action(chest, "Pick the lock")
    picked = m._log_since(off, PICK_OK) or m._log_since(off, PICK_FAIL)
    ok = bool(refused) and still_locked and not picked
    m.say("1 warrior, locked chest", "PASS" if ok else "FAIL",
          "refused=%s still_locked=%s pick_job=%s" % (bool(refused), still_locked, bool(picked)))


BREAK_KIND = 3  # EDDDemoAction::Break
HELD = "The lid holds."


def _kind(obj):
    ok, value = m.call(obj, "get_current_action_kind")
    return value if ok else None


def row_chest_warrior_break(chest):
    """Row 1b: the warrior breaks the locked chest. R chooses Break, E makes one blow; each blow rolls."""
    stand_inside_room(chest, 150.0)
    yield 0.4
    for _ in range(4):
        if _kind(chest) == BREAK_KIND:
            break
        m.key("R")
        yield 0.5
    chose_break = _kind(chest) == BREAK_KIND
    held = 0
    broke_on = 0
    blows = 0
    drawn = False
    if chose_break:
        for n in range(1, TRIES + 1):
            yield from heal_now()
            off = m._log_offset()
            m.key("E")
            blows = n
            for _ in range(24):
                yield 0.5
                if not _has_action(chest, "Pick the lock"):
                    break
                if m._log_since(off, HELD):
                    break
            if not _has_action(chest, "Pick the lock"):
                broke_on = n
                drawn = bool(m._log_since(off, "chest_drawn"))
                break
            if m._log_since(off, HELD):
                held += 1
    ok = chose_break and bool(broke_on) and drawn
    m.say("1b warrior breaks locked chest", "PASS" if ok else "FAIL",
          "chose_break=%s blows=%d held=%d broke_on_blow=%d drawn_logged=%s"
          % (chose_break, blows, held, broke_on, drawn))


def row_chest_thief(chest):
    """Row 2: the thief tries at the chest until the lock gives way."""
    picked_on = 0
    fails = 0
    stand_inside_room(chest, 150.0)
    yield 0.4
    for n in range(1, TRIES + 1):
        yield from heal_now()
        off = m._log_offset()
        m.key("E")
        for _ in range(24):
            yield 0.5
            if m._log_since(off, PICK_OK) or m._log_since(off, PICK_FAIL):
                break
        if m._log_since(off, PICK_OK):
            picked_on = n
            break
        if m._log_since(off, PICK_FAIL):
            fails += 1
    opened = _has_action(chest, "Open the chest")
    ok = bool(picked_on) and opened
    m.say("2 thief, locked chest", "PASS" if ok else "FAIL",
          "tries=%d failed_tries=%d opened_on_try=%d open_action=%s"
          % (n, fails, picked_on, opened))


def row_door_refused(door):
    """Row 3a: the warrior is refused at the locked door; the door stays shut."""
    yield from heal_now()
    before = m._door_turn(door)
    off = m._log_offset()
    yield from m.stand_in_front(door, 200.0)
    m.key("E")
    yield 1.5
    refused = m._log_since(off, REFUSAL)
    still_shut = m._door_turn(door) == before and not _unlocked(door)
    ok = bool(refused) and still_shut
    m.say("3a warrior, locked door e45", "PASS" if ok else "FAIL",
          "refused=%s still_shut=%s" % (bool(refused), still_shut))


def row_door_picked(door):
    """Row 3b: the thief picks the locked door, then it opens."""
    before = m._door_turn(door)
    yield from m.stand_in_front(door, 200.0)
    unlocked_on = 0
    for n in range(1, TRIES + 1):
        yield from heal_now()
        m.key("E")
        for _ in range(20):
            yield 0.5
            if _unlocked(door):
                break
        if _unlocked(door):
            unlocked_on = n
            break
    if unlocked_on:
        m.key("E")
        yield 2.0
    moved = m._door_turn(door) != before
    ok = bool(unlocked_on) and moved
    m.say("3b thief, locked door e45", "PASS" if ok else "FAIL",
          "unlocked_on_try=%d leaf_moved=%s" % (unlocked_on, moved))


def row_stuck_forced(door):
    """Row 4: the stuck door is forced; repeated blows are allowed."""
    yield from heal_now()
    yield from m.stand_in_front(door, 200.0)
    yield from m.shot("row4_stuck_before")
    off = m._log_offset()
    blows = 0
    for n in range(1, TRIES + 1):
        yield from heal_now()
        m.key("E")
        blows = n
        yield 6.0
        if _broken(door):
            break
    broken = _broken(door)
    logged = m._log_since(off, "stuck door breaks")
    ok = broken and bool(logged)
    m.say("4 warrior, stuck door e13", "PASS" if ok else "FAIL",
          "blows=%d broken=%s break_logged=%s" % (blows, broken, bool(logged)))
    yield from m.shot("row4_stuck_after")


def _wait_for_floor(timeout_s=30.0):
    """Poll until the locked chest and doors e45 and e13 are registered (sw-locks-3: the floor
    finished about 4 s after go_down, so a fixed 3 s wait looked too early)."""
    waited = 0.0
    while waited < timeout_s:
        if (_locked_chest() is not None and _door_by_id("e45") is not None
                and _door_by_id("e13") is not None):
            break
        yield 0.5
        waited += 0.5
    found = (_locked_chest() is not None, _door_by_id("e45") is not None,
             _door_by_id("e13") is not None)
    m.say("wait for floor", "PASS" if all(found) else "FAIL",
          "waited %.1f s; chest=%s e45=%s e13=%s" % ((waited,) + found))


def _part(cls, seed):
    yield from m.start_hero(cls)
    m.call(m.store(), "set_seed", seed)
    yield from m.go_down()
    yield from _wait_for_floor()


def main_steps():
    # Part A: the warrior (rows 1, 1b, 3a, 4). Rows 2 and 3b (thief) are not run in this
    # script: Part B used to start a new game inside the dungeon session, where no store was
    # reachable (sw-locks-3 run). They need their own run from town.
    yield from _part("warrior", 7300)
    chest = _locked_chest()
    door = _door_by_id("e45")
    stuck = _door_by_id("e13")
    if chest is None:
        m.say("1 warrior, locked chest", "FAIL", "no chest with Pick the lock found")
    else:
        yield from row_chest_warrior(chest)
        yield from row_chest_warrior_break(chest)
    if door is None:
        m.say("3a warrior, locked door e45", "FAIL", "door tag DDId:e45 not found")
    else:
        yield from row_door_refused(door)
    if stuck is None:
        m.say("4 warrior, stuck door e13", "FAIL", "door tag DDId:e13 not found")
    else:
        yield from row_stuck_forced(stuck)


m.run(main_steps, limit=1500.0, level="/Game/Maps/TownLevel",
      results="t008_locks_test_results.txt")
