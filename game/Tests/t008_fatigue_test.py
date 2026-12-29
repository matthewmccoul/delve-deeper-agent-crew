"""t008_fatigue_test.py: T008 piece sw-fatigue (work/T008/design/fatigue-rules.md, v1, team PROPOSAL).

One warrior "Ada" (seed 7004, via dd_moves.start_hero).

Mended by development-qa-tester for T008-qa-fatigue (2026-12-27; the t008-test-scripts note lets QA mend test scripts).
The engineer's first four steps (town clock, dungeon clock and HUD readout, fight end +3, save and load) were seen
working in run test_t008_fatigue_test_20261227T082537Z; the brief says not to test them again, so SKIP_SEEN skips them.
The rest loop no longer stops on an ambush, and the run no longer ends before the inn.

Fatigue has no test setter, so a value is put in by editing the hero's save (slot 9, plain JSON, "fatigue" key of the
hero in "characters") and loading it back. That route is the brief's own ("write a high fatigue into the hero's save,
load it").

Checks, in this order:
 A. Dungeon rest, ambushed: fatigue stays, the day still passes.     (fatigue set to 40 before each try)
 B. Dungeon rest, not ambushed: fatigue goes to 0, the day passes.
 C. Weary: fatigue 70 loaded from the save; picture weary_hud (HP line should end "Weary"); "growing weary" log line
    looked for; swing gaps measured from the hero's hit/miss DDEVENT lines at 70 against 0.
 D. Revival: fatigue 50, hero dies, Wait, body comes home, healer revives: fatigue 0.
 E. Inn rest: fatigue 45 in town, inn rest: fatigue 0.

Run from the crew folder:
    orchestration/unreal_test.sh t008_fatigue_test.py
Rows go to t008_fatigue_test_results.txt in the Screenshots/T008 folder.
"""

import json
import os
import re
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

SKIP_SEEN = True       # clock, fight end and save/load were seen working (brief: do not test them again)
TOWN_WAIT = 65.0
DUNGEON_WAIT = 65.0
SAVE_WAIT = 40.0
FIGHT_RANGE = 3000.0
FIGHT_LIMIT = 60.0
REST_ATTEMPTS = 10     # tries until both an ambushed and a good night are seen (ambush 25 %)
PLACED = "into hero room"
TAG = "[T008 ambush]"
ROOM_STEP_CM = 2 * 800.0
SLOT = 9               # save slot edited by _set_fat
SWING_BURST = 9.0      # seconds of fast clicking per measurement
TS = re.compile(r"\[(\d{4})\.(\d\d)\.(\d\d)-(\d\d)\.(\d\d)\.(\d\d):(\d{3})\]")

ROOM = {"loc": None}


def _fat():
    c = m.ret(m.call(m.store(), "get_character", m.HERO["id"]))
    if c is None:
        return None
    return int(c.get_editor_property("fatigue"))


def _char():
    return m.ret(m.call(m.store(), "get_character", m.HERO["id"]))


def _day():
    return (m._hero_now() or {}).get("day")


def _heal():
    m.call(m.store(), "heal_character", m.HERO["id"], 999)


def _live_creature_near(rng=FIGHT_RANGE):
    p = m.pawn()
    if p is None:
        return None
    here = p.get_actor_location()
    near = []
    for c in m.find_all("DDSceneCreature"):
        if m.ret(m.call(c, "is_dead")) is True:
            continue
        if m.dist2(c.get_actor_location(), here) <= rng:
            near.append(c)
    return m.nearest(near, here) if near else None


def _to_room():
    p = m.pawn()
    if p is None:
        return None
    v = p.get_actor_location()
    p.set_actor_location(unreal.Vector(v.x, v.y + ROOM_STEP_CM, v.z), False, False)
    yield 0.6
    return (m._hero_now() or {}).get("place")


def _save_path():
    g = m.ret(m.call(m.store(), "get_current_game"))
    gid = str(g.get_editor_property("id")) if g is not None else ""
    base = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
    return os.path.join(base, "SaveGames", "DD", gid, "debug_%d" % SLOT)


def _set_fat(value, gold=None):
    """Save to slot 9, write fatigue (and gold) for the hero into the save's JSON, load it back.
    Returns (fatigue read back from the store, note)."""
    yield from m.save_game(SLOT)
    path = _save_path()
    try:
        with open(path, "rb") as f:
            raw = f.read()
        bom = raw.startswith(b"\xef\xbb\xbf")
        data = json.loads(raw.decode("utf-8-sig"))
        hit = 0
        for ch in data.get("characters", []):
            if str(ch.get("id")) == str(m.HERO["id"]):
                ch["fatigue"] = int(value)
                if gold is not None:
                    ch["gold"] = int(gold)
                hit += 1
        if hit != 1:
            return None, "hero id %s found %d times in %s" % (m.HERO["id"], hit, path)
        out = json.dumps(data, ensure_ascii=False, indent=1).encode("utf-8")
        with open(path, "wb") as f:
            f.write((b"\xef\xbb\xbf" if bom else b"") + out)
    except Exception as e:  # noqa: BLE001
        return None, "save edit failed: %s (%s)" % (e, path)
    yield from m.load_game(SLOT)
    yield 0.5
    p = m.pawn()
    if ROOM["loc"] is not None and p is not None and "DUNGEON" in str((m._hero_now() or {}).get("place", "")).upper():
        if m.dist2(p.get_actor_location(), ROOM["loc"]) > 300.0:
            p.set_actor_location(ROOM["loc"], False, False)
            yield 0.4
    _heal()
    yield 0.3
    return _fat(), "save edit %s -> fatigue %s%s" % (os.path.basename(path), value,
                                                     "" if gold is None else ", gold %s" % gold)


def _stamp(line):
    t = TS.search(line)
    if not t:
        return None
    y, mo, d, h, mi, s, ms = (int(x) for x in t.groups())
    return ((d * 24 + h) * 60 + mi) * 60 + s + ms / 1000.0


def _rest_once():
    """One dungeon rest through the rest page (Z, Yes). Returns (outcome, route, lines).
    outcome: 'ambushed', 'rested', or None. route: 'page' or 'store' (store call when the page would not open)."""
    _heal()
    yield 0.4
    off = m._log_offset()
    m.key("Z", 0.2)
    yield 1.0
    m.click("Yes")
    lines = []
    waited = 0.0
    while waited < 3.0:
        yield 0.25
        waited += 0.25
        lines = m._log_since(off, "DDEVENT rest ")
        if lines:
            break
    route = "page"
    if not lines:
        # The page did not open (a creature is hunting: rest.hunted) or Yes was not pressed: same store call the
        # page's Yes button makes (DDMenuShop.cpp:977), so the rest rule itself is still tested.
        hunted = m._log_since(off, "chest_message")
        m.call(m.store(), "dungeon_rest", m.HERO["id"], False)
        route = "store (page did not answer; messages: %s)" % (hunted[-1][-80:] if hunted else "none")
        yield 0.8
        lines = m._log_since(off, "DDEVENT rest ")
    yield 3.0
    tag = m._log_since(off, TAG)
    text = " ".join(lines)
    outcome = "ambushed" if "rest ambushed" in text else ("rested" if "rest dungeon" in text else None)
    if outcome == "rested" or outcome is None:
        m.click("Continue")
        yield 0.8
    return outcome, route, lines + tag[:1]


def _swing_gaps(seconds):
    """Click the swing key fast at the nearest live creature for `seconds`; return (gaps, swings, creature names)."""
    name = str(m.HERO["name"])
    off = m._log_offset()
    names = []
    t = 0.0
    cr = None
    while t < seconds:
        if cr is None or m.ret(m.call(cr, "is_dead")) is True:
            cr = _live_creature_near()
            if cr is None:
                break
            names.append(cr.get_name())
            m.stand_at(cr, 120.0)
            yield 0.3
            t += 0.3
        _heal()
        m.key("LeftMouseButton", 0.05)
        yield 0.1
        t += 0.1
    yield 1.2
    lines = [ln for ln in m._log_since(off, "DDEVENT ")
             if (" %s swings at " % name) in ln or (" %s hits " % name) in ln]
    stamps = [s for s in (_stamp(ln) for ln in lines) if s is not None]
    gaps = [round(b - a, 3) for a, b in zip(stamps, stamps[1:]) if 0.0 < b - a < 2.5]
    return gaps, len(stamps), names


def _median(xs):
    if not xs:
        return None
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 else round((s[n // 2 - 1] + s[n // 2]) / 2.0, 3)


def _seen_steps():
    """The engineer's steps 1-4, seen working in run test_t008_fatigue_test_20261227T082537Z. Skipped by SKIP_SEEN."""
    f0 = _fat()
    yield TOWN_WAIT
    f1 = _fat()
    m.say("town clock", "PASS" if (f0 is not None and f1 == f0) else "FAIL", "fatigue %s -> %s" % (f0, f1))


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 1.0
    if not SKIP_SEEN:
        yield from _seen_steps()

    went = yield from m.go_down()
    yield 3.0
    if not went:
        m.say("enter dungeon", "FAIL", "could not walk into the dungeon from town")
        return
    place = yield from _to_room()
    p = m.pawn()
    ROOM["loc"] = p.get_actor_location() if p is not None else None
    m.say("setup", "INFO", "hero in the dungeon, place %s, room location %s; clock/fight/save steps skipped (seen)"
          % (place, ROOM["loc"]))

    # A and B. Dungeon rests until both outcomes are seen.
    seen = {"ambushed": False, "rested": False}
    for n in range(REST_ATTEMPTS):
        if seen["ambushed"] and seen["rested"]:
            break
        b, note = yield from _set_fat(40)
        d0 = _day()
        outcome, route, lines = yield from _rest_once()
        a = _fat()
        d1 = _day()
        day_ok = d0 is not None and d1 is not None and d1 == d0 + 1
        info = "try %d via %s: fatigue %s -> %s, day %s -> %s; %s; log: %s" % (
            n + 1, route, b, a, d0, d1, note, " || ".join(ln[-110:] for ln in lines))
        if outcome == "ambushed" and not seen["ambushed"]:
            seen["ambushed"] = True
            m.say("ambushed rest keeps fatigue", "PASS" if (b == 40 and a == 40 and day_ok) else "FAIL",
                  info + " (rule: an ambushed rest keeps fatigue and the day still passes)")
            # The ambush creatures are hunting; use them now for the Weary swing timing (C), then go on resting.
            yield from _weary_steps()
        elif outcome == "rested" and not seen["rested"]:
            seen["rested"] = True
            m.say("good dungeon rest clears fatigue", "PASS" if (b == 40 and a == 0 and day_ok) else "FAIL",
                  info + " (rule: a Rested dungeon rest sets fatigue to 0; the day passes)")
        elif outcome is None:
            m.say("dungeon rest try", "INFO", "no rest line: " + info)
        else:
            m.say("dungeon rest try", "INFO", "outcome %s seen again: %s" % (outcome, info))
    for k, row in (("ambushed", "ambushed rest keeps fatigue"), ("rested", "good dungeon rest clears fatigue")):
        if not seen[k]:
            m.say(row, "NOT RUN", "no %s outcome in %d tries" % (k, REST_ATTEMPTS))
    if not seen["ambushed"]:
        yield from _weary_steps()

    # D. Revival.
    yield from _revival_steps()

    # E. Inn.
    yield from _inn_steps()
    m.say("summary", "INFO", "all steps ran; read the rows above")


WEARY = {"done": False}


def _weary_steps():
    if WEARY["done"]:
        return
    WEARY["done"] = True
    log_off = m._log_offset()
    f, note = yield from _set_fat(70)
    yield 1.0
    yield from m.take_picture("weary_hud")
    words = m._log_since(log_off, "growing weary")
    m.say("weary hud", "INFO",
          "fatigue %s after load (%s); picture weary_hud: the HP line should end 'Weary' (read by eye); "
          "'growing weary' log lines since the load: %d %s"
          % (f, note, len(words), words[:1]))
    if _live_creature_near() is None:
        m.say("weary slower swing", "NOT RUN", "no live creature within 30 m to swing at")
        return
    g_w, n_w, who_w = yield from _swing_gaps(SWING_BURST)
    f2, note2 = yield from _set_fat(0)
    yield 0.5
    if _live_creature_near() is None:
        m.say("weary slower swing", "NOT RUN",
              "weary gaps %s (swings %d, at %s); no live creature left for the fresh measurement" % (g_w, n_w, who_w))
        return
    g_n, n_n, who_n = yield from _swing_gaps(SWING_BURST)
    mw, mn = _median(g_w), _median(g_n)
    lo_w, lo_n = (min(g_w) if g_w else None), (min(g_n) if g_n else None)
    ok = mw is not None and mn is not None and mw > mn and len(g_w) >= 3 and len(g_n) >= 3
    ratio = round(mw / mn, 3) if ok and mn else None
    m.say("weary slower swing", "PASS" if ok and ratio and ratio >= 1.1 else ("FAIL" if (mw and mn) else "NOT RUN"),
          "fatigue 70: %d swings, gaps %s (median %s, min %s) at %s | fatigue %s: %d swings, gaps %s (median %s, min %s) "
          "at %s | ratio %s (rule: x1.25 at >= 60)" % (n_w, g_w, mw, lo_w, who_w, f2, n_n, g_n, mn, lo_n, who_n, ratio))


def _revival_steps():
    s = m.store()
    hid = m.HERO["id"]
    f, note = yield from _set_fat(50, gold=500)
    m.call(s, "set_seed", 7010)
    off = m._log_offset()
    m.call(s, "apply_death", hid)
    yield 2.0
    c = _char()
    try:
        dead = bool(c.get_editor_property("dead"))
    except Exception:  # noqa: BLE001
        dead = None
    f_dead = _fat()
    r = m.call(s, "choose_wait", hid)
    yield 2.0
    lines = m._log_since(off, "DDEVENT wait")
    c = _char()
    try:
        dead2 = bool(c.get_editor_property("dead"))
    except Exception:  # noqa: BLE001
        dead2 = None
    f_after = _fat()
    place = (m._hero_now() or {}).get("place")
    woke = any("wait_woke" in ln for ln in lines)
    ok = woke and dead2 is False and f_after == 0
    m.say("revival clears fatigue", "PASS" if ok else ("FAIL" if woke else "NOT RUN"),
          "before death fatigue %s (%s); dead=%s fatigue %s; choose_wait -> %s; after: dead=%s fatigue %s place %s; "
          "log: %s (rule: revival sets fatigue to 0)"
          % (f, note, dead, f_dead, r, dead2, f_after, place, " || ".join(ln[-120:] for ln in lines)))
    yield 1.0
    yield from m.take_picture("after_revival")


def _inn_steps():
    hid = m.HERO["id"]
    place = str((m._hero_now() or {}).get("place", ""))
    if "TOWN" not in place.upper():
        m.say("inn rest clears fatigue", "NOT RUN", "hero not in town after revival (place %s)" % place)
        return
    ROOM["loc"] = None
    f, note = yield from _set_fat(45, gold=500)
    yield from m.rest_at_inn()
    f_inn = _fat()
    m.say("inn rest clears fatigue", "PASS" if (f == 45 and f_inn == 0) else "FAIL",
          "before inn rest %s (%s), after %s (rule: an inn rest sets fatigue to 0)" % (f, note, f_inn))


m.run(main_steps, limit=1200.0, level="/Game/Maps/TownLevel", results="t008_fatigue_test_results.txt")
