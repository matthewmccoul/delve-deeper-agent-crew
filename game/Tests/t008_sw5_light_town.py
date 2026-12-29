"""t008_sw5_light_town.py: T008 piece sw-hand-5, picture 1 of 3.
Fresh start: Ada (thief, skin tone 0, the light hero) stands beside the shopkeeper in town
and the hands are pictured. Output: beside_shopkeeper_light_hero.png (the label below).

Run from the crew folder:
    orchestration/unreal_test.sh t008_sw5_light_town.py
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

# Shopkeeper talker DDTalker_1 at (-1750, 1250), from town_layout.json (shopkeeper, yaw 270).
SHOP_X, SHOP_Y = -1750.0, 1250.0
VIEW_X = -1450.0  # 300 cm east of the shopkeeper; he is in front of the pawn
LABEL = "beside_shopkeeper_light_hero"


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
    yield from m.start_hero("thief", "Ada")  # skin tone 0 (the light hero), as the default look
    yield 1.0
    yield from place_view()
    yield 1.0
    yield from m.take_picture(LABEL)


m.run(main_steps, level="/Game/Maps/TownLevel")
