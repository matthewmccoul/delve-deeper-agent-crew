# research - Confirm how the HUD's `DrawRect` and `DrawText` handle linear versus sRGB colour in Unreal 5 (the engine vers

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

research - Confirm how the HUD's `DrawRect` and `DrawText` handle linear versus sRGB colour in Unreal 5 (the engine version in use), so the colour conclusion here can be raised from SIMULATED to EXECUTED. Why it matters: every minimap colour depends on it.

It was asked by the development systems analyst of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job inquiry-systems-sendback-9 ended at Dec 25, 5:55 PM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-inquiry-systems-sendback-9.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sendback-9__20261225T225303Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (minimap)

- Dec 25, 6:52 AM, sw-minimap: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-minimap__20261225T115051Z.json
- Dec 25, 8:33 AM, sw-map-join: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-map-join__20261225T115234Z.json
- Dec 25, 3:50 PM, sw-map-play: stopped with no closing reply. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-map-play__20261225T135017Z.json
- Dec 25, 3:58 PM, ux-map-look: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-ux-map-look__20261225T205729Z.json
- Dec 25, 4:00 PM, inquiry-systems-sendback-7: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sendback-7__20261225T205917Z.json
- Dec 25, 5:28 PM, sw-map-marks: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-map-marks__20261225T210122Z.json
- Dec 25, 5:51 PM, ux-map-look-2: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-ux-map-look-2__20261225T225019Z.json
- Dec 25, 5:55 PM, inquiry-systems-sendback-9: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sendback-9__20261225T225303Z.json


Read every note in /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/inquiry-systems-sendback-9.1-175603/ (n1.md to n4.md), and name any that is missing. Open the source yourself where two notes disagree or where a finding decides the answer. Throw out what no source carries. Write the report, at most 700 words: the answer first, then the findings with their sources, where the notes disagreed, and what nobody could find. This replaces the 350-word limit in your own note.


Your team's notes, and no other team's:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/inquiry-systems-sendback-9.1-175603/n1.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/inquiry-systems-sendback-9.1-175603/n2.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/inquiry-systems-sendback-9.1-175603/n3.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/inquiry-systems-sendback-9.1-175603/n4.md
