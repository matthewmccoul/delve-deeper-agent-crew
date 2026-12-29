piece: minimap

# systems analyst - Is the known chest chest_01 (X 5300, Y 635) hidden under the hero arrow on the big map? `map_big.png` 

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

systems analyst - Is the known chest chest_01 (X 5300, Y 635) hidden under the hero arrow on the big map? `map_big.png` says "Chests known: 1" but has no gold pixel. Should the arrow shrink (`ArrowRadiusCells` 0.7) or should the chest draw over the arrow? The brief needs beside-chest pictures before any arrow change.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-map-marks-2 ended at Dec 26, 8:41 PM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-map-marks-2.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-map-marks-2__20261227T010350Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (minimap)

- Dec 25, 6:52 AM, sw-minimap: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-minimap__20261225T115051Z.json
- Dec 25, 8:33 AM, sw-map-join: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-map-join__20261225T115234Z.json
- Dec 25, 3:50 PM, sw-map-play: stopped with no closing reply. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-map-play__20261225T135017Z.json
- Dec 25, 3:58 PM, ux-map-look: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-ux-map-look__20261225T205729Z.json
- Dec 25, 4:00 PM, inquiry-systems-sendback-7: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sendback-7__20261225T205917Z.json
- Dec 25, 5:28 PM, sw-map-marks: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-map-marks__20261225T210122Z.json
- Dec 25, 5:51 PM, ux-map-look-2: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-ux-map-look-2__20261225T225019Z.json
- Dec 25, 5:55 PM, inquiry-systems-sendback-9: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sendback-9__20261225T225303Z.json
- Dec 26, 8:41 PM, sw-map-marks-2: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-map-marks-2__20261227T010350Z.json
