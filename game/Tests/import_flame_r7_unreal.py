import os
# STATUS: NOT RUN - untested. Written by the Asset Curator (T004, flame r7). Not run in this environment.
# Run inside the Unreal Editor's Python environment only by the Software Engineer / QA Tester wrappers.
# Imports the r7 flame flipbook atlas (6 x 5 cells, 64 px, 30 frames) as a texture set for M_TorchFlame.
import unreal

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "torch", "flame_r7", "flame_flipbook_atlas.png")
DEST_DIR = "/Game/Props/Torch"
DEST_NAME = "flame_flipbook_atlas"

task = unreal.AssetImportTask()
task.filename = SRC
task.destination_path = DEST_DIR
task.destination_name = DEST_NAME
task.replace_existing = True
task.automated = True
task.save = False

unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

tex_path = DEST_DIR + "/" + DEST_NAME
tex = unreal.EditorAssetLibrary.load_asset(tex_path)
if tex is None:
    raise RuntimeError("import failed: " + tex_path)

tex.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
tex.set_editor_property("never_stream", True)
tex.set_editor_property("srgb", True)
unreal.EditorAssetLibrary.save_loaded_asset(tex)
print("imported " + tex_path)
