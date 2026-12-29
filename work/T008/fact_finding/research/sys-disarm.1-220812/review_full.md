# research team - how do the reference games (Mordor: The Depths of Dejenol, Shining in the Darkness) and similar dungeon 

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

research team - how do the reference games (Mordor: The Depths of Dejenol, Shining in the Darkness) and similar dungeon crawlers handle a failed trap disarm (does it spring, can you retry) and how high are their thief disarm rates? The lead's ruling on Q1 to Q3 in work/T008/reviews/systems-designer-disarm.md should rest on documented comparisons, not only my proposal.

It was asked by the systems designer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sys-disarm ended at Dec 26, 10:08 PM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sys-disarm.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sys-disarm__20261227T030533Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (search-and-traps)

- Dec 25, 12:50 PM, sw-traps: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-traps__20261225T135017Z.json
- Dec 25, 12:30 PM, curator-traps: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-curator-traps__20261225T170252Z.json
- Dec 25, 6:58 PM, sw-trap-looks: stopped with no closing reply: the Producer: the week's tokens are at 98 percent; to be picked up on Wednesday, December 30, 6 PM Eastern. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-trap-looks__20261225T225058Z.json
- Dec 26, 8:22 AM, sw-trap-looks: stopped with no closing reply. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-trap-looks__20261226T131803Z.json
- Dec 26, 5:16 PM, sw-trap-looks: stopped with no closing reply. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-trap-looks__20261226T220428Z.json
- Dec 26, 7:17 PM, sw-trap-looks: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-trap-looks__20261227T000128Z.json
- Dec 26, 9:05 PM, sw-locks: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-locks__20261227T001716Z.json
- Dec 26, 7:39 PM, inquiry-systems-sw-trap-looks-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-trap-looks-1__20261227T001727Z.json
- Dec 26, 9:52 PM, sw-trap-thief: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-trap-thief__20261227T020550Z.json
- Dec 26, 10:04 PM, sw-locks-2: running since 10:04 PM. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-locks-2__20261227T030403Z.json
- Dec 26, 10:06 PM, inquiry-systems-sw-trap-thief-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-trap-thief-1__20261227T030403Z.json
- Dec 26, 10:08 PM, sys-disarm: rejected: the code springs a trap on every failed disarm with no resist roll, a rule no record approves that makes disarming a found trap riskier than walking onto it, and the pit chance (20-34%, no class term). Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sys-disarm__20261227T030533Z.json


Read every note in /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sys-disarm.1-220812/ (n1.md to n4.md), and name any that is missing. Open the source yourself where two notes disagree or where a finding decides the answer. Throw out what no source carries. Write the report, at most 700 words: the answer first, then the findings with their sources, where the notes disagreed, and what nobody could find. This replaces the 350-word limit in your own note.


Your team's notes, and no other team's:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sys-disarm.1-220812/n1.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sys-disarm.1-220812/n2.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sys-disarm.1-220812/n3.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sys-disarm.1-220812/n4.md
