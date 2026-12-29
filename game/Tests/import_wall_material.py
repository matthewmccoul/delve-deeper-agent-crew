# import_wall_material.py
# Version 1.0 | Task T004 (T004-curator-wall-r1) | Author: development-asset-curator
# Status: NOT RUN (no Unreal Engine access in this run). Evidence: STATIC (written in the same pattern as
#         work/T004/assets/floor/import_floor_material.py, which was checked against Epic's Unreal Python 5.8
#         documentation; syntax check only).
#
# Purpose: import the four wall PNGs and create the material M_WallStone in /Game/T004/Wall/.
# Run INSIDE the Unreal Editor's Python (the editor's "py <path>" command, or File > Execute Python Script),
# not with python3 on the command line. Needs the editor's `unreal` module.
# Safe to run twice: textures are re-imported over the old ones, and the material's graph is rebuilt.
#
# Texture folder: the "textures" folder beside this script, or the folder named in DD_WALL_TEXTURE_DIR.
# Tiling: TILING below is a PROPOSAL. The wall boxes' UV scheme is NOT checked here; the Software Engineer must
# confirm it (the floor uses UVs of world distance / 400). Set TILING so one texture repeat is about 100 cm.

import os
import unreal

DEST_DIR = "/Game/T004/Wall"
MATERIAL_NAME = "M_WallStone"
UV_UNIT_CM = 400.0          # PROPOSAL: assumed wall UVs are world distance / 400 (NOT verified)
REPEAT_CM = 100.0           # one texture repeat per 100 cm (PROPOSAL)
TILING = UV_UNIT_CM / REPEAT_CM   # 4.0

# (asset name, PNG file name, kind)
TEXTURES = [
    ("T_WallStone_BaseColor", "wall_dungeon_basecolor.png", "color"),
    ("T_WallStone_Roughness", "wall_dungeon_roughness.png", "linear"),
    ("T_WallStone_Normal", "wall_dungeon_normal_dx.png", "normal"),
    ("T_WallStone_AO", "wall_dungeon_ao.png", "linear"),
]


def fail(message):
    unreal.log_error("FAIL import_wall_material: " + message)
    raise RuntimeError("import_wall_material: " + message)


def texture_dir():
    env = os.environ.get("DD_WALL_TEXTURE_DIR")
    folder = env if env else os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")
    if not os.path.isdir(folder):
        fail("texture folder not found: " + folder)
    return folder


def enum_value(enum_class, name):
    value = getattr(enum_class, name, None)
    if value is None:
        fail("enum value %s.%s not found in this editor" % (enum_class.__name__, name))
    return value


def ensure_directory(path):
    if not unreal.EditorAssetLibrary.does_directory_exist(path):
        if not unreal.EditorAssetLibrary.make_directory(path):
            fail("could not create folder " + path)


def import_textures(folder):
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    tasks = []
    for asset_name, file_name, _kind in TEXTURES:
        source = os.path.join(folder, file_name)
        if not os.path.isfile(source):
            fail("missing PNG: " + source)
        task = unreal.AssetImportTask()
        task.set_editor_property("automated", True)
        task.set_editor_property("replace_existing", True)
        task.set_editor_property("save", True)
        task.set_editor_property("destination_path", DEST_DIR)
        task.set_editor_property("destination_name", asset_name)
        task.set_editor_property("filename", source)
        tasks.append(task)
    asset_tools.import_asset_tasks(tasks)

    textures = {}
    for task, (asset_name, file_name, kind) in zip(tasks, TEXTURES):
        texture = None
        for obj in task.get_objects():
            if isinstance(obj, unreal.Texture2D):
                texture = obj
        if texture is None:
            fail("imported object for " + file_name + " is not a Texture2D")
        if kind == "color":
            srgb = True
            compression = enum_value(unreal.TextureCompressionSettings, "TC_DEFAULT")
        elif kind == "normal":
            srgb = False
            compression = enum_value(unreal.TextureCompressionSettings, "TC_NORMALMAP")
        else:
            srgb = False
            compression = enum_value(unreal.TextureCompressionSettings, "TC_DEFAULT")
        texture.set_editor_property("srgb", srgb)
        texture.set_editor_property("compression_settings", compression)
        if not unreal.EditorAssetLibrary.save_loaded_asset(texture, only_if_is_dirty=False):
            fail("could not save " + texture.get_path_name())
        textures[asset_name] = texture
    return textures


def get_or_create_material():
    path = DEST_DIR + "/" + MATERIAL_NAME
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        material = unreal.EditorAssetLibrary.load_asset(path)
        if not isinstance(material, unreal.Material):
            fail(path + " exists but is not a Material")
        unreal.MaterialEditingLibrary.delete_all_material_expressions(material)
        return material
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    material = asset_tools.create_asset(MATERIAL_NAME, DEST_DIR, unreal.Material, unreal.MaterialFactoryNew())
    if material is None or not isinstance(material, unreal.Material):
        fail("could not create material " + path)
    return material


def connect_property(mel, source, output_name, prop, label):
    outputs = list(mel.get_material_expression_output_names(source))
    if output_name not in outputs:
        fail("%s: output %s not found (have %s)" % (label, output_name, outputs))
    if not mel.connect_material_property(source, output_name, prop):
        fail("%s: could not connect to the material property" % label)


def build_material(material, textures):
    mel = unreal.MaterialEditingLibrary

    tex_coord = mel.create_material_expression(material, unreal.MaterialExpressionTextureCoordinate, -900, 0)
    tex_coord.set_editor_property("u_tiling", TILING)
    tex_coord.set_editor_property("v_tiling", TILING)

    samples = {}
    row = 0
    for asset_name, _file, kind in TEXTURES:
        sample = mel.create_material_expression(material, unreal.MaterialExpressionTextureSample, -600, row * 260)
        row += 1
        sample.set_editor_property("texture", textures[asset_name])
        if kind == "normal":
            sample.set_editor_property("sampler_type", enum_value(unreal.MaterialSamplerType, "SAMPLERTYPE_NORMAL"))
        inputs = list(mel.get_material_expression_input_names(sample))
        if "UVs" not in inputs:
            fail("%s: input UVs not found (have %s)" % (asset_name, inputs))
        if not mel.connect_material_expressions(tex_coord, "", sample, "UVs"):
            fail(asset_name + ": could not connect the tiled UVs")
        samples[asset_name] = sample

    connect_property(mel, samples["T_WallStone_BaseColor"], "RGB",
                     unreal.MaterialProperty.MP_BASE_COLOR, "base colour")
    connect_property(mel, samples["T_WallStone_Roughness"], "R",
                     unreal.MaterialProperty.MP_ROUGHNESS, "roughness")
    connect_property(mel, samples["T_WallStone_Normal"], "RGB",
                     unreal.MaterialProperty.MP_NORMAL, "normal")
    connect_property(mel, samples["T_WallStone_AO"], "R",
                     unreal.MaterialProperty.MP_AMBIENT_OCCLUSION, "ambient occlusion")

    errors = mel.recompile_material(material)
    if errors:
        fail("material did not compile: " + "; ".join(str(e) for e in errors))
    if not unreal.EditorAssetLibrary.save_loaded_asset(material, only_if_is_dirty=False):
        fail("could not save " + material.get_path_name())


def main():
    folder = texture_dir()
    ensure_directory(DEST_DIR)
    textures = import_textures(folder)
    material = get_or_create_material()
    build_material(material, textures)
    for asset_name, _file, _kind in TEXTURES:
        print("ASSET " + DEST_DIR + "/" + asset_name)
    print("ASSET " + DEST_DIR + "/" + MATERIAL_NAME)
    print("TILING u=%.2f v=%.2f (PROPOSAL; wall UVs not verified)" % (TILING, TILING))
    print("DONE import_wall_material: ok")


main()
