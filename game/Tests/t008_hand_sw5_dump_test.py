# piece: hands
"""t008_hand_sw5_dump_test.py: T008 piece sw-hand-5, step 1 (what the light hero's hand and the shopkeeper's skin have).

One run, no pictures. A light-skinned hero (Ada, skin_tone 0, warrior) starts in town, stands beside the
shopkeeper, and the script writes a dump of the two skin materials and the two meshes' light and shadow settings:
  - the hero's right hand (DDRightHand) and left hand (DDLeftHand), the hero's own body skin
  - the shopkeeper's skin skeletal part (its talker/figure actor and the actors attached to it)
For each material: every level of the parent chain, every scalar, vector (colour) and texture parameter and its value.
For each mesh: the lighting channels, the cast/affect/receive flags and mobility.
Also logs BaseColorFactor as it really is on the hand and on the shopkeeper.

Output: Saved/Screenshots/T008/t008_hand_sw5_dump.txt (the folder from dd_moves._shot_folder()).
Run from the crew folder:
    orchestration/unreal_test.sh t008_hand_sw5_dump_test.py
Rows go to t008_hand_sw5_dump_results.txt in the same folder.
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m


DUMP_NAME = "t008_hand_sw5_dump.txt"
OUT = []


def out(line):
    OUT.append(line)
    unreal.log("T008SW5 " + line)


def _get(o, prop):
    try:
        return o.get_editor_property(prop)
    except Exception as e:
        return "ERR(%s)" % type(e).__name__


def _name(o):
    try:
        return o.get_name()
    except Exception:
        return "?"


def _path(o):
    try:
        return o.get_path_name()
    except Exception:
        return "?"


def _fmt(v):
    if v is None:
        return "None"
    if isinstance(v, str):
        return v
    if hasattr(v, "r") and hasattr(v, "g") and hasattr(v, "b"):
        a = getattr(v, "a", 1.0)
        return "rgba(%.4f, %.4f, %.4f, %.4f)" % (v.r, v.g, v.b, a)
    if hasattr(v, "get_path_name"):
        return v.get_path_name()
    if isinstance(v, float):
        return "%.4f" % v
    return str(v)


def _param_list(mi, prop):
    res = []
    arr = _get(mi, prop)
    if isinstance(arr, str):
        return [("(" + prop + " " + arr + ")", "")]
    for p in arr:
        info = _get(p, "parameter_info")
        if isinstance(info, str):
            nm = info
        else:
            nm = _get(info, "name")
        res.append((str(nm), _fmt(_get(p, "parameter_value"))))
    return res


def dump_material(mat, label):
    out("  material [%s]: %s" % (label, _fmt(mat)))
    depth = 0
    cur = mat
    while cur is not None and depth < 8:
        cls = cur.get_class().get_name()
        out("    level %d class=%s path=%s" % (depth, cls, _path(cur)))
        if cls.startswith("MaterialInstance"):
            for nm, val in _param_list(cur, "scalar_parameter_values"):
                out("      scalar  %s = %s" % (nm, val))
            for nm, val in _param_list(cur, "vector_parameter_values"):
                out("      vector  %s = %s" % (nm, val))
            for nm, val in _param_list(cur, "texture_parameter_values"):
                out("      texture %s = %s" % (nm, val))
            cur = _get(cur, "parent")
            if isinstance(cur, str):
                out("      parent read error: %s" % cur)
                break
        else:
            # A base UMaterial: list its parameter names and the settings that change how it draws.
            for fn in ["get_scalar_parameter_names", "get_vector_parameter_names", "get_texture_parameter_names"]:
                try:
                    names = getattr(unreal.MaterialEditingLibrary, fn)(cur)
                    out("      %s: %s" % (fn, ", ".join(str(n) for n in names)))
                except Exception as e:
                    out("      %s: ERR(%s)" % (fn, type(e).__name__))
            for prop in ["blend_mode", "shading_model", "two_sided", "translucency_lighting_mode"]:
                out("      %s = %s" % (prop, _fmt(_get(cur, prop))))
            cur = None
        depth += 1


def component_slots(comp):
    """(slot name, material) for each material slot of a mesh component."""
    res = []
    try:
        n = comp.get_num_materials()
    except Exception:
        n = 0
    names = []
    try:
        if comp.get_class().get_name() == "SkeletalMeshComponent":
            asset = comp.get_editor_property("skeletal_mesh_asset")
            for sm in asset.get_editor_property("materials"):
                names.append(str(sm.get_editor_property("material_slot_name")))
        else:
            asset = comp.get_editor_property("static_mesh")
            for sm in asset.get_editor_property("static_materials"):
                names.append(str(sm.get_editor_property("material_slot_name")))
    except Exception as e:
        names = []
    for i in range(n):
        slot = names[i] if i < len(names) else "slot%d" % i
        res.append((i, slot, comp.get_material(i)))
    return res


def dump_comp(comp, label):
    owner = comp.get_owner()
    out("")
    out("### %s: component=%s class=%s owner=%s ownerclass=%s" % (
        label, _name(comp), comp.get_class().get_name(), _name(owner),
        owner.get_class().get_name() if owner else "None"))
    out("  mesh=%s" % _path(_get(comp, "skeletal_mesh_asset") if comp.get_class().get_name() == "SkeletalMeshComponent" else _get(comp, "static_mesh")))
    for prop in ["lighting_channels", "cast_shadow", "cast_dynamic_shadow", "cast_static_shadow",
                 "cast_contact_shadow", "cast_hidden_shadow", "cast_inset_shadow",
                 "affect_dynamic_indirect_lighting", "affect_distance_field_lighting",
                 "receives_decals", "visible_in_ray_tracing", "mobility", "bounds_scale",
                 "translucency_sort_priority", "use_as_occluder", "visibility"]:
        out("  %s = %s" % (prop, _fmt(_get(comp, prop))))
    for i, slot, mat in component_slots(comp):
        if mat is None:
            out("  slot %d (%s): None" % (i, slot))
            continue
        dump_material(mat, "slot %d %s" % (i, slot))


def find_shopkeeper_talker():
    cands = m.find_all("DDTalker") + m.find_all("DDTownFigure")
    pick = []
    for t in cands:
        nid = m.ret(m.call(t, "get_npc_id")) or ""
        if "shopkeeper" in str(nid).lower():
            pick.append(t)
    return m.nearest(pick, m.pawn().get_actor_location()) if pick else None


def skin_comps_of(actor):
    """Skeletal components on the actor and on the actors attached to it (one level down), with a 'skin' slot."""
    found = []
    actors = [actor]
    # The talker is spawned with its Owner = the figure's actor and attached to the figure's skeletal component.
    for getter in ("get_owner", "get_attach_parent_actor"):
        try:
            other = getattr(actor, getter)()
            if other is not None and other not in actors:
                actors.append(other)
        except Exception:
            pass
    try:
        actors += [a for a in actor.get_attached_actors() if a not in actors]
    except Exception:
        pass
    for a in actors:
        try:
            comps = a.get_components_by_class(unreal.SkeletalMeshComponent)
        except Exception:
            comps = []
        for c in comps:
            if any(slot == "skin" for _, slot, _m in component_slots(c)):
                found.append((a, c))
    return found


def _dist(p, q):
    return ((p.x - q.x) ** 2 + (p.y - q.y) ** 2 + (p.z - q.z) ** 2) ** 0.5


def skin_comps_near(loc, radius, skip_actor):
    """Every skeletal component with a 'skin' slot on ANY actor in the level within radius of loc (nearest first).

    The talker's own actors did not hold it (sw-hand-5 run: 'no skeletal component with a skin slot'), so the
    townsperson's body is found by place instead of by attachment.
    """
    w = m.world()
    found = []
    if w is None:
        return found
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        if a == skip_actor:
            continue
        try:
            d = _dist(a.get_actor_location(), loc)
        except Exception:
            continue
        if d > radius:
            continue
        try:
            comps = a.get_components_by_class(unreal.SkeletalMeshComponent)
        except Exception:
            comps = []
        for c in comps:
            if any(slot == "skin" for _, slot, _m in component_slots(c)):
                found.append((d, a, c))
    found.sort(key=lambda t: t[0])
    return found


def list_components(actor, label):
    out("%s: actor=%s class=%s" % (label, _name(actor), actor.get_class().get_name()))
    try:
        comps = actor.get_components_by_class(unreal.ActorComponent)
    except Exception as e:
        out("  components read error: %s" % type(e).__name__)
        return
    for c in comps:
        out("  component %s class=%s" % (_name(c), c.get_class().get_name()))


def start_hero(cls, name, skin_tone):
    s = None
    waited = 0.0
    while waited < 20.0:
        s = m.store()
        if s is not None:
            break
        yield 0.2
        waited += 0.2
    if s is None:
        m.say("start_hero %s" % name, "FAIL", "no DDGameStore after 20 s")
        return False
    a = unreal.DDAppearance()
    a.set_editor_property("body", "body_f")
    a.set_editor_property("face", "face_2")
    a.set_editor_property("hair", "hair_2")
    a.set_editor_property("clothes", "clothes_1")
    a.set_editor_property("skin_tone", skin_tone)
    m.call(s, "new_game", "T008 hand sw5 dump")
    m.call(s, "set_seed", 7004)
    yield 1.5
    ok_c, cid = False, None
    # The first call after a new game was refused once (run 2): retry a few times, pausing between tries.
    for _try in range(5):
        # Six arguments: m.call adds the race "human" itself. The seven-argument form returned None (run of 2026-12-26);
        # the six-argument form is the one t008_hand_sw3_test.py used, which made the hero (id c1).
        ok_c, cid = m.call(s, "new_character", name, "f", a,
                           unreal.DDAlign.NEUTRAL, cls, m._stats(cls))
        raw_c = cid
        cid = m._unpack(cid) if ok_c else None
        if ok_c and m._valid_id(cid):
            break
        yield 1.0
    yield 0.6
    if not ok_c or not m._valid_id(cid):
        m.say("start_hero %s" % name, "FAIL", "new_character: %s" % (cid if ok_c else raw_c,))
        return False
    m.HERO["id"], m.HERO["name"] = cid, name
    yield 0.4
    # Place the new hero as the pawn's active character, as dd_moves.start_hero does.
    placed, pmsg = m.apply_active()
    yield 0.6
    if not placed:
        m.say("start_hero %s" % name, "FAIL", "apply_active: %s" % (pmsg,))
        return False
    m.say("start_hero %s" % name, "PASS", "tone=%d class=%s id=%s" % (skin_tone, cls, cid))
    return True


def dump_all():
    pawn = m.pawn()
    out("T008 sw-hand-5 step 1: hand and shopkeeper skin dump")
    out("map=%s" % _name(m.world()))
    out("hero=%s pawn=%s" % (m.HERO.get("name"), _name(pawn)))

    # The hero's hands and body skin.
    for c in pawn.get_components_by_class(unreal.StaticMeshComponent):
        if _name(c) in ("DDRightHand", "DDLeftHand", "TorchHand"):
            dump_comp(c, "HERO " + _name(c))
    for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent):
        if any(slot == "skin" for _, slot, _m in component_slots(c)):
            dump_comp(c, "HERO body skin " + _name(c))

    # The shopkeeper's skin.
    tk = find_shopkeeper_talker()
    if tk is None:
        out("SHOPKEEPER: no shopkeeper talker/figure found in town")
        return
    out("")
    out("SHOPKEEPER actor=%s class=%s" % (_name(tk), tk.get_class().get_name()))
    try:
        own = tk.get_owner()
        out("SHOPKEEPER owner=%s class=%s" % (_name(own), own.get_class().get_name() if own else "None"))
    except Exception as e:
        out("SHOPKEEPER owner lookup failed: %s" % e)
    list_components(tk, "SHOPKEEPER talker")
    found = skin_comps_of(tk)
    # Second route: any actor in the level with a skin slot within 450 cm of the shopkeeper (not the hero).
    near = skin_comps_near(tk.get_actor_location(), 450.0, pawn)
    out("SHOPKEEPER near-scan: %d skin component(s) within 450 cm (not the hero)" % len(near))
    for d, a, c in near[:3]:
        out("  near %.1f cm: actor=%s class=%s" % (d, _name(a), a.get_class().get_name()))
    if not found and not near:
        out("SHOPKEEPER: no skeletal component with a 'skin' slot on the talker, its attached actors, or within 450 cm")
    for a, c in found:
        dump_comp(c, "SHOPKEEPER skin on actor " + _name(a))
    for d, a, c in near[:3]:
        dump_comp(c, "SHOPKEEPER near skin (%.1f cm) on actor %s" % (d, _name(a)))


def write_dump():
    folder = m._shot_folder()
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, DUMP_NAME)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(OUT) + "\n")
    m.say("dump file", "PASS", path)


def main_steps():
    ok = yield from start_hero("warrior", "Ada", 0)
    if not ok:
        return
    yield 1.0
    tk = find_shopkeeper_talker()
    if tk is not None:
        m.call(m.store(), "heal_character", m.HERO["id"], 200)
        m.stand_at(tk, 200.0)
        yield 1.2
    try:
        dump_all()
    except Exception as e:
        out("DUMP ERROR: %s" % e)
        import traceback
        out(traceback.format_exc())
    write_dump()
    yield 0.5


m.run(main_steps, limit=600.0, level="/Game/Maps/TownLevel", results="t008_hand_sw5_dump_results.txt")
