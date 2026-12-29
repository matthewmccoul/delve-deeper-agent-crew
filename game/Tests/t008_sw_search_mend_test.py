"""t008_sw_search_mend_test.py: T008 piece hidden (sw-search-mend), one short run.
Brief: work/T008/briefs/T008-sw-search-mend.md. Author: development-software-engineer.

Checks, in order:
 1. A warrior with WIS 9 and INT 9 at hid_01 presses F once every 4 s until a find or 25 searches. The DDEVENT search
    line must show chance=21 (35 - 5 WIS - 4 INT - 5 difficulty 1; gods neutral so no searching bonus).
 2. The find says the spot's own line; the picture qa_sw_hid_01_found shows it.
 3. The hero's XP rises by xp.search_found (10) per find.
 4. The stone can be aimed at and taken with E (+2 gold). Picture before and after.
 5. A loot pile, if one is in the level, can be aimed at and taken with E (item count rises).
 6. Save, load: the message log on screen is empty after the load (picture qa_sw_after_load).

Not forced by this script: the walk-by notice roll. It happens on its own when the hero comes within 4 m; the
DDEVENT line with via=notice is logged if it fires. A walk-by find is reported as it happens, not forced.

Run from the crew folder:
    orchestration/unreal_test.sh t008_sw_search_mend_test.py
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

HID_SPOT = "hid_01"
HID_POS = (4575.0, 175.0, 120.0)
STAND_CM = 350.0
MAX_SEARCHES = 25
SEARCH_GAP = 4.0
EXPECT_XP = 10   # rules.json xp.search_found
EXPECT_GOLD = 2  # hidden.json hid_01 contents.gold
WIS, INT = 9, 9
STATS_NOTE = "warrior WIS 9 INT 9 (str 14, dex 9, con 9, cha 9)"


def _mod(v):
    return int(math.floor((v - 10) / 2.0))


# rules.json search: base 35, per_wis_mod 5, per_int_mod 4, per_level_above_1 2 (level 1: 0), thief 0 (warrior),
# difficulty_penalty 5 x difficulty 1 (hid_01)
CHANCE = 35 + 5 * _mod(WIS) + 4 * _mod(INT) + 0 - 5 * 1


def _xp():
    s = m.store()
    c = m.ret(m.call(s, "get_character", m.HERO["id"])) if s is not None else None
    if c is None:
        return None
    total = 0
    for cp in c.get_editor_property("classes"):
        total += cp.get_editor_property("xp")
    return total


def _heal():
    return m.call(m.store(), "heal_character", m.HERO["id"], 999)


def _stand_facing_spot():
    hx, hy, hz = HID_POS
    m.stand_at_point(unreal.Vector(hx, hy, hz), STAND_CM)
    loc = m.pawn().get_actor_location()
    d = math.hypot(loc.x - hx, loc.y - hy) / 100.0
    yaw = math.degrees(math.atan2(hy - loc.y, hx - loc.x))
    c = m.controller()
    if c is not None:
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    return d


def _focus_name():
    p = m.pawn()
    f = m.ret(m.call(p, "GetFocus")) if p is not None else None
    return f.get_name() if f is not None else "none"


def _aim_and_take(obj, label):
    """Stand in front of obj, sweep the view pitch until the pawn focuses it, press E. Returns (focused_at, events)."""
    yield from m.stand_in_front(obj, 150.0)
    yield 0.4
    c = m.controller()
    yaw = c.get_control_rotation().yaw if c else 0.0
    focused_at, seen = None, []
    for pitch in range(-60, 31, 5):
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=float(pitch), yaw=yaw))
        yield 0.3
        fn = _focus_name()
        seen.append("%d:%s" % (pitch, fn))
        if fn == obj.get_name():
            focused_at = pitch
            break
    m.say(label + " focus", "PASS" if focused_at is not None else "FAIL",
          "first pitch with focus on %s: %s; sweep %s" % (obj.get_name(), focused_at, " ".join(seen)))
    yield from m.take_picture("qa_sw_" + label.replace(" ", "_") + "_before")
    return focused_at


def _start_warrior():
    ok = yield from m.start_hero("warrior", "Brann")
    m.say("chance", "INFO", "search chance on hid_01 = %d%% (35 base; WIS 9 mod %d x5; INT 9 mod %d x4; level 1; "
          "difficulty 1 x5; gods neutral)" % (CHANCE, _mod(WIS), _mod(INT)))
    return ok


def main_steps():
    ok = yield from _start_warrior()
    if not ok:
        return
    yield from m.read_hero()

    yield from m.go_down()
    yield 3.0
    place = (m._hero_now() or {}).get("place")
    m.say("go down", "PASS" if "DUNGEON" in str(place) else "FAIL", "place now '%s'" % place)
    _heal()

    d = _stand_facing_spot()
    yield 0.6
    m.say("stand", "INFO", "pawn %.2f m from %s, facing it; %s" % (d, HID_SPOT, STATS_NOTE))
    if not (3.0 <= d <= 4.0):
        m.say("search", "NOT RUN", "stand distance %.2f m is outside 3 to 4 m" % d)
        return

    # Searches: F once every 4 s, up to 25, stop at the first find. Notice lines from the walk-up are logged too.
    xp0 = _xp()
    m.say("before", "INFO", "xp total %s; gold %s" % (xp0, (m._hero_now() or {}).get("gold")))
    found, misses, finds_total = None, [], 0
    for t in range(1, MAX_SEARCHES + 1):
        _heal()
        off = m._log_offset()
        m.key("F", 0.1)
        yield SEARCH_GAP
        ev = [ln for ln in m._log_since(off, "DDEVENT search") if "LogTemp" in ln]
        hit = [ln for ln in ev if ("hidden=%s found=true" % HID_SPOT) in ln]
        finds_total += len([ln for ln in ev if "found=true" in ln])
        m.say("search %d" % t, "PASS" if hit else "INFO",
              "new lines: %s" % (" | ".join(ev) if ev else "none within %.0f s" % SEARCH_GAP))
        if hit:
            found = hit[0]
            yield from m.take_picture("qa_sw_hid_01_found")
            break
        misses.extend(ev)

    chance_ok = any(("chance=%d " % CHANCE) in ln for ln in misses) or (found is not None and ("chance=%d " % CHANCE) in found)
    m.say("0 chance 21", "PASS" if chance_ok else "FAIL",
          "expected chance=%d on the search lines; lines: %s" % (CHANCE, " | ".join(misses[:3]) or found))
    if found is None:
        m.say("1 found", "FAIL", "%s not found in %d searches at %d%%" % (HID_SPOT, MAX_SEARCHES, CHANCE))
        return
    m.say("1 found log line", "PASS", found)

    yield 0.5
    xp1 = _xp()
    dxp = (xp1 - xp0) if (xp1 is not None and xp0 is not None) else None
    m.say("3 search XP", "PASS" if dxp == EXPECT_XP * finds_total else "FAIL",
          "xp %s -> %s; gain %s, expected %d x %d finds" % (xp0, xp1, dxp, EXPECT_XP, finds_total))

    # Stone: aim, E, +2 gold
    yield 1.0
    stones = m.find_all("DDSearchStone")
    m.say("stone actor", "PASS" if stones else "FAIL", "DDSearchStone actors: %d" % len(stones))
    if not stones:
        return
    stone = m.nearest(stones, unreal.Vector(*HID_POS))
    _heal()
    g0 = (m._hero_now() or {}).get("gold")
    focused = yield from _aim_and_take(stone, "stone")
    off = m._log_offset()
    m.key("E", 0.2)
    yield 1.5
    g1 = (m._hero_now() or {}).get("gold")
    gain = (g1 - g0) if (g1 is not None and g0 is not None) else None
    m.say("4 take stone gold", "PASS" if gain == EXPECT_GOLD else "FAIL",
          "E at pitch %s: gold %s -> %s (gain %s, expected %d)" % (focused, g0, g1, gain, EXPECT_GOLD))
    yield from m.take_picture("qa_sw_stone_after")

    # Loot pile: only if one is in this level
    piles = m.find_all("DDLootPile")
    if not piles:
        m.say("5 loot pile", "NOT RUN", "no DDLootPile actor in this level")
    else:
        pile = m.nearest(piles, m.pawn().get_actor_location())
        n0 = (m._hero_now() or {}).get("pack")
        focused = yield from _aim_and_take(pile, "loot")
        m.key("E", 0.2)
        yield 1.5
        n1 = (m._hero_now() or {}).get("pack")
        m.say("5 take loot pile", "PASS" if (n0 is not None and n1 is not None and n1 > n0) else "FAIL",
              "E at pitch %s: pack %s -> %s" % (focused, n0, n1))
        yield from m.take_picture("qa_sw_loot_after")

    # Save and load: the message log on screen must be empty after the load
    yield from m.save_game(1)
    yield from m.load_game(1)
    yield 1.0
    yield from m.take_picture("qa_sw_after_load")
    m.say("6 log after load", "INFO", "read picture qa_sw_after_load; the message log should hold no lines from before "
          "the load (the Director feed is a separate list and is read off the picture too)")


m.run(main_steps, limit=600.0, level="/Game/Maps/TownLevel", results="t008_sw_search_mend_results.txt")
