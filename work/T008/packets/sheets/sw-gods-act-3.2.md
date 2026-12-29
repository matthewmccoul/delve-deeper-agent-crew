# squad - Review the placed-kill path in `ResolveMonsterKill` (`DDGameStore_Play.cpp` ~1085–1088). A placed creature's kil

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

squad - Review the placed-kill path in `ResolveMonsterKill` (`DDGameStore_Play.cpp` ~1085–1088). A placed creature's kill clears the placement with no death record and no deed, so check whether that breaks any saved state or deed-based rule.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-gods-act-3 ended at Dec 27, 5:30 AM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-gods-act-3.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-gods-act-3__20261227T095103Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (watchers)

- Dec 27, 3:29 AM, sw-shop-key: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-shop-key__20261227T080906Z.json
- Dec 27, 4:23 AM, sw-gods-act-2: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-gods-act-2__20261227T082905Z.json
- Dec 27, 3:55 AM, sw-errands-3: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-errands-3__20261227T083213Z.json
- Dec 27, 4:30 AM, sw-errands-4: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-errands-4__20261227T085600Z.json
- Dec 27, 4:27 AM, inquiry-systems-sw-gods-act-2-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-gods-act-2-1__20261227T092604Z.json
- Dec 27, 4:56 AM, qa-town: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-qa-town__20261227T093055Z.json
- Dec 27, 4:51 AM, sw-night-resume: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-night-resume__20261227T093113Z.json
- Dec 27, 4:33 AM, inquiry-systems-sw-errands-4-3: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-errands-4-3__20261227T093129Z.json
- Dec 27, 5:30 AM, sw-gods-act-3: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-gods-act-3__20261227T095103Z.json
- Dec 27, 4:52 AM, inquiry-systems-sw-night-resume-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-night-resume-1__20261227T095113Z.json
- Dec 27, 5:14 AM, sw-errands-5: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-errands-5__20261227T095620Z.json
- Dec 27, 5:30 AM, sw-night-resume-2: running since 5:30 AM. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-night-resume-2__20261227T103057Z.json

## From the Producer

The code at about 1076 to 1092 seems to write the deed (`AddDeed`, "kill:<kind>") before it looks at whether the creature was placed, so the "no deed" part of the question may be wrong. Check that first. What is left is the death mark: does anything that counts kills or eases the encounter rates read the death marks and so miss a placed creature?

## The files

- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGameStore_Play.cpp
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGodsAct.cpp
- text: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDSceneLayout.cpp
