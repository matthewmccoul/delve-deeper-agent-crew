"""t008_sw5_light_mine.py: T008 piece sw-hand-5, picture 3 of 3.
Fresh start: Ada (thief, skin tone 0, the light hero) walks through the town doorway into the
mine (dungeon floor 1) and her hands are pictured in the torchlit dungeon.
Output: mine_light_hero.png (the label below).

Run from the crew folder:
    orchestration/unreal_test.sh t008_sw5_light_mine.py
Uses the moves in dd_moves.py. Pictures land in the run's shots folder.
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

LABEL = "mine_light_hero"


def main_steps():
    yield from m.start_hero("thief", "Ada")
    yield 1.0
    ok = yield from m.go_down()
    m.say("go_down", "PASS" if ok else "FAIL", "walked into the mine: %r" % (ok,))
    yield 2.0
    yield from m.take_picture(LABEL)


m.run(main_steps, level="/Game/Maps/TownLevel")
