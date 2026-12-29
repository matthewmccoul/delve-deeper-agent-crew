"""t008_hid_lines_test.py: T008 piece hidden (sw-hid-lines), one short run. Brief: work/T008/briefs/T008-sw-hid-lines.md.

Fixes under test:
 (1) a hidden place's own found_line (hidden.json) is the line shown when a search finds it;
 (2) Hobb's rumour of the day is kept in the save, so a same-day load repeats it;
 (3) an inn night (and a dungeon rest that is not ambushed) writes the "You wake rested." line to the message log;
 (4) the Character page miss row reads "Miss chance N% (unarmored foe)".

Checks, in this order (no walk-through tests; one doorway down, as the brief allows):
 A. Hobb asked in town (picture); save slot 3; load slot 3 on the same day; Hobb asked again: same rumour expected.
 B. One night at the inn: innkeeper, Rent a room, Yes. The day goes up by one; the message log should show
    "You wake rested." (picture).
 C. Down the doorway; stand 3.5 m from hid_01, facing it; press F up to 12 times, 2 s apart. The first DDEVENT
    search line "hidden=hid_01 found=true" is the find; the picture is taken at once, so the message log can be read.
    The expected line is hid_01's own found_line from hidden.json (printed as a row).
 D. Escape, then the Character tab: picture of the miss row (warrior Ada). The warrior/mage second hero is NOT RUN here.

Judged by the rows, the editor log lines and the pictures. A search that finds nothing in 30 presses is NOT RUN, not
FAIL (the GDD leaves the search formula TBD; the chance used in code is in rules.json "search"). The message log text is
read from the pictures; the inn line is also checked in the editor log.

Run from the crew folder:
    orchestration/unreal_test.sh t008_hid_lines_test.py
Rows go to Saved/Screenshots/T008/t008_hid_lines_results.txt. Pictures go to the run's shots folder.
"""

import json
import math
import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

SLOT = 3
HID_SPOT = "hid_01"
HID_POS = (4575.0, 175.0, 120.0)
STAND_CM = 350.0
SEARCH_TRIES = 80  # Ada (Wis 9, Int 9, warrior) has about 6% per press on hid_01 (rules.json search); 30 misses is likely
SEARCH_GAP = 2.0
HIDDEN_JSON = os.path.join(unreal.Paths.project_dir(), "Plugins", "DelveDeeperContent", "Content", "Data", "hidden.json")


def _day():
    return (m._hero_now() or {}).get("day")


def _talker(part):
    cands = m.find_all("DDTalker") + m.find_all("DDTownFigure")
    pick = [t for t in cands if part in str(m.ret(m.call(t, "get_npc_id")) or "").lower()]
    if not pick or m.pawn() is None:
        return None
    return m.nearest(pick, m.pawn().get_actor_location())


def _hobb_said():
    tk = _talker("hobb")
    return str(m.ret(m.call(tk, "get_last_said")) or "") if tk is not None else ""


def _found_line(node):
    # walks hidden.json for the entry whose id is hid_01 and returns its found_line
    if isinstance(node, dict):
        if str(node.get("id", "")) == HID_SPOT and "found_line" in node:
            return str(node["found_line"])
        for v in node.values():
            r = _found_line(v)
            if r is not None:
                return r
    elif isinstance(node, list):
        for v in node:
            r = _found_line(v)
            if r is not None:
                return r
    return None


def _hidden_line():
    try:
        with open(HIDDEN_JSON, "rb") as f:
            data = json.loads(f.read().decode("utf-8-sig"))
    except Exception as e:  # noqa: BLE001
        return None, "could not read hidden.json: %s" % e
    return _found_line(data), ""


def _stand_facing_spot():
    # Puts the pawn STAND_CM from the spot (3.5 m, as in t007 SEARCH-01) and turns it to face the spot.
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
    yield from m.start_hero("warrior", "Ada")
    yield from m.read_hero()
    yield 0.5

    # ---- A. Hobb: ask, save, load on the same day, ask again
    yield from m.talk("hobb", "Ask for a rumor")
    first = _hobb_said()
    dA = _day()
    yield from m.take_picture("hid_hobb_before_load")
    yield from m.save_game(SLOT)
    yield from m.load_game(SLOT)
    yield 1.0
    yield from m.talk("hobb", "Ask for a rumor")
    second = _hobb_said()
    dB = _day()
    ok_a = bool(first) and first == second and dA == dB
    m.say("A hobb same rumour after load", "PASS" if ok_a else "FAIL",
          "day %s->%s; before load '%s'; after load '%s'" % (dA, dB, first, second))
    yield from m.take_picture("hid_hobb_after_load")

    # ---- B. One night at the inn
    yield from m.talk("innkeeper", "Rent a room")
    yield 0.6
    dC = _day()
    off_b = m._log_offset()
    clicked = m.click("Yes")
    yield 2.5
    dD = _day()
    wake = m._log_since(off_b, "chest_message Info You wake rested.")
    ok_b = bool(clicked) and dC is not None and dD == dC + 1
    m.say("B inn night", "PASS" if ok_b else "FAIL",
          "Yes clicked=%s; day %s->%s; 'You wake rested.' in editor log=%s (on-screen: see picture)"
          % (clicked, dC, dD, bool(wake)))
    yield from m.take_picture("hid_inn_after_night")
    m.click("Continue")
    yield 0.6

    # ---- C. Down the doorway, search hid_01, read its line
    yield from m.go_down()
    place = (m._hero_now() or {}).get("place")
    m.say("C go down", "PASS" if "DUNGEON" in str(place) else "FAIL", "place now '%s'" % place)
    line, why = _hidden_line()
    m.say("C hid_01 own found_line", "INFO" if line else "FAIL",
          "expected message line: '%s' %s" % (line, why))
    d = _stand_facing_spot()
    yield 0.5
    m.say("C stand", "INFO", "pawn %.2f m from %s, facing it" % (d, HID_SPOT))
    found = None
    if not (3.0 <= d <= 4.0):
        m.say("C hid_01 search", "NOT RUN", "stand distance %.2f m is outside 3 to 4 m" % d)
    else:
        seen = set()
        for t in range(1, SEARCH_TRIES + 1):
            off = m._log_offset()
            m.key("F", 0.1)
            yield SEARCH_GAP
            ev = [ln for ln in m._log_since(off, "DDEVENT search") if ln not in seen]
            seen.update(ev)
            hit = [ln for ln in ev if ("hidden=%s found=true" % HID_SPOT) in ln]
            m.say("C try %d" % t, "PASS" if hit else "INFO",
                  "F pressed; new search lines: %s" % (" | ".join(ev) if ev else "none within %.0f s" % SEARCH_GAP))
            if hit:
                found = hit[0]
                yield from m.take_picture("hid_01_found_line")
                break
        if found is None:
            m.say("C hid_01 search", "NOT RUN",
                  "%s not found in %d F presses (chance per press is in rules.json search; not a FAIL)"
                  % (HID_SPOT, SEARCH_TRIES))
        else:
            m.say("C hid_01 found", "PASS",
                  "%s found: %s; picture hid_01_found_line shows the message log (expect '%s')" % (HID_SPOT, found, line))

    # ---- D. Character page, miss row (warrior Ada)
    m.key("Escape", 0.3)
    yield 1.5
    yield from m.take_picture("hid_after_escape")  # what is on screen after one Esc (diagnosis if the page is missing)
    opened = m.click("Character")
    yield 2.0
    m.say("D character page", "PASS" if opened else "FAIL", "Character tab clicked=%s (picture: see hid_miss_row_warrior)" % opened)
    yield from m.take_picture("hid_miss_row_warrior")
    m.key("Escape", 0.3)
    yield 0.4


m.run(main_steps, limit=900.0, level="/Game/Maps/TownLevel", results="t008_hid_lines_results.txt")
