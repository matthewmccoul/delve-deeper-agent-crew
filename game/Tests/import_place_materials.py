# import_place_materials.py
# Version 1.6 | Task T004 (T004-curator-place-r8; one pass, stripes on upright faces) | Author: development-asset-curator
# Status: NOT RUN in this run (no Unreal Engine access here). Evidence: STATIC (read back; syntax check only).
# v1.6 change: the Custom UV node now takes two inputs, P (WorldPosition, float3) and N (VertexNormalWS, float3).
#         It picks its projection by the world normal: XY on top and bottom faces (|N.z| largest), YZ on faces
#         facing +/-X, XZ on faces facing +/-Y. The asset names, tints and the other checks are unchanged.
#         The compile warnings of build-report-stone-r9 (ComponentMask) were not explained by this change; see the
#         T004 curator report for r8.
# Version 1.5 | Task T004 (T004-curator-place-r7; fix of v1.4 from build-report-stone-r8) | Author: development-asset-curator
# Status: NOT RUN in this run (no Unreal Engine access here). Evidence: STATIC (syntax check only; the editor names
#         below are NOT checked against this editor except where the project's logs show them).
# v1.5 fix: unreal.CustomInput(input_name=...) raises "call() takes at most 0 arguments (1 given)" in this editor
#         (build-report-stone-r8, section 2). The struct is now created with NO arguments and its name is set with
#         set_editor_property("input_name", ...). Every other editor call that the project's logs have not shown
#         succeeding now has a fallback (other attribute names, a setattr path, or a candidate enum/class name), and
#         on failure the script prints dir() of the object involved, so the next editor log shows the real names.
#         The positional unreal.LinearColor(r, g, b, a) call is replaced by a no-argument constructor with the
#         r, g, b, a attributes set afterwards (same fallback pattern).
# v1.4 (kept): the UV is built by a MaterialExpressionCustom node, not by a float3 Multiply. The Custom node takes
#         the WorldPosition output as input "P" (float3) and returns P.xy / 100.0 as a float2. The four texture
#         samples take that output. Every link is checked (connect_* must return True); the run fails otherwise.
#         The recompile must be clean before anything is saved.
#
# Purpose: create the placed-element material M_PlaceStone in /Game/T004/Place/ and four material instances
#          (MI_Place_Floor, MI_Place_Seal, MI_Place_Pillar, MI_Place_Drum). They use the floor stone textures that
#          import_floor_material.py already imported into /Game/T004/Floor/ (run that script first).
#
# Run INSIDE the Unreal Editor's Python (the editor's "py <path>" command, or File > Execute Python Script).
# Not with python3 on the command line. Needs the editor's `unreal` module.
# Safe to run twice: existing assets are reused and their graph or parameters are rebuilt.
# Every step fails loudly (RuntimeError) when it does not work; each asset path is printed.
#
# UVs: the material reads the ABSOLUTE world position (not camera-relative), divided by 100, so one texture repeat
#      is 100 cm in every element regardless of the cube or cylinder scale.
#      Values of the tints come from place_tints.json (compute_place_tints.py, EXECUTED).

import unreal

FLOOR_DIR = "/Game/T004/Floor"
DEST_DIR = "/Game/T004/Place"
MATERIAL_NAME = "M_PlaceStone"
REPEAT_CM = 100.0
TEXTURE_NAMES = {
    "base": "T_FloorStone_BaseColor",
    "rough": "T_FloorStone_Roughness",
    "normal": "T_FloorStone_Normal",
    "ao": "T_FloorStone_AO",
}

# instance name, linear tint (R, G, B) from place_tints.json (floor = identity)
INSTANCES = [
    ("MI_Place_Floor", (1.0, 1.0, 1.0)),          # start platform and two stepping stones
    ("MI_Place_Seal", (1.644, 1.611, 1.644)),      # storeroom seal, target sRGB #24262A (tints version 1.1)
    ("MI_Place_Pillar", (2.546, 2.553, 2.619)),    # ore lift pillars, target sRGB #2E3136 (tints version 1.1)
    ("MI_Place_Drum", (2.251, 2.008, 1.788)),      # ore drum (stand-in), target sRGB #2B2B2C (tints version 1.1)
]

# The Custom node's code: P is the world position (float3), N is the world normal (float3, VertexNormalWS).
# The output is float2: the projection chosen by the normal, divided by the repeat distance.
# Top and bottom faces (normal mostly along Z) use X and Y; faces facing +/-X use Y and Z; faces facing +/-Y use X and Z.
CUSTOM_UV_CODE = (
    "float3 a = abs(N);\n"
    "float2 uvXY = P.xy;\n"
    "float2 uvXZ = P.xz;\n"
    "float2 uvYZ = P.yz;\n"
    "float2 uv = (a.z >= a.x && a.z >= a.y) ? uvXY : ((a.x >= a.y) ? uvYZ : uvXZ);\n"
    "return uv / %.1f;" % REPEAT_CM
)
CUSTOM_INPUT_NAMES = ("P", "N")


def describe(obj, limit=1800):
    # The names an object exposes in this editor, printed on failure so the next log shows the real names.
    try:
        names = [n for n in dir(obj) if not n.startswith("_")]
    except Exception as exc:
        return "dir() failed: " + str(exc)
    text = ", ".join(names)
    return text[:limit]


def names_with(prefix, limit=1800):
    names = [n for n in dir(unreal) if n.startswith(prefix)]
    return (", ".join(names))[:limit]


def fail(message):
    unreal.log_error("FAIL import_place_materials: " + message)
    raise RuntimeError("import_place_materials: " + message)


def enum_value(enum_name, candidates):
    # candidates: value names to try in order (the editor's Python spelling is not verified).
    enum_class = getattr(unreal, enum_name, None)
    if enum_class is None:
        fail("enum unreal.%s not found in this editor; names with 'Material' or 'WorldPosition': %s"
             % (enum_name, names_with("Material") + " | " + names_with("WorldPosition")))
    for value_name in candidates:
        value = getattr(enum_class, value_name, None)
        if value is not None:
            return value
    fail("no value of unreal.%s among %s; members: %s" % (enum_name, candidates, describe(enum_class)))


def set_property(obj, name, value):
    # Tries set_editor_property first, then a plain attribute. Returns True when one of them worked.
    try:
        obj.set_editor_property(name, value)
        return True
    except Exception:
        pass
    try:
        setattr(obj, name, value)
        return True
    except Exception:
        return False


def set_or_fail(obj, name, value, label):
    if not set_property(obj, name, value):
        fail("could not set '%s' on %s; its names: %s" % (name, label, describe(obj)))


def make_linear_color(r, g, b, a):
    # No-argument constructor, then the r, g, b, a attributes. The positional form is not seen in this project's logs.
    cls = getattr(unreal, "LinearColor", None)
    if cls is None:
        fail("struct unreal.LinearColor not found in this editor")
    try:
        color = cls()
    except Exception as exc:
        fail("unreal.LinearColor() with no arguments failed (%s); names: %s" % (exc, describe(cls)))
    for name, value in (("r", r), ("g", g), ("b", b), ("a", a)):
        set_or_fail(color, name, float(value), "unreal.LinearColor")
    return color


def make_custom_input(input_name):
    # unreal.CustomInput(input_name=...) fails in this editor (call() takes at most 0 arguments): create with no
    # arguments, then set the name.
    cls = getattr(unreal, "CustomInput", None)
    if cls is None:
        fail("struct unreal.CustomInput not found in this editor; names with 'Custom': " + names_with("Custom"))
    try:
        custom_input = cls()
    except Exception as exc:
        fail("unreal.CustomInput() with no arguments failed (%s); names: %s" % (exc, describe(cls)))
    set_or_fail(custom_input, "input_name", input_name, "unreal.CustomInput")
    return custom_input


def custom_output_enum():
    # The enum's Python name is recalled, not verified: try both names the editor may expose.
    for enum_name in ("CustomMaterialOutputType", "CustomOutputType"):
        if getattr(unreal, enum_name, None) is not None:
            return enum_value(enum_name, ["CMOT_FLOAT2", "CMOT_Float2"])
    fail("no Python enum for the Custom node output type (tried CustomMaterialOutputType, CustomOutputType); "
         "names with 'Custom': " + names_with("Custom"))


def create_expression(material, class_name, x, y):
    # Material expression classes are looked up by name; a missing one prints the names the editor has.
    cls = getattr(unreal, class_name, None)
    if cls is None:
        fail("expression class unreal.%s not found in this editor; names with 'MaterialExpression': %s"
             % (class_name, names_with("MaterialExpression")))
    node = unreal.MaterialEditingLibrary.create_material_expression(material, cls, x, y)
    if node is None:
        fail("create_material_expression returned None for " + class_name)
    return node


def ensure_directory(path):
    if not unreal.EditorAssetLibrary.does_directory_exist(path):
        if not unreal.EditorAssetLibrary.make_directory(path):
            fail("could not create folder " + path)


def load_floor_textures():
    textures = {}
    for key, name in TEXTURE_NAMES.items():
        path = FLOOR_DIR + "/" + name
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            fail("floor texture missing (run import_floor_material.py first): " + path)
        texture = unreal.EditorAssetLibrary.load_asset(path)
        if not isinstance(texture, unreal.Texture2D):
            fail(path + " is not a Texture2D")
        textures[key] = texture
    return textures


def get_or_create_material():
    path = DEST_DIR + "/" + MATERIAL_NAME
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        material = unreal.EditorAssetLibrary.load_asset(path)
        if not isinstance(material, unreal.Material):
            fail(path + " exists but is not a Material")
        unreal.MaterialEditingLibrary.delete_all_material_expressions(material)
        return material
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    material = asset_tools.create_asset(MATERIAL_NAME, DEST_DIR, unreal.Material, unreal.MaterialFactoryNew())
    if material is None or not isinstance(material, unreal.Material):
        fail("could not create material " + path)
    return material


def link(source, source_output, target, target_input, what):
    # Every link is checked: the return value of connect_material_expressions must be True.
    if not unreal.MaterialEditingLibrary.connect_material_expressions(source, source_output, target, target_input):
        fail("could not connect " + what + " (output '" + source_output + "' to input '" + target_input + "')")


def link_property(source, source_output, prop, what):
    if not unreal.MaterialEditingLibrary.connect_material_property(source, source_output, prop):
        fail("could not connect " + what + " to the material output")


def build_material(material, textures):
    mel = unreal.MaterialEditingLibrary

    # Absolute world position (not camera-relative). The WorldPosition output (float3) goes into input P of a
    # Custom node; the world normal (VertexNormalWS, float3) goes into input N. The Custom node returns the
    # projection chosen by N, divided by 100, as a float2; the texture UVs take that float2.
    world = create_expression(material, "MaterialExpressionWorldPosition", -1200, 0)
    shader_offset = enum_value("WorldPositionIncludedOffsets",
                               ["WPT_EXCLUDE_ALL_SHADER_OFFSETS", "WPT_ExcludeAllShaderOffsets"])
    set_or_fail(world, "world_position_shader_offset", shader_offset, "the WorldPosition node")

    normal = create_expression(material, "MaterialExpressionVertexNormalWS", -1200, 200)

    uv = create_expression(material, "MaterialExpressionCustom", -850, 0)
    set_or_fail(uv, "code", CUSTOM_UV_CODE, "the Custom UV node")
    set_or_fail(uv, "output_type", custom_output_enum(), "the Custom UV node")
    set_or_fail(uv, "inputs", [make_custom_input(name) for name in CUSTOM_INPUT_NAMES], "the Custom UV node")
    link(world, "", uv, "P", "the world position into the UV Custom node")
    link(normal, "", uv, "N", "the world normal into the UV Custom node")

    tint = create_expression(material, "MaterialExpressionVectorParameter", -600, -260)
    set_or_fail(tint, "parameter_name", "Tint", "the Tint parameter node")
    set_or_fail(tint, "default_value", make_linear_color(1.0, 1.0, 1.0, 1.0), "the Tint parameter node")

    samples = {}
    row = 0
    for key in ("base", "rough", "normal", "ao"):
        sample = create_expression(material, "MaterialExpressionTextureSample", -600, row * 260)
        row += 1
        set_or_fail(sample, "texture", textures[key], "the " + key + " texture sample")
        if key == "normal":
            sampler = enum_value("MaterialSamplerType", ["SAMPLERTYPE_NORMAL", "SAMPLERTYPE_Normal"])
            set_or_fail(sample, "sampler_type", sampler, "the normal texture sample")
        link(uv, "", sample, "UVs", key + " texture UVs")
        samples[key] = sample

    base_tinted = create_expression(material, "MaterialExpressionMultiply", -300, -120)
    link(samples["base"], "RGB", base_tinted, "A", "the base colour into the tint multiply")
    link(tint, "", base_tinted, "B", "the Tint parameter into the tint multiply")

    link_property(base_tinted, "", unreal.MaterialProperty.MP_BASE_COLOR, "the tinted base colour")
    link_property(samples["rough"], "R", unreal.MaterialProperty.MP_ROUGHNESS, "the roughness")
    link_property(samples["normal"], "RGB", unreal.MaterialProperty.MP_NORMAL, "the normal")
    link_property(samples["ao"], "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION, "the ambient occlusion")

    # Compile. recompile_material may return nothing in some editor versions, so the links above are
    # the main check; any errors it does return still stop the run.
    errors = mel.recompile_material(material)
    if errors:
        fail("material did not compile: " + "; ".join(str(e) for e in errors))
    if not unreal.EditorAssetLibrary.save_loaded_asset(material, only_if_is_dirty=False):
        fail("could not save " + material.get_path_name())
    print("UV graph: WorldPosition (P) + VertexNormalWS (N) -> Custom node (projection by normal / 100, float2) -> texture UVs; no ComponentMask, no Multiply")


def set_instance_tint(instance, tint):
    mel = unreal.MaterialEditingLibrary
    setter = getattr(mel, "set_material_instance_vector_parameter_value", None)
    if setter is None:
        fail("MaterialEditingLibrary.set_material_instance_vector_parameter_value not found; names: "
             + describe(mel))
    try:
        setter(instance, "Tint", make_linear_color(tint[0], tint[1], tint[2], 1.0))
    except Exception as exc:
        fail("could not set the Tint parameter on %s (%s); MEL names: %s"
             % (instance.get_path_name(), exc, describe(mel)))


def get_or_create_instance(parent, name, tint):
    path = DEST_DIR + "/" + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        instance = unreal.EditorAssetLibrary.load_asset(path)
    else:
        asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
        instance = asset_tools.create_asset(name, DEST_DIR, unreal.MaterialInstanceConstant,
                                            unreal.MaterialInstanceConstantFactoryNew())
    if instance is None or not isinstance(instance, unreal.MaterialInstanceConstant):
        fail("could not create material instance " + path)
    set_or_fail(instance, "parent", parent, "material instance " + name)
    set_instance_tint(instance, tint)
    if not unreal.EditorAssetLibrary.save_loaded_asset(instance, only_if_is_dirty=False):
        fail("could not save " + path)
    return instance


def main():
    ensure_directory(DEST_DIR)
    textures = load_floor_textures()
    material = get_or_create_material()
    build_material(material, textures)
    print("ASSET " + DEST_DIR + "/" + MATERIAL_NAME)
    for name, tint in INSTANCES:
        get_or_create_instance(material, name, tint)
        print("ASSET " + DEST_DIR + "/" + name + " tint " + str(tint))
    print("DONE import_place_materials: ok")


main()
