"""T006 step 4: builds /Game/Maps/TownLevel.

Run INSIDE the Unreal Editor through orchestration/unreal_test.sh t006_town_level.py (visible window).
Writes t006_town_level_result.txt next to itself and prints one [T006TWN] line per step.

What it makes (plan.md, brief T006-sw-kit step 4):
  - Daylight: one sun (DirectionalLight, intensity 10, pitch -40, yaw 120), SkyAtmosphere (blue sky),
    SkyLight (intensity SKY_INTENSITY, soft sky light that lifts the shade), one unbound PostProcessVolume with auto exposure set to Manual.
  - The scene actor ADDSceneLayout, labelled T006_TownLayout, reading town_layout.json.
  - A PlayerStart near town_square (0, -500, 150).
  - Template floor removed (the town has its own terrain piece from the layout).
Nothing here touches the dungeon floor builder, walls or torches, and DemoLevel is not changed.

Status: written in T006; nothing is claimed until the run log shows it.
"""
import os
import unreal

LEVEL = "/Game/Maps/TownLevel"
LAYOUT_CLASS = "/Script/DelveDeeperTest.DDSceneLayout"
LAYOUT_FILE = "town_layout.json"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_town_level_result.txt")
TAG = "[T006TWN]"
# EV offset for manual exposure. Round 1 used 8.0 (+8 from the exposure sweep: +4 dark, +12 washed out).
# T006 sky round 2 (2026-12-23): round 1 with sky luminance 2.0 measured square 117.4, mine 122.9, innkeeper 80.6
# (targets ~100, ~105, ~68 within 15). Lowering the bias by 0.25 EV scales every lit part by about 0.84.
EXPOSURE_BIAS = 7.75
# T006 round 1 (2026-12-23): the shade was lit by the sky light alone (1.0), so it was near black (innkeeper 18.6).
# Raising the sky light lifts the shade; the sun and the exposure stay as they were, so sunlit parts keep their brightness.
SKY_INTENSITY = 4.5
# T006 sky round 1 (2026-12-23): the navy look comes from the SkyAtmosphere (hiding it turns the sky black; the dome
# and fog are not the cause). Its sky_luminance_factor is 1.0 by default. It is set on the SkyAtmosphereComponent,
# not on the actor (setting it on the actor fails). Probe E (3.0) was clear blue but the means rose to 132-137;
# 2.0 is the first round-1 try, measured against the brightness targets.
SKY_LUMINANCE = 2.0
LINES = []
FAILS = []


def out(text):
    LINES.append(text)
    unreal.log("%s %s" % (TAG, text))


def fail(step, err):
    FAILS.append("%s: %s" % (step, err))
    out("FAIL %s: %s" % (step, err))


les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

# 1. Level: load if it exists, otherwise create from the engine template.
try:
    if unreal.EditorAssetLibrary.does_asset_exist(LEVEL):
        les.load_level(LEVEL)
        out("loaded existing %s" % LEVEL)
    else:
        les.new_level_from_template(LEVEL, "/Engine/Maps/Templates/Template_Default")
        out("created %s from Template_Default" % LEVEL)
except Exception as ex:
    fail("level", ex)

actors = list(eas.get_all_level_actors())

# 2. Remove the template floor(s) and any old town scene actors (re-runs stay clean).
removed = []
for a in actors:
    label = a.get_actor_label()
    try:
        if isinstance(a, unreal.StaticMeshActor) and "floor" in label.lower():
            removed.append(label)
            eas.destroy_actor(a)
        elif label.startswith("T006_TownLayout"):
            removed.append(label)
            eas.destroy_actor(a)
    except Exception as ex:
        fail("remove %s" % label, ex)
out("removed: %s" % removed)


def first_or_none(cls):
    for a in eas.get_all_level_actors():
        if isinstance(a, cls):
            return a
    return None


def destroy_extra(cls, keep):
    for a in list(eas.get_all_level_actors()):
        if isinstance(a, cls) and a != keep:
            try:
                eas.destroy_actor(a)
            except Exception as ex:
                fail("destroy extra %s" % cls.__name__, ex)


# 3. Sun: one DirectionalLight, intensity 10, pitch -40, yaw 120.
try:
    sun = first_or_none(unreal.DirectionalLight)
    if sun is None:
        sun = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 3000))
    destroy_extra(unreal.DirectionalLight, sun)
    sun.set_actor_label("T006_Sun")
    sun.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=-40.0, yaw=120.0), False)
    comp = sun.get_component_by_class(unreal.DirectionalLightComponent)
    comp.set_editor_property("intensity", 10.0)
    out("sun: intensity 10, pitch -40, yaw 120")
except Exception as ex:
    fail("sun", ex)

# 4. Blue sky: SkyAtmosphere.
try:
    sky = first_or_none(unreal.SkyAtmosphere)
    if sky is None:
        sky = eas.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0))
    destroy_extra(unreal.SkyAtmosphere, sky)
    sky.set_actor_label("T006_SkyAtmosphere")
    sky_comp = sky.get_component_by_class(unreal.SkyAtmosphereComponent)
    sky_comp.set_editor_property("sky_luminance_factor", unreal.LinearColor(SKY_LUMINANCE, SKY_LUMINANCE, SKY_LUMINANCE, 1.0))
    out("SkyAtmosphere present; sky_luminance_factor %.2f (on the component)" % SKY_LUMINANCE)
except Exception as ex:
    fail("sky atmosphere", ex)

# 5. Soft sky light: SkyLight intensity 1.0.
try:
    skylight = first_or_none(unreal.SkyLight)
    if skylight is None:
        skylight = eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 0))
    destroy_extra(unreal.SkyLight, skylight)
    skylight.set_actor_label("T006_SkyLight")
    sl = skylight.get_component_by_class(unreal.SkyLightComponent)
    sl.set_editor_property("intensity", SKY_INTENSITY)
    out("SkyLight: intensity %.2f" % SKY_INTENSITY)
except Exception as ex:
    fail("sky light", ex)

# 6. Fixed exposure: one unbound PostProcessVolume, auto exposure method Manual.
try:
    ppv = None
    for a in eas.get_all_level_actors():
        if isinstance(a, unreal.PostProcessVolume) and a.get_actor_label().startswith("T006_"):
            ppv = a
            break
    if ppv is None:
        ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
    ppv.set_actor_label("T006_TownExposure")
    ppv.set_editor_property("unbound", True)
    settings = ppv.get_editor_property("settings")
    settings.set_editor_property("override_auto_exposure_method", True)
    settings.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    # Manual exposure value (EV offset). Starting point for a bright morning; tuned from the town shots.
    settings.set_editor_property("override_auto_exposure_bias", True)
    settings.set_editor_property("auto_exposure_bias", EXPOSURE_BIAS)
    ppv.set_editor_property("settings", settings)
    out("PostProcessVolume unbound, auto exposure = Manual, exposure bias %.2f" % EXPOSURE_BIAS)
except Exception as ex:
    fail("exposure", ex)

# 7. The scene actor that builds the town from town_layout.json.
try:
    layout_cls = unreal.load_class(None, LAYOUT_CLASS)
    if layout_cls is None:
        raise RuntimeError("class %s not found (is the game module built?)" % LAYOUT_CLASS)
    layout = eas.spawn_actor_from_class(layout_cls, unreal.Vector(0, 0, 0))
    layout.set_actor_label("T006_TownLayout")
    layout.set_editor_property("LayoutFile", LAYOUT_FILE)
    out("ADDSceneLayout placed, LayoutFile=%s" % LAYOUT_FILE)
except Exception as ex:
    fail("layout actor", ex)

# 8. Player start near town_square.
try:
    for a in list(eas.get_all_level_actors()):
        if isinstance(a, unreal.PlayerStart):
            eas.destroy_actor(a)
    start = eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(0, -500, 150))
    start.set_actor_label("T006_TownStart")
    out("PlayerStart at (0, -500, 150)")
except Exception as ex:
    fail("player start", ex)

# 9. Save and list what the level now holds.
try:
    les.save_current_level()
    names = sorted(a.get_actor_label() for a in eas.get_all_level_actors())
    out("saved %s; actors: %s" % (LEVEL, names))
except Exception as ex:
    fail("save", ex)

result = "RESULT: PASS (no failures in the steps above; look at the editor log for engine warnings)" if not FAILS \
    else "RESULT: FAIL (%d failures)" % len(FAILS)
out(result)
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")
