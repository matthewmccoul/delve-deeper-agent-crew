# UE 5.8 instancing, occlusion cost, and GPU load on menu or capture pages

## Answer first

- The walls' draw-call drop (1,580 to 760) is almost all occlusion tests (1,347 to 540). Our own Producer run says the fps gain came from the Static change, not from the 126 shared meshes.
- No source we could reach covers 5.8. The Epic pages were labelled 5.9, and the 5.8 release-notes page returned only a title.
- Nobody has shown what a draw call costs in UE 5.8, or what drives GPU load on the creation page. The code gives one clue (a 10 Hz redraw), and it does not fit the "renders as fast as it can" guess in our analysis.

## Findings

- Walls, one Producer run each, uncapped, room c_11_5: draw calls 1,580 to 760; occlusion tests 1,347 to 540; Basepass 49 to 52; Prepass 34 to 38; 121 to 132 fps. Round 1 (Static only) already gave 131 fps. (work/T008/analysis/systems_10.md:144-150)
- Round 1's 158-draw captures drew no scene (all SlateUI), so they are not a baseline. (systems_10.md:185)
- The one valid capture: 1,933 draws; Basepass 106, Prepass 105, BeginOcclusionTests 1,039, ShadowDepths 416. (systems_10.md:186)
- GPUTime 2.3 to 2.6 ms in one dungeon room, uncapped. About 90% GPU was on the creation page, not in the dungeon. (systems_10.md:152-154)
- Creation preview: bCaptureEveryFrame and bCaptureOnMovement are both false (DDCreatePreview.cpp:154-155). Redraw constants: 0.1 s period, 3 s minimum, 30 s maximum (:50-54). Only the preview's own meshes are drawn; fog, atmosphere, and post-process are off (:271-290).
- Official Epic pages (cached, labelled 5.9), per n1: an ISM "combines draw calls"; hardware occlusion issues one query per Actor per frame, read back a frame late; Nanite bypasses traditional draw calls. Links are in n1 and n3.
- Forum only, not official, mostly UE 5.1 era (n2): occlusion time can be a GPU stall showing up as occlusion cost (forum thread 750084); a constant ~0.4 ms minimum per Scene Capture 2D (thread 759741).

## Where the notes disagreed

1. HISM draw calls: n1 (Epic doc) says identical meshes are combined, so draws fall. n3 reports forum threads that disagree, one saying HISM adds about 4 draw calls over a plain ISM. Not settled.
2. Occlusion granularity: n1 quotes the doc as one query per Actor. n2 says HISM gets per-instance queries (r.AllowSubPrimitiveQueries, default 1). Both may hold, with HISM as a special case. Forum-sourced; not checked.
3. Draw calls versus fps: n1 cites forum thread 2835880, where halving mesh draws changed no fps. That toggle is a Lumen mesh-card setting in the editor, not the game's draw calls, so it is a weak analogy. n2 says instancing cuts draw-thread time, not GPU time.
4. Heat cause: systems_10.md:155 guesses the uncapped preview "renders as fast as it can". The constants I read give a 0.1 s redraw run lasting 3 to 30 s, which is not continuous. I did not open StartRedrawRun, so this is a mismatch with the stated constants, not proof.
5. Whether the 126 shared meshes merge: the engineer says no; the inquiry says maybe (systems_10.md:173-174). Not measured.

## Not found

- Any UE 5.8-specific source on draw-call cost or occlusion cost (n1, n2, n3).
- Official Scene Capture 2D cost guidance; the Epic page returned no text (n1).
- Any published benchmark matching 1,580/760 draw calls or the 10% fps result (n2).
- Game code with occlusion or instancing settings: n4 says none. My wide grep was truncated, and my narrower grep covered only the DDCreatePreview files.
- The brief at the path given in the task (work/T008/briefs/T008-analyst-systems-10.md) does not exist, and n4 could not resolve it either. I used the job log instead. Its reply ends with this question unanswered. It was written 8:36 PM Eastern on Dec 27, which matches the stated end time.
- Notes: n1 to n4 are all present. None is missing.

## Unsure (my conclusions, no source states them)

- The 1,039 occlusion tests may scale with primitive and light count rather than mesh sharing. Nobody measured this.
- Most of the draw-call drop is occlusion, but no source links draw-call count to fps on this scene.
