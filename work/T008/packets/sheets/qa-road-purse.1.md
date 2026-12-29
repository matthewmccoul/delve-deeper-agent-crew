# Critical Thinking Pipeline, then the Systems Analyst - Is it intended that a new warrior can't beat the ore-lift wraiths

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

Critical Thinking Pipeline, then the Systems Analyst - Is it intended that a new warrior can't beat the ore-lift wraiths, with the long detour as the only way to the barracks purse? And is a 6% search chance meant to keep the secret route (e09) nearly closed? Both decide what the Systems Designer should change. The lead wants a working full demo, and right now the direct road and the secret route are both closed to a new warrior. Evidence: work/T008/qa_report_qa-road-purse.md.

It was asked by the qa tester of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job qa-road-purse ended at Dec 26, 11:18 PM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-qa-road-purse.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-road-purse__20261227T021109Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (whole-game)

- Dec 25, 5:11 PM, inquiry-systems-after-death: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-after-death__20261225T220959Z.json
- Dec 26, 7:12 AM, sw-after-death: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-after-death__20261226T115308Z.json
- Dec 26, 7:17 AM, qa-wholegame-3: stopped with no closing reply. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-wholegame-3__20261226T121224Z.json
- Dec 26, 5:16 PM, qa-wholegame-3: stopped with no closing reply. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-wholegame-3__20261226T220427Z.json
- Dec 26, 8:48 PM, qa-wholegame-3: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-wholegame-3__20261227T000127Z.json
- Dec 26, 7:14 PM, inquiry-systems-ctp-after-death: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-ctp-after-death__20261227T001310Z.json
- Dec 26, 8:27 PM, sw-back-after-death: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-back-after-death__20261227T001445Z.json
- Dec 26, 8:30 PM, inquiry-systems-sw-back-after-death-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-back-after-death-1__20261227T012726Z.json
- Dec 26, 9:11 PM, sw-walk-faults: ended without a status word. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-walk-faults__20261227T020352Z.json
- Dec 26, 11:18 PM, qa-road-purse: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-road-purse__20261227T021109Z.json
- Dec 26, 10:04 PM, sw-back-after-death-2: running since 10:04 PM. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-back-after-death-2__20261227T030403Z.json
- Dec 26, 11:18 PM, sw-walk-faults-2: running since 11:18 PM. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-walk-faults-2__20261227T041829Z.json
