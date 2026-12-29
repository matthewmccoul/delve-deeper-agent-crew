# reader squad - read `DDLoot.cpp` (the code that builds the "this place" set), `DDMenuPack.cpp` around line 554, and `DDS

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

reader squad - read `DDLoot.cpp` (the code that builds the "this place" set), `DDMenuPack.cpp` around line 554, and `DDServiceTown.cpp` HealBodies, and report every place a stored hero Position or SpotId is trusted as "where the hero is now", because the stale-saved-state family keeps producing faults (purse, pawn, spot, and now the body position) and one map of it would let a single fix cover them.

It was asked by the development systems analyst of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job inquiry-systems-analyst-failure-05-1 ended at Dec 27, 12:44 AM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-inquiry-systems-analyst-failure-05-1.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-analyst-failure-05-1__20261227T054156Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDLoot.cpp
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDMenuPack.cpp
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDServiceTown.cpp
