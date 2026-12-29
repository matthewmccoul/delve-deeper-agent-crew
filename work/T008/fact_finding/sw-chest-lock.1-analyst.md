## Summary
The chest is probably not losing to a door inside the view cone. It is probably failing the sight test, and then a door wins on the fallback rule. When nothing passes inside the 35° cone, the focus loop takes the nearest thing within 280 cm, cone or no cone. The plain door e89, between Passage 1,6 and Chamber 1,7, sits about 150 cm from where the hero stood, so it would win. The test script's own map figures put chest_03 at x 950, which is 50 cm beyond the passage's east edge (x 900) and also outside the room's south wall (y 5250). If so, the chest stands in solid rock, and the line from the hero's eye to it hits a wall. I could not confirm this from a log or a picture: the test log is empty and the screenshot tool was refused. The stuck door e13 probably has a different cause. The bigger point is that the build failed, so this whole run tested the old game binary.

## What I noticed
- **Known (STATIC), from `DDDemoCharacter.cpp` 614–690 and `DDDemoInteractable.cpp` 18–87:**
  - To be a candidate, a thing must be within reach (280 cm, or 170 cm for a torch holder), within 250 cm in height, have a prompt, and pass `DDTargetInSight`.
  - `DDTargetInSight` is one Visibility trace from the camera to the middle of the target's collision box. Any hit that is not the target, something attached to it, or one of its tagged sight pieces blocks it.
  - Anything inside the cone beats anything outside it. Inside the cone, the smallest angle wins. **Outside the cone, the nearest thing within reach wins.**
- **Known (STATIC), from `DDChest.cpp`:** the chest's prompt is never empty, and its BlockBox does block Visibility. So the chest can be traced to, and its prompt cannot be what disqualifies it. That leaves sight or reach.
- **Known (STATIC), from the results file:** the hero stood at (812.4, 5105.4). The chest is at (950, 5165), about 150 cm away. That is within reach, so reach is not the problem.
- **Known (STATIC), from `t008_locks_test.py` 64–67:** the script says the passage runs x 700–900 and the room's south wall is at y 5250. `chests.json` says chest_03 has its back wall at y 5200, on the south side. The data and the built layout disagree by 50 cm on where that wall is.
- **Known (STATIC), from `floor1_map_16.json`:**
  - c_1_6 is grid cell (1,6) and room_1_7 is cell (1,7).
  - Edge e89 (c_1_6 → room_1_7) is a **plain** door, which is the "E Open door" in the prompt.
  - Edge e88 (c_1_5 → c_1_6) is a locked door at the passage's other end.
  - This file holds grid cells, not wall coordinates, so it can't confirm the x 900 or y 5250 figures. I did not read the wall geometry in `dungeon_layout.json` (lines 1447–1485).
- **Likely (SIMULATED):**
  - The eye-to-chest line crosses x = 900, so it would hit the passage's east wall. The chest then never becomes a candidate.
  - Nothing is left in the cone, so the fallback picks the nearest door. e89, at the passage/room join, fits at about 150 cm.
  - The other explanation needs a door almost exactly in line with a chest the hero faces head-on (angle about 0°). That is unlikely.
- **Known (STATIC), from the engineer's log `T008-sw-chest-lock__20261227T050205Z.json` and `build_20261227T051146Z.log`:**
  - The build failed with EXIT=6, on warning C4458 treated as an error (`Label` at DDTalker.cpp:171, `Kind` at DDTalker.cpp:460).
  - The test then ran against the binary from before that build.
  - The engineer changed only where the test stands the hero; no game code changed.
  - Every screenshot was refused with "no Unreal test window is open".
- **What is working:** row 3a, door e45, passed using `stand_in_front(door, 200)`. That placement helper and the door focus path do work in at least one case.

## Patterns
- Rows 1 and 2 (thief) both ended with the focus on a door rather than the chest. The engineer wrote "focus stayed on the door" for row 2. This is one cause showing up twice, not two failures. *(Inferred.)*
- e13 (row 4) is different. Its focus was none on all 12 presses, which means **no** candidate at all, not the wrong one. Row 4 uses the same `stand_in_front` helper that passed for e45. Possible causes: the hero was placed on the wrong side of e13 or in empty space; a sight piece of e13 is not tagged; e13's prompt is empty while it is stuck; or the `DDFloorDoor: Internal Error - ObjectInstance is null!` script error broke the run. *(Not established; each is a guess.)* So the answer to "same cause?" is: probably not.
- This test went round again without a log line that names what was blocking. Each round leaves the engineer guessing between the same two explanations. *(Observed for this run.)*

## Questions I asked
- **What would change our mind?** Which actor the sight trace hits. One log line would settle it; the prompt text cannot.
- **Where is this in relation to everything else?** I checked the chest's position against the map figures in the script, and that turned up the rock-placement problem.
- **What is the same across the failures?** Rows 1 and 2 share it. Row 4 does not.
- **Who benefits from fixing it first?** Every later locks run. Fixing the build comes before any of them, or the next run tests stale code again.

## What I looked into
I sent no helpers and ran no web searches. This was a code and data question, answered by reading the files (STATIC). I did not view the row1 screenshot, `editor.log` or `window_log.txt` in the shots folder. Those are gaps.

## Questions for the developer
- Is chest_03 meant to stand inside Chamber 1,7, against its south wall? If so, which is right: the data's back wall at y 5200, or the built wall at y 5250?

## Proposals
- **PROPOSAL 1 (Software Engineer):** fix the two C4458 shadowing errors in DDTalker.cpp before the next locks run, and check that `unreal_build.sh` exits 0. Without that, the run tests old code. No change to constraints.
- **PROPOSAL 2 (Software Engineer, test only):** have the locks test print, for each E press, every focus candidate with its distance, angle, in-cone flag, sight result and the actor that blocked the trace. *Alternative:* temporarily log that from `DDTargetInSight` itself. Either one answers rows 1, 2 and 4 in a single run.
- **PROPOSAL 3 (data owner / World Designer):** move chest_03 into Chamber 1,7, for example near (800, 5150) against the real wall, or line up its back wall with the built layout. Then stand the hero inside the room. *Alternative:* keep the data as it is and make the chest's sight test aim at a point that can be seen. That only papers over a chest set in rock, so I don't recommend it.
- **PROPOSAL 4:** look into e13 on its own, using the PROPOSAL 2 output and the null-ObjectInstance error. Don't assume it shares the chest's cause.

STATUS: done
OUTPUTS: none
ISSUES:
- Build failure in DDTalker.cpp (C4458 at lines 171 and 460) means tests run the old binary. Owner: Software Engineer.
- chest_03 may sit outside the walkable space; the data's back wall (y 5200) disagrees with the built wall (y 5250). Owner: World Designer / data owner, decision via the Producer.
- Cause of e13 having no focus is unknown, and the null-ObjectInstance script error is unexplained. Owner: Software Engineer.
- Screenshot tool refused ("no Unreal test window is open") and test log empty, so nothing could be checked visually. Owner: Producer / orchestration.
- Not read: `dungeon_layout.json` walls (1447–1485), the row1 screenshot, the shots folder's editor.log. Owner: next agent on this piece.
