# T004 round 4 (task T004-sw-torch-r4; author: development-software-engineer).
# A copy of Tests/make_torch_flame.py (round 3, left unchanged) with one addition: a FlameGain scalar (default 2.0)
# multiplied into the emissive chain. Reason: in r3 the emissive was atlas RGB x FlameTint x Flicker with no gain, so the
# flame's mid tones came out a dim brown against the dark room and the flame did not show (build-report-torch-r3.md).
# Emissive = atlas RGB x FlameTint x Flicker x FlameGain. Opacity = atlas alpha, as in r3.
# The graph rebuilds /Game/Materials/M_TorchFlame (an existing asset is deleted and recreated).
# Run once in the editor window: orchestration/unreal_test.sh make_torch_flame_r4.py
import os
import traceback
import unreal

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_torch_flame_r4_result.txt")
lines = []

PKG = "/Game/Materials"
NAME = "M_TorchFlame"
PATH = PKG + "/" + NAME
ATLAS = "/Game/Props/Torch/flame_flipbook_atlas"
AMBER = (224.0 / 255.0, 160.0 / 255.0, 64.0 / 255.0)  # TorchAmber 0xE0A040
TINT_SCALE = 0.9
FLAME_GAIN = 2.0
COLS = 6.0
ROWS = 5.0


def log(msg):
    lines.append(str(msg))
    unreal.log("[DDFLAME] " + str(msg))


def try_set(obj, prop, value, what):
    try:
        obj.set_editor_property(prop, value)
        log("set " + what + " = " + str(value))
        return True
    except Exception as e:
        log("could not set " + what + " (" + prop + "): " + str(e))
        return False


def set_atlas_settings():
    # The atlas is the curator's import; these settings make the 32 px frames sharp and stable.
    tex = unreal.EditorAssetLibrary.load_asset(ATLAS)
    if tex is None:
        raise RuntimeError("atlas not found: " + ATLAS)
    try:
        src = tex.get_editor_property("source")
        log("atlas source: size %s x %s, format %s" % (src.get_size_x(), src.get_size_y(), src.get_format()))
    except Exception as e:
        log("INFO atlas source not read (" + str(e) + ")")
    try_set(tex, "filter", unreal.TextureFilter.TF_NEAREST, "atlas filter")
    try_set(tex, "mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS, "atlas mips")
    try_set(tex, "never_stream", True, "atlas never stream")
    saved = unreal.EditorAssetLibrary.save_loaded_asset(tex)
    log("atlas saved=" + str(saved))
    return tex


def link(lib, a, a_out, b, b_in, what):
    # Tries the pin names in turn ("" is the first output or input); logs the one that works.
    names_out = [a_out] if a_out != "RGB" and a_out != "A" else [a_out, ""]
    for an in names_out:
        for bn in ([b_in] if not isinstance(b_in, list) else b_in):
            if lib.connect_material_expressions(a, an, b, bn):
                log("link " + what + " (" + repr(an) + " -> " + repr(bn) + ")")
                return
    raise RuntimeError("link failed: " + what)


def build(tex):
    if unreal.EditorAssetLibrary.does_asset_exist(PATH):
        unreal.EditorAssetLibrary.delete_asset(PATH)
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    mat = tools.create_asset(NAME, PKG, unreal.Material, unreal.MaterialFactoryNew())
    if mat is None:
        raise RuntimeError("create_asset returned None for " + PATH)
    lib = unreal.MaterialEditingLibrary

    def node(cls, x, y):
        return lib.create_material_expression(mat, cls, x, y)

    try_set(mat, "blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT, "blend mode")
    try_set(mat, "two_sided", True, "two sided")
    try_set(mat, "shading_model", unreal.MaterialShadingModel.MSM_UNLIT, "shading model")

    # UV = TexCoord x (1/6, 1/5) + FrameOffset (col/6, row/5).
    tc = node(unreal.MaterialExpressionTextureCoordinate, -900, 0)
    cell = node(unreal.MaterialExpressionConstant2Vector, -900, 200)
    cell.set_editor_property("r", 1.0 / COLS)
    cell.set_editor_property("g", 1.0 / ROWS)
    scaled = node(unreal.MaterialExpressionMultiply, -680, 60)
    link(lib, tc, "", scaled, "A", "texcoord -> scale")
    link(lib, cell, "", scaled, "B", "cell size -> scale")
    frame = node(unreal.MaterialExpressionVectorParameter, -680, 260)
    frame.set_editor_property("parameter_name", "FrameOffset")
    frame.set_editor_property("default_value", unreal.LinearColor(0.0, 0.0, 0.0, 0.0))
    # T004 r5: the FrameOffset vector is masked to R and G before the Add (a float2 UV cannot add a float3 or float4).
    mask = node(unreal.MaterialExpressionComponentMask, -560, 260)
    mask.set_editor_property("r", True)
    mask.set_editor_property("g", True)
    mask.set_editor_property("b", False)
    mask.set_editor_property("a", False)
    uv = node(unreal.MaterialExpressionAdd, -460, 120)
    link(lib, scaled, "", uv, "A", "scaled UV -> add")
    link(lib, frame, "", mask, "", "frame offset -> component mask")
    link(lib, mask, "", uv, "B", "component mask (R,G) -> add")

    # The atlas sample (parameter "Atlas" so the texture can be changed on instances).
    samp = node(unreal.MaterialExpressionTextureSampleParameter2D, -240, 80)
    samp.set_editor_property("parameter_name", "Atlas")
    samp.set_editor_property("texture", tex)
    link(lib, uv, "", samp, ["UVs", "Coordinates", "UV"], "UV -> atlas")

    # Emissive = atlas RGB x FlameTint x Flicker x FlameGain.
    tint = node(unreal.MaterialExpressionVectorParameter, -240, 360)
    tint.set_editor_property("parameter_name", "FlameTint")
    tint.set_editor_property("default_value", unreal.LinearColor(AMBER[0] * TINT_SCALE, AMBER[1] * TINT_SCALE,
                                                                 AMBER[2] * TINT_SCALE, 1.0))
    flicker = node(unreal.MaterialExpressionScalarParameter, -240, 520)
    flicker.set_editor_property("parameter_name", "Flicker")
    flicker.set_editor_property("default_value", 1.0)
    gain = node(unreal.MaterialExpressionScalarParameter, -240, 680)
    gain.set_editor_property("parameter_name", "FlameGain")
    gain.set_editor_property("default_value", FLAME_GAIN)
    tint_x_flicker = node(unreal.MaterialExpressionMultiply, -20, 440)
    link(lib, tint, "", tint_x_flicker, "A", "tint -> product")
    link(lib, flicker, "", tint_x_flicker, "B", "flicker -> product")
    tint_flicker_gain = node(unreal.MaterialExpressionMultiply, 60, 520)
    link(lib, tint_x_flicker, "", tint_flicker_gain, "A", "tint x flicker -> product")
    link(lib, gain, "", tint_flicker_gain, "B", "gain -> product")
    emissive = node(unreal.MaterialExpressionMultiply, 200, 200)
    link(lib, samp, "RGB", emissive, "A", "atlas RGB -> emissive")
    link(lib, tint_flicker_gain, "", emissive, "B", "tint x flicker x gain -> emissive")
    if not lib.connect_material_property(emissive, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR):
        raise RuntimeError("could not connect the emissive colour")
    log("emissive = atlas RGB x FlameTint x Flicker x FlameGain")

    # Opacity = atlas alpha, so the dark background of each frame is see-through.
    if not lib.connect_material_property(samp, "A", unreal.MaterialProperty.MP_OPACITY):
        if not lib.connect_material_property(samp, "", unreal.MaterialProperty.MP_OPACITY):
            raise RuntimeError("could not connect the opacity")
    log("opacity = atlas alpha")

    lib.recompile_material(mat)
    saved = unreal.EditorAssetLibrary.save_loaded_asset(mat)
    log("created " + PATH + " saved=" + str(saved))
    log("parameters: Atlas (texture); FrameOffset (vector, 0); FlameTint (vector, amber x 0.9); Flicker (scalar, 1.0); "
        "FlameGain (scalar, 2.0)")


try:
    tex = set_atlas_settings()
    build(tex)
    log("DONE: ok")
except Exception:
    log("FAIL: " + traceback.format_exc())
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
