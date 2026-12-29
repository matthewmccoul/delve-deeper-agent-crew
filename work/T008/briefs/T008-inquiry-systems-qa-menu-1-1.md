piece: rest

# CTP - should a dead hero be able to reach "Restore backup" from the death page? The GDD says backups are for recovering 

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

CTP - should a dead hero be able to reach "Restore backup" from the death page? The GDD says backups are for recovering from catastrophic glitches but are "deliberately clunky to access", and right now the death page offers only Wait and Switch, which matters for done-list row 10.

It was asked by the qa tester of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job qa-menu-1 ended at Dec 27, 5:32 AM.

## From the Producer

The Critical Thinking Pipeline has answered: read /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/qa-menu-1.1-ctp.md. My draft of the team's decision: no restore button on the death page, because the GDD wants backups "deliberately clunky to access" and that page is where the design's loss is decided. A player hit by a glitch still has a clunky way: Switch to another hero, or make a new one, and use Save & Load from there, or start the game again and restore from the start menu. A short QA run shows that both ways work, and also what dying does to the autosave. Is anything wrong with that, and is there a case where a player is truly stuck? Six sentences are enough.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-qa-menu-1.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-menu-1__20261227T101737Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (rest)

- Dec 27, 2:50 AM, des-fatigue: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-des-fatigue__20261227T074807Z.json
- Dec 27, 3:32 AM, sw-fatigue: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fatigue__20261227T075019Z.json
- Dec 27, 4:17 AM, sw-wait-floor: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-wait-floor__20261227T083236Z.json
- Dec 27, 4:31 AM, qa-fatigue: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-fatigue__20261227T091702Z.json
- Dec 27, 4:31 AM, inquiry-wait-ctp: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-wait-ctp__20261227T093007Z.json
- Dec 27, 4:58 AM, sw-wait-floor-2: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-wait-floor-2__20261227T093159Z.json
- Dec 27, 5:32 AM, qa-menu-1: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-menu-1__20261227T101737Z.json
- Dec 27, 5:32 AM, qa-menu-2: running since 5:32 AM. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-menu-2__20261227T103201Z.json
