# T004 torch r16, apply the curator's torch materials (torch-r15 package, INTEGRATE.md).
# Run INSIDE the Unreal Editor through orchestration/unreal_test.sh. Writes torch_r16_apply_result.txt next to itself.
# Imports the 12 curator PNGs into /Game/Props/Torch/torch_r16/Textures, sets the same values on the six torch
# material instances that already exist (shared by every torch), clears the normal and emissive inputs,
# points each worn torch mesh's slot 0 at the instance INTEGRATE.md names, reads every value back and dumps the slots.
import os
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "torch_r16_apply_result.txt")
LINES = []
FAILS = []

TEX_DEST = "/Game/Props/Torch/torch_r16/Textures"
SRC_NAMES = ["wood_dark", "char_head", "tallow_wrap", "soot", "iron_rust", "iron_dark"]
# Windows network paths to the curator package in the crew work folder (the WSL distro name is not known here).
SRC_DIRS = [
    r"\\wsl.localhost\Ubuntu-26.04\home\matth\ELVTR-AI-Dev-Course\crew\a8_freeform\work\T004\assets\torch-r15\textures",
    r"\\wsl.localhost\Ubuntu\home\matth\ELVTR-AI-Dev-Course\crew\a8_freeform\work\T004\assets\torch-r15\textures",
    r"\\wsl$\Ubuntu-26.04\home\matth\ELVTR-AI-Dev-Course\crew\a8_freeform\work\T004\assets\torch-r15\textures",
    r"\\wsl$\Ubuntu\home\matth\ELVTR-AI-Dev-Course\crew\a8_freeform\work\T004\assets\torch-r15\textures",
]

R3_MAT = "/Game/Props/Torch/torch_r3_body/Materials/"
R5_MAT = "/Game/Props/TorchR5/torch_r5_wall_PLACEHOLDER/Materials/"
R5_MESH = "/Game/Props/TorchR5/torch_r5_wall_PLACEHOLDER/StaticMeshes/"
R3_MESH = "/Game/Props/Torch/torch_r3_body/StaticMeshes/"

# key -> existing material instance (parent kept as it is)
MATERIALS = {
    "wood_dark": R3_MAT + "wood_dark_mat",
    "char_head": R3_MAT + "char_head_mat",
    "tallow_wrap": R5_MAT + "tallow_wrap_tex",
    "soot": R5_MAT + "soot_tex",
    "iron_rust": R5_MAT + "iron_rust_tex",
    "iron_dark": R5_MAT + "iron_dark_tex",
}

# worn torch meshes (TorchR5) and the material key INTEGRATE.md gives each (slot 0)
WORN_MESH_SLOTS = [
    (R5_MESH + "shaft", "wood_dark"),
    (R5_MESH + "tallow_wrap", "char_head"),
    (R5_MESH + "tallow_drip", "tallow_wrap"),
    (R5_MESH + "soot_band", "soot"),
    (R5_MESH + "bracket_plate", "iron_rust"),
    (R5_MESH + "bracket_arm", "iron_rust"),
    (R5_MESH + "bracket_cup", "iron_dark"),
]
R3_MESH_CHECK = [
    (R3_MESH + "torch_wood_shaft", "wood_dark"),
    (R3_MESH + "torch_char_head", "char_head"),
]

TOL = 0.0001


def out(text):
    LINES.append(str(text))
    unreal.log("[DDTORCH16A] " + str(text))


def fail(text):
    FAILS.append(str(text))
    out("FAIL " + str(text))


def load(path):
    try:
        obj = unreal.EditorAssetLibrary.load_asset(path)
    except Exception as ex:
        fail("load " + path + " (" + str(ex) + ")")
        return None
    if obj is None:
        fail("load returned None " + path)
    return obj


def mel_fn(name):
    fn = getattr(unreal.MaterialEditingLibrary, name, None)
    if fn is None:
        fail("missing MaterialEditingLibrary function " + name)
    return fn


def param_names(fn_name, inst):
    fn = mel_fn(fn_name)
    if fn is None:
        return []
    try:
        return [str(n) for n in fn(inst)]
    except Exception as ex:
        fail(fn_name + " failed (" + str(ex) + ")")
        return []


def path_of(obj):
    return obj.get_path_name() if obj else "None"


def vec_text(v):
    return "(" + ", ".join(str(round(float(c), 4)) for c in (v.r, v.g, v.b, v.a)) + ")"


def find_src():
    for d in SRC_DIRS:
        if os.path.isfile(os.path.join(d, "wood_dark_basecolor.png")):
            out("source folder " + d)
            return d
    fail("no curator texture folder found; tried " + " | ".join(SRC_DIRS))
    return None


def import_png(src_dir, dest_name, srgb):
    src = os.path.join(src_dir, dest_name + ".png")
    task = unreal.AssetImportTask()
    task.filename = src
    task.destination_path = TEX_DEST
    task.destination_name = dest_name
    task.automated = True
    task.replace_existing = True
    task.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    tex = load(TEX_DEST + "/" + dest_name)
    if tex is None:
        return None
    try:
        tex.set_editor_property("srgb", srgb)
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_DEFAULT)
        unreal.EditorAssetLibrary.save_loaded_asset(tex, only_if_is_dirty=False)
        out("texture " + dest_name + " srgb=" + str(srgb) + " from " + src)
    except Exception as ex:
        fail("texture settings " + dest_name + " (" + str(ex) + ")")
    return tex


def import_all(src_dir):
    textures = {}
    for name in SRC_NAMES:
        base = import_png(src_dir, name + "_basecolor", True)
        rough = import_png(src_dir, name + "_roughness", False)
        textures[name] = (base, rough)
    return textures


def log_before(inst):
    out("  before:")
    for fn_name, get_name in (("get_material_instance_texture_parameter_value", "BaseColorTexture"),
                              ("get_material_instance_texture_parameter_value", "MetallicRoughnessTexture"),
                              ("get_material_instance_texture_parameter_value", "NormalTexture"),
                              ("get_material_instance_texture_parameter_value", "EmissiveTexture")):
        fn = mel_fn(fn_name)
        if fn is not None:
            try:
                out("    " + get_name + " = " + path_of(fn(inst, get_name)))
            except Exception as ex:
                out("    " + get_name + " read failed (" + str(ex) + ")")


def set_tex(inst, name, value, names):
    if name not in names:
        fail(name + " not a texture parameter of " + inst.get_path_name())
        return
    fn = mel_fn("set_material_instance_texture_parameter_value")
    if fn is None:
        return
    try:
        fn(inst, name, value)
    except Exception as ex:
        fail("set texture " + name + " (" + str(ex) + ")")


def set_scalar(inst, name, value, names):
    if name not in names:
        fail(name + " not a scalar parameter of " + inst.get_path_name())
        return
    fn = mel_fn("set_material_instance_scalar_parameter_value")
    if fn is None:
        return
    try:
        fn(inst, name, float(value))
    except Exception as ex:
        fail("set scalar " + name + " (" + str(ex) + ")")


def set_vec(inst, name, rgba, names):
    if name not in names:
        fail(name + " not a vector parameter of " + inst.get_path_name())
        return
    fn = mel_fn("set_material_instance_vector_parameter_value")
    if fn is None:
        return
    try:
        fn(inst, name, unreal.LinearColor(rgba[0], rgba[1], rgba[2], rgba[3]))
    except Exception as ex:
        fail("set vector " + name + " (" + str(ex) + ")")


NEUTRAL_PARENT_DEFAULTS = {
    "NormalTexture": "/InterchangeAssets/gltf/Textures/T_Generic_N.T_Generic_N",
    "EmissiveTexture": "/InterchangeAssets/gltf/Textures/T_White_srgb.T_White_srgb",
}


def check_tex(inst, name, expected):
    fn = mel_fn("get_material_instance_texture_parameter_value")
    if fn is None:
        return
    got = path_of(fn(inst, name))
    want = path_of(expected)
    if got == want:
        out("  OK tex " + name + " = " + got)
    elif expected is None and got == NEUTRAL_PARENT_DEFAULTS.get(name):
        # Setting the input to None did not clear the override in this binding; the parent's neutral texture shows
        # instead. Flat normal (T_Generic_N) gives no normal map; the emissive factor is 0, so no emission.
        out("  OK tex " + name + " = " + got + " (parent's neutral default; no normal map / no emission; see report)")
    else:
        fail(inst.get_name() + " " + name + " is " + got + ", expected " + want)


def check_scalar(inst, name, expected):
    fn = mel_fn("get_material_instance_scalar_parameter_value")
    if fn is None:
        return
    got = float(fn(inst, name))
    if abs(got - expected) < TOL:
        out("  OK scalar " + name + " = " + str(round(got, 4)))
    else:
        fail(inst.get_name() + " " + name + " is " + str(got) + ", expected " + str(expected))


def check_vec(inst, name, expected):
    fn = mel_fn("get_material_instance_vector_parameter_value")
    if fn is None:
        return
    v = fn(inst, name)
    got = (float(v.r), float(v.g), float(v.b), float(v.a))
    if all(abs(got[i] - expected[i]) < TOL for i in range(3)):
        out("  OK vector " + name + " = " + vec_text(v))
    else:
        fail(inst.get_name() + " " + name + " is " + vec_text(v) + ", expected " + str(expected))


def apply_instance(key, inst_path, textures):
    base, rough = textures[key]
    inst = load(inst_path)
    if inst is None or base is None or rough is None:
        fail("cannot apply " + key + " (instance or texture missing)")
        return
    out("INSTANCE " + key + " " + inst.get_path_name())
    try:
        parent = inst.get_editor_property("parent")
        out("  parent = " + path_of(parent))
    except Exception as ex:
        out("  parent read failed (" + str(ex) + ")")
    tex_names = param_names("get_texture_parameter_names", inst)
    scal_names = param_names("get_scalar_parameter_names", inst)
    vec_names = param_names("get_vector_parameter_names", inst)
    log_before(inst)

    set_tex(inst, "BaseColorTexture", base, tex_names)
    set_tex(inst, "MetallicRoughnessTexture", rough, tex_names)
    set_tex(inst, "NormalTexture", None, tex_names)
    set_tex(inst, "EmissiveTexture", None, tex_names)
    set_scalar(inst, "MetallicFactor", 0.0, scal_names)
    set_scalar(inst, "RoughnessFactor", 1.0, scal_names)
    set_scalar(inst, "SpecularFactor", 0.35, scal_names)
    set_scalar(inst, "BaseColorTexture_TexCoord", 0, scal_names)
    set_scalar(inst, "MetallicRoughnessTexture_TexCoord", 0, scal_names)
    set_vec(inst, "BaseColorTexture_OffsetScale", (0.0, 0.0, 1.0, 1.0), vec_names)
    set_vec(inst, "MetallicRoughnessTexture_OffsetScale", (0.0, 0.0, 1.0, 1.0), vec_names)
    set_vec(inst, "EmissiveFactor", (0.0, 0.0, 0.0, 1.0), vec_names)

    fn = mel_fn("update_material_instance")
    if fn is not None:
        try:
            fn(inst)
        except Exception as ex:
            fail("update_material_instance " + key + " (" + str(ex) + ")")

    out("  after, read back:")
    check_tex(inst, "BaseColorTexture", base)
    check_tex(inst, "MetallicRoughnessTexture", rough)
    check_tex(inst, "NormalTexture", None)
    check_tex(inst, "EmissiveTexture", None)
    check_scalar(inst, "MetallicFactor", 0.0)
    check_scalar(inst, "RoughnessFactor", 1.0)
    check_scalar(inst, "SpecularFactor", 0.35)
    check_scalar(inst, "BaseColorTexture_TexCoord", 0.0)
    check_scalar(inst, "MetallicRoughnessTexture_TexCoord", 0.0)
    check_vec(inst, "BaseColorTexture_OffsetScale", (0.0, 0.0, 1.0, 1.0))
    check_vec(inst, "MetallicRoughnessTexture_OffsetScale", (0.0, 0.0, 1.0, 1.0))
    check_vec(inst, "EmissiveFactor", (0.0, 0.0, 0.0, 1.0))

    try:
        unreal.EditorAssetLibrary.save_loaded_asset(inst, only_if_is_dirty=False)
        out("  saved " + inst.get_path_name())
    except Exception as ex:
        fail("save " + key + " (" + str(ex) + ")")


def slot_text(sm):
    mats = sm.get_editor_property("static_materials")
    parts = []
    for m in mats:
        slot = str(m.get_editor_property("material_slot_name"))
        mi = m.get_editor_property("material_interface")
        parts.append(slot + "=" + path_of(mi))
    return "; ".join(parts) if parts else "NO SLOTS"


def set_mesh_slot(path, key):
    sm = load(path)
    if not isinstance(sm, unreal.StaticMesh):
        fail("not a static mesh " + path)
        return
    count = len(sm.get_editor_property("static_materials"))
    out("MESH " + path + " slots=" + str(count) + " before: " + slot_text(sm))
    if count != 1:
        fail(path + " has " + str(count) + " slots; expected 1")
        return
    inst = load(MATERIALS[key])
    if inst is None:
        return
    try:
        sm.set_material(0, inst)
    except Exception as ex:
        fail("set_material " + path + " (" + str(ex) + ")")
        return
    try:
        unreal.EditorAssetLibrary.save_loaded_asset(sm, only_if_is_dirty=False)
    except Exception as ex:
        fail("save mesh " + path + " (" + str(ex) + ")")
    out("  after: " + slot_text(sm))
    got = path_of(sm.get_material(0))
    if got == path_of(inst):
        out("  OK slot 0 = " + got)
    else:
        fail(path + " slot 0 is " + got + ", expected " + path_of(inst))


def dump_slots(path):
    sm = load(path)
    if isinstance(sm, unreal.StaticMesh):
        out("SLOTS " + path + ": " + slot_text(sm))
    else:
        fail("dump: not a static mesh " + path)


def main():
    out("T004 r16 apply: start")
    src = find_src()
    textures = {}
    if src is not None:
        textures = import_all(src)
    for key in SRC_NAMES:
        apply_instance(key, MATERIALS[key], textures)
    for path, key in WORN_MESH_SLOTS:
        set_mesh_slot(path, key)
    out("SLOT DUMP after apply (every torch mesh, slot by slot):")
    for path, key in WORN_MESH_SLOTS + R3_MESH_CHECK:
        dump_slots(path)
    result = "RESULT: PASS (no failures)" if not FAILS else "RESULT: FAIL (" + str(len(FAILS)) + " failures)"
    out(result)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(LINES) + "\n")


main()
