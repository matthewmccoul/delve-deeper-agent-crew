# reader squad - Do any other classes built on ADDDemoInteractable replace its root part the way ADDSearchStone does? If s

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

reader squad - Do any other classes built on ADDDemoInteractable replace its root part the way ADDSearchStone does? If so, they may be just as impossible to focus and use, and the Software Engineer should fix them all at once.

It was asked by the qa tester of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job qa-hid-1 ended at Dec 27, 6:22 AM.

## From the Producer

A search for `SetRootComponent` in the code finds two: `ADDSearchStone` (DDSearch.cpp 141) and `ADDLootPile` (DDLoot.cpp 82). Check that, and look for what a search for that word would miss: a class whose mesh, label or old root part is left at the world origin in some other way, or whose aim point (GetLookAimPoint) or bounds would then be wrong. For each of the nine classes say: can the hero aim at it and use it, yes, no, or not sure, and the lines that show it.

- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDDemoInteractable.h
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDDemoInteractable.cpp
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDSearch.h
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDSearch.cpp
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDLoot.h
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDLoot.cpp
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDChest.h
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDChest.cpp
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDBodies.h
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDBodies.cpp
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDSceneDoor.h
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDSceneDoor.cpp
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTalker.h
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTalker.cpp
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTorchBarrel.h
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTorchBarrel.cpp
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTorchHolder.h
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTorchHolder.cpp
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTownFigure.h
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTownFigure.cpp

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-qa-hid-1.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-hid-1__20261227T110436Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (hidden)

- Dec 27, 2:44 AM, nar-hid-lines: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-nar-hid-lines__20261227T074353Z.json
- Dec 27, 6:03 AM, sw-hid-lines: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hid-lines__20261227T101419Z.json
- Dec 27, 6:06 AM, inquiry-systems-sw-hid-lines-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-hid-lines-1__20261227T110436Z.json
- Dec 27, 6:22 AM, qa-hid-1: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-hid-1__20261227T110436Z.json
- Dec 27, 6:08 AM, inquiry-search-rate: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-search-rate__20261227T110645Z.json
