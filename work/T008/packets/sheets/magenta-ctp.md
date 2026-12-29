# Why is the hero magenta on the character creation page?

Every time here is US Eastern. The names of run files and the lines in the logs use UTC, which is five hours ahead of Eastern.

## The lead's words

December 27, 2026, first: "The charachter creator is awfully dim, cloudy, and blue"

December 27, 2026, 7:06 AM, asking for this team: "we need a critical thinking team for that. they'll think outside the box by asking questions we may not have asked"

## The problem, in the Producer's words

Delve Deeper is a first-person dungeon game in Unreal Engine 5.8. Its character creation page shows the hero in a picture on the left. A small camera in the game draws the hero into a picture held in memory (a render target), and the page shows that picture. The hero comes out pure magenta. Three engineers have worked on it, a fourth job (sw-preview-4) is running now, and the research team has looked twice. Nobody knows the cause. The packaged game waits on it.

Think outside the box. We want the questions that nobody here has asked, about the fault, about how we have been looking for it, and about whether this is the right way to show a hero on a page at all. Nothing below is settled only because we wrote it down.

## What we have seen

- 4:54 AM: in the packaged game the hero is in the picture, dim and purple-blue.
- About 5:00 to 5:30 AM: the engineer turned off fog, sky, atmosphere, bloom and post-processing for that camera, and made the lights white. After that the hero has been pure magenta, and the haze is gone.
- 6:32 AM, `sw_yeti.png`: in the crop of the hero's picture (91,184 pixels) green is 0 at every pixel. Red and blue are equal almost everywhere. The figure has light, shade and folds. The backdrop is pure black, though it was set to a dark brown.
- Everything else on the same page keeps its green: amber text, tan skin squares, brown panels.
- A reading of the picture in memory, on the first frame, had green in it and was plain grey: 0.557 0.530 0.553 at the head. The base colour read 0.2158 for skin and cloth alike. Nobody has read it at the moment the page is magenta.
- Another colour format (8-bit) changed nothing.
- The hero's hands, the creatures and the town look right in the normal game view. Nobody has looked at this same hero body through the normal camera.

## What we think, and have not proven

- That there are two faults: the page loses the green, and the figure has no colours of its own.
- That the loss is in how the page draws the picture and not in the picture.

## Files to read

Pictures: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/sw_human.png` and `sw_yeti.png`.
What was done, in order: `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/software_report_sw-preview.md`, `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/software_report_sw-preview-2.md`, `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sw-preview.1-research.md`, `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sw-preview-2.1-research.md`, `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sw-preview-2.2-analyst.md`, and the running job's brief `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-preview-4.md`.
Our code: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDCreatePreview.cpp`, `DDMenuCreate.cpp`, `DDAssets.cpp` (another engineer is changing DDCreatePreview.cpp as you read; read it and change nothing).
Unreal's own code, which nobody has read for this yet: `/mnt/c/Program Files/Epic Games/UE_5.8/Engine/Shaders/Private/SlateElementPixelShader.usf`, `/mnt/c/Program Files/Epic Games/UE_5.8/Engine/Source/Runtime/SlateRHIRenderer/Private/` (above all `SlateRHIResourceManager.cpp`, `SlateUTextureResource.cpp`, `SlateRHIRenderingPolicy.cpp`), and `/mnt/c/Program Files/Epic Games/UE_5.8/Engine/Source/Runtime/Engine/` for scene captures and render targets.

## What it is for

The answer goes to the engineer who mends the page. Say which questions matter most, what each answer would change, and the cheapest way to find it out. Say what is known and from where, what is only likely, and what nobody could find out.
