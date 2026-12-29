"""t008_sw_create_tidy_test2.py: T008 job sw-create-tidy-1 (piece: whole-game), run 2 (the final pictures).

Closes what run 1 did not reach (run 1 hit its 300 s limit after yeti 0.15):
  (a) yeti at dd.preview.lightscale 0.2 (the last value of the item 5 sweep);
  (b) the creation page with a class picked (Warrior, the class the stats allow), and the Thief note on the same page;
  (c) Begin makes a test hero through the page's own buttons (the form the first-start test uses, Neutral alignment);
  (d) the Character page: a picture at the top, then dd.scroll (test-only console command), then a picture at the end.

No save is moved, renamed or deleted. Begin adds one new autosave folder (the normal path); nothing else is touched.
Escape is not pressed. Rows go to Saved/Screenshots/T008/t008_sw_create_tidy_test2_results.txt (run 1's file is kept;
run 2 rows are prefixed R2).
Pictures go to Saved/Screenshots/T008/ (sweep_yeti_ls0p2, class_*_run2, character_*_run2) and the run folder.

Run from the crew folder:
    orchestration/unreal_test.sh t008_sw_create_tidy_test2.py
"""

import os
import re
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m


NAME = "Swtidy"
ALIGN = "Neutral"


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


def press(label, row, wait=0.8):
    """Press a button by its words, log what the console said, return True when it was clicked."""
    off = m._log_offset()
    m.click(label)
    yield wait
    lines = m._log_since(off, "dd.click")
    clicked = any("clicked" in ln for ln in lines)
    m.say("R2 " + row, "PASS" if clicked else "FAIL",
          "dd.click \"%s\": %s | %s" % (label, " || ".join(lines) or "no dd.click line", page()))
    return clicked


def form(row):
    """Ask the DD form for its lines (read only) and return them."""
    off = m._log_offset()
    m.cmd("dd.form")
    yield 0.5
    lines = m._log_since(off, "DD form")
    m.say("R2 " + row, "INFO", " | ".join(lines) or "no DD form line")
    return lines


def stat_values(lines):
    vals = {}
    for ln in lines:
        mt = re.search(r"(STR|DEX|CON|INT|WIS|CHA) line value (\d+)", ln)
        if mt:
            vals[mt.group(1)] = int(mt.group(2))
    return vals


def sweep_shot(tag, value):
    """One picture at one lightscale value, after a redraw has had time to settle (RedrawMinSeconds is 3.0)."""
    name = "sweep_%s_ls%s" % (tag, value.replace(".", "p"))
    m.cmd("dd.preview.lightscale %s" % value)
    m.cmd("dd.preview.redraw")
    yield 5.0
    yield from m.shot_ui(name)
    m.say("R2 I5 %s lightscale %s" % (tag, value), "INFO",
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
    m.say("R2 S0 start", "INFO", "has_game=%s | %s" % (m.ret(m.call(s, "has_game")), page()))

    # The creation page (a fresh launch lands here; if not, open it).
    if not (is_open() and cur_page() == "creation"):
        m.call(menu(), "open", "creation")
        yield 1.5
    ok = is_open() and cur_page() == "creation"
    m.say("R2 S1 creation page open", "PASS" if ok else "FAIL", page())
    if not ok:
        return

    # (a) Yeti at the last sweep value.
    yield from press("Yeti", "S2 race Yeti")
    yield from sweep_shot("yeti", "0.2")

    # (b)/(c) The test hero: Human, name, Male, six stat plus presses, read the stats, class, alignment.
    yield from press("Human", "S3 race Human")
    m.cmd("dd.type " + NAME)
    yield 0.6
    yield from press("Male", "S3 Male")
    off = m._log_offset()
    for _ in range(6):
        m.click("+")
        yield 0.4
    lines = m._log_since(off, "dd.click")
    m.say("R2 S4 plus presses", "INFO", "%d clicked" % sum(1 for ln in lines if "clicked" in ln))
    fl = yield from form("S4 stats after six +")
    vals = stat_values(fl)
    route = "Warrior" if vals.get("STR", 0) >= 12 else ("Mage" if vals.get("INT", 0) >= 12
                                                        else ("Thief" if vals.get("DEX", 0) >= 12 else None))
    m.say("R2 S4 class route", "PASS" if route else "FAIL", "stats=%s route=%s" % (vals, route))
    if route is None:
        return
    yield from press(ALIGN, "S5 " + ALIGN)
    yield from press(route, "S5 class " + route)
    yield from m.shot_ui("class_%s_run2" % route.lower())

    # The Thief note on the same page (it shows "Needs: DEX ... Not open to this character yet" when not met).
    if route != "Thief":
        yield from press("Thief", "S6 class Thief (note only)")
        yield from m.shot_ui("class_thief_note_run2")
        yield from press(route, "S6 class back to " + route)

    fl = yield from form("S7 form before Begin")
    yield from m.shot_ui("creation_filled_run2")

    # Begin: the game and the hero are made by the page's own button.
    before = str(m.ret(m.call(s, "get_active_character_id")) or "")
    yield from press("Begin", "S8 Begin pressed", wait=2.0)
    after = str(m.ret(m.call(s, "get_active_character_id")) or "")
    has = m.ret(m.call(s, "has_game"))
    m.say("R2 S8 Begin accepted", "PASS" if (after and after != before and bool(has) and not is_open()) else "FAIL",
          "active '%s' -> '%s' | has_game=%s | %s" % (before, after, has, page()))
    if not after:
        return
    yield 1.0

    # (d) The Character page: the top, then dd.scroll, then the end.
    yield from m.shot_ui("character_top_run2")
    off = m._log_offset()
    m.call(menu(), "open", "character")
    yield 1.5
    m.say("R2 S9 Character page", "INFO", page())
    yield from m.shot_ui("character_open_run2")
    m.cmd("dd.scroll")
    yield 1.0
    lines = m._log_since(off, "dd.scroll")
    m.say("R2 S10 dd.scroll", "PASS" if any("scrolled" in ln for ln in lines) else "FAIL",
          " | ".join(lines) or "no dd.scroll line")
    yield from m.shot_ui("character_scrolled_run2")

    m.say("R2 END", "INFO", "run 2 done; no save moved or deleted; one new game made by Begin (%s)" % NAME)


m.run(main_steps, limit=600.0, level="/Game/Maps/TownLevel", results="t008_sw_create_tidy_test2_results.txt")
