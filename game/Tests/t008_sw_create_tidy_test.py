"""t008_sw_create_tidy_test.py: T008 job sw-create-tidy-1 (piece: whole-game), run 1 (the lightscale sweep).

Item 5 measurement, one editor run on the current build:
  palest human (dd.skin 0), darkest human (dd.skin 4) and yeti, each at dd.preview.lightscale 0.1, 0.15 and 0.2.
  Each value is set with the console, the preview is redrawn (dd.preview.redraw), it is given time to settle, then
  a window picture is taken (dd.shot, menus included).
Then the class buttons are pressed (Warrior, Thief) so the class notes can be pictured on the creation page.

Only the creation page is used. No save is touched. Escape is not pressed.
Rows go to Saved/Screenshots/T008/t008_sw_create_tidy_test_results.txt.
Pictures go to Saved/Screenshots/T008/ (names start with sweep_ and class_).

Run from the crew folder:
    orchestration/unreal_test.sh t008_sw_create_tidy_test.py
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m


LIGHT_VALUES = ["0.1", "0.15", "0.2"]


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


def tap(label, row, wait=1.0):
    """Press a button by its words, then log what the console said."""
    off = m._log_offset()
    m.click(label)
    yield wait
    lines = m._log_since(off, "dd.click")
    m.say(row, "INFO", "click \"%s\" | %s | log %s"
          % (label, page(), " || ".join(lines)[:300] or "none"))


def sweep_shot(tag, value):
    """One picture at one lightscale value, after a redraw has had time to settle (RedrawMinSeconds is 3.0)."""
    name = "sweep_%s_ls%s" % (tag, value.replace(".", "p"))
    m.cmd("dd.preview.lightscale %s" % value)
    m.cmd("dd.preview.redraw")
    yield 5.0
    yield from m.shot_ui(name)
    m.say("I5 %s lightscale %s" % (tag, value), "INFO",
          "dd.preview.lightscale %s, dd.preview.redraw, shot %s" % (value, name))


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
    m.say("S0 start", "INFO", "has_game=%s | %s" % (m.ret(m.call(s, "has_game")), page()))

    # Open the creation page (not via Back or Escape).
    if not (is_open() and cur_page() == "creation"):
        m.call(mn, "open", "creation")
        yield 1.5
    ok = is_open() and cur_page() == "creation"
    m.say("S1 creation page open", "PASS" if ok else "FAIL", page())
    if not ok:
        return

    # Human, palest (skin 0) and darkest (skin 4).
    yield from tap("Human", "S2 race Human")
    for skin, tag in [(0, "human_skin0"), (4, "human_skin4")]:
        m.cmd("dd.skin %d" % skin)
        yield 1.0
        m.say("I5 %s" % tag, "INFO", "dd.skin %d set; %s" % (skin, page()))
        for value in LIGHT_VALUES:
            yield from sweep_shot(tag, value)

    # Yeti at the three values.
    yield from tap("Yeti", "S3 race Yeti")
    for value in LIGHT_VALUES:
        yield from sweep_shot("yeti", value)

    # Class notes on the creation page: Warrior (eligible) and Thief (its note is the long one).
    yield from tap("Human", "S4 race Human again")
    yield from tap("Warrior", "S4 class Warrior")
    yield from m.shot_ui("class_warrior_picked_run1")
    yield from tap("Thief", "S5 class Thief")
    yield from m.shot_ui("class_thief_run1")

    m.say("S6 end", "INFO", "sweep done; the lightscale value is left at the last value set (0.2)")


m.run(main_steps, limit=300.0, level="/Game/Maps/TownLevel", results="t008_sw_create_tidy_test_results.txt")
