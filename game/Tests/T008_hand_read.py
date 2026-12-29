"""T008 sw-hand-5, step 1: read the light hero's hand material and the shopkeeper's skin material.

Read only: it changes nothing in the game. It starts a new hero (skin tone 0, the lightest,
which is the tone the 0.96 cap touched), lists the two hand parts' materials and the shopkeeper's
skin material with every parameter it can name, and the light and "affects" settings of each mesh.
The shopkeeper's body is not on the talker actor, so the script finds the skinned skeletal mesh
nearest to the shopkeeper's talker actor in the running world.
Rows go to Saved/Screenshots/T008/T008_hand_read_results.txt.

Run: orchestration/unreal_test.sh T008_hand_read.py
"""

import math
import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

HAND_PARTS = ("DDRightHand", "DDLeftHand")
LIGHT_PROPS = [
    "visible", "hidden_in_game", "cast_shadow", "cast_dynamic_shadow", "cast_static_shadow",
    "cast_contact_shadow", "affect_distance_field_lighting", "affect_dynamic_indirect_lighting",
    "lighting_channels", "use_as_occluder", "render_custom_depth", "bounds_scale",
]
INSTANCE_CLASSES = ("MaterialInstanceDynamic", "MaterialInstanceConstant")


def _safe(fn, *args):
    try:
        return fn(*args), None
    except Exception as e:  # noqa: BLE001 - every failure is reported as text
        return None, str(e)[:160]


def _row(tag, text):
    m.say(tag, "READ", text)


def _is_instance(obj):
    return obj is not None and obj.get_class().get_name() in INSTANCE_CLASSES


def _parent_of(mat):
    # Only an instance has a parent. A base material (class Material) is the end of the chain.
    if not _is_instance(mat):
        return None
    p, _ = _safe(lambda: mat.get_editor_property("parent"))
    return p


def _root_of(mat):
    root, depth = mat, 0
    while depth < 8 and _is_instance(root):
        p = _parent_of(root)
        if p is None:
            break
        root, depth = p, depth + 1
    return root


def _names(mat, kind):
    lib = unreal.MaterialEditingLibrary
    fn = getattr(lib, "get_%s_parameter_names" % kind, None)
    if fn is not None:
        got, _ = _safe(fn, mat)
        if got is not None:
            return [str(n) for n in got]
    return []


def _value(mat, kind, name):
    # On an instance, read its own value. On a base material, read the material's default.
    if _is_instance(mat):
        if kind == "scalar":
            v, e = _safe(lambda: mat.get_scalar_parameter_value(name))
            return ("%.4f" % v) if v is not None else ("error " + str(e))
        if kind == "vector":
            c, e = _safe(lambda: mat.get_vector_parameter_value(name))
            if c is None:
                return "error " + str(e)
            return "(%.4f, %.4f, %.4f, %.4f)" % (c.r, c.g, c.b, c.a)
        t, e = _safe(lambda: mat.get_texture_parameter_value(name))
        if t is None:
            return ("error " + str(e)) if e else "none"
        return t.get_path_name()
    lib = unreal.MaterialEditingLibrary
    if kind == "scalar":
        v, e = _safe(lambda: lib.get_material_default_scalar_parameter_value(mat, name))
        return ("%.4f" % v) if v is not None else ("error " + str(e))
    if kind == "vector":
        c, e = _safe(lambda: lib.get_material_default_vector_parameter_value(mat, name))
        if c is None:
            return "error " + str(e)
        return "(%.4f, %.4f, %.4f, %.4f)" % (c.r, c.g, c.b, c.a)
    t, e = _safe(lambda: lib.get_material_default_texture_parameter_value(mat, name))
    if t is None:
        return ("error " + str(e)) if e else "none"
    return t.get_path_name()


def _describe_material(mat, tag):
    if mat is None:
        _row(tag, "no material in this slot")
        return
    _row(tag, "class=%s object=%s" % (mat.get_class().get_name(), mat.get_path_name()))
    chain, p, depth = [], _parent_of(mat), 0
    while p is not None and depth < 8:
        chain.append("%s (%s) %s" % (p.get_name(), p.get_class().get_name(), p.get_path_name()))
        p = _parent_of(p)
        depth += 1
    root = _root_of(mat)
    _row(tag, "parent chain: %s" % (" -> ".join(chain) if chain else "none (this is a base material)"))
    _row(tag, "base material used for defaults: %s" % root.get_path_name())
    for kind in ("scalar", "vector", "texture"):
        names = _names(mat, kind)
        if not names:
            _row(tag, "(%s names: the editor listed none)" % kind)
        for name in names:
            v = _value(mat, kind, name)
            pv = _value(root, kind, name)
            _row(tag, "%s %s = %s   [base: %s]" % (kind, name, v, pv))


def _describe_mesh(comp, tag):
    mesh, _ = _safe(lambda: comp.get_editor_property("static_mesh"))
    if mesh is None:
        mesh, _ = _safe(lambda: comp.get_editor_property("skeletal_mesh_asset"))
    _row(tag, "component %s class=%s mesh=%s" % (
        comp.get_name(), comp.get_class().get_name(), mesh.get_path_name() if mesh else "none"))
    for prop in LIGHT_PROPS:
        v, e = _safe(lambda: comp.get_editor_property(prop))
        _row(tag, "%s = %s" % (prop, str(v) if e is None else "n/a (%s)" % e))


def _hero_settings():
    c = m.ret(m.call(m.store(), "get_character", m.HERO["id"]))
    if c is None:
        _row("HERO looks", "no character in the store")
        return
    looks = c.get_editor_property("looks")
    _row("HERO looks", "skin_tone=%s body=%s face=%s hair=%s clothes=%s" % (
        looks.get_editor_property("skin_tone"), looks.get_editor_property("body"),
        looks.get_editor_property("face"), looks.get_editor_property("hair"),
        looks.get_editor_property("clothes")))


def _hands():
    pawn = m.pawn()
    comps = pawn.get_components_by_class(unreal.StaticMeshComponent) if pawn is not None else []
    found = [c for c in comps if c.get_name() in HAND_PARTS]
    _row("HERO hands", "found %d hand components: %s" % (len(found), [c.get_name() for c in found]))
    for c in found:
        tag = "HERO %s" % c.get_name()
        _describe_mesh(c, tag)
        for i, mat in enumerate(c.get_materials() or []):
            _describe_material(mat, "%s slot %d" % (tag, i))


def _shop_talker():
    for t in m.find_all("DDTalker") + m.find_all("DDTownFigure"):
        nid = m.ret(m.call(t, "get_npc_id"))
        if nid is not None and "shopkeeper" in str(nid).lower():
            return t
    return None


def _pos(o):
    # A component has a world location; an actor has an actor location.
    if hasattr(o, "get_world_location"):
        return o.get_world_location()
    return o.get_actor_location()


def _dist(a, b):
    la, lb = _pos(a), _pos(b)
    return math.sqrt((la.x - lb.x) ** 2 + (la.y - lb.y) ** 2 + (la.z - lb.z) ** 2)


def _shopkeeper():
    shop = _shop_talker()
    if shop is None:
        m.say("SHOP", "FAIL", "no shopkeeper talker found")
        return
    _row("SHOP", "talker actor %s at %s" % (shop.get_name(), shop.get_actor_location()))
    world = m.world()
    actors, err = _safe(lambda: unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor))
    if actors is None:
        _row("SHOP", "could not list actors: %s" % err)
        return
    skins = []
    for a in actors:
        if a == m.pawn():
            continue
        for c in (a.get_components_by_class(unreal.SkeletalMeshComponent) or []):
            mats = c.get_materials() or []
            if any(mat is not None and "skin" in mat.get_name().lower() for mat in mats):
                skins.append((_dist(c, shop), a, c))
    skins.sort(key=lambda t: t[0])
    _row("SHOP", "skinned skeletal meshes in the world: %d" % len(skins))
    for d, a, c in skins[:4]:
        _row("SHOP", "candidate owner=%s class=%s component=%s distance=%.0f cm" % (
            a.get_name(), a.get_class().get_name(), c.get_name(), d))
    if not skins:
        return
    d, a, c = skins[0]
    tag = "SHOP owner=%s component=%s" % (a.get_name(), c.get_name())
    _describe_mesh(c, tag)
    for i, mat in enumerate(c.get_materials() or []):
        if mat is not None and "skin" in mat.get_name().lower():
            _describe_material(mat, "%s slot %d" % (tag, i))
        else:
            _row(tag, "slot %d material %s" % (i, mat.get_name() if mat else None))


def main_steps():
    yield from m.start_hero("thief", "Ada")
    yield 1.5
    _hero_settings()
    _hands()
    yield 0.3
    _shopkeeper()
    yield 0.3
    _row("END", "step 1 read done; nothing was changed")


m.run(main_steps, results="T008_hand_read_results.txt")
