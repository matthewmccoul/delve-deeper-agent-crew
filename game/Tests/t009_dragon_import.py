"""T009 dragon importer (brief T009 piece dragon-import), reusing Tests/t006_import.py as t007_import.py does.
Imports work/T009/assets/dragon/dragon.glb into /Game/T006/dragon (same sub-folder layout as the T007 models),
then makes every fire material slot see-through (M_dragon_fire, translucent, opacity FIRE_OPACITY).
Run: orchestration/unreal_test.sh t009_dragon_import.py. Prints one line per step and a last line
'T009 IMPORT OK' or 'T009 IMPORT FAILED: <why>'."""
import os
import types
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
T006 = os.path.join(HERE, "t006_import.py")
GLB = r"\\wsl.localhost\Ubuntu\home\matth\ELVTR-AI-Dev-Course\crew\a8_freeform\work\T009\assets\dragon\dragon.glb"
DEST_ROOT = "/Game/T006"  # the model lands in /Game/T006/dragon (stem = dragon), like the T006/T007 monsters
DRAGON_DIR = DEST_ROOT + "/dragon"
FIRE_OPACITY = 0.35
FIRE_COLOUR = (1.0, 0.45, 0.1)  # fallback; the imported fire material's base colour is not read (no simple API)
FIRE_MAT_NAME = "M_dragon_fire"
PH = "_PLACEHOLDER"
LINES = []

# t006_import.py without its trailing main() call (that call would import the T006 folder).
SRC = open(T006, encoding="utf-8").read()
assert "\nmain()\n" in SRC, "t006_import.py: trailing main() call not found"
m = types.ModuleType("t006_import")
m.__file__ = T006  # t006 reads __file__ at module level
exec(compile(SRC.replace("\nmain()\n", "\n"), T006, "exec"), m.__dict__)
m.TAG = "[T009IMP]"
m.OUT, m.MANIFEST = os.path.join(HERE, "t009_import_result.txt"), os.path.join(HERE, "t009_import_manifest.json")


def say(text):
    LINES.append(text)
    print(text)


def import_named(glb, dest):
    # same as t007_import.py: the asset is named after the file stem
    task = unreal.AssetImportTask()
    task.filename, task.destination_path = glb, dest
    task.destination_name = os.path.splitext(os.path.basename(glb))[0].replace(PH, "")
    task.automated = task.replace_existing = task.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    return [str(p) for p in task.imported_object_paths]


m.import_glb = import_named


def skel_mesh(path):
    for p in unreal.EditorAssetLibrary.list_assets(path, recursive=True, include_folder=False):
        obj = unreal.EditorAssetLibrary.load_asset(p)
        if isinstance(obj, unreal.SkeletalMesh):
            return obj
    return None


def list_made_assets():
    made = []
    for p in unreal.EditorAssetLibrary.list_assets(DRAGON_DIR, recursive=True, include_folder=False):
        obj = unreal.EditorAssetLibrary.load_asset(p)
        cls = obj.get_class().get_name() if obj is not None else "unloaded"
        made.append((cls, p, obj))
    return made


def fire_slots(sm):
    """Return (slot names, indices of slots whose slot or material name contains 'fire' or 'flame')."""
    names, fire = [], []
    for i, entry in enumerate(sm.get_editor_property("materials")):
        slot = str(entry.get_editor_property("material_slot_name"))
        mi = entry.get_editor_property("material_interface")
        mname = mi.get_name() if mi is not None else ""
        names.append("%s (%s)" % (slot, mname or "no material"))
        if any(w in slot.lower() or w in mname.lower() for w in ("fire", "flame")):
            fire.append(i)
    return names, fire


def make_fire_material():
    path = DRAGON_DIR + "/" + FIRE_MAT_NAME
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        FIRE_MAT_NAME, DRAGON_DIR, unreal.Material, unreal.MaterialFactoryNew())
    mel = unreal.MaterialEditingLibrary
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    try:
        mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    except Exception as ex:
        say("T009 fire: shading model left as default (%s)" % str(ex)[:100])
    colour = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -400, 0)
    colour.set_editor_property("constant", unreal.LinearColor(FIRE_COLOUR[0], FIRE_COLOUR[1], FIRE_COLOUR[2], 1.0))
    mel.connect_material_property(colour, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    opac = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -400, 200)
    opac.set_editor_property("r", FIRE_OPACITY)
    mel.connect_material_property(opac, "", unreal.MaterialProperty.MP_OPACITY)
    mel.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat


def assign(sm, idx, mat):
    if hasattr(sm, "set_material"):
        sm.set_material(idx, mat)
    else:
        materials = sm.get_editor_property("materials")
        materials[idx].set_editor_property("material_interface", mat)
        sm.set_editor_property("materials", materials)


def main():
    try:
        if not os.path.isfile(GLB):
            say("T009 IMPORT FAILED: no dragon.glb at %s" % GLB)
            return

        # 1. import, resumable through the t006 manifest like t007 does
        manifests = m.load_manifest()
        manifest = manifests.setdefault(DEST_ROOT, {})
        m.DEST_ROOT = DEST_ROOT
        ok = m.process("dragon", GLB, manifest)
        m.save_manifest(manifests)
        say("T009 import: dragon -> %s | %s" % (DRAGON_DIR, "ok" if ok else "NOT ok, see the log above"))

        # 2. what was made
        sm = skel_mesh(DRAGON_DIR)
        made = list_made_assets()
        for cls, p, _ in made:
            say("T009 asset: %s | %s" % (cls, p))
        if sm is None:
            say("T009 IMPORT FAILED: no SkeletalMesh under %s" % DRAGON_DIR)
            return
        clip_names = [os.path.basename(p).lower() for _, p, _ in made]
        has_idle = any("idle" in n for n in clip_names)
        has_fire = any("firebreath" in n for n in clip_names)
        say("T009 clips: idle %s | firebreath %s" % ("found" if has_idle else "MISSING",
                                                    "found" if has_fire else "MISSING"))

        # 3. fire material slots
        names, fire = fire_slots(sm)
        if not fire:
            say("T009 fire: no fire slot found; slots are %s" % "; ".join(names))
        else:
            mat = make_fire_material()
            for idx in fire:
                assign(sm, idx, mat)
                say("T009 fire: slot %d -> %s (opacity %.2f)" % (idx, mat.get_path_name(), FIRE_OPACITY))
            unreal.EditorAssetLibrary.save_loaded_asset(sm)

        # 4. save
        unreal.EditorAssetLibrary.save_loaded_asset(sm)
        say("T009 IMPORT OK")
    except Exception as ex:
        say("T009 IMPORT FAILED: %s" % str(ex)[:300])
    finally:
        with open(os.path.join(HERE, "t009_import_log.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(LINES) + "\n")


main()
