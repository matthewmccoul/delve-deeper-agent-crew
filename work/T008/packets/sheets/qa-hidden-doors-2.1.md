# reader squad - Read the T006 scene-layout code and assets (DDSceneLayout and the "T006_DungeonLayout" actor's StaticMesh

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

reader squad - Read the T006 scene-layout code and assets (DDSceneLayout and the "T006_DungeonLayout" actor's StaticMeshComponent_2) and say what that mesh is and why it stands across the middle of the entry hall at y 1382. The hero has stopped there in four walks now, and nobody has named it, so it may cut off the main route from the mine mouth into the floor.

It was asked by the qa tester of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job qa-hidden-doors-2 ended at Dec 27, 10:10 PM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-qa-hidden-doors-2.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-hidden-doors-2__20261228T025638Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (hidden-door)

- Dec 27, 9:17 PM, sw-hidden-door-look: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hidden-door-look__20261228T020950Z.json
- Dec 27, 9:35 PM, sw-hidden-door-look-2: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hidden-door-look-2__20261228T021814Z.json
- Dec 27, 9:55 PM, qa-hidden-doors: rejected: find, open and save/load pass, but my test pinned the hero inside the wall's collision, so "stops the hero", "walk through" and the plain-wall pictures from 250 cm were never really tested. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-hidden-doors__20261228T023547Z.json
- Dec 27, 10:10 PM, qa-hidden-doors-2: approved. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-hidden-doors-2__20261228T025638Z.json
- Dec 27, 9:59 PM, inquiry-systems-hidden-doors: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-hidden-doors__20261228T025643Z.json

## The texts for the readers

- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDSceneLayout.cpp
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t006_dungeon_layout.py
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/dungeon_layout.json
- text: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/reviews/qa-hidden-doors.md
