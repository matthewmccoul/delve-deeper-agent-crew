# research - Why does the human stay grey (not the palest skin, clothes uncoloured) after linear-light tint ratios and dis

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

research - Why does the human stay grey (not the palest skin, clothes uncoloured) after linear-light tint ratios and distance-squared lights? Check UE 5.8 SceneCapture2D FinalColorLDR into an RGBA8 render target: sRGB encoding, and whether the material's base colour is applied as expected.

It was asked by the software engineer of a small team building a first-person game in Unreal Engine 5.8, when the job sw-preview-7 ended at Dec 27, 7:48 AM.

## From the Producer

The human in the 7:43 AM picture is not grey any more: brown trousers and shoes, pale skin that is burnt out. The preview's own lights were changed fourfold and the picture stayed the same, so the level's sun (a directional light, which reaches everywhere) is the likely light. Please check above all: do lighting channels keep a directional light off meshes drawn by a SceneCapture2D in UE 5.8, and does turning post-processing off on the capture leave the exposure fixed? Unreal's own source is on this machine: `/mnt/c/Program Files/Epic Games/UE_5.8/Engine/Source/Runtime/Renderer/Private` and `Engine/Shaders/Private`. Read it before the web.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-preview-7.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-preview-7__20261227T123014Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (preview)

- Dec 27, 6:52 AM, sw-preview-3: stopped with no closing reply: One minute in, only reading. The Producer has a new measure that changes the brief; sw-preview-4 takes its place.. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-preview-3__20261227T115135Z.json
- Dec 27, 7:17 AM, sw-preview-4: stopped with no closing reply: The Producer found the cause (a magenta default tint in our own widget). The fallbacks this job would build next would be magenta too. sw-preview-5 mends it.. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-preview-4__20261227T115246Z.json
- Dec 27, 7:17 AM, inquiry-magenta: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-magenta__20261227T121348Z.json
- Dec 27, 7:27 AM, sw-preview-5: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-preview-5__20261227T121757Z.json
- Dec 27, 7:30 AM, sw-preview-6: stopped with no closing reply: The Producer: a third fault was found (the colour sum) that has to be mended before the lights. No file was changed yet. sw-preview-7 holds all three.. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-preview-6__20261227T122741Z.json
- Dec 27, 7:29 AM, inquiry-systems-sw-preview-5-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-preview-5-1__20261227T122809Z.json
- Dec 27, 7:48 AM, sw-preview-7: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-preview-7__20261227T123014Z.json


Read every note in /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-preview-7.1-074918/ (n1.md to n4.md), and name any that is missing. Open the source yourself where two notes disagree or where a finding decides the answer. Throw out what no source carries. Write the report, at most 700 words: the answer first, then the findings with their sources, where the notes disagreed, and what nobody could find. This replaces the 350-word limit in your own note.


Your team's notes, and no other team's:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-preview-7.1-074918/n1.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-preview-7.1-074918/n2.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-preview-7.1-074918/n3.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-preview-7.1-074918/n4.md
