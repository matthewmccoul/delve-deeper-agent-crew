piece: watchers

# Systems Analyst - Decide where slay/bring errand turn logic should live (in the core dd::quest state machine, or in a ga

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

Systems Analyst - Decide where slay/bring errand turn logic should live (in the core dd::quest state machine, or in a game-side layer above Offer/Observe/Report). The core currently hard-codes the one ore-lift errand (quest.cpp transition table ~487–500 and save validation ~755–762). The choice decides how much of the working ore-lift errand is touched. Team decision, to go in work/T008/design/decisions-errands.md.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-errands ended at Dec 27, 2:53 AM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-errands.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-errands__20261227T075139Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (watchers)

- Dec 25, 11:59 AM, sw-watchers: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-watchers__20261225T160401Z.json
- Dec 25, 6:10 PM, sw-night: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-night__20261225T205619Z.json
- Dec 25, 6:15 PM, inquiry-systems-sw-night-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-night-1__20261225T231024Z.json
- Dec 26, 9:04 PM, sw-god-gift: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-god-gift__20261227T001725Z.json
- Dec 26, 9:46 PM, sw-night-2: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-night-2__20261227T010350Z.json
- Dec 26, 9:06 PM, sys-gift: approved. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sys-gift__20261227T020431Z.json
- Dec 26, 9:06 PM, narr-gift: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-narr-gift__20261227T020431Z.json
- Dec 26, 10:05 PM, inquiry-systems-sw-night-2-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-night-2-1__20261227T030403Z.json
- Dec 27, 2:52 AM, des-gods: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-des-gods__20261227T074631Z.json
- Dec 27, 2:51 AM, des-errands: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-des-errands__20261227T074724Z.json
- Dec 27, 2:53 AM, sw-errands: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-errands__20261227T075139Z.json
- Dec 27, 2:52 AM, sw-gods-act: running since 2:52 AM. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-gods-act__20261227T075215Z.json
