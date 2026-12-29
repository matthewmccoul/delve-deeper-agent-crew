"""T008 chest listing (brief T008-sw-chest-looks): read-only. Lists the assets the editor holds under the three chest
folders, so the import can be checked against what the game reads. Writes t008_chest_list_result.txt.
Run: orchestration/unreal_test.sh t008_chest_list.py"""
import os
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t008_chest_list_result.txt")
lines = []


def out(s):
    lines.append(s)
    unreal.log("[T008LIST] " + s)


for root in ("/Game/T007/chest_base", "/Game/T007/chest_lid", "/Game/T007/chest_hoard"):
    out("DIR %s exists=%s" % (root, unreal.EditorAssetLibrary.does_directory_exist(root)))
    for p in sorted(unreal.EditorAssetLibrary.list_assets(root, recursive=True, include_folder=False)):
        out("  ASSET " + str(p))

out("DIR /Game/T007 children (folders and assets, not recursive):")
for p in sorted(unreal.EditorAssetLibrary.list_assets("/Game/T007", recursive=False, include_folder=True)):
    out("  " + str(p))

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
