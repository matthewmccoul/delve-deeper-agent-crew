"""T006 step 5 (dungeon side): places the doorway back to town and the from_town arrival in /Game/Maps/DemoLevel.

Run INSIDE the Unreal Editor through orchestration/unreal_test.sh t006_doorways.py (visible window).
Writes t006_doorways_result.txt next to itself.

Positions (PROPOSAL, from the dungeon data, not yet seen in play):
  - Floor origin is (0,0,0): the Director spawns ADDFloorMapActor at ZeroVector (DDDemoDirector.cpp:64).
  - CellSize is 800 (ddsq::Pitch). town_entrance is grid (2,0): cell centre (1600, 0). Its passage to entry_hall
    (e02) is centred at (1600, 400), so the cell spans y -400..400 and x 1200..2000.
  - ToTown doorway: moved for the new town_entrance at grid (7,0), centre (5600, 0). Doorway at (5600, -330),
    trigger box 300 x 120 x 300 (default extent). (dungeon_layout.json doorway_town is at y -350; the brief says -330.)
  - from_town spawn: (5600, 0, 0) facing +Y (yaw 0), clear of the trigger.
The Director's own start platform sits 1200 cm further north (see the ISSUES list): it is not moved here.
Nothing here touches the floor builder, walls or torches, and the Director is not edited.
"""
import os
import unreal

LEVEL = "/Game/Maps/DemoLevel"
DOORWAY_CLASS = "/Script/DelveDeeperTest.DDSceneDoorway"
SPAWN_CLASS = "/Script/DelveDeeperTest.DDSceneSpawn"
DOORWAY_POS = unreal.Vector(5600.0, -330.0, 150.0)   # z = half the trigger height, so the box stands on the floor
SPAWN_POS = unreal.Vector(5600.0, 0.0, 0.0)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_doorways_result.txt")
TAG = "[T006DOOR]"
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

try:
    if not unreal.EditorAssetLibrary.does_asset_exist(LEVEL):
        raise RuntimeError("%s does not exist" % LEVEL)
    les.load_level(LEVEL)
    out("loaded %s" % LEVEL)
except Exception as ex:
    fail("load", ex)

# Remove our own earlier placements so a re-run does not stack them.
for a in list(eas.get_all_level_actors()):
    try:
        if a.get_actor_label().startswith("T006_") and a.get_actor_label() in ("T006_ToTown", "T006_FromTown"):
            eas.destroy_actor(a)
    except Exception as ex:
        fail("remove old", ex)

floors = [a.get_actor_label() for a in eas.get_all_level_actors() if "FloorMap" in a.get_class().get_name()]
out("floor map actors in the level before play: %s (expected none; the Director spawns the floor at Play)" % floors)

try:
    door_cls = unreal.load_class(None, DOORWAY_CLASS)
    if door_cls is None:
        raise RuntimeError("class %s not found (is the game module built?)" % DOORWAY_CLASS)
    door = eas.spawn_actor_from_class(door_cls, DOORWAY_POS)
    door.set_actor_label("T006_ToTown")
    door.set_editor_property("ToMap", "town")
    door.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0), False)
    out("doorway to town at (5600, -330, 150), ToMap=town")
except Exception as ex:
    fail("doorway", ex)

try:
    spawn_cls = unreal.load_class(None, SPAWN_CLASS)
    if spawn_cls is None:
        raise RuntimeError("class %s not found (is the game module built?)" % SPAWN_CLASS)
    sp = eas.spawn_actor_from_class(spawn_cls, SPAWN_POS)
    sp.set_actor_label("T006_FromTown")
    sp.set_editor_property("SpawnId", "from_town")
    sp.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0), False)
    out("from_town spawn at (5600, 0, 0), yaw 0 (+Y)")
except Exception as ex:
    fail("spawn", ex)

try:
    les.save_current_level()
    out("saved %s" % LEVEL)
except Exception as ex:
    fail("save", ex)

result = "RESULT: PASS (placements made; positions are PROPOSAL until seen in play)" if not FAILS \
    else "RESULT: FAIL (%d failures)" % len(FAILS)
out(result)
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")
