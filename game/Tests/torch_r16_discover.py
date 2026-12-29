# T004 torch r16, discovery only. Changes nothing in the project.
# Lists the parameter names of the torch parents and the torch material instances, the mesh slot materials,
# and the material-related functions this Unreal Python binding exposes. Writes torch_r16_discover_result.txt
# next to this script.
import os
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "torch_r16_discover_result.txt")
LINES = []


def out(text):
    LINES.append(str(text))
    unreal.log("[DDTORCH16D] " + str(text))


def load(path):
    try:
        return unreal.EditorAssetLibrary.load_asset(path)
    except Exception as ex:
        out("load failed " + path + " (" + str(ex) + ")")
        return None


def names_of(fn_name, obj):
    mel = unreal.MaterialEditingLibrary
    fn = getattr(mel, fn_name, None)
    if fn is None:
        return "NO FUNCTION " + fn_name
    try:
        return [str(n) for n in fn(obj)]
    except Exception as ex:
        return "error " + str(ex)


def dump_params(label, obj):
    out(label + ": class " + obj.get_class().get_name() + " path " + obj.get_path_name())
    for fn_name in ("get_texture_parameter_names", "get_scalar_parameter_names", "get_vector_parameter_names",
                    "get_static_switch_parameter_names"):
        out("  " + fn_name + " = " + str(names_of(fn_name, obj)))
    for attr in ("texture_parameter_values", "scalar_parameter_values", "vector_parameter_values"):
        try:
            vals = obj.get_editor_property(attr)
            out("  " + attr + " (" + str(len(vals)) + "):")
            for v in vals:
                pv = v.get_editor_property("parameter_value")
                out("    " + str(v.get_editor_property("parameter_name")) + " = " + str(pv))
        except Exception as ex:
            out("  " + attr + " read failed: " + str(ex))
    try:
        parent = obj.get_editor_property("parent")
        out("  parent = " + (parent.get_path_name() if parent else "None"))
    except Exception as ex:
        out("  parent read failed: " + str(ex))


def main():
    mel = unreal.MaterialEditingLibrary
    out("MaterialEditingLibrary members with 'param' or 'instance' in the name:")
    out([n for n in dir(mel) if ("param" in n.lower() or "instance" in n.lower())])

    for p in ("/Game/Props/Torch/torch_r3_body/Materials/wood_dark_mat",
              "/Game/Props/Torch/torch_r3_body/Materials/char_head_mat",
              "/Game/Props/TorchR5/torch_r5_wall_PLACEHOLDER/Materials/iron_rust_tex",
              "/Game/Props/TorchR5/torch_r5_wall_PLACEHOLDER/Materials/iron_dark_tex",
              "/Game/Props/TorchR5/torch_r5_wall_PLACEHOLDER/Materials/soot_tex",
              "/Game/Props/TorchR5/torch_r5_wall_PLACEHOLDER/Materials/tallow_wrap_tex"):
        obj = load(p)
        if obj is not None:
            dump_params(p, obj)

    for p in ("/Game/Props/TorchR5/torch_r5_wall_PLACEHOLDER/Materials/iron_rust_tex",):
        obj = load(p)
    for parent_path in ("/Engine/MaterialInstances/MI_Default_Opaque", "/Game/Materials/MI_Default_Opaque",
                        "/Engine/MaterialInstances/MI_Default_Opaque_DS", "/Game/Materials/MI_Default_Opaque_DS"):
        if unreal.EditorAssetLibrary.does_asset_exist(parent_path):
            obj = load(parent_path)
            if obj is not None:
                dump_params("PARENT " + parent_path, obj)

    out("assets under /Game/Props/TorchR5 and /Game/Props/Torch (folder listing):")
    for a in unreal.EditorAssetLibrary.list_assets("/Game/Props/TorchR5", recursive=True, include_folder=False):
        out("  " + str(a))
    for a in unreal.EditorAssetLibrary.list_assets("/Game/Props/Torch", recursive=True, include_folder=False):
        out("  " + str(a))

    out("static mesh slot materials:")
    meshes = [a for a in unreal.EditorAssetLibrary.list_assets("/Game/Props/TorchR5", recursive=True,
                                                             include_folder=False)
              if "StaticMeshes" in str(a)]
    meshes += [a for a in unreal.EditorAssetLibrary.list_assets("/Game/Props/Torch", recursive=True,
                                                               include_folder=False)
               if "StaticMeshes" in str(a)]
    for a in meshes:
        path = str(a).split(".")[0]
        sm = load(path)
        if not isinstance(sm, unreal.StaticMesh):
            continue
        try:
            mats = sm.get_editor_property("static_materials")
            slots = []
            for m in mats:
                slots.append(str(m.get_editor_property("material_slot_name")) + "=" +
                             (m.get_editor_property("material_interface").get_path_name()
                              if m.get_editor_property("material_interface") else "None"))
            out("  " + path + " : " + "; ".join(slots))
        except Exception as ex:
            out("  " + path + " slot read failed: " + str(ex))

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(LINES) + "\n")
    out("DONE torch_r16_discover")


main()
