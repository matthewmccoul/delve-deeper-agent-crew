# reader squad - Please check `work/T008/design/gods-act-rules.md` sections 2 to 4 against `Source/DelveDeeperTest/DDGodsA

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

reader squad - Please check `work/T008/design/gods-act-rules.md` sections 2 to 4 against `Source/DelveDeeperTest/DDGodsAct.cpp` and `JudgeOne` in `DDWatchers.cpp`, including the Day/4 check rotation in the spec against the Day/3 fallback in code. This matters because the drop and rotation rules are STATIC only, so a reader check is the cheapest way to catch a spec mismatch before QA.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-gods-act-2 ended at Dec 27, 4:23 AM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- text: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/design/gods-act-rules.md
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGodsAct.cpp
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDWatchers.cpp

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-gods-act-2.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-gods-act-2__20261227T082905Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (watchers)

- Dec 26, 9:06 PM, narr-gift: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-narr-gift__20261227T020431Z.json
- Dec 26, 10:05 PM, inquiry-systems-sw-night-2-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-night-2-1__20261227T030403Z.json
- Dec 27, 2:52 AM, des-gods: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-des-gods__20261227T074631Z.json
- Dec 27, 2:51 AM, des-errands: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-des-errands__20261227T074724Z.json
- Dec 27, 2:53 AM, sw-errands: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-errands__20261227T075139Z.json
- Dec 27, 3:09 AM, sw-gods-act: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-gods-act__20261227T075215Z.json
- Dec 27, 2:55 AM, inquiry-systems-sw-errands-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-errands-1__20261227T075332Z.json
- Dec 27, 3:32 AM, sw-errands-2: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-errands-2__20261227T075649Z.json
- Dec 27, 3:29 AM, sw-shop-key: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-shop-key__20261227T080906Z.json
- Dec 27, 4:23 AM, sw-gods-act-2: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-gods-act-2__20261227T082905Z.json
- Dec 27, 3:55 AM, sw-errands-3: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-errands-3__20261227T083213Z.json
- Dec 27, 3:56 AM, sw-errands-4: running since 3:56 AM. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-errands-4__20261227T085600Z.json
