# research - check in our own files (the ore_shed mesh asset and its collision settings, and the town building generator i

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

research - check in our own files (the ore_shed mesh asset and its collision settings, and the town building generator in DelveDeeperTest's Source and Content) whether town building meshes have simple collision for visibility traces, and what the ore_shed's pivot is. This decides the shade question.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-hand-7 ended at Dec 26, 10:49 PM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-hand-7.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hand-7__20261227T030738Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (hands)

- Dec 25, 3:56 PM, inquiry-systems-sw-hand-cold-3-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-hand-cold-3-1__20261225T205422Z.json
- Dec 25, 5:02 PM, sw-hand-cold-4: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hand-cold-4__20261225T205647Z.json
- Dec 25, 5:50 PM, style-hands-2: rejected: Ada's hands are still a cold near-white glove (P5, M5), the blade has a bright polished edge (M3), the hands are unweathered (M4), and the mine light cannot yet be judged (M2); score 71.9, revise.. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-style-hands-2__20261225T220959Z.json
- Dec 25, 5:51 PM, inquiry-systems-sendback-8: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sendback-8__20261225T225003Z.json
- Dec 25, 6:58 PM, sw-hand-5: stopped with no closing reply: the Producer: the week's tokens are at 98 percent; to be picked up on Wednesday, December 30, 6 PM Eastern. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hand-5__20261225T225304Z.json
- Dec 26, 8:22 AM, sw-hand-5: stopped with no closing reply. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hand-5__20261226T131803Z.json
- Dec 26, 5:16 PM, sw-hand-5: stopped with no closing reply. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hand-5__20261226T220427Z.json
- Dec 26, 9:05 PM, sw-hand-5: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hand-5__20261227T000127Z.json
- Dec 26, 9:08 PM, inquiry-systems-sw-hand-5-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-hand-5-1__20261227T020559Z.json
- Dec 26, 9:52 PM, sw-hand-6: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hand-6__20261227T020824Z.json
- Dec 26, 10:07 PM, inquiry-systems-sw-hand-6-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-hand-6-1__20261227T030403Z.json
- Dec 26, 10:49 PM, sw-hand-7: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hand-7__20261227T030738Z.json


Read every note in /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-hand-7.2-225009/ (n1.md to n4.md), and name any that is missing. Open the source yourself where two notes disagree or where a finding decides the answer. Throw out what no source carries. Write the report, at most 700 words: the answer first, then the findings with their sources, where the notes disagreed, and what nobody could find. This replaces the 350-word limit in your own note.


Your team's notes, and no other team's:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-hand-7.2-225009/n1.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-hand-7.2-225009/n2.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-hand-7.2-225009/n3.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-hand-7.2-225009/n4.md
