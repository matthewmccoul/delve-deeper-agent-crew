"""T004 torch r3: Unreal Editor import script (run INSIDE the Unreal Editor Python console on the user's PC).

STATUS: NOT RUN. The curator has no Unreal here; this script is untested and was written from the Unreal Python API.
Only the Producer, Software Engineer or QA Tester can run it, through their wrappers.

Imports:
  - the flipbook atlas as a texture (nearest filter, no mips, no compression), for a flipbook flame material;
  - the torch body GLB (needs the glTF Importer plugin enabled; if it is not, use an FBX export).
The flame material graph is NOT built here; see flame_note_r3.md.
"""
import os
import unreal

TORCH_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "torch", "out_r3"))
DEST = "/Game/Props/Torch"  # PROPOSAL; the Software Engineer decides the final path
ATLAS = os.path.join(TORCH_DIR, "flame_flipbook_atlas.png")
BODY = os.path.join(TORCH_DIR, "torch_r3_body.glb")


def import_file(path, dest, options=None):
    task = unreal.AssetImportTask()
    task.filename = path
    task.destination_path = dest
    task.automated = True
    task.replace_existing = True
    task.save = True
    if options is not None:
        task.options = options
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    return task.imported_object_paths


def main():
    atlas_paths = import_file(ATLAS, DEST)
    for p in atlas_paths:
        tex = unreal.EditorAssetLibrary.load_asset(p)
        if isinstance(tex, unreal.Texture2D):
            tex.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
            tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
            tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_DEFAULT)
            tex.set_editor_property("never_stream", True)
            unreal.EditorAssetLibrary.save_loaded_asset(tex)
            print("atlas texture", p, "nearest, no mips")
    body_paths = import_file(BODY, DEST)
    print("body imported", body_paths)


if __name__ == "__main__":
    main()
