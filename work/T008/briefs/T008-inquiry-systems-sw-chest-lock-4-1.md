piece: sw-chest-lock

# Development Systems Analyst - the chest focus and e13 break failures were caused by the test placing the hero at the che

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

Development Systems Analyst - the chest focus and e13 break failures were caused by the test placing the hero at the chest's height (Z 0), which dropped him into the room slab; the game's focus height check (DDDemoCharacter.cpp:642, |dZ| >= 250) is correct and unchanged. Need: a review that the test-side fix is the right place (not the floor), and whether `Floors` never being filled (DDFloorMapActor.cpp:673, zero floor shells) should go to the World Designer.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-chest-lock-4 ended at Dec 27, 1:12 AM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-chest-lock-4.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-chest-lock-4__20261227T055543Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (sw-chest-lock)

- Dec 27, 12:25 AM, sw-chest-lock: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-chest-lock__20261227T050205Z.json
- Dec 27, 12:29 AM, inquiry-systems-sw-chest-lock-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-chest-lock-1__20261227T052552Z.json
- Dec 27, 12:35 AM, sw-chest-lock-2: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-chest-lock-2__20261227T052912Z.json
- Dec 27, 12:41 AM, inquiry-systems-sw-chest-lock-2-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-chest-lock-2-1__20261227T053622Z.json
- Dec 27, 12:55 AM, sw-chest-lock-3: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-chest-lock-3__20261227T054125Z.json
- Dec 27, 1:01 AM, inquiry-systems-sw-chest-lock-3-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-chest-lock-3-1__20261227T055543Z.json
- Dec 27, 1:12 AM, sw-chest-lock-4: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-chest-lock-4__20261227T055543Z.json
