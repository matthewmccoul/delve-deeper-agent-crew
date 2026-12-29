piece: sw-chest-lock

# Development Systems Analyst - In the T008 locks run (row 1, `row1_chest_warrior.png`), the hero stands in passage 1,6 ab

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

Development Systems Analyst - In the T008 locks run (row 1, `row1_chest_warrior.png`), the hero stands in passage 1,6 about 150 cm from the locked chest at (950,5165), facing it, and the prompt is "E Open door", not the chest. Is the chest out of sight (its niche or the passage's east wall blocks `DDTargetInSight`), or is a door in the 35° view cone outranking it in the focus loop (`DDDemoCharacter.cpp` 624–690)? And does the stuck door e13, with focus none on every press, have the same cause? Needed before the next locks run.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-chest-lock ended at Dec 27, 12:25 AM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-chest-lock.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-chest-lock__20261227T050205Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (sw-chest-lock)

- Dec 27, 12:25 AM, sw-chest-lock: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-chest-lock__20261227T050205Z.json
