piece: hidden

# Development Systems Analyst - 122 F presses found nothing for hid_01 at a 5-6% chance, though the hidden list loads, the

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

Development Systems Analyst - 122 F presses found nothing for hid_01 at a 5-6% chance, though the hidden list loads, the reach check passes and each press runs the search. Is Hidden() populated at runtime, and should each miss be logged per spot for testing (diagnostic only, no balance change)?

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-hid-lines ended at Dec 27, 6:03 AM.

## From the Producer

I read the code and the logs. A search takes 3 seconds and a press during it does nothing (`DDSearch.cpp` BeginSearch), so the presses came to 55 real searches in the two logs I have (15 and 40), about 61 with the first run. The hero had WIS 9 and INT 9 as a warrior: 20 - 5 - 4 - 5 = 6% each. No find in 61 such searches happens about 2 times in 100: unlucky, and not proof of a fault. I am having QA search once with a thief of high WIS and INT, about 40% each. Is there a fault in the search code that I missed? And is 6% for an ordinary warrior, at 3 seconds a search, a good rule for the player? The second is for the Systems Designer to decide; give your view. Six sentences are enough.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-hid-lines.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hid-lines__20261227T101419Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (hidden)

- Dec 27, 2:44 AM, nar-hid-lines: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-nar-hid-lines__20261227T074353Z.json
- Dec 27, 6:03 AM, sw-hid-lines: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hid-lines__20261227T101419Z.json
