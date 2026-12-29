# T004 torch simple r2, read-only look at the imported parts (no import, no changes).
# Run INSIDE the Unreal Editor through orchestration/unreal_test.sh. Writes torch_simple_r2_inspect_result.txt next to itself.
# For every static mesh under /Game/Props/Torch/torch_simple_r2: bounds (cm, as imported), slot materials, sockets,
# and the material parameter names of each material instance (values are only read).
import os
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "torch_simple_r2_inspect_result.txt")
LINES = []
DEST = "/Game/Props/Torch/torch_simple_r2"


def out(text):
    LINES.append(str(text))
    unreal.log("[DDTORCHSR2I] " + str(text))


def path_of(obj):
    try:
        return obj.get_path_name() if obj else "None"
    except Exception:
        return str(obj)


def mesh_info(sm):
    try:
        box = sm.get_bounding_box()
        lo, hi = box.min, box.max
        out("  bounds cm min=(%.2f, %.2f, %.2f) max=(%.2f, %.2f, %.2f)"
            % (lo.x, lo.y, lo.z, hi.x, hi.y, hi.z))
    except Exception as ex:
        out("  bounds failed (" + str(ex) + ")")
    try:
        slots = sm.get_editor_property("static_materials")
        for i, slot in enumerate(slots):
            out("  slot " + str(i) + " " + str(slot.get_editor_property("material_slot_name"))
                + " -> " + path_of(slot.get_editor_property("material_interface")))
    except Exception as ex:
        out("  slots failed (" + str(ex) + ")")
    try:
        socks = sm.get_editor_property("sockets")
        out("  sockets " + str(len(socks)))
        for s in socks:
            loc = s.get_editor_property("relative_location")
            out("    socket " + str(s.get_editor_property("socket_name"))
                + " at (%.2f, %.2f, %.2f)" % (loc.x, loc.y, loc.z))
    except Exception as ex:
        out("  sockets failed (" + str(ex) + ")")


def mi_info(mi):
    names = []
    for fn_name in ("get_texture_parameter_names", "get_scalar_parameter_names", "get_vector_parameter_names"):
        fn = getattr(unreal.MaterialEditingLibrary, fn_name, None)
        if fn is None:
            continue
        try:
            names.append(fn_name.replace("get_", "").replace("_names", "") + "=" + str([str(n) for n in fn(mi)]))
        except Exception as ex:
            names.append(fn_name + " failed (" + str(ex) + ")")
    out("  params " + "; ".join(names))


def main():
    out("T004 torch_simple_r2 inspect: start")
    try:
        paths = sorted(str(p) for p in unreal.EditorAssetLibrary.list_assets(DEST, recursive=True, include_folder=False))
        for p in paths:
            obj = unreal.EditorAssetLibrary.load_asset(p)
            if obj is None:
                out("load failed " + p)
                continue
            if isinstance(obj, unreal.StaticMesh):
                out("MESH " + p.split("/")[-1])
                mesh_info(obj)
            elif isinstance(obj, unreal.MaterialInstanceConstant):
                out("MI " + p.split("/")[-1])
                mi_info(obj)
    except Exception as ex:
        out("FAIL unexpected (" + str(ex) + ")")
    out("RESULT: done")
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(LINES) + "\n")


main()
