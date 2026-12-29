# research - verify (a) that UE 5.8 stages a whole plugin folder listed by `RuntimeDependencies.Add("$(PluginDir)/Content/

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

research - verify (a) that UE 5.8 stages a whole plugin folder listed by `RuntimeDependencies.Add("$(PluginDir)/Content/Data")` in a packaged PC build, and (b) that `+DirectoriesToAlwaysCook=(Path="/Game/...")` is the correct 5.8 format. Packaging is untested. Owner: Producer to send.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-package-data ended at Dec 27, 2:47 AM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-package-data.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-package-data__20261227T073825Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (whole-game)

- Dec 27, 12:03 AM, inquiry-systems-targeting: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-targeting__20261227T050205Z.json
- Dec 27, 12:54 AM, sw-purse-taken: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-purse-taken__20261227T053642Z.json
- Dec 27, 12:38 AM, inquiry-systems-sw-walk-faults-2-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-walk-faults-2-1__20261227T053653Z.json
- Dec 27, 12:38 AM, sw-body-spot: stopped with no closing reply: not needed: the body is already where the hero fell (analyst). Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-body-spot__20261227T053701Z.json
- Dec 27, 12:55 AM, sw-body-position: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-body-position__20261227T054744Z.json
- Dec 27, 12:57 AM, inquiry-systems-sw-purse-taken-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-purse-taken-1__20261227T055526Z.json
- Dec 27, 12:59 AM, inquiry-systems-looking-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-looking-1__20261227T055828Z.json
- Dec 27, 1:10 AM, inquiry-systems-looking-2: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-looking-2__20261227T060816Z.json
- Dec 27, 1:40 AM, inquiry-systems-homestretch-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-homestretch-1__20261227T063749Z.json
- Dec 27, 2:34 AM, inquiry-systems-homestretch-2: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-homestretch-2__20261227T073022Z.json
- Dec 27, 2:47 AM, sw-package-data: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-package-data__20261227T073825Z.json
- Dec 27, 2:41 AM, sw-ship-code: running since 2:41 AM. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-ship-code__20261227T074137Z.json


Read every note in /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-package-data.1-024747/ (n1.md to n4.md), and name any that is missing. Open the source yourself where two notes disagree or where a finding decides the answer. Throw out what no source carries. Write the report, at most 700 words: the answer first, then the findings with their sources, where the notes disagreed, and what nobody could find. This replaces the 350-word limit in your own note.


Your team's notes, and no other team's:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-package-data.1-024747/n1.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-package-data.1-024747/n2.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-package-data.1-024747/n3.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-package-data.1-024747/n4.md
