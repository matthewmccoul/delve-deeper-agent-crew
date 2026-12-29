"""T008 chest importer (brief T008-sw-chest-looks): the new chest base, lid and hoard take the place of the T007 ones.
Same asset names and folders as the old chests (/Game/T007/<name>/<name>), same rules as t007_import.py (PLACEHOLDER
suffix stripped, nanite off, no collision for chests). Reuses Tests/t006_import.py. The old GLBs in work/T007 are not touched.
Run: orchestration/unreal_test.sh t008_chest_import.py. Writes t008_chest_import_result.txt."""
import os
import shutil
import types
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
T006 = os.path.join(HERE, "t006_import.py")
ASSETS = r"\\wsl.localhost\Ubuntu\home\matth\ELVTR-AI-Dev-Course\crew\a8_freeform\work\T008\assets\chests"
CHESTS = ("chest_base", "chest_lid", "chest_hoard")
PH = "_PLACEHOLDER"
# Where the game looks first (DDAssets.cpp): /Game/T007/<name>/<name>/StaticMeshes/<name>. The old
# /Game/T007/<name>/<name>_PLACEHOLDER folders are not touched: they stay as they are.
ROOT = "/Game/T007"

# t006_import.py without its trailing main() call (that call would import the T006 folder).
SRC = open(T006, encoding="utf-8").read()
assert "\nmain()\n" in SRC, "t006_import.py: trailing main() call not found"
m = types.ModuleType("t006_import")
m.__file__ = T006  # t006 reads __file__ at module level
exec(compile(SRC.replace("\nmain()\n", "\n"), T006, "exec"), m.__dict__)
m.ASSETS, m.TAG = ASSETS, "[T008IMP]"
m.OUT = os.path.join(HERE, "t008_chest_import_result.txt")
m.MANIFEST = os.path.join(HERE, "t008_chest_import_manifest.json")


def import_named(glb, dest):
    # The importer makes a folder named after the file's stem. The file is chest_base_PLACEHOLDER.glb, which would
    # give .../chest_base_PLACEHOLDER/StaticMeshes/chest_base (not where the game looks). So a byte-for-byte copy
    # named chest_base.glb is imported from the project's Saved folder (scratch), and the folder comes out as
    # /Game/T007/<name>/<name>/StaticMeshes/<name>, the game's first lookup (DDAssets.cpp line 167).
    name = os.path.splitext(os.path.basename(glb))[0].replace(PH, "")
    scratch = os.path.join(unreal.Paths.project_saved_dir(), "T008_import")
    os.makedirs(scratch, exist_ok=True)
    clean = os.path.join(scratch, name + ".glb")
    shutil.copyfile(glb, clean)
    if os.path.getsize(clean) != os.path.getsize(glb):
        raise RuntimeError("copy of %s differs in size" % glb)
    task = unreal.AssetImportTask()
    task.filename, task.destination_path = clean, os.path.dirname(dest)
    task.destination_name = name
    task.automated = task.replace_existing = task.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    return [str(p) for p in task.imported_object_paths]


def no_collision(sm):
    # Same as the T007 run: the chests had no collision there, so they get none now.
    sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    if sub is None or not hasattr(sub, "remove_collisions"):
        return "NOT removed (no remove_collisions in this build)"
    sub.remove_collisions(sm)
    return "removed (no collision)"


m.import_glb, m.set_collision_usable = import_named, no_collision


def main():
    manifests = m.load_manifest()
    ok_all = True
    for name in CHESTS:
        glb = os.path.join(ASSETS, name + PH + ".glb")
        m.out("GLB %s | %d bytes" % (glb, os.path.getsize(glb)))
        # process() imports to DEST_ROOT + "/" + name; here DEST_ROOT is /Game/T007/<name>, so the folder is /Game/T007/<name>/<name>
        m.DEST_ROOT = ROOT + "/" + name
        # own manifest key, so the failed first run's stamps do not make this run skip
        mf = manifests.setdefault("T008-v2 " + m.DEST_ROOT, {})
        ok = m.process(name, glb, mf)
        ok_all = ok_all and bool(ok)
        m.save_manifest(manifests)
    m.out("RESULT: " + ("ALL IN" if ok_all and not m.FAILS else "NOT ALL IN"))
    with open(m.OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(m.LINES) + "\n")


main()
