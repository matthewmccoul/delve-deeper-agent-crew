# import_floor_material.py
# Version 1.0 | Task T004 (T004-curator-floor-import) | Author: development-asset-curator
# Status: NOT RUN (no Unreal Engine access in this run). Evidence: STATIC (written and checked against Epic's
#         Unreal Python 5.8 documentation, Experimental, read 2026-12-22); syntax check only (see the task report).
#
# Purpose: import the four floor PNGs and create the material M_FloorStone in /Game/T004/Floor/.
# Run INSIDE the Unreal Editor's Python (the editor's "py <path>" command, or the File > Execute Python Script menu),
# not with python3 on the command line. Needs the editor's `unreal` module.
# Safe to run twice: textures are re-imported over the old ones (replace_existing), and the material's graph is
# cleared and rebuilt. Every step fails loudly (RuntimeError) if it does not work; each asset path is printed.
#
# Texture folder: the "textures" folder beside this script (work/T004/assets/floor/textures/), or the folder named
# in the environment variable DD_FLOOR_TEXTURE_DIR. The Software Engineer copies this script and that folder together.
#
# Tiling: the floor boxes use UVs of world distance / 400 (one UV unit = 400 cm). One texture repeat per 100 cm
# therefore needs 400 / 100 = 4.0 repeats per UV unit, set on the TextureCoordinate node.

import os
import unreal

DEST_DIR = "/Game/T004/Floor"
MATERIAL_NAME = "M_FloorStone"
UV_UNIT_CM = 400.0          # the floor boxes' UVs: world distance / 400
REPEAT_CM = 100.0           # one texture repeat per 100 cm (PROPOSAL, World Designer and SE to confirm in engine)
TILING = UV_UNIT_CM / REPEAT_CM   # 4.0

# (asset name, PNG file name, kind)
TEXTURES = [
    ("T_FloorStone_BaseColor", "floor_dungeon_basecolor.png", "color"),
    ("T_FloorStone_Roughness", "floor_dungeon_roughness.png", "linear"),
    ("T_FloorStone_Normal", "floor_dungeon_normal_dx.png", "normal"),
    ("T_FloorStone_AO", "floor_dungeon_ao.png", "linear"),
]


def fail(message):
    unreal.log_error("FAIL import_floor_material: " + message)
    raise RuntimeError("import_floor_material: " + message)


def texture_dir():
    env = os.environ.get("DD_FLOOR_TEXTURE_DIR")
    if env:
        folder = env
    else:
        folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")
    if not os.path.isdir(folder):
        fail("texture folder not found: " + folder)
    return folder


def enum_value(enum_class, name):
    # Checks an enum value name against the running editor; fails loudly if it is missing.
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
        objects = task.get_objects()
        if not objects:
            fail("import produced no object for " + file_name)
        texture = None
        for obj in objects:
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

    connect_property(mel, samples["T_FloorStone_BaseColor"], "RGB",
                     unreal.MaterialProperty.MP_BASE_COLOR, "base colour")
    connect_property(mel, samples["T_FloorStone_Roughness"], "R",
                     unreal.MaterialProperty.MP_ROUGHNESS, "roughness")
    connect_property(mel, samples["T_FloorStone_Normal"], "RGB",
                     unreal.MaterialProperty.MP_NORMAL, "normal")
    connect_property(mel, samples["T_FloorStone_AO"], "R",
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
        path = DEST_DIR + "/" + asset_name
        print("ASSET " + path)
    material_path = DEST_DIR + "/" + MATERIAL_NAME
    print("ASSET " + material_path)
    print("TILING u=%.2f v=%.2f (one repeat per %.0f cm on %.0f cm UV units)" % (TILING, TILING, REPEAT_CM, UV_UNIT_CM))
    print("DONE import_floor_material: ok")


main()
