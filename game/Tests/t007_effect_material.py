# STATUS: NOT RUN - written by the Asset Curator (T007), untested in the Unreal Editor.
# Makes /Game/T007/Effects/M_EffectStrip: unlit, two-sided, translucent. It shows one frame of an 8-frame strip
# (4 columns x 2 rows, read left to right, top to bottom).
# Parameters: texture "Strip", scalar "Frame" (0 to last frame), scalar "Frames" (default 8).
# Run only by the Producer, Software Engineer or QA Tester wrappers (orchestration/unreal_test.sh).
import os
import unreal

DEST = "/Game/T007/Effects"
MAT_NAME = "M_EffectStrip"
DEFAULT_TEX = DEST + "/fx_firebolt_flame"
HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "t007_effect_material_result.txt")

lines = []


def log(text):
    print("[t007-effect-material] " + text)
    lines.append(text)


def finish():
    with open(RESULT, "w") as handle:
        handle.write("\n".join(lines) + "\n")


def try_set(obj, prop, value):
    try:
        obj.set_editor_property(prop, value)
    except Exception as err:  # keep going; the log shows what did not take
        log("WARN could not set " + prop + ": " + str(err))


ELA = unreal.EditorAssetLibrary
ML = unreal.MaterialEditingLibrary


def join(a, b, name):
    """Connect a to the named input of b; single inputs have no name in some versions. A miss stops the script."""
    for n in {"Input": ("Input", ""), "Tex": ("Tex", "TextureObject"), "UVs": ("UVs", "Coordinates")}.get(name, (name,)):
        if ML.connect_material_expressions(a, "", b, n):
            return
    raise RuntimeError("could not connect to input " + name + " of " + b.get_name())


try:
    if not ELA.does_asset_exist(DEFAULT_TEX):
        log("NOT READY: " + DEFAULT_TEX + " is not imported yet; the strips are imported by another run. Try again later.")
        finish()
        raise SystemExit(0)

    tex = ELA.load_asset(DEFAULT_TEX)
    if tex is None:
        raise RuntimeError("could not load " + DEFAULT_TEX)

    if ELA.does_asset_exist(DEST + "/" + MAT_NAME):
        ELA.delete_asset(DEST + "/" + MAT_NAME)
        log("replaced the old " + MAT_NAME)

    tools = unreal.AssetToolsHelpers.get_asset_tools()
    mat = tools.create_asset(MAT_NAME, DEST, unreal.Material, unreal.MaterialFactoryNew())
    if mat is None:
        raise RuntimeError("could not create " + MAT_NAME)

    try_set(mat, "material_domain", unreal.MaterialDomain.MD_SURFACE)
    try_set(mat, "blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    try_set(mat, "two_sided", True)
    try_set(mat, "shading_model", unreal.MaterialShadingModel.MSM_UNLIT)

    def node(cls, x, y):
        return ML.create_material_expression(mat, cls, x, y)

    def const(value, x, y):
        n = node(unreal.MaterialExpressionConstant, x, y)
        try_set(n, "r", float(value))
        return n

    # Inputs
    tex_param = node(unreal.MaterialExpressionTextureObjectParameter, -1100, 0)
    try_set(tex_param, "parameter_name", "Strip")
    try_set(tex_param, "texture", tex)

    frame = node(unreal.MaterialExpressionScalarParameter, -1100, 250)
    try_set(frame, "parameter_name", "Frame")
    try_set(frame, "default_value", 0.0)

    frames = node(unreal.MaterialExpressionScalarParameter, -1100, 400)
    try_set(frames, "parameter_name", "Frames")
    try_set(frames, "default_value", 8.0)

    one = const(1.0, -1100, 550)
    four = const(4.0, -900, 600)
    quarter = const(0.25, -700, 700)
    half = const(0.5, -700, 800)

    # index = min(Frame, Frames - 1), so a frame past the end shows the last one
    last = node(unreal.MaterialExpressionSubtract, -900, 400)
    join(frames, last, "A")
    join(one, last, "B")

    index = node(unreal.MaterialExpressionMin, -700, 250)
    join(frame, index, "A")
    join(last, index, "B")

    # row = floor(index / 4); col = index - row * 4
    div = node(unreal.MaterialExpressionDivide, -500, 250)
    join(index, div, "A")
    join(four, div, "B")

    row = node(unreal.MaterialExpressionFloor, -350, 250)
    join(div, row, "Input")

    row4 = node(unreal.MaterialExpressionMultiply, -200, 300)
    join(row, row4, "A")
    join(four, row4, "B")

    col = node(unreal.MaterialExpressionSubtract, -50, 250)
    join(index, col, "A")
    join(row4, col, "B")

    # u = (uv.x + col) / 4 ; v = (uv.y + row) / 2
    tc = node(unreal.MaterialExpressionTextureCoordinate, -700, -150)
    mask_u = node(unreal.MaterialExpressionComponentMask, -500, -150)
    try_set(mask_u, "r", True)
    try_set(mask_u, "g", False)
    join(tc, mask_u, "Input")
    mask_v = node(unreal.MaterialExpressionComponentMask, -500, -50)
    try_set(mask_v, "r", False)
    try_set(mask_v, "g", True)
    join(tc, mask_v, "Input")

    add_u = node(unreal.MaterialExpressionAdd, -300, -150)
    join(mask_u, add_u, "A")
    join(col, add_u, "B")
    u = node(unreal.MaterialExpressionMultiply, -150, -150)
    join(add_u, u, "A")
    join(quarter, u, "B")

    add_v = node(unreal.MaterialExpressionAdd, -300, -50)
    join(mask_v, add_v, "A")
    join(row, add_v, "B")
    v = node(unreal.MaterialExpressionMultiply, -150, -50)
    join(add_v, v, "A")
    join(half, v, "B")

    uv = node(unreal.MaterialExpressionAppendVector, 0, -100)
    join(u, uv, "A")
    join(v, uv, "B")

    # Sample and output: picture colour to emissive (unlit), its own alpha to opacity
    sample = node(unreal.MaterialExpressionTextureSample, 200, -100)
    join(tex_param, sample, "Tex")
    join(uv, sample, "UVs")

    ML.connect_material_property(sample, "RGB", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    ML.connect_material_property(sample, "A", unreal.MaterialProperty.MP_OPACITY)

    ML.recompile_material(mat)
    ELA.save_loaded_asset(mat)
    log("OK: created " + DEST + "/" + MAT_NAME + " (default texture " + DEFAULT_TEX + ")")
    log("NOT VERIFIED: the material has not been looked at in the editor; check the frame cut in a screenshot.")
    finish()
except SystemExit:
    raise
except Exception as err:
    log("FAILED: " + str(err))
    finish()
    raise
