piece: seer

# Development Systems Analyst - review D1 (the walk origin: `town_entrance` is a graph node with no layout object, so I us

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

Development Systems Analyst - review D1 (the walk origin: `town_entrance` is a graph node with no layout object, so I used layout `from_town` at the mine mouth; every distance word depends on it) and W1 (monsters dominate the seer's pool; standing and body rarely come up; is a per-kind weight or cap needed?). Why it matters: both change what the player hears from the seer, and neither is a rule I should decide alone.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-seer-more ended at Dec 25, 5:36 PM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-seer-more.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-seer-more__20261225T175003Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (seer)

- Dec 25, 8:29 AM, sw-seer-join: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-seer-join__20261225T115201Z.json
- Dec 25, 11:03 AM, sw-seer-play: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-seer-play__20261225T135017Z.json
- Dec 25, 11:09 AM, sys-seer-look: approved: The seer reads, charges gold, and her hints point at real things on the floor (STATIC) and match the GDD's approximate, non-AI form; the gaps (standing, monsters, body lines, untested fail path) are r. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sys-seer-look__20261225T160403Z.json
- Dec 25, 11:59 AM, narr-seer-hints: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-narr-seer-hints__20261225T165841Z.json
- Dec 25, 5:36 PM, sw-seer-more: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-seer-more__20261225T175003Z.json
