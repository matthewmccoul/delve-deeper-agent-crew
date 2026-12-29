"""t008_clerk_shot.py: T008 piece sw-clerk. Picture the hall clerk at his desk,
talk to him ("Make a new character") and picture what the screen shows after.

Uses the moves in dd_moves.py. Run from the crew folder:
    orchestration/unreal_test.sh t008_clerk_shot.py
Pictures land in work/unreal_logs/shots/<run>/ and the rows in dd_moves_results.txt.
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

# Hall desk and clerk, from Plugins/DelveDeeperContent/Content/Data/town_layout.json
# (hall_desk_prop at (-3400, 2600), hall_clerk at (-3300, 2600)).
CLERK_X, CLERK_Y = -3300.0, 2600.0
VIEW_X = -2950.0  # 350 cm east of the clerk: he and the desk are in front, facing west


def place_view():
    """Set the pawn in front of the clerk and face him (teleport, no walking)."""
    p = m.pawn()
    c = m.controller()
    if p is None or c is None:
        m.say("place_view", "FAIL", "no pawn or controller")
        return False
    z = p.get_actor_location().z
    p.set_actor_location(unreal.Vector(VIEW_X, CLERK_Y, z), False, False)
    c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=180.0))
    m.say("place_view", "PASS", "pawn at x=%s y=%s facing 180 (clerk at x=%s)" % (VIEW_X, CLERK_Y, CLERK_X))
    yield 0.6
    return True


def main_steps():
    yield from m.start_hero("thief", "Pip")
    yield 1.0
    yield from place_view()
    yield 1.0
    yield from m.take_picture("hall_clerk_desk")
    yield from m.talk("hall", "Make a new character")
    yield 2.5
    yield from m.take_picture("after_talk_hall_clerk")


m.run(main_steps, level="/Game/Maps/TownLevel")  # the hall is in town, not on dungeon floor 1
