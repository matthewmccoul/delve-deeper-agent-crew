piece: sw-chest-lock

# Development Systems Analyst - Please confirm where `ddsq::RoomRect` is defined and how the Floor origin maps floor cells

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

Development Systems Analyst - Please confirm where `ddsq::RoomRect` is defined and how the Floor origin maps floor cells (pitch 800) to world cm for room_1_7 and c_1_6. Chest_03 at (950,5165) is 50 cm past the passage's east edge in the test comment, and its data back wall (y 5200) disagrees with the test's south wall (y 5250). Without this we cannot say whether the chest is in rock; this decides the move.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-chest-lock-2 ended at Dec 27, 12:35 AM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-chest-lock-2.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-chest-lock-2__20261227T052912Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (sw-chest-lock)

- Dec 27, 12:25 AM, sw-chest-lock: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-chest-lock__20261227T050205Z.json
- Dec 27, 12:29 AM, inquiry-systems-sw-chest-lock-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-chest-lock-1__20261227T052552Z.json
- Dec 27, 12:35 AM, sw-chest-lock-2: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-chest-lock-2__20261227T052912Z.json
