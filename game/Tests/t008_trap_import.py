"""T008 trap importer (brief T008-sw-trap-looks): the six trap models from work/T008/assets/traps take the place of the
plain placeholder boxes. Each goes to /Game/T007/<name>/<name>/StaticMeshes/<name>, the first place DDAssets::Mesh looks
(DDAssets.cpp line 167), so DDTraps.cpp finds it by its id with no DDAssets change. Same pattern as t008_chest_import.py:
reuses Tests/t006_import.py (minus its trailing main() call). The GLBs are copied byte for byte, the size is checked, and
the collision is removed (the trap plates are NoCollision in DDTraps.cpp anyway).
Run: orchestration/unreal_test.sh t008_trap_import.py. Writes t008_trap_import_result.txt."""
import os
import shutil
import types
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
T006 = os.path.join(HERE, "t006_import.py")
ASSETS = r"\\wsl.localhost\Ubuntu\home\matth\ELVTR-AI-Dev-Course\crew\a8_freeform\work\T008\assets\traps"
TRAPS = ("trap_pit_closed", "trap_pit_open", "trap_darts_plate", "trap_darts_wall", "trap_gust_plate", "trap_gust_wall")
PH = "_PLACEHOLDER"  # not used by the trap files; stripped anyway if present
ROOT = "/Game/T007"

# t006_import.py without its trailing main() call (that call would import the T006 folder).
SRC = open(T006, encoding="utf-8").read()
assert "\nmain()\n" in SRC, "t006_import.py: trailing main() call not found"
m = types.ModuleType("t006_import")
m.__file__ = T006  # t006 reads __file__ at module level
exec(compile(SRC.replace("\nmain()\n", "\n"), T006, "exec"), m.__dict__)
m.ASSETS, m.TAG = ASSETS, "[T008IMP]"
m.OUT = os.path.join(HERE, "t008_trap_import_result.txt")
m.MANIFEST = os.path.join(HERE, "t008_trap_import_manifest.json")


def import_named(glb, dest):
    # Same as the chest run: a byte-for-byte copy named <name>.glb is imported from the project's Saved folder
    # (scratch), so the folder comes out as /Game/T007/<name>/<name>/StaticMeshes/<name>.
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
    sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    if sub is None or not hasattr(sub, "remove_collisions"):
        return "NOT removed (no remove_collisions in this build)"
    sub.remove_collisions(sm)
    return "removed (no collision)"


m.import_glb, m.set_collision_usable = import_named, no_collision


def main():
    manifests = m.load_manifest()
    ok_all = True
    for name in TRAPS:
        glb = os.path.join(ASSETS, name + ".glb")
        m.out("GLB %s | %d bytes" % (glb, os.path.getsize(glb)))
        # process() imports to DEST_ROOT + "/" + name; DEST_ROOT is /Game/T007/<name>, so the folder is /Game/T007/<name>/<name>
        m.DEST_ROOT = ROOT + "/" + name
        # own manifest key, so earlier runs' stamps do not make this run skip
        mf = manifests.setdefault("T008-trap " + m.DEST_ROOT, {})
        ok = m.process(name, glb, mf)
        ok_all = ok_all and bool(ok)
        m.save_manifest(manifests)
    m.out("RESULT: " + ("ALL IN" if ok_all and not m.FAILS else "NOT ALL IN"))
    with open(m.OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(m.LINES) + "\n")


main()
