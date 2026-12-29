# research team - Does UE 5.8 `USkeletalMeshComponent::GetBoneLocation` return the animated pose or the rest pose when cal

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

research team - Does UE 5.8 `USkeletalMeshComponent::GetBoneLocation` return the animated pose or the rest pose when called from `AHUD::DrawHUD` (and can it be a frame behind)? We need to know this to tell whether Hobb's frame is built from his seated pose or from a rest pose about 50 cm taller.

It was asked by the development systems analyst of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job inquiry-systems-outline ended at Dec 26, 10:05 PM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-inquiry-systems-outline.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-outline__20261227T030403Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (target-outline)

- Dec 25, 12:55 PM, sw-outline: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-outline__20261225T175044Z.json
- Dec 25, 1:56 PM, sw-outline-2: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-outline-2__20261225T175723Z.json
- Dec 25, 1:59 PM, inquiry-systems-sw-outline-2-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-outline-2-1__20261225T185635Z.json
- Dec 25, 5:37 PM, sw-outline-3: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-outline-3__20261225T185943Z.json
- Dec 25, 5:51 PM, inquiry-systems-sw-outline-3-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-outline-3-1__20261225T225005Z.json
- Dec 25, 6:58 PM, sw-outline-4: stopped with no closing reply: the Producer: the week's tokens are at 98 percent; to be picked up on Wednesday, December 30, 6 PM Eastern. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-outline-4__20261225T225008Z.json
- Dec 26, 8:22 AM, sw-outline-4: stopped with no closing reply. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-outline-4__20261226T131803Z.json
- Dec 26, 5:16 PM, sw-outline-4: stopped with no closing reply. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-outline-4__20261226T220427Z.json
- Dec 26, 7:13 PM, sw-outline-4: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-outline-4__20261227T000127Z.json
- Dec 26, 7:17 PM, inquiry-systems-sw-outline-4-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-outline-4-1__20261227T001324Z.json
- Dec 26, 9:43 PM, sw-outline-5: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-outline-5__20261227T012708Z.json
- Dec 26, 10:05 PM, inquiry-systems-outline: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-outline__20261227T030403Z.json


Read every note in /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/inquiry-systems-outline.1-220530/ (n1.md to n4.md), and name any that is missing. Open the source yourself where two notes disagree or where a finding decides the answer. Throw out what no source carries. Write the report, at most 700 words: the answer first, then the findings with their sources, where the notes disagreed, and what nobody could find. This replaces the 350-word limit in your own note.


Your team's notes, and no other team's:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/inquiry-systems-outline.1-220530/n1.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/inquiry-systems-outline.1-220530/n2.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/inquiry-systems-outline.1-220530/n3.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/inquiry-systems-outline.1-220530/n4.md
