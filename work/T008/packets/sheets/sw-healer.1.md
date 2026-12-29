# CTP - Should the healer restore mana, and which afflictions are built for it to clear? The team has not ruled on mana re

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

CTP - Should the healer restore mana, and which afflictions are built for it to clear? The team has not ruled on mana restore (healer-rules.md section 7), and the code has no affliction states, so the "heal all afflictions" rule has nothing to clear yet. The answer decides whether the next pass adds mana restore or a status-effect field.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-healer ended at Dec 27, 2:17 AM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-healer.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-healer__20261227T071148Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (healer)

- Dec 27, 1:52 AM, sys-healer: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sys-healer__20261227T065010Z.json
- Dec 27, 2:17 AM, sw-healer: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-healer__20261227T071148Z.json
