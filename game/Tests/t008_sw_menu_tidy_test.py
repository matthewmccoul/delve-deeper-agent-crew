"""t008_sw_menu_tidy_test.py: T008 job sw-menu-tidy-1 (piece: whole-game).

Three menu fixes, looked at in pictures:
  1. Creation page Back: hidden with no hero and no saved game; with saves but no hero it opens Save & Load;
     with a hero it closes to the game (as before).
  2. The tab column (Character ... Quit to desktop) is sized to its longest label, so no label is cut off.
  3. The race line on the creation page (the "good at" line under Race) wraps inside its column.

Only buttons are pressed (dd.click, by the words on the button). Save folders are not touched.
The state on disk is read and reported, not changed. Escape is not pressed (it ends the play session);
open_pause() stands in for it.

Pictures: dd.shot via shot_ui (window, menus included). Judge them by looking at them.
A 1280 x 720 picture is NOT RUN here (the window size is not changed by this test).
The Back rule with NO saves and NO hero needs a fresh disk; it is NOT RUN unless the disk has no saves.

Run from the crew folder:
    orchestration/unreal_test.sh t008_sw_menu_tidy_test.py
Rows go to Saved/Screenshots/T008/t008_sw_menu_tidy_test_results.txt.
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m


def menu():
    for x in unreal.ObjectIterator(unreal.DDMenu):
        if x is not None and not x.get_name().startswith("Default__"):
            return x
    return None


def is_open():
    mn = menu()
    return bool(m.ret(m.call(mn, "is_open"))) if mn is not None else False


def cur_page():
    mn = menu()
    return str(m.ret(m.call(mn, "current_page"))) if mn is not None else ""


def page():
    return "open=%s page=%s" % (is_open(), cur_page())


def press(label, row, before, wait=0.8):
    """Click a button by its words. PASS only if the menu state changed; the log lines are shown as evidence."""
    off = m._log_offset()
    m.click(label)
    yield wait
    lines = m._log_since(off, "dd.click")
    after = page()
    changed = after != before
    m.say(row, "PASS" if changed else "INFO",
          "click \"%s\": before %s | after %s | log %s" % (label, before, after, " || ".join(lines)[:300] or "none"))
    return changed


def main_steps():
    s = None
    waited = 0.0
    while waited < 20.0:
        s = m.store()
        if s is not None:
            break
        yield 0.5
        waited += 0.5
    yield 4.0
    mn = menu()
    games = m.ret(m.call(s, "list_games")) or []
    m.say("S0 start state", "INFO", "has_game=%s saved games on disk=%d | %s"
          % (m.ret(m.call(s, "has_game")), len(games), page()))
    yield from m.shot_ui("s0_start")

    # 1. Back on the creation page (only if the start shows it).
    if is_open() and cur_page() == "creation":
        yield from m.shot_ui("s1_creation_before_back")
        yield from press("Back", "S1 Back on creation", page())
        m.say("S1 after Back", "INFO", "has_game=%s saved games=%d | %s"
              % (m.ret(m.call(s, "has_game")), len(games), page()))
        yield from m.shot_ui("s1_after_back")
    else:
        m.say("S1 Back on creation", "NOT RUN", "start page is not creation (%s); see the start state" % page())

    # 2. The pause menu: the tab column.
    if not is_open():
        m.call(mn, "open_pause")
        yield 0.8
    m.say("S2 pause menu open", "PASS" if is_open() else "FAIL", page())
    yield from m.shot_ui("s2_pause_tabs")

    # 3. Save & Load and Pack & Equipment, to see the tab column beside each body.
    yield from press("Save & Load", "S3 Save & Load", page())
    yield from m.shot_ui("s3_save_page")
    yield from press("Pack & Equipment", "S4 Pack & Equipment", page())
    yield from m.shot_ui("s4_pack_page")

    # 4. The creation page (for the race line), opened from the menu when it is not already open.
    if not (is_open() and cur_page() == "creation"):
        m.call(mn, "open", "creation")
        yield 1.2
    m.say("S5 creation page open", "PASS" if (is_open() and cur_page() == "creation") else "FAIL", page())
    yield from m.shot_ui("s5_creation_race_line")

    # 5b. Back on the creation page, with no hero: saves exist on disk, so Back must go to Save & Load.
    hero = m.ret(m.call(s, "has_game"))
    if is_open() and cur_page() == "creation" and len(games) > 0 and not hero:
        yield from press("Back", "S5b Back on creation (no hero, saves exist)", page())
        m.say("S5b expectation", "PASS" if cur_page() == "save" else "FAIL",
              "Back with saves and no hero should open save; page now %s" % cur_page())
        yield from m.shot_ui("s5b_after_back_to_save")
    else:
        m.say("S5b Back on creation", "NOT RUN", "not in the no-hero, saves-exist state (has_game=%s saves=%d page=%s)"
              % (hero, len(games), page()))

    # Close the menu again (not Escape).
    if is_open():
        m.call(mn, "close")
        yield 0.5
    m.say("S6 menu closed at the end", "INFO", page())


m.run(main_steps, limit=240.0, level="/Game/Maps/TownLevel", results="t008_sw_menu_tidy_test_results.txt")
