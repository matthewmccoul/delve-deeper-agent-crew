"""t008_door_look (Producer, 2026-12-25): one plain dungeon door, shut and then open, with a picture of each."""
import sys
sys.path.insert(0, "C:/src/a8_freeform_unreal/DelveDeeperTest/Tests")
import unreal
import dd_moves as m


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 1.0
    m.key("T", 0.2)
    yield 1.5
    d = m.find_door("plain") or m.nearest(m.find_all("DDFloorDoor"), m.pawn().get_actor_location())
    yield from m.stand_in_front(d, 200.0)
    yield 0.5
    yield from m.take_picture("door_look_shut")
    yield from m.open_door(d)
    yield 0.5
    yield from m.take_picture("door_look_open")


m.run(main_steps, level="/Game/Maps/DemoLevel")
