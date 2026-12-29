piece: fights

# Systems Analyst - why focus drops on the ore golem fight but once on the crawler, whether the aim or the frame cut is th

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

Systems Analyst - why focus drops on the ore golem fight but once on the crawler, whether the aim or the frame cut is the cause, and whether the 11/13 degree keep-limit needs the posed centre for big creatures.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-fight-view-4 ended at Dec 27, 9:51 AM.

## From the Producer

What matters to the player: while the focus is lost in a fight, the frame and the talking prompts go away. Please read the code and `Saved/Screenshots/T008/t008_fight_view4_results.txt`, and check these, briefly.
1. Does the posed middle move with the golem's swing, so that it leaves the 11 or 13 degrees at 110 cm? The hero stood by a script teleport, and the tilt sets the view only once, at the start.
2. Did some of those counts come after the creature had fallen, when no focus is right? The test counts after every swing, the last one included.
3. Does a lost focus stop the hero's blows from landing, or only hide the prompts?
If it is a real fault, give the smallest edit. One idea to judge, not an order: while a fight is on, the creature being fought stays the focus as long as it is alive, in reach and in view. It must not stop the player from looking at another creature or a door. No run is needed.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-fight-view-4.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fight-view-4__20261227T144428Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (fights)

- Dec 27, 4:26 AM, qa-run-a: stopped with no closing reply: the trade choice it would test is not in the talk box yet; it runs as qa-run-a2 after the talk box. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-run-a__20261227T092602Z.json
- Dec 27, 6:07 AM, sw-ambush: ended without a status word. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-ambush__20261227T103532Z.json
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
