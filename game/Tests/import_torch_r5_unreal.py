"""T004 worn wall torch r5 (textured): Unreal Editor import script (run INSIDE the Unreal Editor Python console on the user's PC).

STATUS: NOT RUN. The curator has no Unreal here; this script is untested and was written from the Unreal Python API.
Only the Producer, Software Engineer or QA Tester can run it, through their wrappers.
Imports only the PLACEHOLDER body GLB (needs the glTF Importer plugin; if it is not enabled, use an FBX export).
The four embedded colour maps are part of the GLB; Unreal may create them as textures inside the destination folder.
The flame is not in this file; it attaches at the node named flame_socket (0.58 m above the origin).
"""
import os
import unreal

TORCH_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "torch", "r5"))
DEST = "/Game/Props/TorchR5"  # PROPOSAL; the Software Engineer decides the final path
BODY = os.path.join(TORCH_DIR, "torch_r5_wall_PLACEHOLDER.glb")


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
    body_paths = import_file(BODY, DEST)
    print("torch r5 PLACEHOLDER body imported", body_paths)


if __name__ == "__main__":
    main()
