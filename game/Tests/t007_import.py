"""T007 importer (brief T007-sw-import), reusing Tests/t006_import.py with the T007 folders.
Run: orchestration/unreal_test.sh t007_import.py. Resumable: unchanged items skip; stops after BUDGET s."""
import os
import time
import types
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
T006 = os.path.join(HERE, "t006_import.py")
ASSETS = r"\\wsl.localhost\Ubuntu\home\matth\ELVTR-AI-Dev-Course\crew\a8_freeform\work\T007\assets"
BUDGET = 30.0
MONSTERS = ("mon_1", "mon_2", "mon_3", "bandit", "bandit_boss")  # /Game/T006/<id>, all clips
BODIES = ("body_m", "body_f")  # every part on one skeleton; body.glb with its clip
TOWN = {"clerk": "clerk.glb"}  # town people: /Game/T006/<id>, where DDSceneLayout looks; only the newest file (clerk_v2/v3 are earlier tries)
COLLIDE = ("trap_gust", "search_stone")  # the only items with collision
PH = "_PLACEHOLDER"

# t006_import.py without its trailing main() call (that call would import the T006 folder).
SRC = open(T006, encoding="utf-8").read()
assert "\nmain()\n" in SRC, "t006_import.py: trailing main() call not found"
m = types.ModuleType("t006_import")
m.__file__ = T006  # t006 reads __file__ at module level
exec(compile(SRC.replace("\nmain()\n", "\n"), T006, "exec"), m.__dict__)
m.ASSETS, m.TAG = ASSETS, "[T007IMP]"
m.OUT, m.MANIFEST = os.path.join(HERE, "t007_import_result.txt"), os.path.join(HERE, "t007_import_manifest.json")


def import_named(glb, dest):
    task = unreal.AssetImportTask()
    task.filename, task.destination_path = glb, dest
    task.destination_name = os.path.splitext(os.path.basename(glb))[0].replace(PH, "")
    task.automated = task.replace_existing = task.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    return [str(p) for p in task.imported_object_paths]


orig_collide = m.set_collision_usable


def collision_rule(sm):
    if any("/%s/" % c in sm.get_path_name() for c in COLLIDE):
        return orig_collide(sm)
    sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    if sub is None or not hasattr(sub, "remove_collisions"):
        return "NOT removed (no remove_collisions in this build)"
    sub.remove_collisions(sm)
    return "removed (no collision)"


m.import_glb, m.set_collision_usable = import_named, collision_rule


def primary(files, ext):
    return [f for f in files if f.endswith(ext)
            and not (f[:-len(ext)].endswith(PH) and f[:-len(ext) - len(PH)] + ext in files)]


def import_picture(png, dest, name, pics):
    stamp = {"size": os.path.getsize(png), "mtime": int(os.path.getmtime(png))}
    path = dest + "/" + name
    if pics.get(path) == stamp and unreal.EditorAssetLibrary.does_asset_exist(path):
        m.out("SKIP %s: unchanged" % path)
        return True
    task = unreal.AssetImportTask()
    task.filename, task.destination_path, task.destination_name = png, dest, name
    task.automated = task.replace_existing = task.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    tex = unreal.EditorAssetLibrary.load_asset(path)
    tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property("never_stream", True)
    unreal.EditorAssetLibrary.save_loaded_asset(tex)
    pics[path] = stamp
    m.out("PICTURE %s | interface texture, no mip maps" % path)
    return True


def skel_mesh(path):
    for p in unreal.EditorAssetLibrary.list_assets(path, recursive=True, include_folder=False):
        obj = unreal.EditorAssetLibrary.load_asset(p)
        if isinstance(obj, unreal.SkeletalMesh):
            return obj
    return None


def skeleton_check(folder):
    root = "/Game/T007/" + folder
    body = skel_mesh(root + "/body")
    if body is None:
        return "body not in yet"
    base = body.get_editor_property("skeleton")
    names = [f[:-4].replace(PH, "") for f in sorted(primary(os.listdir(os.path.join(ASSETS, folder)), ".glb"))]
    names = [n for n in names if n != "body"]
    shared = 0
    for n in names:
        part = skel_mesh(root + "/" + n)
        sk = part.get_editor_property("skeleton") if part else None
        if sk is not None and base is not None and sk.get_path_name() == base.get_path_name():
            shared += 1
        else:
            why = "not in yet" if part is None else "own skeleton " + (sk.get_path_name() if sk else "none")
            m.out("SKELETON %s/%s: %s" % (folder, n, why))
    return "%d of %d parts on the body skeleton" % (shared, len(names))


def main():
    t0, manifests = time.time(), m.load_manifest()
    pics = manifests.setdefault("pictures", {})
    items = []
    for folder in sorted(os.listdir(ASSETS)):
        fdir = os.path.join(ASSETS, folder)
        if folder.startswith(("_", "curator-")) or not os.path.isdir(fdir):
            continue
        files = sorted(os.listdir(fdir))
        root = "/Game/T007/" + folder if folder in BODIES else "/Game/T006" if folder in MONSTERS or folder in TOWN else "/Game/T007"
        for f in primary(files, ".glb"):
            if folder in TOWN and f != TOWN[folder]:
                continue
            stem, glb = f[:-4].replace(PH, ""), os.path.join(fdir, f)
            items.append(("MODEL " + stem, lambda r=root, s=stem, g=glb: run_model(r, s, g, manifests)))
        for f in primary(files, ".png"):
            if f.startswith("icon_") or (folder == "effects" and f.startswith("fx_")):
                dest = "/Game/T007/Effects" if folder == "effects" else "/Game/T007/Icons"
                name = f[:-4].replace(PH, "")
                items.append(("PICTURE " + name, lambda p=os.path.join(fdir, f), d=dest, n=name: import_picture(p, d, n, pics)))
    done = fails = left = 0
    for i, (label, fn) in enumerate(items):
        if time.time() - t0 > BUDGET:
            left = len(items) - i
            m.out("TIME BUDGET (%d s) reached: %d left for the next run" % (BUDGET, left))
            break
        try:
            ok = fn()
        except Exception as ex:
            ok = False
            m.fail(label + " (" + str(ex)[:120] + ")")
        done += bool(ok)
        fails += not ok
        m.save_manifest(manifests)
    m.out("body parts on the body skeleton: " + ("; ".join(skeleton_check(f) for f in BODIES) if left == 0 else "waits until every item is in"))
    m.out("in or skipped: %d | failed: %d | left for the next run: %d" % (done, fails, left))
    m.out("RESULT: " + ("ALL IN" if fails == 0 and left == 0 else "NOT ALL IN"))
    with open(m.OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(m.LINES) + "\n")


def run_model(root, stem, glb, manifests):
    m.DEST_ROOT = root
    return m.process(stem, glb, manifests.setdefault(root, {}))


main()
