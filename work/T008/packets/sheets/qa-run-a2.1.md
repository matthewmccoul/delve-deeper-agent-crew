# reader squad - find where a monster's talk name turns into the code "mon_1" even though DDSceneLayout.cpp:426 passes the

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

reader squad - find where a monster's talk name turns into the code "mon_1" even though DDSceneLayout.cpp:426 passes the proper name, so the Software Engineer's fix for D-A2-1 hits the real cause the first time.

It was asked by the qa tester of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job qa-run-a2 ended at Dec 27, 6:28 AM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-qa-run-a2.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-run-a2__20261227T105332Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (fights)

- Dec 27, 2:46 AM, sw-hold: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hold__20261227T073844Z.json
- Dec 27, 3:08 AM, sw-flee: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-flee__20261227T074638Z.json
- Dec 27, 2:49 AM, inquiry-systems-sw-hold-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-hold-1__20261227T074701Z.json
- Dec 27, 2:49 AM, inquiry-systems-sw-hold-2: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-hold-2__20261227T074702Z.json
- Dec 27, 3:53 AM, sw-fight-talk: stopped with no closing reply. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fight-talk__20261227T075342Z.json
- Dec 27, 3:25 AM, sw-flee-2: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-flee-2__20261227T080938Z.json
- Dec 27, 4:22 AM, sw-flee-3: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-flee-3__20261227T082643Z.json
- Dec 27, 5:35 AM, sw-fight-talk-2: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fight-talk-2__20261227T092249Z.json
- Dec 27, 4:26 AM, qa-run-a: stopped with no closing reply: the trade choice it would test is not in the talk box yet; it runs as qa-run-a2 after the talk box. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-run-a__20261227T092602Z.json
- Dec 27, 6:07 AM, sw-ambush: ended without a status word. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-ambush__20261227T103532Z.json
- Dec 27, 6:28 AM, qa-run-a2: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-run-a2__20261227T105332Z.json
- Dec 27, 6:22 AM, qa-ambush-1: running since 6:22 AM. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-ambush-1__20261227T112216Z.json
