# research team - In UE 5.8 packaged builds, is `/Engine/BasicShapes` (Cube, BasicShapeMaterial) cooked without being list

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

research team - In UE 5.8 packaged builds, is `/Engine/BasicShapes` (Cube, BasicShapeMaterial) cooked without being listed, and does the `DelveDeeperContent.Build.cs` RuntimeDependencies wildcard stage `Content/Data` in a package? Both decide whether a packaged dungeon loads.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-dungeon-in-package ended at Dec 27, 1:33 PM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-dungeon-in-package.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-dungeon-in-package__20261227T182718Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (saving)

- Dec 27, 1:05 PM, sw-load-place: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-load-place__20261227T173258Z.json
- Dec 27, 1:33 PM, sw-dungeon-in-package: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-dungeon-in-package__20261227T182718Z.json
