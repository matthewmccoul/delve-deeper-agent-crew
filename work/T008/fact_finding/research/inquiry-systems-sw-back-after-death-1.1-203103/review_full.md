# research team. In UE 5.8, does `Shot showui`, or `FScreenshotRequest::RequestScreenshot` with bShowUI=true, capture Slat

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

research team. In UE 5.8, does `Shot showui`, or `FScreenshotRequest::RequestScreenshot` with bShowUI=true, capture Slate widgets added through `GameViewportClient::AddViewportWidgetContent` while running in an in-editor PIE viewport, and where is the file saved? Every menu check in T008 depends on a picture that can contain the menu, and the current HighResShot pictures cannot.

It was asked by the development systems analyst of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job inquiry-systems-sw-back-after-death-1 ended at Dec 26, 8:30 PM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-inquiry-systems-sw-back-after-death-1.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-back-after-death-1__20261227T012726Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (whole-game)

- Dec 25, 12:51 PM, sw-moves: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-moves__20261225T115307Z.json
- Dec 25, 8:36 AM, sw-clerk: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-clerk__20261225T115502Z.json
- Dec 25, 4:51 PM, qa-wholegame-2: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-wholegame-2__20261225T175200Z.json
- Dec 25, 6:58 PM, sw-after-death: stopped with no closing reply: the Producer: the week's tokens are at 98 percent; to be picked up on Wednesday, December 30, 6 PM Eastern. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-after-death__20261225T215227Z.json
- Dec 25, 5:11 PM, inquiry-systems-after-death: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-after-death__20261225T220959Z.json
- Dec 26, 7:12 AM, sw-after-death: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-after-death__20261226T115308Z.json
- Dec 26, 7:12 AM, qa-wholegame-3: running since 7:12 AM. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-wholegame-3__20261226T121224Z.json
- Dec 26, 5:04 PM, qa-wholegame-3: running since 5:04 PM. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-wholegame-3__20261226T220427Z.json
- Dec 26, 7:01 PM, qa-wholegame-3: running since 7:01 PM. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-wholegame-3__20261227T000127Z.json
- Dec 26, 7:14 PM, inquiry-systems-ctp-after-death: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-ctp-after-death__20261227T001310Z.json
- Dec 26, 8:27 PM, sw-back-after-death: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-back-after-death__20261227T001445Z.json
- Dec 26, 8:30 PM, inquiry-systems-sw-back-after-death-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-back-after-death-1__20261227T012726Z.json


Read every note in /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/inquiry-systems-sw-back-after-death-1.1-203103/ (n1.md to n4.md), and name any that is missing. Open the source yourself where two notes disagree or where a finding decides the answer. Throw out what no source carries. Write the report, at most 700 words: the answer first, then the findings with their sources, where the notes disagreed, and what nobody could find. This replaces the 350-word limit in your own note.


Your team's notes, and no other team's:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/inquiry-systems-sw-back-after-death-1.1-203103/n1.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/inquiry-systems-sw-back-after-death-1.1-203103/n2.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/inquiry-systems-sw-back-after-death-1.1-203103/n3.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/inquiry-systems-sw-back-after-death-1.1-203103/n4.md
