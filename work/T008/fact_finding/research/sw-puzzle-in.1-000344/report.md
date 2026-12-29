# Report: is layout slab `foreman_office_carving_3` meant to block sight?

## Answer
No source states the design intent. The evidence points to the slab blocking the game's sight test, so "solid only for collision" is not supported. Whether the slab's Visibility trace response is set to Block is not confirmed: I did not find where it is set.

## Findings, with sources
- The game's sight test traces the Visibility channel from the eye to the target's aim point: `DDDemoInteractable.cpp` line 62.
- It returns false when the first hit is not the target or attached to it: lines 67-68. So any unattached Visibility-blocking piece counts as blocking.
- The scene layout sets pieces to QueryAndPhysics collision: `DDSceneLayout.cpp` line 231. That line does not set trace responses. I read lines 215-240 only.
- Probe (executed run 20261226T121035Z), `software_report_sw-carving.md` lines 14-17: the carving is BLOCKED at bearings 0 and 180. The ray hits `DDSceneLayout_0 / StaticMeshComponent_6` at x=3860 and x=3660, the slab's two faces. Line 23 gives the slab size as 200x20x160 and says the carving's cube lies inside it.
- The probe report does not name its trace channel. `sw-puzzle.1-ctp.md` line 136 says the probe used the visibility channel, but I did not see that in the report itself.
- At bearing 0 the game focus is door e19, not the carving (report line 16). The carving may lose the focus contest as well as fail sight.
- Engine docs (n1, n4, cited from UE 5.9 pages, not 5.8): Trace Responses (Visibility, Camera) are set separately from Object Responses. Source: https://dev.epicgames.com/documentation/en-us/unreal-engine/collision-response-reference-in-unreal-engine. I did not open this page myself.
- Options in n4 (not verified by me): (A) set the slab's Visibility response to Ignore, which changes every Visibility trace; (B) a dedicated sight channel, which is project-wide. The team's proposed tag exemption (report lines 32-34) is not reviewed here.

## Where the notes disagreed or conflicted
- Lever explanation: n3 and the report (line 23) say the levers pass sight because their model is part of the lever actor. `sw-puzzle.1-ctp.md` line 76 says the lever layout pieces are solid, and line 138 says they focus. n3 flagged this conflict too. I did not resolve it.
- n1 and n2 say the result depends on the slab's Visibility response and the channel the probe uses. If the probe used Visibility, the hit implies Block. The channel is not stated, so this is open.
- The forum posts in n2 disagree: one says Visibility Block did not stop AI sight, another says Ignore worked. I did not open these threads. I did not use them for the answer.

## Not found
- Any design statement on whether the slab should block sight. I searched the code (above) and did not open the GDD. n3 reports a GDD grep (`08_Final_GDD_Extracted.txt`) that found nothing relevant. The brief itself is silent.
- The slab's trace responses in the asset or in `dungeon_layout.json`. `DDSceneLayout.cpp` lines 317-318 set Ignore on all channels for a different path (walls), so they do not apply to the slab.
- A 5.8-specific source. All engine docs in the notes are 5.9.
- Missing notes: none. n1 to n4 are all present. The folder also holds `q1.web.md`, `q2.web.md`, `q3.web.md`, `q4.data.md`, `review.md` and `review_full.md`. They are not in the named list, and I did not read them.

## Unsure (my conclusions, not stated by any source)
- The slab most likely blocks sight. The probe hit it, and the code treats unattached hits as blocking. The slab's Visibility response is probably Block, because the probe hit it, but I have not seen that setting.
- If the slab does block sight, the sight-gate change alone may not make the carving readable, because e19 may win the focus contest at bearing 0.
- n3 used 13 tool calls against a limit of 12 and relied on a read made over the limit. I did not rely on its process, only on its cited lines, which I checked where they decide the answer.
