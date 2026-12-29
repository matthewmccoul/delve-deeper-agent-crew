# T004 torch r16, light discovery only. Changes nothing in the project and does not enter play.
# Lists every light component in the editor world (class, owner, location, intensity, visibility, colour),
# the sky, directional and post-process settings that can light or tint the room, and every actor within
# 800 cm of torch 1. Writes torch_r16_lights_result.txt next to this script.
import math
import os
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "torch_r16_lights_result.txt")
LINES = []
TORCH1 = (1475.0, 310.0, 240.0)
NEAR_CM = 800.0


def out(text):
    LINES.append(str(text))
    unreal.log("[DDTORCH16L] " + str(text))


def safe(fn, default="?"):
    try:
        return fn()
    except Exception as ex:
        return default if default != "?" else "ERR " + str(ex)


def loc_text(v):
    return "(%.1f, %.1f, %.1f)" % (v.x, v.y, v.z)


def light_components(actor):
    found = []
    try:
        comps = actor.get_components_by_class(unreal.LightComponent)
        found.extend(list(comps))
    except Exception as ex:
        out("  components_by_class failed for " + actor.get_name() + ": " + str(ex))
    return found


def describe_light(comp):
    cls = safe(lambda: comp.get_class().get_name())
    inten = safe(lambda: comp.get_editor_property("intensity"))
    vis = safe(lambda: comp.is_visible())
    col = safe(lambda: comp.get_editor_property("light_color"))
    casts = safe(lambda: comp.get_editor_property("cast_shadows"))
    use_cd = safe(lambda: comp.get_editor_property("use_temperature"))
    return "%s intensity %s visible %s colour %s cast_shadows %s" % (cls, inten, vis, col, casts)


def main():
    editor = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = list(editor.get_all_level_actors())
    out("level actors in the editor world: %d" % len(actors))

    lit = []
    for a in actors:
        comps = light_components(a)
        if comps:
            lit.append((a, comps))
    out("actors with a LightComponent: %d" % len(lit))
    for a, comps in lit:
        loc = safe(lambda: a.get_actor_location())
        loc_s = loc_text(loc) if not isinstance(loc, str) else loc
        out("  %s | class %s | label %s | at %s" % (a.get_name(), a.get_class().get_name(),
                                                  safe(lambda: a.get_actor_label()), loc_s))
        for c in comps:
            out("      " + describe_light(c))

    out("sky, directional and post-process actors:")
    for a in actors:
        cn = a.get_class().get_name()
        if any(k in cn for k in ("Sky", "Directional", "PostProcess", "Fog", "Exponential", "Atmosphere")):
            out("  %s | class %s | label %s" % (a.get_name(), cn, safe(lambda: a.get_actor_label())))
            try:
                ll = a.get_actor_location()
                out("      location " + loc_text(ll))
            except Exception as ex:
                out("      location read failed: " + str(ex))
            try:
                pp = a.get_editor_property("settings")
                out("      settings present: bloom %s exposure bias %s" % (
                    safe(lambda: pp.get_editor_property("bloom_intensity")),
                    safe(lambda: pp.get_editor_property("auto_exposure_bias"))))
            except Exception:
                pass
            try:
                out("      enabled %s; unbound %s" % (safe(lambda: a.get_editor_property("bounded"), "n/a"),
                                                   safe(lambda: a.get_editor_property("unbound"), "n/a")))
            except Exception:
                pass

    out("actors within %.0f cm of torch 1 %s:" % (NEAR_CM, loc_text(unreal.Vector(*TORCH1))))
    tx, ty, tz = TORCH1
    for a in actors:
        try:
            p = a.get_actor_location()
        except Exception:
            continue
        d = math.sqrt((p.x - tx) ** 2 + (p.y - ty) ** 2 + (p.z - tz) ** 2)
        if d <= NEAR_CM:
            out("  %s | class %s | %.0f cm | at %s" % (a.get_name(), a.get_class().get_name(), d, loc_text(p)))

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(LINES) + "\n")
    out("DONE torch_r16_lights")


main()
