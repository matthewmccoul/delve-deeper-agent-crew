piece: preview

A question to you, the Development Systems Analyst. Read only. The hero on the character creation page is magenta. The lead asked for the Critical Thinking Pipeline on it: "we need a critical thinking team for that. they'll think outside the box by asking questions we may not have asked". Its report is `work/T008/fact_finding/magenta-ctp.md`. Your own earlier answer is `fact_finding/sw-preview-2.2-analyst.md`.

New since then, from the Producer:
- `Saved/Screenshots/T008/probe_town_copy.png` (7:06 AM Eastern): the same body, through the normal game camera, is pale and not magenta. `probe_page.png`, same run: still magenta on the page, and a black panel beside it, which may be the known-colour patch.
- The readings at 1, 5 and 10 seconds never came. The menu pauses the game (`DDMenu.cpp` 348, `SetGamePaused(World, true)`), and the world's timers stop with it. So the preview's own second picture (`DDCreatePreview.cpp`, `SetTimerForNextTick(..., CaptureAgain)`) is most likely never taken on the page. Read from the code, not run.
- The pipeline read Unreal's Slate code and found nothing in it that drops green alone. It thinks the fault is in the picture, not in the page.

Tell us:
1. Taking all of it together, what is the most likely story, and what in the evidence speaks against it?
2. What are the one or two things the next build must contain, so that the page shows a true-coloured hero whatever the cause turns out to be? One way named by the pipeline: no picture in memory at all, the hero standing in the world before a normal camera, and the page a window onto it. The stop rule you set still holds.
3. Which question from the pipeline's report has nobody taken up yet that should be?

The game's code: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/`. Unreal's: `/mnt/c/Program Files/Epic Games/UE_5.8/Engine/Source/Runtime/`. Under a page. Times in Eastern. Your answer goes to the engineer and to the lead.
