"""T006 creatures fix: adds the dungeon scene actor to /Game/Maps/DemoLevel.

Run INSIDE the Unreal Editor through orchestration/unreal_test.sh t006_dungeon_layout.py (visible window).
Writes t006_dungeon_layout_result.txt next to itself and prints one [T006DNG] line per step.

Why: the creature shots found no dungeon layout in DemoLevel. The log had no ADDSceneLayout line for
the dungeon, and DemoLevel.umap holds no layout actor (TownLevel does, placed by t006_town_level.py).
So the dungeon's figures, props and layout doors were never placed.

What it does (nothing else):
  - Loads DemoLevel.
  - Removes any earlier actor labelled T006_DungeonLayout (re-runs stay clean).
  - Places one ADDSceneLayout actor, labelled T006_DungeonLayout, with LayoutFile = dungeon_layout.json.
  - Saves DemoLevel.
Nothing else in the level is changed. The Director, walls and torches are not touched.

Status: written in T006; nothing is claimed until the run log shows it.
"""
import os
import unreal

LEVEL = "/Game/Maps/DemoLevel"
LAYOUT_CLASS = "/Script/DelveDeeperTest.DDSceneLayout"
LAYOUT_FILE = "dungeon_layout.json"
LABEL = "T006_DungeonLayout"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_dungeon_layout_result.txt")
TAG = "[T006DNG]"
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

# 1. Load DemoLevel.
try:
    les.load_level(LEVEL)
    out("loaded %s" % LEVEL)
except Exception as ex:
    fail("load level", ex)

# 2. Remove an earlier dungeon layout actor from a previous run.
try:
    removed = []
    for a in list(eas.get_all_level_actors()):
        if a.get_actor_label() == LABEL:
            removed.append(a.get_actor_label())
            eas.destroy_actor(a)
    out("removed earlier %s: %d" % (LABEL, len(removed)))
except Exception as ex:
    fail("remove earlier", ex)

# 3. Place the dungeon scene actor.
try:
    layout_cls = unreal.load_class(None, LAYOUT_CLASS)
    if layout_cls is None:
        raise RuntimeError("class %s not found (is the game module built?)" % LAYOUT_CLASS)
    layout = eas.spawn_actor_from_class(layout_cls, unreal.Vector(0, 0, 0))
    layout.set_actor_label(LABEL)
    layout.set_editor_property("LayoutFile", LAYOUT_FILE)
    out("ADDSceneLayout placed, LayoutFile=%s" % LAYOUT_FILE)
except Exception as ex:
    fail("layout actor", ex)

# 4. Save DemoLevel and list the layout actors it holds.
try:
    les.save_current_level()
    names = sorted(a.get_actor_label() for a in eas.get_all_level_actors()
                   if a.get_actor_label().startswith("T006_"))
    out("saved %s; T006 actors: %s" % (LEVEL, names))
except Exception as ex:
    fail("save", ex)

result = "RESULT: PASS (no failures in the steps above; look at the editor log for the ADDSceneLayout line)" \
    if not FAILS else "RESULT: FAIL (%d failures)" % len(FAILS)
out(result)
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")
