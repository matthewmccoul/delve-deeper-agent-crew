"""t008_minimap_test.py: the mine map (T008, minimap piece).

A warrior (Rook) rests in town (full HP before the walk: monsters have killed
test heroes), goes down, and the small map is pictured. The hero is walked
into the dungeon's unknown squares: any direction is tried, and the hero is
put back in the dungeon whenever a step takes them out to town.

The known-square count is read from the STORE, not from the logs: each check
saves the game to a debug slot (7, 8, 9) and counts the set bits of the
"map_fog" entry for this floor in that save file. (The logs are shared with
other engineers' editor runs, so they cannot be read by time.)

The count must rise during the walk. N opens the large map (picture). The game
is saved to slot 1 and loaded; the count after the load must not fall. A
second warrior (Brann) is added to the SAME game and goes down the same stairs:
the count must not fall.
Secret doors are not checked by this script (NOT RUN); judge them in the pictures.
The moves come from Tests/dd_moves.py.
"""
import math
import os
import re
import sys

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import dd_moves as m  # noqa: E402

SAVED = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
SAVES = os.path.join(SAVED, "SaveGames", "DD")
FOG_ENTRY = re.compile(r"floor1_map_16\.json:([0-9a-fA-F]*)")
# The grid-to-yaw axis is not confirmed (open ISSUE in DDDemoDirector.cpp), so all eight
# yaws are tried in turn. After a step into town, the sweep goes back down and moves the
# hero into the room again before the next yaw.
YAWS = (180.0, 90.0, -90.0, 0.0, 135.0, -135.0, 45.0, -45.0)
# Cell size is 800 cm (ddsq::Pitch). The hero comes down at the mine mouth (cell 7,0);
# cells 7,1 and 7,2 are known floor (the entry hall). Grid y is world Y (the Director
# takes HeroCell from P.Y), so two cells in +Y put the hero at 7,2.
ROOM_STEP_CM = 2 * 800.0


def place_now():
    h = m._hero_now() or {}
    return str(h.get("place", "")).upper()


def in_dungeon():
    return "DUNGEON" in place_now()


def fog_now(slot):
    """Known squares in the store's fog: save to debug slot, then count the bits in that file.

    Returns -1 when the save file has no fog entry for this floor.
    """
    s = m.store()
    g = m.ret(m.call(s, "get_current_game"))
    gid = g.get_editor_property("id") if g is not None else None
    ok, msg = m.call(s, "debug_save", slot)
    yield 0.8
    if not ok or gid is None:
        return -1
    path = os.path.join(SAVES, str(gid), "debug_%d" % slot)
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return -1
    found = FOG_ENTRY.search(text)
    if not found:
        return -1
    return sum(bin(int(ch, 16)).count("1") for ch in found.group(1))


def to_room(why):
    """Move the hero two cells into the entry hall (7,2), so the walk starts beside unknown squares."""
    p = m.pawn()
    if p is None:
        m.say("to the room", "FAIL", "%s: no pawn" % why)
        return False
    before = p.get_actor_location()
    p.set_actor_location(unreal.Vector(before.x, before.y + ROOM_STEP_CM, before.z), False, False)
    yield 0.6
    after = p.get_actor_location()
    ok = in_dungeon()
    m.say("to the room", "PASS" if ok else "FAIL",
          "%s: +%d cm in Y: %s -> %s; place %s" % (why, ROOM_STEP_CM, before, after, place_now()))
    return ok


def ensure_dungeon(why):
    """Go down if the hero is not in the dungeon, then into the room; say so in a row."""
    if in_dungeon():
        return True
    m.say("back to dungeon", "INFO", "%s: place %s; going down again" % (why, place_now()))
    ok = yield from m.go_down()
    yield 2.0
    if ok:
        ok = yield from to_room(why)
    return ok


def go_up_safe():
    """Walk to town; one retry after a failure (a level change can leave a stale doorway)."""
    for attempt in (1, 2):
        try:
            ok = yield from m.go_up()
        except Exception as e:  # the row says what happened
            m.say("go_up attempt %d" % attempt, "FAIL", "exception: %s" % (e,))
            ok = False
        if ok:
            return True
        yield 3.0
    return False


CHEST_ID_CM = unreal.Vector(5300.0, 635.0, 0.0)   # chest_01 (DemoPlace log, DDChest_0)


def beside_chest(squares, label):
    """Stand on (squares=0), beside (1) or two squares (2) from chest_01; big map picture.

    The hero's arrow is drawn over the map, so this shows whether a known chest
    is still visible when the hero is on or next to its square (sw-map-marks-3).
    """
    chests = m.find_all("DDChest")
    chest = m.nearest(chests, CHEST_ID_CM)
    if chest is None or m.dist2(chest.get_actor_location(), CHEST_ID_CM) > 50.0:
        m.say("beside chest %s" % label, "FAIL",
              "chest_01 not found near X 5300 Y 635; chests in level %d" % len(chests))
        return False
    cl = chest.get_actor_location()
    offsets = [(0, 0)] if squares == 0 else [(0, 1), (0, -1), (1, 0), (-1, 0)]
    placed, where = False, None
    for dx, dy in offsets:
        ok = yield from ensure_dungeon("before beside chest %s" % label)
        if not ok:
            break
        p = m.pawn()
        if p is None:
            break
        pl = p.get_actor_location()
        tgt = unreal.Vector(cl.x + dx * squares * 800.0, cl.y + dy * squares * 800.0, pl.z)
        p.set_actor_location(tgt, False, False)
        yield 1.5                              # settle: the movement component may pull the hero back
        got = p.get_actor_location()
        if m.dist2(got, tgt) <= 100.0 and in_dungeon():
            placed, where = True, (dx, dy)
            break
        m.say("beside chest step", "INFO", "%s: offset %s did not land; now at %s place %s"
              % (label, (dx, dy), got, place_now()))
    if placed:
        c = m.controller()
        if c is not None:
            yaw = 0.0 if squares == 0 else math.degrees(
                math.atan2(cl.y - (cl.y + where[1] * squares * 800.0),
                           cl.x - (cl.x + where[0] * squares * 800.0)))
            c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    yield 1.5                                  # settle before the picture (sw-map-marks-4)
    m.key("N", 0.1)                            # large map
    yield 1.0
    yield from m.take_picture(label)
    m.key("N", 0.1)
    yield 1.5
    p = m.pawn()
    gap = m.dist2(p.get_actor_location(), cl) / 800.0 if p is not None else -1.0
    # The hero must still stand the wanted number of squares away after the settle, not one square less.
    at_place = placed and (squares == 0 or abs(gap - squares) <= 0.25)
    m.say("beside chest %s" % label, "PASS" if at_place else "FAIL",
          "hero %.2f squares from chest_01 (wanted %d) at %s; offset %s; place %s; picture %s.png"
          % (gap, squares, cl, where, place_now(), label))
    return at_place


def main_steps():
    yield from m.start_hero("warrior", "Rook")
    yield from m.rest_at_inn()                 # full HP before the walk
    yield from m.go_down()
    yield 3.0                                  # let the dungeon's things load
    yield from m.take_picture("map_small")
    base = yield from fog_now(7)
    m.say("fog at entry", "PASS" if base > 0 else "FAIL",
          "store fog known %s place %s" % (base, place_now()))
    yield from to_room("walk start")
    base = yield from fog_now(7)               # the walk counts from here
    m.say("fog in the room", "PASS" if base > 0 else "FAIL",
          "store fog known %s place %s" % (base, place_now()))

    # Walk: try each direction; after every step read the store's fog count.
    grew, used, steps, after = False, None, 0, base
    for yaw in YAWS:
        ok = yield from ensure_dungeon("before yaw %s" % yaw)
        if not ok:
            break
        c = m.controller()
        if c is not None:
            c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        yield 0.5
        for _ in range(4):
            m.key("W", 1.0)
            yield 1.4
            steps += 1
            after = yield from fog_now(7)
            if not in_dungeon():
                break
            if after > base:
                grew, used = True, yaw
                break
        if grew:
            break
    if grew:
        for _ in range(3):                     # three more steps in that direction
            if not in_dungeon():
                break
            m.key("W", 1.0)
            yield 1.4
            steps += 1
        after = yield from fog_now(7)
    m.say("walk six steps", "PASS" if grew else "FAIL",
          "store known before %s after %s; yaw used %s; key presses %s; place %s"
          % (base, after, used, steps, place_now()))

    ok = yield from ensure_dungeon("before the large map")
    m.key("N", 0.1)                            # large map
    yield 1.0
    yield from m.take_picture("map_big")
    m.key("N", 0.1)
    yield 0.8

    # sw-map-marks-3: a known chest must show on the big map with the hero on or beside it.
    for k, label in ((0, "map_big_on_chest"), (1, "map_big_beside_chest"), (2, "map_big_two_squares")):
        yield from beside_chest(k, label)

    best = after
    ok = yield from ensure_dungeon("before save")
    yield from m.save_game(1)
    yield from m.load_game(1)
    yield 3.0
    ok = yield from ensure_dungeon("after load")
    yield 2.0
    loaded = yield from fog_now(8)
    m.say("save and load", "PASS" if loaded >= best and best > 0 else "FAIL",
          "store known before save %s; after load %s; place %s" % (best, loaded, place_now()))

    # Second hero in the SAME game: a new character, switched to, and sent down.
    walked = yield from go_up_safe()
    if not walked:
        m.say("second hero", "FAIL", "could not walk back to town; place %s" % place_now())
        return
    s = m.store()
    ok_n, out = m.call(s, "new_character", "Brann", "m", m._look(), unreal.DDAlign.NEUTRAL,
                       "warrior", m._stats("warrior"))
    brann = m._unpack(out) if ok_n else None
    yield 0.6
    if not ok_n or not brann:
        m.say("second hero", "FAIL", "new_character: %s" % (out,))
        return
    m.call(s, "switch_character", brann)
    yield 0.6
    active = m.ret(m.call(s, "get_active_character_id"))
    m.say("second hero active", "PASS" if str(active) == str(brann) else "FAIL",
          "Brann=%s active=%s" % (brann, active))
    m.HERO["id"] = brann
    yield from m.rest_at_inn()
    yield from m.go_down()
    yield 3.0
    second = yield from fog_now(9)
    m.say("second hero, same game", "PASS" if second >= best and best > 0 else "FAIL",
          "store known before %s; second hero (Brann) sees %s; place %s" % (best, second, place_now()))


m.run(main_steps, hold=240, limit=900.0, level="/Game/Maps/TownLevel",
      results="t008_minimap_result.txt")
