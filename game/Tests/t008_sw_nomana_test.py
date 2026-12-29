"""t008_sw_nomana_test (Software Engineer, T008 sw-no-mana): one build, one run.

A Mage (start_hero) walks down to the dungeon if the doorway allows it, then casts Firebolt (quick slot 1, key One)
until mana is below its cost (spells.json: 4), waits out the cast and the cooldown, and presses once more.
Checks:
  - the out_of_mana line is in the editor log as "DDEVENT chest_message Info <line>" after that press, and was not there before it;
  - a picture (dd.shot with the UI) is taken while the line is on screen (Saved/Screenshots/T008/nomana_line*.png);
  - a second press about 0.6 s later adds no line (4-second repeat limit);
  - a third press after about 6 s (wall clock) adds one line again.
Changes no game code and changes no mana or spell rule. Rows: Saved/Screenshots/T008/t008_sw_nomana_test_results.txt."""
import os
import sys
import time

import unreal
try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

LINE = "You reach for the magic and find nothing left in you. Rest, or drink a crystal."
NEEDLE = "DDEVENT chest_message"
FIREBOLT_MANA = 4        # spells.json spell_firebolt "mana"
CAST_WAIT = 2.2          # spells.json cast_s 0.5 + cooldown_s 1.5, with margin
MAX_CASTS = 20
REPEAT_WAIT_WALL = 6.0   # the game's repeat limit is 4 s of world time; 6 s of wall time leaves margin


def mana():
    s = m.store()
    c = m.ret(m.call(s, "get_character", m.HERO["id"]))
    if c is None:
        return None
    try:
        return int(c.get_editor_property("mana"))
    except Exception:  # noqa: BLE001
        return int(c.get_editor_property("Mana"))


def line_lines(off):
    """Log lines written since offset off that carry the out_of_mana line through the chest-message route."""
    return [ln for ln in m._log_since(off, NEEDLE) if LINE in ln and "chest_message Info" in ln]


def start_mage(name="Ash"):
    """A new game and a Mage, placed as the active hero (as m.start_hero, but the id comes from the active hero).
    T008 sw-no-mana, 2026-12-27: the first run's new_character returned no value, so m.start_hero stopped there.
    Returns True when placed."""
    s = None
    waited = 0.0
    while waited < 20.0:
        s = m.store()
        if s is not None:
            break
        yield 0.2
        waited += 0.2
    if s is None:
        m.say("start_hero", "FAIL", "no DDGameStore after 20 s")
        return False
    ok_g, raw_g = m.call(s, "new_game", "T008 mage")
    m.call(s, "set_seed", 7004)
    # T008 sw-no-mana, 2026-12-27: point buy is the sum of (stat - start min 6) and must be <= 27 (rules.json creation_points).
    # m._stats("mage") gives Str 14 + Int 14 + four 9s = 28 points, which the game refuses. Str 9 + Int 14 = 23 points; Mage needs Int 12.
    stats = m._stats("mage")
    stats.set_editor_property("str", 9)
    stats.set_editor_property("int", 14)
    ok_c, raw_c = m.call(s, "new_character", name, "f", m._look(),
                         unreal.DDAlign.NEUTRAL, "mage", stats, "human")
    yield 0.6
    ok_a, act = m.call(s, "get_active_character_id")
    cid = str(m._unpack(act)) if ok_a else ""
    if not cid or cid == "None":
        m.say("start_hero", "FAIL", "new_character returned %r; active id %r; new_game ok=%r raw=%r"
              % (raw_c, act, ok_g, raw_g))
        return False
    m.HERO["id"], m.HERO["name"] = cid, name
    yield 0.4
    placed, pmsg = m.apply_active()
    yield 0.6
    if not placed:
        m.say("start_hero", "FAIL", "debug_apply_active_character: %s" % pmsg)
        return False
    m.say("start_hero", "PASS", "Mage %s id=%s placed by ApplyActiveCharacter (new_character returned %r)" % (name, cid, raw_c))
    return True


def main_steps():
    ok = yield from start_mage("Ash")
    if not ok:
        m.say("start", "FAIL", "no Mage started; see start_hero row")
        return
    yield 1.0
    down = yield from m.go_down()
    m.say("go_down", "PASS" if down else "NOT RUN", "walk to the dungeon before the casts: %s (if not, the casts run in town and the line goes to the town feed)" % down)
    yield 1.0

    m0 = mana()
    m.say("mana_start", "PASS" if m0 is not None else "FAIL", "mana before the casts: %s" % m0)
    if m0 is None:
        return

    off_loop = m._log_offset()
    casts, stuck = 0, 0
    while True:
        mp = mana()
        if mp is None or mp < FIREBOLT_MANA or casts >= MAX_CASTS:
            break
        m.key("One", 0.1)
        casts += 1
        yield CAST_WAIT
        mn = mana()
        if mn is not None and mp is not None and mn >= mp:
            stuck += 1  # the press did nothing: at most two in a row before the loop gives up
            if stuck >= 2:
                break
        else:
            stuck = 0
    left = mana()
    m.say("casts", "PASS" if casts > 0 and left is not None and left < FIREBOLT_MANA else "FAIL",
          "%d Firebolt presses; mana %s -> %s (Firebolt costs %d); stuck presses %d" % (casts, m0, left, FIREBOLT_MANA, stuck))
    before = line_lines(off_loop)
    m.say("line_before_last_press", "PASS" if not before else "FAIL",
          "out_of_mana line in the log before the last press: %d" % len(before))

    # The last press: mana is below the cost. Wait out the last cooldown first, so the refusal is not a cooldown refusal.
    yield CAST_WAIT
    off1 = m._log_offset()
    m.key("One", 0.1)
    yield 0.3
    shown1 = line_lines(off1)
    t0 = time.monotonic()
    m.say("press_no_mana", "PASS" if len(shown1) == 1 else "FAIL",
          "press with mana %s: out_of_mana line written to the log %d time(s): %s" % (mana(), len(shown1), shown1[:1]))

    # A second press at once: no new line (4-second repeat limit).
    yield 0.6
    off2 = m._log_offset()
    m.key("One", 0.1)
    yield 0.3
    shown2 = line_lines(off2)
    m.say("press_repeat_within_4s", "PASS" if not shown2 else "FAIL",
          "second press about 0.9 s later: new out_of_mana lines %d (expect 0)" % len(shown2))

    # The picture, while the line is on screen (about 1 s after the first press).
    yield from m.shot_ui("nomana_line")
    m.say("picture", "INFO", "picture taken with dd.shot (UI) after the first press; see Saved/Screenshots/T008/nomana_line*.png")

    # A press after the repeat limit: a new line.
    while time.monotonic() - t0 < REPEAT_WAIT_WALL:
        yield 0.2
    off3 = m._log_offset()
    m.key("One", 0.1)
    yield 0.3
    shown3 = line_lines(off3)
    m.say("press_after_repeat_limit", "PASS" if len(shown3) == 1 else "FAIL",
          "press about %.1f s (wall) after the first: out_of_mana lines %d (expect 1)" % (time.monotonic() - t0, len(shown3)))
    yield 0.5


m.run(main_steps, hold=240, limit=600.0, level="/Game/Maps/TownLevel", results="t008_sw_nomana_test_results.txt")
