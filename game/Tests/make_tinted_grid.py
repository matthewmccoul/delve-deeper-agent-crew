# T004 grid round 4: makes our own /Game/Materials/M_TintedGrid (not a copy of the reference asset).
# The engine's grid texture is multiplied by a "Tint" vector parameter (default white) and sampled with
# world-distance coordinates, one UV unit per 400 world units, on all three axes (so walls get the grid too).
# Run once in the editor window: orchestration/unreal_test.sh make_tinted_grid.py
import os
import traceback
import unreal

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_tinted_grid_result.txt")
lines = []

PKG = "/Game/Materials"
NAME = "M_TintedGrid"
PATH = PKG + "/" + NAME
ENGINE_GRID_MATERIAL = "/Engine/EngineMaterials/WorldGridMaterial"
TEXTURE_CANDIDATES = ["/Engine/EngineMaterials/Textures/T_Default_Material_Grid_N"]
UNIT = 400.0


def log(msg):
    lines.append(str(msg))
    unreal.log("[DDGRID] " + str(msg))


def find_grid_texture():
    # First: the texture the engine's own world-grid material samples (read from its expressions).
    engine_mat = unreal.load_asset(ENGINE_GRID_MATERIAL)
    if engine_mat is not None:
        used = list(unreal.MaterialEditingLibrary.get_used_textures(engine_mat) or [])
        for t in used:
            log("WorldGridMaterial uses texture: " + t.get_path_name())
        if used:
            for t in used:
                if "grid" in t.get_name().lower():
                    return t
            return used[0]
        log("WorldGridMaterial found but it uses no textures")
    else:
        log("could not load " + ENGINE_GRID_MATERIAL)
    for path in TEXTURE_CANDIDATES:
        t = unreal.load_asset(path)
        if t is not None:
            log("grid texture fallback: " + path)
            return t
    return None


def build():
    tex = find_grid_texture()
    if tex is None:
        raise RuntimeError("no engine grid texture found")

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

    def mask(src, r, g, b, x, y):
        m = node(unreal.MaterialExpressionComponentMask, x, y)
        m.set_editor_property("r", r)
        m.set_editor_property("g", g)
        m.set_editor_property("b", b)
        m.set_editor_property("a", False)
        link(src, "", m, "")
        return m

    def sample(uv, x, y):
        s = node(unreal.MaterialExpressionTextureSample, x, y)
        s.set_editor_property("texture", tex)
        link(uv, "", s, "")
        return s

    def mul(a, a_out, b, b_out, x, y):
        m = node(unreal.MaterialExpressionMultiply, x, y)
        link(a, a_out, m, "A")
        link(b, b_out, m, "B")
        return m

    # World-distance coordinates: absolute world position times 1/400.
    awp = node(unreal.MaterialExpressionWorldPosition, -1400, 0)
    inv_unit = node(unreal.MaterialExpressionConstant, -1400, 200)
    inv_unit.set_editor_property("r", 1.0 / UNIT)
    scaled = mul(awp, "", inv_unit, "", -1200, 0)
    uv_xy = mask(scaled, True, True, False, -1000, -200)
    uv_yz = mask(scaled, False, True, True, -1000, 0)
    uv_xz = mask(scaled, True, False, True, -1000, 200)
    s_xy = sample(uv_xy, -800, -200)
    s_yz = sample(uv_yz, -800, 0)
    s_xz = sample(uv_xz, -800, 200)

    # Blend weights from the vertex normal: the face's own axis wins, the other two fade out.
    vn = node(unreal.MaterialExpressionVertexNormalWS, -1400, 500)
    an = node(unreal.MaterialExpressionAbs, -1200, 500)
    link(vn, "", an, "")
    p2 = mul(an, "", an, "", -1000, 500)
    p4 = mul(p2, "", p2, "", -850, 500)
    p8 = mul(p4, "", p4, "", -700, 500)
    ones = node(unreal.MaterialExpressionConstant3Vector, -850, 650)
    ones.set_editor_property("constant", unreal.LinearColor(1.0, 1.0, 1.0, 0.0))
    total = node(unreal.MaterialExpressionDotProduct, -550, 600)
    link(p8, "", total, "A")
    link(ones, "", total, "B")
    weights = node(unreal.MaterialExpressionDivide, -400, 500)
    link(p8, "", weights, "A")
    link(total, "", weights, "B")
    w_x = mask(weights, True, False, False, -200, 450)
    w_y = mask(weights, False, True, False, -200, 550)
    w_z = mask(weights, False, False, True, -200, 650)

    # X faces use the YZ projection, Y faces XZ, Z faces XY.
    b1 = mul(s_yz, "RGB", w_x, "", -400, -50)
    b2 = mul(s_xz, "RGB", w_y, "", -400, 50)
    b3 = mul(s_xy, "RGB", w_z, "", -400, 150)
    a1 = node(unreal.MaterialExpressionAdd, -200, 0)
    link(b1, "", a1, "A")
    link(b2, "", a1, "B")
    a2 = node(unreal.MaterialExpressionAdd, 0, 50)
    link(a1, "", a2, "A")
    link(b3, "", a2, "B")

    tint = node(unreal.MaterialExpressionVectorParameter, 0, 250)
    tint.set_editor_property("parameter_name", "Tint")
    tint.set_editor_property("default_value", unreal.LinearColor(1.0, 1.0, 1.0, 1.0))
    final = mul(a2, "", tint, "", 200, 100)

    if not lib.connect_material_property(final, "", unreal.MaterialProperty.MP_BASE_COLOR):
        raise RuntimeError("could not connect the base colour")
    lib.recompile_material(mat)
    saved = unreal.EditorAssetLibrary.save_loaded_asset(mat)
    log("created " + PATH + " saved=" + str(saved))
    log("parameter: Tint (vector, default white); UV unit = %d world units; texture = %s" % (int(UNIT), tex.get_path_name()))


try:
    build()
    log("DONE: ok")
except Exception:
    log("FAIL: " + traceback.format_exc())
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
