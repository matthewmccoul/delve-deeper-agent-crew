"""t008_big_things (Producer, 2026-12-25): lists every mesh in the running town that is larger than 40 m, with its place."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "C:/src/a8_freeform_unreal/DelveDeeperTest/Tests")
import unreal
import dd_moves as m


def main_steps():
    yield 6.0
    w = m.world()
    n = 0
    for c in unreal.ObjectIterator(unreal.MeshComponent):
        try:
            if c.get_world() != w:
                continue
            o, e, r = unreal.SystemLibrary.get_component_bounds(c)
        except Exception:
            continue
        n += 1
        if max(e.x, e.y, e.z) > 2000:
            mesh = c.static_mesh if isinstance(c, unreal.StaticMeshComponent) else c.get_skeletal_mesh_asset()
            mats = [x.get_path_name() for x in c.get_materials() if x][:3]
            m.say("big", "INFO", "%s %s centre=(%d %d %d) half=(%d %d %d) scale=%s mats=%s" % (
                c.get_owner().get_name(), mesh.get_path_name() if mesh else None, o.x, o.y, o.z, e.x, e.y, e.z, c.get_world_scale(), mats))
    m.say("count", "PASS", "%d meshes looked at" % n)


m.run(main_steps, hold=5, limit=60.0, level="/Game/Maps/TownLevel", results="t008_big_things.txt")
