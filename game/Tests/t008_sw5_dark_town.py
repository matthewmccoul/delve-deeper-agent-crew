"""t008_sw5_dark_town.py: T008 piece sw-hand-5, picture 2 of 3.
Fresh start: a thief with skin tone 4 (the dark hero, Dara's skin) stands beside the shopkeeper
in town and the hands are pictured. Output: beside_shopkeeper_dark_hero.png (the label below).

Run from the crew folder:
    orchestration/unreal_test.sh t008_sw5_dark_town.py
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

SHOP_X, SHOP_Y = -1750.0, 1250.0
VIEW_X = -1450.0
LABEL = "beside_shopkeeper_dark_hero"
DARK_TONE = 4  # index in skin_tones.tones: #573822, the darkest

_base_look = m._look


def _dark_look():
    a = _base_look()
    a.set_editor_property("skin_tone", DARK_TONE)
    return a


m._look = _dark_look  # start_hero builds its character with _look(); only this run uses the dark tone


def place_view():
    """Set the pawn beside the shopkeeper and face him (teleport, no walking)."""
    p = m.pawn()
    c = m.controller()
    if p is None or c is None:
        m.say("place_view", "FAIL", "no pawn or controller")
        return False
    z = p.get_actor_location().z
    p.set_actor_location(unreal.Vector(VIEW_X, SHOP_Y, z), False, False)
    c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=180.0))
    m.say("place_view", "PASS", "pawn at x=%s y=%s facing 180 (shopkeeper at x=%s)" % (VIEW_X, SHOP_Y, SHOP_X))
    yield 0.6
    return True


def main_steps():
    yield from m.start_hero("thief", "Dara")
    yield 1.0
    yield from place_view()
    yield 1.0
    yield from m.take_picture(LABEL)


m.run(main_steps, level="/Game/Maps/TownLevel")
