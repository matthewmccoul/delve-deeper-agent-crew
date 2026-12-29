# Unreal Engine import script for the T004 wall torch (version r2).
# Status: NOT RUN. Written by development-asset-curator; not tested in Unreal.
# Run inside the Unreal Editor's Python console (Tools > Execute Python Script),
# or with UnrealEditor-Cmd.exe -ExecutePythonScript=<this file>.
# It imports the GLB into a game folder. The FBX is the fallback source.
#
# Scale: the source FBX is in centimetres (inog torch.fbx, Scaling 8,8,100 with
# Rotation -90 about X). The GLB was written in metres (about 2.08 m tall).
# Check the imported scale against a door (about 2 m) before use.
#
# The flame is a PLACEHOLDER (two crossed cards with a flicker scale animation).
# It needs a real Niagara or particle effect from the Software Engineer.

import os
import unreal

GLB_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "torch", "out", "torch_inog_flame.glb")
FBX_FALLBACK = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "downloads", "inog_3d_torch",
    "unpacked", "torch.fbx")
DEST_FOLDER = "/Game/Props/WallTorch_PLACEHOLDER"
SOURCE = GLB_PATH if os.path.exists(GLB_PATH) else FBX_FALLBACK


def import_source(source_path, dest_folder):
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", os.path.normpath(source_path))
    task.set_editor_property("destination_path", dest_folder)
    task.set_editor_property("destination_name", "SM_WallTorch_PLACEHOLDER")
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    imported = list(task.get_editor_property("imported_object_paths") or [])
    return imported


if __name__ == "__main__":
    print("[torch import] source:", SOURCE)
    if not os.path.exists(SOURCE):
        raise SystemExit("[torch import] source file missing: " + SOURCE)
    paths = import_source(SOURCE, DEST_FOLDER)
    print("[torch import] imported objects:", paths)
    print("[torch import] NOTE: placeholder flame; scale and look not verified.")
