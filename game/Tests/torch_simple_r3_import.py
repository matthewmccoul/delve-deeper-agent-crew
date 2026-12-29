# T006 torch simple r3 (dark walnut), import the curator's glb (torch_simple_r3_PLACEHOLDER.glb) with its embedded textures.
# Run INSIDE the Unreal Editor through orchestration/unreal_test.sh. Writes torch_simple_r3_import_result.txt next to itself.
# Imports into /Game/Props/Torch/torch_simple_r3. Makes no textures or models and changes no material values.
# Same method as torch_simple_r2_import.py. Lists every asset created, with class, parent, slot materials,
# static mesh bounds in centimetres, and sockets (flame_socket is expected if the importer keeps empty nodes).
import os
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "torch_simple_r3_import_result.txt")
LINES = []
FAILS = []

DEST = "/Game/Props/Torch/torch_simple_r3"
GLB_NAME = "torch_simple_r3_PLACEHOLDER.glb"
# Windows network paths to the crew work folder (the WSL distro name is not confirmed here).
GLB_DIRS = [
    r"\\wsl.localhost\Ubuntu-26.04\home\matth\ELVTR-AI-Dev-Course\crew\a8_freeform\work\T005\assets\torch-simple-r3",
    r"\\wsl.localhost\Ubuntu\home\matth\ELVTR-AI-Dev-Course\crew\a8_freeform\work\T005\assets\torch-simple-r3",
    r"\\wsl$\Ubuntu-26.04\home\matth\ELVTR-AI-Dev-Course\crew\a8_freeform\work\T005\assets\torch-simple-r3",
    r"\\wsl$\Ubuntu\home\matth\ELVTR-AI-Dev-Course\crew\a8_freeform\work\T005\assets\torch-simple-r3",
]


def out(text):
    LINES.append(str(text))
    unreal.log("[DDTORCHSR3] " + str(text))


def fail(text):
    FAILS.append(str(text))
    out("FAIL " + str(text))


def path_of(obj):
    try:
        return obj.get_path_name() if obj else "None"
    except Exception:
        return str(obj)


def find_glb():
    for d in GLB_DIRS:
        p = os.path.join(d, GLB_NAME)
        if os.path.isfile(p):
            out("source file " + p + " (" + str(os.path.getsize(p)) + " bytes)")
            return p
    fail("glb not found; tried " + " | ".join(GLB_DIRS))
    return None


def import_glb(src):
    task = unreal.AssetImportTask()
    task.filename = src
    task.destination_path = DEST
    task.destination_name = "torch_simple_r3"
    task.automated = True
    task.replace_existing = True
    task.save = True
    try:
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        out("import_asset_tasks returned; imported paths: " + str([path_of(p) for p in (task.imported_object_paths or [])]))
    except Exception as ex:
        fail("import (" + str(ex) + ")")


def list_created():
    try:
        paths = unreal.EditorAssetLibrary.list_assets(DEST, recursive=True, include_folder=False)
    except Exception as ex:
        fail("list_assets (" + str(ex) + ")")
        return []
    out("ASSETS under " + DEST + ": " + str(len(paths)))
    return [str(p) for p in paths]


def describe_mesh(sm):
    try:
        slots = sm.get_editor_property("static_materials")
    except Exception as ex:
        out("  slots read failed (" + str(ex) + ")")
        slots = []
    out("  slots: " + str(len(slots)))
    for i, slot in enumerate(slots):
        mi = None
        try:
            mi = slot.get_editor_property("material_interface")
        except Exception:
            pass
        out("    slot " + str(i) + " slot_name=" + str(getattr(slot, "material_slot_name", "?")) + " material=" + path_of(mi))
    try:
        if hasattr(sm, "get_bounding_box"):
            lo, hi = sm.get_bounding_box()
            out("  bounds (cm, mesh space) min=(%.2f, %.2f, %.2f) max=(%.2f, %.2f, %.2f)"
                % (lo.x, lo.y, lo.z, hi.x, hi.y, hi.z))
    except Exception as ex:
        out("  bounds read failed (" + str(ex) + ")")
    try:
        if hasattr(sm, "get_sockets"):
            socks = sm.get_sockets()
            out("  sockets: " + str(len(socks)))
            for s in socks:
                loc = s.get_editor_property("relative_location")
                out("    socket " + str(s.get_editor_property("socket_name"))
                    + " at (%.2f, %.2f, %.2f)" % (loc.x, loc.y, loc.z))
    except Exception as ex:
        out("  sockets read failed (" + str(ex) + ")")


def describe(path):
    try:
        obj = unreal.EditorAssetLibrary.load_asset(path)
    except Exception as ex:
        fail("load " + path + " (" + str(ex) + ")")
        return
    if obj is None:
        fail("load returned None " + path)
        return
    cls = obj.get_class().get_name()
    out(cls + " " + path)
    if isinstance(obj, unreal.StaticMesh):
        describe_mesh(obj)
    elif isinstance(obj, unreal.MaterialInstanceConstant) or isinstance(obj, unreal.Material):
        try:
            parent = obj.get_editor_property("parent")
            out("  parent " + path_of(parent))
        except Exception:
            pass


def main():
    out("T006 torch_simple_r3 import: start")
    try:
        src = find_glb()
        if src is not None:
            import_glb(src)
        for p in sorted(list_created()):
            describe(p)
    except Exception as ex:
        fail("unexpected (" + str(ex) + ")")
    result = "RESULT: PASS (no failures)" if not FAILS else "RESULT: FAIL (" + str(len(FAILS)) + " failures)"
    out(result)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(LINES) + "\n")


main()
