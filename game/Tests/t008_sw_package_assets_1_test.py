"""t008_sw_package_assets_1_test.py (T008 sw-package-assets-1): one run, four looks.

Pictures (whole window, menus in them, via dd.shot): palest human (skin 0), darkest human (skin 4),
yeti at the new default light, and the Character page scrolled to its end (the Mana line must be whole).
Each step prints PASS or FAIL through m.say(); results go to t008_sw_package_assets_1_results.txt.
No fight, no walk, no save. The Producer looks at the town picture himself.
"""
import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m


def main_steps():
    # Run 3 (145402Z) lesson: PIE started and the first click came in the same second, before the menu
    # existed ("no button 'New Game'"). Wait for the title menu to be built before any click.
    yield 8.0
    # The creation page: New Game from the title (no hero yet).
    # New Game asks first ("Start a new Game?"), so answer Yes; the creation page opens after it.
    opened = m.click("New Game")
    yield 1.5
    yes = m.click("Yes")
    yield 2.5
    m.say("creation page opened", "PASS" if (opened and yes) else "FAIL", "dd.click New Game=%s Yes=%s (sent; the editor log shows whether dd.skin found the page)" % (opened, yes))

    # Palest human: race Human, skin 0 (palest).
    human = m.click("Human")
    yield 1.5
    m.cmd("dd.skin 0")
    yield 3.0
    m.say("race Human", "PASS" if human else "FAIL", "dd.click Human=%s" % human)
    yield from m.take_picture("sw_pkg1_palest_human_ui")
    yield from m.shot_ui("sw_pkg1_palest_human")

    # Darkest human: skin 4.
    m.cmd("dd.skin 4")
    yield 3.0
    yield from m.shot_ui("sw_pkg1_darkest_human")

    # Yeti at the new default light (dd.preview.lightscale 0.1, no console override).
    yeti = m.click("Yeti")
    yield 3.0
    m.say("race Yeti", "PASS" if yeti else "FAIL", "dd.click Yeti=%s" % yeti)
    yield from m.shot_ui("sw_pkg1_yeti_default_light")

    # Name and begin, then the Character page scrolled to its end.
    # Run 4 (145916Z) lesson: Begin refused ("Choose an alignment first"), so pick Good first.
    good = m.click("Good")
    yield 1.0
    # Run 5 (150536Z) lesson: Begin refused ("Choose a class first"). Warrior needs STR 12 (rules.json),
    # the hero starts at 8 with 27 points left, so buy four STR points (the "+" beside STR), then pick Warrior.
    for _ in range(4):
        m.cmd("dd.click + beside:STR")
        yield 0.5
    yield 1.0
    warrior = m.click("Warrior")
    yield 1.0
    m.cmd("dd.type Ash")
    yield 0.8
    began = m.click("Begin")
    yield 3.0
    m.say("Begin", "PASS" if (good and warrior and began) else "FAIL", "dd.click Good=%s Warrior=%s Begin=%s (sent; the editor log shows whether Begin was refused)" % (good, warrior, began))

    m.key("Escape", 0.3)
    yield 1.5
    page = m.click("Character")
    yield 2.0
    m.say("Character page opened", "PASS" if page else "FAIL", "dd.click Character=%s" % page)
    m.cmd("dd.scroll")
    yield 1.5
    yield from m.shot_ui("sw_pkg1_character_scrolled_end")
    m.key("Escape", 0.3)
    yield 0.4


m.run(main_steps, limit=900.0, level="/Game/Maps/TownLevel", results="t008_sw_package_assets_1_results.txt")
