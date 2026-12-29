# T006 sky probe (task T006-sw-town-sky; author: development-software-engineer).
# READ ONLY. Loads /Game/Maps/TownLevel and prints the settings of every sky, fog, cloud, light and post-process
# actor that could make the sky dark navy. It changes nothing and saves nothing.
# Writes t006_sky_probe_result.txt next to itself. Last line: PROBE DONE.
import os
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_sky_probe_result.txt")
LEVEL = "/Game/Maps/TownLevel"
TAG = "[T006SKY]"
LINES = []


def out(text):
    LINES.append(str(text))
    unreal.log(TAG + " " + str(text))


def prop(obj, name):
    try:
        v = obj.get_editor_property(name)
    except Exception as ex:
        return "n/a(%s)" % str(ex)[:40]
    try:
        if hasattr(v, "r") and hasattr(v, "g") and hasattr(v, "b"):
            return "(r %.3f g %.3f b %.3f a %.3f)" % (v.r, v.g, v.b, getattr(v, "a", 1.0))
        if hasattr(v, "x") and hasattr(v, "y") and hasattr(v, "z"):
            return "(%.2f, %.2f, %.2f)" % (v.x, v.y, v.z)
    except Exception:
        pass
    try:
        if v is not None and hasattr(v, "get_path_name"):
            return v.get_path_name()
    except Exception:
        pass
    return str(v)


def comp(actor, cls_name):
    cls = getattr(unreal, cls_name, None)
    if cls is None:
        return None
    try:
        return actor.get_component_by_class(cls)
    except Exception:
        return None


def dump_props(label, obj, names):
    if obj is None:
        out("  %s: no component" % label)
        return
    for n in names:
        out("  %s.%s = %s" % (label, n, prop(obj, n)))


def dump_material(mat, depth=0):
    pad = "    " * (depth + 1)
    if mat is None:
        out(pad + "material: None")
        return
    try:
        out(pad + "material %s (class %s)" % (mat.get_path_name(), mat.get_class().get_name()))
    except Exception:
        out(pad + "material (name unreadable)")
    try:
        parent = mat.get_editor_property("parent")
        if parent is not None:
            out(pad + "parent %s" % parent.get_path_name())
    except Exception:
        pass
    for pname in ("vector_parameter_values", "scalar_parameter_values"):
        try:
            vals = mat.get_editor_property(pname)
        except Exception:
            vals = None
        if vals:
            for pv in vals:
                try:
                    pn = pv.get_editor_property("parameter_info").get_editor_property("name")
                    val = pv.get_editor_property("parameter_value")
                    out(pad + "param %s = %s" % (pn, prop(pv, "parameter_value") if not isinstance(val, float) else val))
                except Exception as ex:
                    out(pad + "param unreadable (%s)" % str(ex)[:60])


def main():
    out("T006 sky probe: start, level " + LEVEL)
    try:
        ok = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(LEVEL)
        out("load_level returned %s" % ok)
    except Exception:
        out("load_level FAILED: " + traceback.format_exc().strip().splitlines()[-1])
    try:
        actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    except Exception:
        actors = unreal.EditorLevelLibrary.get_all_level_actors()
    out("actors in level: %d" % len(actors))
    for a in actors:
        cname = a.get_class().get_name()
        label = a.get_actor_label()
        out("ACTOR %s | class %s | path %s" % (label, cname, a.get_path_name()))
        try:
            if cname == "ExponentialHeightFog" or "ExponentialHeightFog" in cname:
                c = comp(a, "ExponentialHeightFogComponent")
                dump_props(label, c, ["fog_density", "fog_height_falloff", "fog_inscattering_color",
                                      "fog_max_opacity", "start_distance", "volumetric_fog", "fog_density_multiplier"])
            elif cname == "SkyAtmosphere":
                c = comp(a, "SkyAtmosphereComponent")
                dump_props(label, c, ["ground_albedo", "rayleigh_scattering_scale", "mie_scattering_scale",
                                      "multi_scattering_factor", "sky_luminance_factor",
                                      "aerial_perspective_view_distance_scale", "transform_scale"])
            elif cname == "VolumetricCloud":
                c = comp(a, "VolumetricCloudComponent")
                dump_props(label, c, ["layer_bottom_altitude", "layer_height", "tracing_start_max_distance",
                                      "tracing_max_distance", "material"])
            elif cname == "DirectionalLight":
                c = comp(a, "DirectionalLightComponent")
                dump_props(label, c, ["intensity", "light_color", "atmosphere_sun_light",
                                      "atmosphere_sun_light_index", "cast_shadows", "used_as_atmosphere_sun_light"])
                out("  %s rotation = %s" % (label, a.get_actor_rotation()))
            elif cname == "SkyLight":
                c = comp(a, "SkyLightComponent")
                dump_props(label, c, ["intensity", "light_color", "source_type", "cloud_ambient_occlusion_strength"])
            elif cname == "PostProcessVolume":
                dump_props(label, a, ["unbound", "priority", "enabled"])
                st = a.get_editor_property("settings")
                for n in ("auto_exposure_method", "auto_exposure_bias", "auto_exposure_apply_physical_camera_exposure",
                          "color_gain", "color_saturation", "color_contrast", "color_offset", "bloom_intensity"):
                    out("  %s.settings.%s = %s" % (label, n, prop(st, n)))
        except Exception:
            out("  %s: read failed: %s" % (label, traceback.format_exc().strip().splitlines()[-1]))
        if cname == "StaticMeshActor":
            try:
                smc = a.get_component_by_class(unreal.StaticMeshComponent)
                mesh = smc.get_editor_property("static_mesh")
                mname = mesh.get_path_name() if mesh is not None else "None"
                out("  %s mesh %s" % (label, mname))
                for i, m in enumerate(smc.get_materials()):
                    out("  %s slot %d" % (label, i))
                    dump_material(m)
            except Exception:
                out("  %s: mesh read failed: %s" % (label, traceback.format_exc().strip().splitlines()[-1]))
    out("PROBE DONE")
    try:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write("\n".join(LINES) + "\n")
    except Exception as ex:
        unreal.log(TAG + " could not write %s: %s" % (OUT, ex))


main()
