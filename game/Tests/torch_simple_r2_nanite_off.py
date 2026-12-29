# T004 torch simple-r2, turn Nanite OFF on the static meshes under /Game/Props/Torch/torch_simple_r2, then save them.
# Run INSIDE the Unreal Editor through orchestration/unreal_test.sh. Writes torch_simple_r2_nanite_off_result.txt next to itself.
# Changes only each static mesh's Nanite setting (enabled = False). Changes no material, no texture, no level actor.
# Reads the setting back from the in-memory asset after the save and reports it, and reports the save result.
import os
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "torch_simple_r2_nanite_off_result.txt")
DEST = "/Game/Props/Torch/torch_simple_r2"
EXPECT = 12
LINES = []
FAILS = []


def out(text):
    LINES.append(str(text))
    unreal.log("[DDNANITE] " + str(text))


def fail(text):
    FAILS.append(str(text))
    out("FAIL " + str(text))


def path_of(obj):
    try:
        return obj.get_path_name() if obj else "None"
    except Exception:
        return str(obj)


def struct_get(s, name):
    try:
        return getattr(s, name)
    except Exception:
        return s.get_editor_property(name)


def nanite_enabled(sm):
    s = sm.get_editor_property("nanite_settings")
    return bool(struct_get(s, "enabled"))


def static_mesh_subsystem():
    try:
        return unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    except Exception as ex:
        out("INFO StaticMeshEditorSubsystem not used (" + str(ex) + ")")
        return None


def set_nanite_off(sm, sub):
    s = sm.get_editor_property("nanite_settings")
    s.enabled = False
    if sub is not None:
        try:
            sub.set_nanite_settings(sm, s, True)
            return "StaticMeshEditorSubsystem.set_nanite_settings (rebuild on)"
        except Exception as ex:
            out("INFO set_nanite_settings not used on " + sm.get_name() + " (" + str(ex) + ")")
    sm.set_editor_property("nanite_settings", s)
    return "set_editor_property('nanite_settings')"


def run_one(path, sub):
    try:
        sm = unreal.EditorAssetLibrary.load_asset(path)
    except Exception as ex:
        fail("load " + path + " (" + str(ex) + ")")
        return False
    if sm is None or not isinstance(sm, unreal.StaticMesh):
        out("skip (not a StaticMesh): " + path)
        return False
    try:
        before = nanite_enabled(sm)
    except Exception as ex:
        fail("read nanite before " + path + " (" + str(ex) + ")")
        return False
    try:
        how = set_nanite_off(sm, sub)
    except Exception as ex:
        fail("set nanite " + path + " (" + str(ex) + ")")
        return False
    try:
        saved = unreal.EditorAssetLibrary.save_loaded_asset(sm)
    except Exception as ex:
        saved = False
        fail("save " + path + " (" + str(ex) + ")")
    try:
        after = nanite_enabled(sm)
    except Exception as ex:
        after = None
        fail("read nanite after " + path + " (" + str(ex) + ")")
    sub_read = "not read"
    if sub is not None:
        try:
            sub_read = str(struct_get(sub.get_nanite_settings(sm), "enabled"))
        except Exception as ex:
            sub_read = "NOT RUN (" + str(ex) + ")"
    out("MESH " + path_of(sm) + " | nanite enabled before=%s after=%s (subsystem read: %s) | set by %s | saved=%s"
        % (before, after, sub_read, how, saved))
    if after is not False:
        fail("nanite still enabled on " + path_of(sm))
        return False
    if saved is not True:
        fail("save returned " + str(saved) + " for " + path_of(sm))
        return False
    return True


def main():
    out("T004 torch_simple_r2 Nanite off: start")
    try:
        paths = [str(p) for p in unreal.EditorAssetLibrary.list_assets(DEST, recursive=True, include_folder=False)]
    except Exception as ex:
        fail("list_assets (" + str(ex) + ")")
        paths = []
    meshes = []
    for p in sorted(paths):
        try:
            obj = unreal.EditorAssetLibrary.load_asset(p)
        except Exception:
            obj = None
        if obj is not None and isinstance(obj, unreal.StaticMesh):
            meshes.append(p)
    out("static meshes under " + DEST + ": " + str(len(meshes)) + " (expected " + str(EXPECT) + ")")
    if len(meshes) != EXPECT:
        fail("static mesh count " + str(len(meshes)) + " is not " + str(EXPECT))
    sub = static_mesh_subsystem()
    ok = 0
    for p in meshes:
        try:
            if run_one(p, sub):
                ok += 1
        except Exception as ex:
            fail("unexpected on " + p + " (" + str(ex) + ")")
    out("meshes set Nanite off and saved: %d of %d" % (ok, len(meshes)))
    result = "RESULT: PASS (no failures)" if not FAILS else "RESULT: FAIL (" + str(len(FAILS)) + " failures)"
    out(result)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(LINES) + "\n")


main()
