piece: seer

# Systems Analyst - decide how the seer's readings should vary with the test seed. The seer ignores the store's seed, so t

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

Systems Analyst - decide how the seer's readings should vary with the test seed. The seer ignores the store's seed, so the test's 1000-apart seeds do not change its readings; the fix means a new accessor on the shared `DDGameStore`, which is shared, so it is not done yet. Needed before the seer test can be trusted to cover different readings.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-seer-north ended at Dec 26, 7:35 PM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-seer-north.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-seer-north__20261227T000127Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (seer)

- Dec 25, 8:29 AM, sw-seer-join: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-seer-join__20261225T115201Z.json
- Dec 25, 11:03 AM, sw-seer-play: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-seer-play__20261225T135017Z.json
- Dec 25, 11:09 AM, sys-seer-look: approved: The seer reads, charges gold, and her hints point at real things on the floor (STATIC) and match the GDD's approximate, non-AI form; the gaps (standing, monsters, body lines, untested fail path) are r. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sys-seer-look__20261225T160403Z.json
- Dec 25, 11:59 AM, narr-seer-hints: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-narr-seer-hints__20261225T165841Z.json
- Dec 25, 5:36 PM, sw-seer-more: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-seer-more__20261225T175003Z.json
- Dec 25, 5:51 PM, inquiry-systems-sw-seer-more-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-seer-more-1__20261225T225017Z.json
- Dec 25, 6:58 PM, sw-seer-north: stopped with no closing reply: the Producer: the week's tokens are at 98 percent; to be picked up on Wednesday, December 30, 6 PM Eastern. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-seer-north__20261225T225306Z.json
- Dec 26, 8:22 AM, sw-seer-north: stopped with no closing reply. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-seer-north__20261226T131802Z.json
- Dec 26, 5:16 PM, sw-seer-north: stopped with no closing reply. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-seer-north__20261226T220426Z.json
- Dec 26, 7:35 PM, sw-seer-north: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-seer-north__20261227T000127Z.json
