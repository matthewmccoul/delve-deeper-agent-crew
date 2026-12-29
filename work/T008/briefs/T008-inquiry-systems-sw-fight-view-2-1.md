piece: fights

# Development Systems Analyst - please check the posed-bone frame and the tilt-to-body-centre (is the 80% hide rule right,

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

Development Systems Analyst - please check the posed-bone frame and the tilt-to-body-centre (is the 80% hide rule right, and should the frame cut apply to doors and plates?), and the missing crawler word picture, because the helper's float labels make the run hard to read.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-fight-view-2 ended at Dec 27, 9:26 AM.

## From the Producer

I have looked at the golem pictures (`/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/t008_fight_view2_002_sw_fv2_golem_word.png` and `..._003_sw_float_hit.png`): both words are easy to read, the frame is far smaller than it was, and it covers only the middle of the golem, because it is cut to the part of the screen the HUD leaves free. That is good enough for the demo, and the crawler's words were seen in sw-float-1, so no run is planned for the missing picture. Two things are worth an answer, briefly and from the code: does cutting the frame for doors and plates hide or shrink a frame that was right before, and can the 80% rule leave a creature at arm's length with no frame at all while it is the target?

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-fight-view-2.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fight-view-2__20261227T140202Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (fights)

- Dec 27, 3:53 AM, sw-fight-talk: stopped with no closing reply. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fight-talk__20261227T075342Z.json
- Dec 27, 3:25 AM, sw-flee-2: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-flee-2__20261227T080938Z.json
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
