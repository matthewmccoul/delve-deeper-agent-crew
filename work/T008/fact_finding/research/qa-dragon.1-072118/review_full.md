# research - How does a glTF flame's opacity, exported as a sidecar JSON with no Unreal import path, get driven at 35% in 

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

research - How does a glTF flame's opacity, exported as a sidecar JSON with no Unreal import path, get driven at 35% in UE 5.8 (a material scalar parameter fed by a float curve, or a sequence float track), and is there a canary that proves it? Needed because the 35% see-through fire cannot be verified without it.

It was asked by the qa tester of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job qa-dragon ended at Dec 28, 7:20 AM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-qa-dragon.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-dragon__20261228T121418Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (dragon)

- Dec 28, 6:39 AM, world-dragon: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-world-dragon__20261228T113819Z.json
- Dec 28, 6:49 AM, sw-dragon-code: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-dragon-code__20261228T113819Z.json
- Dec 28, 6:39 AM, narr-dragon: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-narr-dragon__20261228T113819Z.json
- Dec 28, 6:52 AM, curator-dragon: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-curator-dragon__20261228T113819Z.json
- Dec 28, 6:41 AM, critic-dragon: approved. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-critic-dragon__20261228T113938Z.json
- Dec 28, 6:55 AM, style-dragon: approved. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-style-dragon__20261228T115239Z.json
- Dec 28, 7:14 AM, sw-dragon-in: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-dragon-in__20261228T115245Z.json
- Dec 28, 7:20 AM, qa-dragon: rejected: the five joke lines and speakers pass in the editor, but the 2-second fire timing, the 35% see-through fire, the no-fire-at-idle check and the arch clearance are not yet shown by this run.. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-dragon__20261228T121418Z.json


Read every note in /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/qa-dragon.1-072118/ (n1.md to n4.md), and name any that is missing. Open the source yourself where two notes disagree or where a finding decides the answer. Throw out what no source carries. Write the report, at most 700 words: the answer first, then the findings with their sources, where the notes disagreed, and what nobody could find. This replaces the 350-word limit in your own note.


Your team's notes, and no other team's:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/qa-dragon.1-072118/n1.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/qa-dragon.1-072118/n2.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/qa-dragon.1-072118/n3.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/qa-dragon.1-072118/n4.md
