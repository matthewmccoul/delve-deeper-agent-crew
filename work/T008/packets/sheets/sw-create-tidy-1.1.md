# CTP - Packaged build: which material paints the blue tilted checker plane at the town starting door after `M_TintedGrid`

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

CTP - Packaged build: which material paints the blue tilted checker plane at the town starting door after `M_TintedGrid` is cooked, and does the packaged `DefaultGame.ini` change remove it? Needed to confirm item 4 before release.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-create-tidy-1 ended at Dec 27, 9:34 AM.

## From the Producer

What the pictures show. In the package (`/mnt/c/src/a8_package/shots/play_3_after_begin.png`) a tilted slab with a checkered grid lies over a blue disc to the right of the town's starting door, and a yellow-green disc to the left has a fine hatch. In the editor (`/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/t008_sw_create_tidy_test2_005_character_top_run2.png`) both discs are there, plain, and there is no slab where it should show. Neither picture has been explained. My guess is Unreal's default material on something that was not cooked; it is a guess. A job is starting now that compares every asset loaded by a path with what the package holds. What would help most: which other explanations fit both pictures, and what single look at the next package would tell them apart?

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-create-tidy-1.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-create-tidy-1__20261227T140028Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (whole-game)

- Dec 27, 1:10 AM, inquiry-systems-looking-2: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-looking-2__20261227T060816Z.json
- Dec 27, 1:40 AM, inquiry-systems-homestretch-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-homestretch-1__20261227T063749Z.json
- Dec 27, 2:34 AM, inquiry-systems-homestretch-2: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-homestretch-2__20261227T073022Z.json
- Dec 27, 2:47 AM, sw-package-data: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-package-data__20261227T073825Z.json
- Dec 27, 2:48 AM, sw-ship-code: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-ship-code__20261227T074137Z.json
- Dec 27, 3:38 AM, sw-package-data-2: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-package-data-2__20261227T083116Z.json
- Dec 27, 4:33 AM, sw-package-look: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-package-look__20261227T092255Z.json
- Dec 27, 5:31 AM, sw-preview: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-preview__20261227T095551Z.json
- Dec 27, 6:51 AM, sw-preview-2: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-preview-2__20261227T103156Z.json
- Dec 27, 6:55 AM, inquiry-systems-sw-preview-2-2: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-preview-2-2__20261227T115256Z.json
- Dec 27, 8:03 AM, sw-menu-tidy-1: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-menu-tidy-1__20261227T124208Z.json
- Dec 27, 9:34 AM, sw-create-tidy-1: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-create-tidy-1__20261227T140028Z.json
