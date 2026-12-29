"""T007 hands, part a (brief T007-sw-hands-a): report the imported hand_* models. No game is played.

For each /Game/T007/hand_* folder (not hand_knife): its path, the number of static meshes in the folder
(must be 1), its material slot names, and its bounds in metres in Unreal axes (X forward, Y right, Z up).
Writes Tests/t007_hands_a_result.txt, which unreal_test.sh prints.
"""
import os
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "t007_hands_a_result.txt")
ROOT = "/Game/T007"
lines = []


def out(s):
    lines.append(s)
    unreal.log("[T007HANDSA] " + s)


def write():
    with open(RESULT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def bounds_m(mesh):
    """(min, max) in metres. StaticMesh.get_bounding_box gives cm; fall back to the bounds property."""
    try:
        box = mesh.get_bounding_box()
        mn, mx = box.min, box.max
    except Exception:
        b = mesh.get_editor_property("bounds")
        o, e = b.origin, b.box_extent
        mn = unreal.Vector(o.x - e.x, o.y - e.y, o.z - e.z)
        mx = unreal.Vector(o.x + e.x, o.y + e.y, o.z + e.z)
    f = 0.01
    return ((mn.x * f, mn.y * f, mn.z * f), (mx.x * f, mx.y * f, mx.z * f))


def main():
    eal = unreal.EditorAssetLibrary
    names = []
    for p in eal.list_assets(ROOT, recursive=False, include_folder=True):
        name = p.rstrip("/").split("/")[-1]
        if name.startswith("hand_") and name != "hand_knife" and eal.does_directory_exist(ROOT + "/" + name):
            if name not in names:
                names.append(name)
    names.sort()
    out("HANDS FOUND: %d (%s)" % (len(names), ", ".join(names)))
    axes = "XYZ"
    for name in names:
        folder = ROOT + "/" + name
        meshes = []
        for p in eal.list_assets(folder, recursive=True, include_folder=False):
            obj = eal.load_asset(p)
            if isinstance(obj, unreal.StaticMesh):
                meshes.append((p, obj))
        out("HAND %s | folder %s | static meshes %d%s" % (name, folder, len(meshes),
                                                          "" if len(meshes) == 1 else " | NOT ONE"))
        for p, mesh in meshes:
            out("  mesh %s" % p)
            slots = [str(sm.get_editor_property("material_slot_name"))
                     for sm in mesh.get_editor_property("static_materials")]
            out("  material slots (%d): %s" % (len(slots), ", ".join(slots)))
            mn, mx = bounds_m(mesh)
            size = [mx[i] - mn[i] for i in range(3)]
            long_i = max(range(3), key=lambda i: size[i])
            out("  bounds min (m) X %.3f Y %.3f Z %.3f | max X %.3f Y %.3f Z %.3f" % (mn + mx))
            out("  size (m) X %.3f Y %.3f Z %.3f | longest axis %s (%.3f m)"
                % (size[0], size[1], size[2], axes[long_i], size[long_i]))
            out("  origin inside the bounds: X %s Y %s Z %s (0 = at min end, 1 = at max end)"
                % tuple(("%.2f" % ((0.0 - mn[i]) / size[i])) if size[i] else "n/a" for i in range(3)))
    out("END hands report")
    write()


main()
