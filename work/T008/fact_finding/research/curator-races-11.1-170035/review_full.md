# research team - Need to know where the Elf's flaps and hand hole come from in the shared body steps. Matters because the

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

research team - Need to know where the Elf's flaps and hand hole come from in the shared body steps. Matters because the Human path and the Elf path are now identical, so the cause must be in code both use. Start from `work/T008/assets/races/probe_elf_9e.py` (probe 9e).

It was asked by the asset curator of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job curator-races-11 ended at Dec 25, 4:59 PM.

## What the Producer saw, and a guess to test

This part is the Producer's. In the newest picture (`work/T008/assets/races/elf_11.png`) no skin shows through the trousers at the hip that can be seen. The curator says that flaps remain; say which is right. The hole in the back of the hand is plain to see.

A guess about the hole, from reading `work/T008/assets/races/build_races.py`, lines 868 to 900. It has not been tested. `remove_covered_body` keeps a point of skin only when the joint that moves it most is in `HIDDEN_KEEP_JOINTS`. Every other point lower than the top of the trousers plus 8 cm is deleted with no distance test (lines 893 to 897), and the hands hang lower than that line. So any hand point that is tied most strongly to a thigh joint would be deleted along with the thigh. An earlier probe (9e) found open edges at the wrist that were all on thigh joints 15 and 18.

What would settle it:
1. In the source body, are there points on the hands whose strongest joint is a thigh joint, or any joint that is not in `HIDDEN_KEEP_JOINTS`? How many, on which hand, and on which joints?
2. Do the Human and the Dwarf have the same hole? They go through the same step.
3. If hand points are tied to the thigh, will that skin also stay behind with the leg when the arm moves in the game? What is the usual, simple way to mend such ties?

You may read the model files with a small script of your own. Change nothing in the crew's folder.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-curator-races-11.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-curator-races-11__20261225T215439Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (races)

- Dec 25, 8:58 AM, inquiry-systems-sendback-2: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sendback-2__20261225T135749Z.json
- Dec 25, 11:01 AM, curator-races-4: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-curator-races-4__20261225T145429Z.json
- Dec 25, 11:30 AM, curator-races-5: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-curator-races-5__20261225T160140Z.json
- Dec 25, 12:02 PM, curator-races-6: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-curator-races-6__20261225T165001Z.json
- Dec 25, 1:00 PM, curator-races-7: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-curator-races-7__20261225T175003Z.json
- Dec 25, 2:01 PM, curator-races-8: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-curator-races-8__20261225T180127Z.json
- Dec 25, 3:54 PM, sw-races: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-races__20261225T190948Z.json
- Dec 25, 4:01 PM, curator-races-9: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-curator-races-9__20261225T205025Z.json
- Dec 25, 3:55 PM, sw-races-2: running since 3:55 PM. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-races-2__20261225T205530Z.json
- Dec 25, 4:03 PM, inquiry-systems-curator-races-9-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-curator-races-9-1__20261225T210223Z.json
- Dec 25, 4:54 PM, curator-races-10: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-curator-races-10__20261225T210409Z.json
- Dec 25, 4:59 PM, curator-races-11: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-curator-races-11__20261225T215439Z.json


Read every note in /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/curator-races-11.1-170035/ (n1.md to n4.md), and name any that is missing. Open the source yourself where two notes disagree or where a finding decides the answer. Throw out what no source carries. Write the report, at most 700 words: the answer first, then the findings with their sources, where the notes disagreed, and what nobody could find. This replaces the 350-word limit in your own note.


Your team's notes, and no other team's:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/curator-races-11.1-170035/n1.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/curator-races-11.1-170035/n2.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/curator-races-11.1-170035/n3.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/curator-races-11.1-170035/n4.md
