piece: fights

# analyst - The fight-keep run had a dead hero for all 60 swings. The HeroDown gate in UpdateFocusLook skips the candidate

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

analyst - The fight-keep run had a dead hero for all 60 swings. The HeroDown gate in UpdateFocusLook skips the candidate loop, so there was no focus and no angle log. The test cannot judge the 35-degree keep until the hero is alive. Does a second run need approval, and does the golem attack a dead hero?

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-fight-view-5 ended at Dec 27, 10:14 AM.

## From the Producer

The second run is approved and starting (`work/T008/briefs/T008-sw-fight-view-6.md`), so that part is answered. The HP of 13 of 13 on a dead hero came from the test's own healing call, I think. Please read the code for what is left, briefly:
1. Do creatures leave a dead hero alone, and does the fight end cleanly?
2. Can a player do in the real game what the test did, that is, be healed while down: by a potion, a spell, the healer or a rest? A hero with full HP who is still down would be stuck. If it can happen, give the smallest edit.
No run is needed.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-fight-view-5.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fight-view-5__20261227T145611Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (fights)

- Dec 27, 6:28 AM, qa-run-a2: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-run-a2__20261227T105332Z.json
- Dec 27, 6:32 AM, qa-ambush-1: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-ambush-1__20261227T112216Z.json
- Dec 27, 7:20 AM, sw-float-1: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-float-1__20261227T115603Z.json
- Dec 27, 7:40 AM, sw-fight-view-1: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fight-view-1__20261227T122123Z.json
- Dec 27, 7:43 AM, inquiry-systems-sw-fight-view-1-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-fight-view-1-1__20261227T124038Z.json
- Dec 27, 9:26 AM, sw-fight-view-2: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fight-view-2__20261227T140202Z.json
- Dec 27, 9:30 AM, inquiry-systems-sw-fight-view-2-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-fight-view-2-1__20261227T142718Z.json
- Dec 27, 9:41 AM, sw-fight-view-3: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fight-view-3__20261227T143033Z.json
- Dec 27, 9:44 AM, inquiry-systems-sw-fight-view-3-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-fight-view-3-1__20261227T144155Z.json
- Dec 27, 9:51 AM, sw-fight-view-4: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fight-view-4__20261227T144428Z.json
- Dec 27, 9:55 AM, inquiry-systems-sw-fight-view-4-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-fight-view-4-1__20261227T145214Z.json
- Dec 27, 10:14 AM, sw-fight-view-5: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fight-view-5__20261227T145611Z.json
