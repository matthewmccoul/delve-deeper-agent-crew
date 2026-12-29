# Lists the parameter names of the imported T007 materials (a question for the tint code). Changes nothing.
import os
import unreal

out = []
lib = unreal.MaterialEditingLibrary
for p in ("body_m/body/body/Materials/skin", "body_m/face_1/face_1/Materials/skin", "arms_m/arms_m/Materials/sleeve"):
    a = unreal.EditorAssetLibrary.load_asset("/Game/T007/" + p)
    out.append("%s: %s parent %s" % (p, type(a).__name__, a.get_editor_property("parent").get_path_name() if isinstance(a, unreal.MaterialInstance) else "-"))
    if a:
        out.append("  vectors: %s" % [str(n) for n in lib.get_vector_parameter_names(a)])
        out.append("  textures: %s" % [str(n) for n in lib.get_texture_parameter_names(a)])
for d in ("body_m/hair_1", "body_m/clothes_1", "body_m/beard", "body_f/clothes_2"):
    for n in unreal.EditorAssetLibrary.list_assets("/Game/T007/" + d, recursive=True):
        if "/Materials/" in n:
            a = unreal.EditorAssetLibrary.load_asset(n)
            out.append("%s: %s" % (n.split(".")[0], [str(x) for x in lib.get_vector_parameter_names(a)][:8]))
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "t007_matparams_result.txt"), "w") as f:
    f.write("\n".join(out) + "\n")
