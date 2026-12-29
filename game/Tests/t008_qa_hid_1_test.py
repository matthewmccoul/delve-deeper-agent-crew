"""t008_qa_hid_1_test.py: T008 piece hidden, QA run qa-hid-1. Brief: work/T008/briefs/T008-qa-hid-1.md.
Author: development-qa-tester. Based on t008_hid_lines_test.py (step C only).

One thing under test: a hidden place (hid_01) can be found by searching and says its own written line.

Hero: human thief, neutral, point buy STR 6 DEX 12 CON 9 INT 15 WIS 15 CHA 6 (27 points from human start_min 6;
INT and WIS at the human start_max 15; DEX 12 is the thief minimum).
Chance (rules.json "search"): 20 + 5*mod(WIS 15)=10 + 4*mod(INT 15)=8 + 2*(level 1 - 1)=0 + thief 10 - 5*difficulty 1
= 43% per search. 25 misses at 43% has probability 0.57^25 ~ 7.6e-7.

Steps: start hero, go down the doorway, heal, stand 3.5 m from hid_01 facing it, press F once every 4 s (a search
takes 3 s), stop at the first find or after 25 searches. Checks:
 1. editor log has "hidden=hid_01 found=true" (DDEVENT search line);
 2. picture qa_hid_01_found_line shows "A loose stone. A few coins rattle behind it." in the message box;
 3. the hero's XP rose by rules.json xp.search_found (10);
 4. taking the stone (E at the DDSearchStone) adds 2 gold.

Run from the crew folder:
    orchestration/unreal_test.sh t008_qa_hid_1_test.py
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
EXPECT_LINE = "A loose stone. A few coins rattle behind it."
EXPECT_XP = 10   # rules.json xp.search_found
EXPECT_GOLD = 2  # hidden.json hid_01 contents.gold
STATS = {"str": 6, "dex": 12, "con": 9, "int": 15, "wis": 15, "cha": 6}


def _mod(v):
    return int(math.floor((v - 10) / 2.0))


CHANCE = 20 + 5 * _mod(STATS["wis"]) + 4 * _mod(STATS["int"]) + 0 + 10 - 5 * 1


def _xp():
    s = m.store()
    c = m.ret(m.call(s, "get_character", m.HERO["id"])) if s is not None else None
    if c is None:
        return None, ""
    total, parts = 0, []
    for cp in c.get_editor_property("classes"):
        x = cp.get_editor_property("xp")
        total += x
        parts.append("%s:%s" % (cp.get_editor_property("class_id"), x))
    return total, ",".join(parts)


def _focus_name():
    p = m.pawn()
    f = m.ret(m.call(p, "GetFocus")) if p is not None else None
    return f.get_name() if f is not None else "none"


def _heal():
    s = m.store()
    ok, raw = m.call(s, "heal_character", m.HERO["id"], 999)
    return ok, raw


def _start_thief():
    s = None
    waited = 0.0
    while waited < 20.0:
        s = m.store()
        if s is not None:
            break
        yield 0.2
        waited += 0.2
    if s is None:
        return m.say("start_thief", "FAIL", "no DDGameStore after 20 s") and False
    st = unreal.DDStats()
    for k, v in STATS.items():
        st.set_editor_property(k, v)
    m.call(s, "new_game", "T008 qa-hid-1")
    m.call(s, "set_seed", 7004)
    ok_c, raw_c = m.call(s, "new_character", "Wren", "f", m._look(), unreal.DDAlign.NEUTRAL, "thief", st, "human")
    cid = m._unpack(raw_c) if ok_c else None
    yield 0.6
    if not (ok_c and m._flag(raw_c) and m._valid_id(cid)):
        return m.say("start_thief", "FAIL", "new_character refused: ok=%r raw=%r" % (ok_c, raw_c)) and False
    m.HERO["id"], m.HERO["name"] = cid, "Wren"
    yield 0.4
    placed, pmsg = m.apply_active()
    yield 0.6
    if not placed:
        return m.say("start_thief", "FAIL", "apply_active: %s" % pmsg) and False
    return m.say("start_thief", "PASS", "thief Wren id=%s stats %s" % (cid, STATS)) and True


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


def main_steps():
    ok = yield from _start_thief()
    if not ok:
        return
    m.say("chance", "INFO", "search chance on hid_01 = %d%% (20 + 5*%d WIS + 4*%d INT + 0 level + 10 thief - 5*1 difficulty)"
          % (CHANCE, _mod(STATS["wis"]), _mod(STATS["int"])))
    yield from m.read_hero()

    yield from m.go_down()
    yield 3.0  # let the floor's actors appear
    place = (m._hero_now() or {}).get("place")
    m.say("go down", "PASS" if "DUNGEON" in str(place) else "FAIL", "place now '%s'" % place)
    hok, hraw = _heal()
    m.say("heal", "INFO", "heal_character ok=%s raw=%r hp now %s" % (hok, hraw, (m._hero_now() or {}).get("hp")))

    d = _stand_facing_spot()
    yield 0.6
    m.say("stand", "INFO", "pawn %.2f m from %s, facing it" % (d, HID_SPOT))
    if not (3.0 <= d <= 4.0):
        m.say("search", "NOT RUN", "stand distance %.2f m is outside 3 to 4 m" % d)
        return

    xp0, xp0s = _xp()
    gold0 = (m._hero_now() or {}).get("gold")
    m.say("before", "INFO", "xp total %s (%s); gold %s" % (xp0, xp0s, gold0))

    found, misses = None, []
    for t in range(1, MAX_SEARCHES + 1):
        _heal()
        off = m._log_offset()
        m.key("F", 0.1)
        yield SEARCH_GAP
        ev = [ln for ln in m._log_since(off, "DDEVENT search") if "LogTemp" in ln]
        hit = [ln for ln in ev if ("hidden=%s found=true" % HID_SPOT) in ln]
        finds = len([ln for ln in ev if "found=true" in ln])
        m.say("search %d" % t, "PASS" if hit else "INFO",
              "new search lines: %s" % (" | ".join(ev) if ev else "none within %.0f s" % SEARCH_GAP))
        if hit:
            found = hit[0]
            yield from m.take_picture("qa_hid_01_found_line")
            break
        misses.extend(ev)

    if found is None:
        m.say("1 found log line", "FAIL", "%s not found in %d searches at %d%% each; lines: %s"
              % (HID_SPOT, MAX_SEARCHES, CHANCE, " | ".join(misses)))
        return
    m.say("1 found log line", "PASS", found)
    m.say("2 message box line", "INFO", "read picture qa_hid_01_found_line; expect '%s'" % EXPECT_LINE)

    yield 0.5
    xp1, xp1s = _xp()
    dxp = (xp1 - xp0) if (xp1 is not None and xp0 is not None) else None
    # One search rolls every unfound place within 400 cm (DDSearch.cpp FinishSearch); hid_02 is near, so a search can
    # find two. Each find gives xp.search_found.
    m.say("3 search XP", "PASS" if dxp == EXPECT_XP * finds else "FAIL",
          "xp %s -> %s (%s); gain %s, expected %d x %d finds" % (xp0, xp1, xp1s, dxp, EXPECT_XP, finds))

    # ---- take the stone
    yield 1.0
    stones = m.find_all("DDSearchStone")
    m.say("stone actor", "PASS" if stones else "FAIL", "DDSearchStone actors: %d" % len(stones))
    if not stones:
        return
    stone = m.nearest(stones, unreal.Vector(*HID_POS))
    sl = stone.get_actor_location()
    m.say("stone where", "INFO", "%s at (%.0f, %.0f, %.0f); prompt %s"
          % (stone.get_name(), sl.x, sl.y, sl.z, m._prompt_of(stone)))
    _heal()
    g0 = (m._hero_now() or {}).get("gold")
    yield from m.stand_in_front(stone, 150.0)
    yield 0.4
    p = m.pawn()
    c = m.controller()
    pl = p.get_actor_location()
    aim = m.ret(m.call(p, "GetLookAimPoint", stone))
    m.say("aim diag", "INFO", "pawn (%.0f, %.0f, %.0f); GetLookAimPoint %s; control %s; focus %s"
          % (pl.x, pl.y, pl.z, aim, c.get_control_rotation() if c else None, _focus_name()))
    # A player looks up and down until the stone's prompt shows. Tilt the view from -60 to +30 degrees, keep the yaw
    # stand_in_front set, and stop at the first pitch where the pawn's own focus (GetFocus) is the stone.
    yaw = c.get_control_rotation().yaw if c else 0.0
    focused_at = None
    seen = []
    for pitch in range(-60, 31, 5):
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=float(pitch), yaw=yaw))
        yield 0.3
        fn = _focus_name()
        seen.append("%d:%s" % (pitch, fn))
        if fn == stone.get_name():
            focused_at = pitch
            break
    m.say("focus stone", "PASS" if focused_at is not None else "FAIL",
          "first pitch with focus on the stone: %s; sweep %s" % (focused_at, " ".join(seen)))
    yield from m.take_picture("qa_hid_01_before_take")
    off = m._log_offset()
    m.key("E", 0.2)
    yield 1.5
    g1 = (m._hero_now() or {}).get("gold")
    ev = [ln for ln in m._log_since(off, "DDEVENT") if "LogTemp" in ln]
    gain = (g1 - g0) if (g1 is not None and g0 is not None) else None
    m.say("4 take stone gold", "PASS" if gain == EXPECT_GOLD else "FAIL",
          "E at pitch %s: gold %s -> %s (gain %s, expected %d); events: %s"
          % (focused_at, g0, g1, gain, EXPECT_GOLD, " | ".join(ev[-4:])))
    yield from m.take_picture("qa_hid_01_after_take")
    if gain != EXPECT_GOLD:
        # Diagnosis only, not the player's take: the store's own take, to split a focus fault from a store fault.
        s = m.store()
        ok_t, raw_t = m.call(s, "take_hidden", m.HERO["id"], HID_SPOT)
        yield 0.5
        g2 = (m._hero_now() or {}).get("gold")
        m.say("diag store take_hidden", "INFO", "take_hidden ok=%s raw=%r; gold %s -> %s" % (ok_t, raw_t, g1, g2))


m.run(main_steps, limit=600.0, level="/Game/Maps/TownLevel", results="t008_qa_hid_1_results.txt")
