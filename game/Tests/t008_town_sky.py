"""t008_town_sky (Producer, 2026-12-25): the town by day from three places, after the giant chests were mended."""
import os, sys
sys.path.insert(0, "C:/src/a8_freeform_unreal/DelveDeeperTest/Tests")
import unreal
import dd_moves as m


def big():
    w = m.world()
    n = 0
    for c in unreal.ObjectIterator(unreal.StaticMeshComponent):
        try:
            if c.get_world() == w and c.static_mesh and "DDChest" in c.get_owner().get_name():
                n += 1
        except Exception:
            continue
    m.say("chests_in_town", "PASS" if n == 0 else "FAIL", "%d chest parts stand in town" % n)


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 2.0
    big()
    p = unreal.GameplayStatics.get_player_pawn(m.world(), 0)
    c = unreal.GameplayStatics.get_player_controller(m.world(), 0)
    for name, x, y, pitch, yaw in (("sky_square", 0, 0, 8, 90), ("sky_gate", -500, 3300, 5, 80), ("sky_back", 0, 1500, 5, 230)):
        z = p.get_actor_location().z
        p.set_actor_location(unreal.Vector(x, y, z + 60), False, False)
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
        yield 2.5
        yield from m.take_picture(name)


m.run(main_steps, level="/Game/Maps/TownLevel")
