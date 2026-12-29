"""T007 icon importer, the five item pictures only (brief T007-sw-import-icons).
Copy of the picture part of Tests/t007_import.py: same header, same settings, same folder, no models.
Run: orchestration/unreal_test.sh t007_import_icons.py. Ends well inside the 45 seconds."""
import os
import time
import types
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
T006 = os.path.join(HERE, "t006_import.py")
ASSETS = r"\\wsl.localhost\Ubuntu\home\matth\ELVTR-AI-Dev-Course\crew\a8_freeform\work\T007\assets"
ICONS = ("torch_dark", "spell_firebolt", "spell_mend", "spell_frost", "spell_unlock")
DEST = "/Game/T007/Icons"

# t006_import.py without its trailing main() call (that call would import the T006 folder).
SRC = open(T006, encoding="utf-8").read()
assert "\nmain()\n" in SRC, "t006_import.py: trailing main() call not found"
m = types.ModuleType("t006_import")
m.__file__ = T006  # t006 reads __file__ at module level
exec(compile(SRC.replace("\nmain()\n", "\n"), T006, "exec"), m.__dict__)
m.ASSETS, m.TAG = ASSETS, "[T007ICO]"
m.OUT, m.MANIFEST = os.path.join(HERE, "t007_import_icons_result.txt"), os.path.join(HERE, "t007_import_icons_manifest.json")


def import_picture(png, dest, name, pics):
    # Same settings as t007_import.py: interface texture, no mip maps, never streamed.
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


def main():
    manifests = m.load_manifest()
    pics = manifests.setdefault("pictures", {})
    done = fails = 0
    for name in ICONS:
        png = os.path.join(ASSETS, name, "icon_" + name + ".png")
        label = "PICTURE icon_" + name
        try:
            ok = import_picture(png, DEST, "icon_" + name, pics)
        except Exception as ex:
            ok = False
            m.fail(label + " (" + str(ex)[:120] + ")")
        done += bool(ok)
        fails += not ok
        m.save_manifest(manifests)
    m.out("icons in or skipped: %d | failed: %d | left: 0" % (done, fails))
    m.out("RESULT: " + ("ALL IN" if fails == 0 else "NOT ALL IN"))


main()
