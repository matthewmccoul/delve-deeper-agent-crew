# T004 round 2: makes our own /Game/Materials/M_TorchGlow (not a copy of the reference .uasset).
# Glow for the torch sunburst: translucent, unlit, two-sided. Emissive = amber colour x scalar "Flicker"
# (the floor actor sets Flicker = F * TorchScale each frame, reference DDDemoDirector.cpp 1460-1472).
# Amber (0xE0, 0xA0, 0x40) comes from the reference TorchAmber in DDDemoDirector.cpp; the blend mode,
# two-sided flag, opacity value and shading model are INFERENCE (the reference .uasset was not read).
# Run once in the editor window: orchestration/unreal_test.sh make_torch_glow.py
import os
import traceback
import unreal

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_torch_glow_result.txt")
lines = []

PKG = "/Game/Materials"
NAME = "M_TorchGlow"
PATH = PKG + "/" + NAME
AMBER = (224.0 / 255.0, 160.0 / 255.0, 64.0 / 255.0)  # TorchAmber 0xE0A040 -> (0.878, 0.627, 0.251)
OPACITY = 0.6  # INFERENCE: translucent sunburst, not stated in the reference text


def log(msg):
    lines.append(str(msg))
    unreal.log("[DDGLOW] " + str(msg))


def try_set(obj, prop, value, what):
    try:
        obj.set_editor_property(prop, value)
        log("set " + what + " = " + str(value))
        return True
    except Exception as e:
        log("could not set " + what + " (" + prop + "): " + str(e))
        return False


def build():
    if unreal.EditorAssetLibrary.does_asset_exist(PATH):
        unreal.EditorAssetLibrary.delete_asset(PATH)
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    mat = tools.create_asset(NAME, PKG, unreal.Material, unreal.MaterialFactoryNew())
    if mat is None:
        raise RuntimeError("create_asset returned None for " + PATH)
    lib = unreal.MaterialEditingLibrary

    def node(cls, x, y):
        return lib.create_material_expression(mat, cls, x, y)

    def link(a, a_out, b, b_in):
        if not lib.connect_material_expressions(a, a_out, b, b_in):
            raise RuntimeError("link failed: %s -> %s" % (a_out, b_in))

    # Material settings: translucent, unlit, two-sided (INFERENCE, see header).
    try_set(mat, "blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT, "blend mode")
    try_set(mat, "two_sided", True, "two sided")
    if not try_set(mat, "shading_model", unreal.MaterialShadingModel.MSM_UNLIT, "shading model"):
        log("shading model not set by property; the emissive path below still applies")

    # Emissive = amber (vector parameter GlowColour) x scalar parameter Flicker.
    colour = node(unreal.MaterialExpressionVectorParameter, -400, 0)
    colour.set_editor_property("parameter_name", "GlowColour")
    colour.set_editor_property("default_value", unreal.LinearColor(AMBER[0], AMBER[1], AMBER[2], 1.0))
    flicker = node(unreal.MaterialExpressionScalarParameter, -400, 200)
    flicker.set_editor_property("parameter_name", "Flicker")
    flicker.set_editor_property("default_value", 1.0)
    emissive = node(unreal.MaterialExpressionMultiply, -150, 80)
    link(colour, "", emissive, "A")
    link(flicker, "", emissive, "B")
    if not lib.connect_material_property(emissive, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR):
        raise RuntimeError("could not connect the emissive colour")
    log("emissive = GlowColour x Flicker")

    # Opacity: constant (INFERENCE).
    op = node(unreal.MaterialExpressionConstant, -150, 300)
    op.set_editor_property("r", OPACITY)
    if not lib.connect_material_property(op, "", unreal.MaterialProperty.MP_OPACITY):
        raise RuntimeError("could not connect the opacity")
    log("opacity = constant %.2f (INFERENCE)" % OPACITY)

    lib.recompile_material(mat)
    saved = unreal.EditorAssetLibrary.save_loaded_asset(mat)
    log("created " + PATH + " saved=" + str(saved))
    log("parameters: GlowColour (vector, amber); Flicker (scalar, default 1.0)")


try:
    build()
    log("DONE: ok")
except Exception:
    log("FAIL: " + traceback.format_exc())
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
