piece: target-outline

# Development Systems Analyst - The HUD outline draws only when all eight bounds corners project to the screen, and on the

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

Development Systems Analyst - The HUD outline draws only when all eight bounds corners project to the screen, and on the T008 test the chest and the Hobb talker show no line while a door marker shows one edge only. The cause is not yet measured (bounds size, a far or hidden component, or a corner near the camera). We need a second opinion on how to measure bounds and projection for these actors before a diagnostic run is approved, and on whether the focus rule (in-cone first, then nearest) is the right one for the test placements.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-outline-2 ended at Dec 25, 1:56 PM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-outline-2.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-outline-2__20261225T175723Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (target-outline)

- Dec 25, 12:55 PM, sw-outline: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-outline__20261225T175044Z.json
- Dec 25, 1:56 PM, sw-outline-2: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-outline-2__20261225T175723Z.json
