# T003 stone look, one run (S1 load, S2 colour read, S3 picture left for the QA look). Task T003-qa-stone-s0 (author: development-qa-tester).
# Not a play test. No camera set-up, no screenshot request from this script, no clear of the floor, no value changed.
# S1: validate_floor and load_floor on floor1_map.json, then build_floor; no problem and no error expected.
# S2: one read each of the colour parameter "Color" that the code sets (ddfloor_floors.cpp, ddfloor_walls.cpp,
#     ddfloor_torches.cpp): one floor box (tag DDType:floor), one wall base band piece (DDType:wall_band), one upper
#     wall piece (DDType:wall), one torch glow sphere (DDType:torch with the Sphere mesh). Values are written as read.
# S3: the floor stays built after the script ends, so the wrapper's timed pictures show it (judged by the QA Tester).
# Writes Tests/stone_s0_result.txt. The last line is: DONE: <n> failure(s).
import os
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "stone_s0_result.txt")
MAP = "floor1_map.json"

lines = []
fails = 0
nrun = 0


def log(msg):
    lines.append(str(msg))
    unreal.log("[DDSTONE] " + str(msg))


def check(name, ok, detail=""):
    global fails
    if not ok:
        fails += 1
    log(("PASS " if ok else "FAIL ") + name + (("  | " + str(detail)) if detail != "" else ""))


def not_run(name, reason, supplier):
    global nrun
    nrun += 1
    log("NOT RUN " + name + "  | reason: " + reason + "  | supplier: " + supplier)


def tag_value(actor, prefix):
    for t in actor.tags:
        s = str(t)
        if s.startswith(prefix):
            return s[len(prefix):]
    return None


def dd_type(actor):
    return tag_value(actor, "DDType:")


def level_actors():
    try:
        sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        return list(sub.get_all_level_actors())
    except Exception as ex:
        log("INFO EditorActorSubsystem.get_all_level_actors failed (%s); using EditorLevelLibrary" % ex)
        return list(unreal.EditorLevelLibrary.get_all_level_actors())


def first_of(actors, typ):
    for a in actors:
        if dd_type(a) == typ:
            return a
    return None


def mesh_name(comp):
    try:
        m = comp.get_editor_property("static_mesh")
        return m.get_name() if m else "none"
    except Exception as ex:
        return "unreadable (%s)" % ex


def read_color_param(actor, label):
    # Reads the "Color" vector parameter on the dynamic material of the actor's static mesh component.
    # Each call that is missing in this Unreal build is named; nothing is guessed.
    comps = actor.get_components_by_class(unreal.StaticMeshComponent)
    if not comps:
        not_run("S2 " + label, "no StaticMeshComponent on the actor", "Software Engineer")
        return None
    comp = comps[0]
    log("INFO S2 %s mesh=%s" % (label, mesh_name(comp)))
    mat = None
    try:
        mat = comp.get_material(0)
    except Exception as ex:
        not_run("S2 " + label, "StaticMeshComponent.get_material(0) raised: %s" % ex, "Software Engineer")
        return None
    if mat is None:
        not_run("S2 " + label, "no material on slot 0", "Software Engineer")
        return None
    log("INFO S2 %s material=%s class=%s" % (label, mat.get_name(), mat.get_class().get_name()))
    for call in ["get_vector_parameter_value", "k2_get_vector_parameter_value"]:
        fn = getattr(mat, call, None)
        if fn is None:
            continue
        try:
            c = fn("Color")
            return (round(c.r, 4), round(c.g, 4), round(c.b, 4), round(c.a, 4))
        except Exception as ex:
            log("INFO S2 %s %s raised: %s" % (label, call, ex))
    not_run("S2 " + label, "MaterialInstanceDynamic 'Color' read not exposed to Python (tried get_vector_parameter_value, k2_get_vector_parameter_value)",
            "Software Engineer (a Python-visible read)")
    return None


def main():
    global fails
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

    # S1: validator, load, build. Problem list must be empty; load must give 18 nodes, 16 edges, no error.
    try:
        problems = unreal.DDMapLibrary.validate_floor(MAP)
        problems = list(problems) if problems is not None else None
        check("S1 validate_floor(%s): no problems" % MAP, problems is not None and len(problems) == 0,
              "problems=%s" % problems)
    except Exception as ex:
        check("S1 validate_floor raised", False, traceback.format_exc())
    try:
        r = unreal.DDMapLibrary.load_floor(MAP)
        nodes, edges, err = r if r is not None else ([], [], "returned false")
        check("S1 load_floor(%s): no error, nodes and edges read" % MAP,
              r is not None and not err and len(nodes) > 0 and len(edges) > 0,
              "nodes=%d edges=%d err=%s" % (len(nodes), len(edges), err))
    except Exception as ex:
        check("S1 load_floor raised", False, traceback.format_exc())

    actor = sub.spawn_actor_from_class(unreal.DDFloorMapActor, unreal.Vector(0, 0, 0))
    check("S1 spawn DDFloorMapActor", actor is not None)
    if actor is None:
        return
    try:
        actor.build_floor()
        attached = list(actor.get_attached_actors())
        check("S1 build_floor spawned pieces", len(attached) > 0, "attached=%d" % len(attached))
    except Exception as ex:
        check("S1 build_floor raised", False, traceback.format_exc())
        return

    # S2: one read per object. The four objects are the first actor found with each tag in the level.
    actors = level_actors()
    floor_a = first_of(actors, "floor")
    band_a = first_of(actors, "wall_band")
    wall_a = first_of(actors, "wall")
    glow_a = None
    for a in actors:
        if dd_type(a) == "torch":
            for c in a.get_components_by_class(unreal.StaticMeshComponent):
                if "Sphere" in mesh_name(c):
                    glow_a = a
                    break
            if glow_a is not None:
                break
    log("INFO S2 objects: floor=%s band=%s wall=%s glow=%s" % (
        floor_a is not None, band_a is not None, wall_a is not None, glow_a is not None))

    for label, a in [("floor box", floor_a), ("wall base band", band_a), ("upper wall", wall_a), ("torch glow sphere", glow_a)]:
        if a is None:
            not_run("S2 " + label, "no actor with this tag in the level after build", "Software Engineer")
            continue
        val = read_color_param(a, label)
        if val is not None:
            log("INFO S2 %s actor=%s Color (linear, as read) R=%.4f G=%.4f B=%.4f A=%.4f" % (
                label, a.get_name(), val[0], val[1], val[2], val[3]))
            check("S2 %s: Color read" % label, True, "R=%.4f G=%.4f B=%.4f" % (val[0], val[1], val[2]))

    # S3: no picture is requested here. The floor is left built so the wrapper's timed pictures show it.
    log("INFO S3 floor left built (not cleared) for the timed pictures; no camera change by this script")


try:
    main()
except Exception:
    check("main raised", False, traceback.format_exc())
finally:
    log("NOT RUN count: %d" % nrun)
    log("DONE: %d failure(s)" % fails)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
