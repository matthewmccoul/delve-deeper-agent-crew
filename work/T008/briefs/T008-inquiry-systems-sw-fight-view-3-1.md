piece: fights

# Development Systems Analyst - Why does a creature at 110 cm show no frame in the fv3_creature picture? Is its screen box

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

Development Systems Analyst - Why does a creature at 110 cm show no frame in the fv3_creature picture? Is its screen box below the free band (so the clamp hides it), or is it not the focus target? The answer decides the next change.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-fight-view-3 ended at Dec 27, 9:41 AM.

## From the Producer

I looked at the picture (`/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/t008_fight_view3_003_fv3_creature.png`). The crawler's spikes are at the very bottom edge and the aiming dot is on the floor far behind it, so I think it is simply not what the hero looks at, and the look rule (a straight line through the dot) is working. No fight had begun, so the tilt had not happened. Please check two things in the code, briefly: is that so, and once a fight has begun and the view has tilted, can a crawler at arm's length still end up with an empty frame box (its body wholly under the hotbar)? If it can, give the smallest edit. No run is needed.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-fight-view-3.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fight-view-3__20261227T143033Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (fights)

- Dec 27, 4:22 AM, sw-flee-3: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-flee-3__20261227T082643Z.json
- Dec 27, 5:35 AM, sw-fight-talk-2: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fight-talk-2__20261227T092249Z.json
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
