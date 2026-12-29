# reader squad - read the plugin's DDFloorDoor source and floor1_map_squares.json and report how thick the hidden doors' p

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

reader squad - read the plugin's DDFloorDoor source and floor1_map_squares.json and report how thick the hidden doors' plug and wall are and where the door actor's origin sits compared with the wall face, because that decides whether "120 cm out from the door" lands inside collision, and it should set the minimum safe distance for any shared placement helper.

It was asked by the development systems analyst of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job inquiry-systems-hidden-doors ended at Dec 27, 9:59 PM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-inquiry-systems-hidden-doors.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-hidden-doors__20261228T025643Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (hidden-door)

- Dec 27, 9:17 PM, sw-hidden-door-look: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hidden-door-look__20261228T020950Z.json
- Dec 27, 9:35 PM, sw-hidden-door-look-2: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hidden-door-look-2__20261228T021814Z.json
- Dec 27, 9:55 PM, qa-hidden-doors: rejected: find, open and save/load pass, but my test pinned the hero inside the wall's collision, so "stops the hero", "walk through" and the plain-wall pictures from 250 cm were never really tested. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-hidden-doors__20261228T023547Z.json
- Dec 27, 9:56 PM, qa-hidden-doors-2: running since 9:56 PM. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-hidden-doors-2__20261228T025638Z.json
- Dec 27, 9:59 PM, inquiry-systems-hidden-doors: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-hidden-doors__20261228T025643Z.json

## The texts for the readers

- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Source/DelveDeeperContent/Private/Core/ddfloor_doors.cpp
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Source/DelveDeeperContent/Private/Core/ddfloor_walls.cpp
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Source/DelveDeeperContent/Public/Core/dd/ddfloor_geom.h
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Source/DelveDeeperContent/Public/DDFloorDoor.h
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/floor1_map_squares.json
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_qa_hidden_doors_test.py
