# T004 torch round 5, texture check (task T004-sw-torch-r5; author: development-software-engineer).
# READ-ONLY. It changes no asset and takes no picture. It reads what the torch material instances (wood_dark_mat,
# char_head_mat) override (texture, scalar and vector parameters), their parent, and the default slot materials of
# the two torch meshes. It writes torch_r5_textures_result.txt next to this script.
# "NOT RUN" = an operation was not available. "ERROR" = an operation failed.
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "torch_r5_textures_result.txt")
BASE = "/Game/Props/Torch/torch_r3_body"
MATS = [(BASE + "/Materials/wood_dark_mat", "wood_dark_mat"),
        (BASE + "/Materials/char_head_mat", "char_head_mat")]
MESHES = [(BASE + "/StaticMeshes/torch_wood_shaft", "torch_wood_shaft"),
          (BASE + "/StaticMeshes/torch_char_head", "torch_char_head")]
TEXTURES = [(BASE + "/Textures/torch_r3_body_texture_0", "torch_r3_body_texture_0"),
            (BASE + "/Textures/torch_r3_body_texture_1", "torch_r3_body_texture_1")]

lines = []
errors = [0]
T0 = time.time()


def log(msg):
    lines.append("[%6.1f s] %s" % (time.time() - T0, str(msg)))
    unreal.log("[DDTORCH5] " + str(msg))


def error(msg):
    errors[0] += 1
    log("ERROR " + str(msg))


def obj_name(obj):
    if obj is None:
        return "None"
    try:
        return str(obj.get_name())
    except Exception:
        return str(obj)


def param_name(info):
    try:
        return str(info.get_editor_property("name"))
    except Exception:
        try:
            return str(info.name)
        except Exception:
            return "?"


def list_overrides(mi, label):
    for attr, kind in (("texture_parameter_values", "texture"),
                       ("scalar_parameter_values", "scalar"),
                       ("vector_parameter_values", "vector")):
        try:
            vals = mi.get_editor_property(attr)
        except Exception as ex:
            log("%s: %s not read (%s)" % (label, attr, ex))
            continue
        if not vals:
            log("%s: %s overrides: none" % (label, kind))
            continue
        for v in vals:
            try:
                nm = param_name(v.get_editor_property("parameter_info"))
                val = v.get_editor_property("parameter_value")
                if kind == "texture":
                    shown = obj_name(val)
                else:
                    shown = str(val)
                log("%s: %s override '%s' = %s" % (label, kind, nm, shown))
            except Exception as ex:
                error("%s: %s override read failed (%s)" % (label, kind, ex))


def check_material(path, name):
    try:
        mi = unreal.load_asset(path)
    except Exception as ex:
        error("%s: load failed (%s)" % (name, ex))
        return
    if mi is None:
        error("%s: not found at %s" % (name, path))
        return
    log("%s: class %s" % (name, mi.get_class().get_name()))
    try:
        parent = mi.get_editor_property("parent")
        log("%s: parent = %s" % (name, obj_name(parent)))
        if parent is not None:
            list_overrides(parent, "%s parent (%s)" % (name, obj_name(parent)))
    except Exception as ex:
        log("%s: parent not read (%s)" % (name, ex))
    list_overrides(mi, name)


def check_mesh(path, name):
    try:
        sm = unreal.load_asset(path)
    except Exception as ex:
        error("%s: load failed (%s)" % (name, ex))
        return
    if sm is None:
        error("%s: not found at %s" % (name, path))
        return
    try:
        slots = sm.get_editor_property("static_materials")
        for i, s in enumerate(slots):
            mat = s.get_editor_property("material_interface")
            slot = s.get_editor_property("material_slot_name")
            log("%s: default slot %d '%s' = %s" % (name, i, slot, obj_name(mat)))
    except Exception as ex:
        log("%s: static_materials not read (%s)" % (name, ex))


def check_texture(path, name):
    try:
        tex = unreal.load_asset(path)
    except Exception as ex:
        error("%s: load failed (%s)" % (name, ex))
        return
    if tex is None:
        error("%s: not found at %s" % (name, path))
        return
    log("%s: class %s" % (name, tex.get_class().get_name()))
    for attr in ("srgb", "compression_settings", "lod_group", "filter", "never_stream", "mip_gen_settings"):
        try:
            log("%s: %s = %s" % (name, attr, tex.get_editor_property(attr)))
        except Exception as ex:
            log("%s: %s not read (%s)" % (name, attr, ex))
    try:
        log("%s: size = %s" % (name, tex.blueprint_get_size()))
    except Exception as ex:
        log("%s: size not read (%s)" % (name, ex))


def write_file():
    try:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
            f.write("DONE: run finished; script errors %d (operational only; no verdict in this file)\n" % errors[0])
    except Exception as ex:
        unreal.log_warning("[DDTORCH5] could not write result file: %s" % ex)


try:
    for path, name in MATS:
        check_material(path, name)
    for path, name in MESHES:
        check_mesh(path, name)
    for path, name in TEXTURES:
        check_texture(path, name)
except Exception as ex:
    error("unexpected: %s" % ex)
    unreal.log_error("[DDTORCH5] " + traceback.format_exc())
finally:
    log("DONE: run finished; script errors %d" % errors[0])
    write_file()
