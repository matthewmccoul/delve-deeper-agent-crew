"""t008_sw_menu_tidy2_test.py: T008 job sw-menu-tidy-2 (piece: whole-game).

Five page mends, looked at in pictures (full-height walls are the rule; nothing here checks wall height):
  1. Character page: scrolled to its end, the last line (the miss chance) is not cut at the viewport bottom.
  2. Pack & Equipment page: the notes and the Back button stay inside the panel (the page scrolls inside it).
  3. Spells page: the spell reads "Mend" (the spell's shown name), not "Spell mend".
  4. Fight: the "X: Flee" prompt and a floating "hit" word both read on a low blow (picture during a fight).
  5. Creation page: the class notes reserve room for two lines, so the stat buttons do not jump when an
     alignment is picked.

Creation hero: name "Pip" (dd.type), alignment Good then Evil then Neutral, STR raised to 12, Warrior, Begin.
Only buttons are pressed (dd.click, by the words on the button) and text is typed with dd.type.
Escape is not pressed (it ends the play session); open_pause() and close() stand in for it.

Pictures: dd.shot via shot_ui (the whole window, menus included). Judge them by looking at them.
The window size is not set by this test; the picture size is read from the PNG header and reported.

Run from the crew folder:
    orchestration/unreal_test.sh t008_sw_menu_tidy2_test.py
Rows go to Saved/Screenshots/T008/t008_sw_menu_tidy2_test_results.txt.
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


def press(label, row, wait=0.8):
    """Click a button by its words; the log line that dd.click wrote is shown as evidence."""
    off = m._log_offset()
    before = page()
    m.click(label)
    yield wait
    lines = m._log_since(off, "dd.click")
    after = page()
    m.say(row, "PASS" if after != before else "INFO",
          "click \"%s\": before %s | after %s | log %s" % (label, before, after, " || ".join(lines)[:300] or "none"))


def creation_hero():
    """Name, alignments, STR to 12, Warrior, Begin. Each step is a row."""
    mn = menu()
    if not (is_open() and cur_page() == "creation"):
        m.call(mn, "open", "creation")
        yield 1.2
    m.say("C0 creation page", "PASS" if (is_open() and cur_page() == "creation") else "FAIL", page())
    if not (is_open() and cur_page() == "creation"):
        return

    m.cmd("dd.type Pip")
    yield 0.6
    yield from m.shot_ui("c1_creation_name_no_alignment")

    # Item 5: the class note must not move the stat buttons. Good, then Evil, then Neutral, a picture each.
    m.click("Good")
    yield 0.8
    yield from m.shot_ui("c2_alignment_good")
    m.click("Evil")
    yield 0.8
    yield from m.shot_ui("c3_alignment_evil")
    m.click("Neutral")
    yield 0.8
    yield from m.shot_ui("c4_alignment_neutral")

    # STR from 6 (the human start minimum, rules.json) to 12 (Warrior requirement): six presses of the plus beside STR.
    for _ in range(6):
        m.click("+ beside:str")
        yield 0.4
    m.cmd("dd.form")
    yield 0.6
    yield from m.shot_ui("c5_str_12")

    m.click("Warrior")
    yield 0.8
    yield from m.shot_ui("c6_warrior_picked")
    m.click("Begin")
    yield 4.0
    s = m.store()
    m.say("C7 Begin", "PASS" if m.ret(m.call(s, "has_game")) else "FAIL", "has_game=%s | %s"
          % (m.ret(m.call(s, "has_game")), page()))


def scroll_end():
    """Scroll the page to its end twice, with a layout wait between: the first ScrollToEnd can run before
    the wrapped rows have their final height, so the second one lands on the true end."""
    m.cmd("dd.scroll")
    yield 0.6
    m.cmd("dd.scroll")
    yield 0.8


def pause_page(label, tab, row):
    """Open a tab on the pause menu, scroll it to its end, and picture the end."""
    yield from press(tab, row)
    yield 0.6
    yield from scroll_end()
    yield from m.shot_ui(label)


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
    had_game = m.ret(m.call(s, "has_game"))
    m.say("S0 start state", "INFO", "has_game=%s | %s" % (had_game, page()))

    if had_game:
        m.say("C creation hero", "NOT RUN", "a hero already exists on this disk; the creation mends are not in this run")
    else:
        yield from creation_hero()

    # The game is in town with the hero (or was already). Open the pause menu, not Escape.
    if not had_game:
        yield 1.5
    if not m.ret(m.call(s, "has_game")):
        m.say("S1 pause menu", "NOT RUN", "no hero, so no pause menu pages to look at")
        return
    if not is_open():
        m.call(mn, "open_pause")
        yield 0.8
    m.say("S1 pause menu open", "PASS" if is_open() else "FAIL", page())

    # Item 1: the Character page, scrolled to its end.
    yield from pause_page("p1_character_end", "Character", "S2 Character")

    # Item 2: Pack & Equipment, top then end (the notes and Back must be inside the panel at the end).
    yield from press("Pack & Equipment", "S3 Pack & Equipment")
    yield from m.shot_ui("p2_pack_top")
    yield from scroll_end()
    yield from m.shot_ui("p2_pack_end")

    # Item 3: Spells. The start spell is Mend; it must read "Mend".
    yield from press("Spells", "S4 Spells")
    yield from m.shot_ui("p3_spells_mend")

    # Close the menu again (not Escape).
    if is_open():
        m.call(mn, "close")
        yield 0.6
    m.say("S5 menu closed", "INFO", page())

    # Item 4: a fight with a creature, pictures while the flee prompt is up and the hit words float.
    # The doorway walk failed once in run 2 (place read None while the level changed). One retry after a
    # longer wait; the place must read Dungeon before anything is looked for.
    yield 1.0
    ok_down = yield from m.go_down()
    if not ok_down:
        yield 3.0
        m.say("F0 go_down retry", "INFO", "first walk did not read Dungeon; waiting 3 s, then one more walk")
        ok_down = yield from m.go_down()
    if not ok_down:
        # Run 3: the place read came back empty during both walks, but the second walk found only doorways
        # back to town, so the level is the dungeon. Accept that evidence, labelled as inferred.
        listing = m._doorway_list()
        if "to=town" in listing and "to=dungeon" not in listing:
            ok_down = True
            m.say("F0 in dungeon", "PASS", "inferred from the level's doorways (place read empty): %s" % listing)
        else:
            m.say("F0 in dungeon", "FAIL", "go_down result False; doorways: %s" % listing)
    else:
        m.say("F0 in dungeon", "PASS", "place read Dungeon")
    if not ok_down:
        m.say("F1 fight", "NOT RUN", "the hero did not reach the dungeon; the flee and hit pictures are not taken")
        return
    yield 3.0  # after a doorway, wait for the new level's things to appear (temp note t008-test-scripts)
    creatures = m.find_all("SceneCreature")
    if not creatures or m.pawn() is None:
        m.say("F1 fight", "NOT RUN", "no creature found after go_down; the flee and hit picture is not taken")
        return
    c = m.nearest(creatures, m.pawn().get_actor_location())
    m.say("F1 creature", "INFO", "nearest creature %s" % c.get_name())
    m.stand_at(c, 120.0)
    yield 0.4
    for i in range(9):
        if m.ret(m.call(c, "is_dead")) is True:
            m.say("F1 fight", "INFO", "creature fell after %d swings" % i)
            break
        m.key("LeftMouseButton", 0.3)
        yield 0.6
        if i in (1, 3, 5):
            yield from m.shot_ui("f1_flee_and_hit_%d" % i)
    m.say("F1 fight", "INFO", "%d swings; pictures f1_flee_and_hit_1/3/5 hold the prompt and any hit word"
          % (i + 1))


m.run(main_steps, limit=300.0, level="/Game/Maps/TownLevel", results="t008_sw_menu_tidy2_test_results.txt")
