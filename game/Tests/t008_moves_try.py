"""t008_moves_try: uses each dd_moves move once, in play order (T008).

Run: orchestration/unreal_test.sh t008_moves_try.py
Results: Saved/Screenshots/T008/dd_moves_try_results.txt and the PIC-* rows.
The torch is worn only after the dungeon, so the fight is made with the knife (a torch hits for 1 to 2).
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m


def _nearest_pawn(objs):
    return m.nearest(objs, m.pawn().get_actor_location())


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield from m.read_hero()
    yield from m.take_picture("01_town_start")
    yield from m.talk("hobb", "Ask for a rumor")
    yield from m.buy_item("torch_dark")
    potion = m.pack_index_of("con_potion")
    if potion is not None:
        yield from m.sell_item(potion)
    else:
        m.say("sell_item con_potion", "FAIL", "no con_potion in the pack to sell")
    yield from m.rest_at_inn()
    yield from m.save_game(1)
    yield from m.load_game(1)
    yield from m.take_picture("02_after_inn")
    yield from m.go_down()
    yield from m.wait_secs(4)  # let the dungeon's doors, chests and creatures spawn
    kinds = [str(m._door_kind(d)) for d in m.find_all("DDFloorDoor")]
    m.say("INFO door kinds", "INFO","%d DDFloorDoor in the level: %s" % (len(kinds), kinds))
    door = m.find_door("plain")
    if door is not None:
        yield from m.open_door(door)
    else:
        m.say("open_door", "FAIL", "no plain DDFloorDoor in the level (kinds %s)" % kinds)
    chest = _nearest_pawn(m.find_all("DDChest"))
    if chest is not None:
        yield from m.open_chest(chest)
    else:
        m.say("open_chest", "FAIL", "no DDChest in the level; classes: " + m.class_names())
    creature = _nearest_pawn(m.find_all("DDSceneCreature"))
    if creature is not None:
        yield from m.fight_until_done(creature)
    else:
        m.say("fight", "FAIL", "no DDSceneCreature in the level; classes: " + m.class_names())
    pile = _nearest_pawn(m.find_all("DDLootPile"))
    if pile is not None:
        yield from m.pick_up(pile)
    else:
        m.say("pick_up", "FAIL", "no DDLootPile in the level; classes: " + m.class_names())
    yield from m.go_up()
    torch = m.pack_index_of("torch_dark")
    if torch is not None:
        yield from m.wear_item(torch)
    else:
        m.say("wear_item torch_dark", "FAIL", "no torch_dark in the pack after buying")
    yield from m.read_hero()
    yield from m.take_picture("03_end")


m.run(main_steps, level="/Game/Maps/TownLevel", results="dd_moves_try_results.txt")
