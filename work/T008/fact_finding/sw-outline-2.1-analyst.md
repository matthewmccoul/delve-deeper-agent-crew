**Thoughts: T008 inquiry, outline bounds and focus (T008-inquiry-systems-sw-outline-2-1)**

Version 1 · Task T008 · Author role: development-development-systems-analyst (helper, inquiry only) · Inputs read: the brief; `T008-sw-outline-2__20261225T175723Z.json`; `T008-sw-outline-2.md`; `dd_outline_results.txt`; `dd_outline.py`; `dd_moves.py` (stand functions); `DDDemoHUD.cpp` 472–543; `DDDemoCharacter.cpp` 420–431; `DDDemoInteractable.cpp`; `DDChest.cpp`; `DelveDeeperContent/.../ddfloor_doors.cpp` 110–141; the four PNGs in `Saved/Screenshots/T008/` (person, chest, door, none); one WebSearch. Evidence labels are given inline. I wrote no files and ran no builds or tests.

## Summary

The outline code does what the software job said it does, and reading it closely changes one of the job's conclusions. A failed corner draws nothing. The one-line picture can only come from a screen box narrower than 2 px, which the code draws as a full-height line. Our own test also mislabels its "none" picture: the focus there was the door, not the chest at 600 cm. The most useful next step is a single measurement run that logs the bounds, the eight projections, the behind-camera test, `NoPageOpen()` and the actual focus before each picture. I recommend a hypothesis to test first: one colliding component on Hobb or the chest is much larger than what is drawn, the same kind of fault as the 100× chest scale. That is an inference, not something I have seen.

## What I noticed

- **A failed corner draws nothing (STATIC, `DDDemoHUD.cpp` 516–541).** The loop sets `bAllVisible` from `ProjectWorldLocationToScreen`. If any corner returns false, the four bars are skipped. So "no line" on the person and the chest can mean a corner failed, or `NoPageOpen()` was false, or the outlined actor was not the one expected. It cannot be explained by a narrow box, because a narrow box still draws.
- **The one-line symptom is a narrow box, not a missing corner (STATIC, lines 535–540).** With `W = max(MaxX − MinX, 2)`, the left and right bars sit at `MinX` and `MinX + W − 2`. A screen width under 2 px puts both on the same x, giving one full-height 2 px line. So the door's single vertical edge means all eight corners project to almost the same screen x. That is a real geometric fact about the door's box as the camera sees it.
- **The door's collision box is a thin slab (STATIC, `ddfloor_doors.cpp` 116–140).** The `Blocker` is 8 cm thick in X, 220 cm tall, and about 110 cm across in Y, attached to the hinge. The `WoodMesh` (procedural, `QueryAndPhysics`) is the other colliding component. The leaf and frame are `NoCollision` or not colliding. The `Frame` and `Leaf` have rotations of 90 and 90 within the hinge, so the collision box and the visible leaf may not share an orientation. This is an inference from the code; I have not measured it.
- **The door picture argues against a pure edge-on box (STATIC from the picture, `outline_door.png` and `outline_none.png`).** In the picture, the door face is visible and reasonably square to the camera. A face-on 110 cm-wide slab would project to a wide box, not a line. So either the box is not where the picture's door is, or the `WoodMesh` bounds are wrong, or the drawn box belongs to a different object. Only a measurement can settle it.
- **The chest's box is small and valid (STATIC, `DDChest.cpp`).** `BlockBox` is 70 × 45 × 50 cm and is the only colliding component; the other meshes are `NoCollision`, and `kModelScale` is 1.0. At 150 cm, facing it, that box should project to a wide, on-screen rectangle. So the chest's missing line is not explained by its own box being narrow. It must come from a failed corner, from `NoPageOpen()`, or from an oversized component that is not in `DDChest.cpp`. The large orange shape at lower-left of `outline_chest.png` could be a mesh very close to the camera (SIMULATED; unresolved from the picture alone).
- **Hobb's picture is clear and his box should be too (STATIC, `outline_person.png`).** Hobb is fully in view at about the middle of the lower half, the prompt is shown, and no page is open. No outline. Hobb is in front of the camera at 150 cm, so a behind-camera corner is unlikely unless his bounds are much larger than the drawn figure. That again points at an oversized colliding component, or at `NoPageOpen()`, or at the focus not being Hobb. I did not read the talker's class, so I cannot name its colliding components.
- **The "none" picture is a door, not a chest (STATIC, `dd_outline_results.txt`).** The row reads `focus-outline_none INFO (focus DDDemoInteractable_11, the door marker, at 600 cm from DDChest_0)`. So the one-line picture the software job reported as "none" is the door's outline. The true "no target" case was never tested. The door placement's focus was the chest, so both door-related pictures are contaminated.
- **The focus fallback can pick an object the hero is not facing (STATIC, `DDDemoCharacter.cpp`, as recorded in my earlier notes).** When nothing is in the 35° cone, the nearest in-reach object still wins. This is the cause of both test contaminations above.
- **The test logs focus as INFO, not PASS (STATIC, `dd_outline_results.txt`).** A wrong focus was recorded but did not fail the step, so the run reported PASS on pictures of the wrong target. That is a process gap, not a game problem.

## Patterns

- Two of the four pictures show no line, and in both the target is on screen and in front. The door shows a narrow box. The "none" shows the door. So the test has been judging outlines without first confirming which actor was outlined and what its box looked like. (Inference from the records.)
- The chest, after a scale fault, and the talker share the pattern "shape looks right, collision does not". The codebase has already had one oversized-geometry fault in this same area, and the bounds were never measured. (Inference.)
- Each reported result has been a picture, judged by eye, plus an INFO row that nobody had to act on. Nothing in the test reads back the numbers that the outline depends on. (Observed.)

## Questions I asked

- *Where is the thing that should be here, and is it the right size?* Asked of the chest and the talker: the outlined boxes were never printed, so nobody knows their size. The door's `Blocker` and `WoodMesh` give a plausible reason for a narrow box and a wrong orientation.
- *What happens when the rule's fallback is used?* Asked of focus: the fallback made the test's "none" case a door, and the door case a chest. The rule is fine for play; it is a poor fit for a test that needs a named target.
- *What is the check that was never run?* Asked of the outline: the projection function's failure mode. It is taken as a behind-camera test (WEB below), so it is the one check that tells a missing frame from a wrong focus.
- *Is the cause one thing or several?* Two candidates fit the symptoms: an oversized colliding component, and the focus/page state. They produce different numbers, so one run can separate them.

## What I looked into

- **Projection behaviour (WEB, standard search, 2026-12-25, confidence moderate).** Community posts say `ProjectWorldLocationToScreen` returns false when the point is behind the camera and true for points that are in front but off-screen. One post reports the return as always true in one engine build (UE-57273), and a VR thread reports the reverse. Results vary by engine version, so we must check on this build.
  - https://forums.unrealengine.com/t/projectworldlocationtoscreen-returns-false/328447
  - https://forums.unrealengine.com/t/why-project-world-position-to-screen-always-output-true/1257342
  - https://issues.unrealengine.com/issue/UE-57273
  - https://forums.unrealengine.com/t/project-world-to-screen-location-stops-returning-a-value/57135
  - No official Epic documentation was found in this search. The result is community-sourced.
- **Not done:** the talker's components, `DDSightTargetOf` in full, `ActiveHeroIsDown()`, and any measured bounds. No Haiku helpers were started; the search and the code reads were enough to answer both questions.

## Questions for the developer

- Do you want the test to treat a wrong focus as a FAIL rather than INFO? That changes what a "PASS" on a picture means.
- Is the door's visible leaf meant to share the collision box's orientation? If the frame's 90° turns are intended, the door's bounds need checking against its picture.

## Proposals

**(a) How to measure before the diagnostic run is approved.** PROPOSAL. Make one run that writes, for each target (Hobb's talker, the chest, the door's linked door, and a "none" case that is really none):

1. The focus actor's name and class, and whether it equals the intended target. Fail the step if not.
2. `GetComponentsBoundingBox(false)` and `(true)`: Min, Max, and `IsValid`. Also list every colliding component's class, name and own bounds, so an oversized component shows at once.
3. The eight corners: world position, the result of `ProjectWorldLocationToScreen`, and the screen x and y. Add a behind-camera test: dot product of (corner minus camera location) with the camera's forward vector. This answers the behind-camera question without relying on the engine's return value.
4. The screen box width and height before the 2 px clamp.
5. `NoPageOpen()`, `ActiveHeroIsDown()`, the hero's control yaw and location, the camera location, and the distance to the target.
6. The same for the door's linked door, and the door's `Blocker` and `WoodMesh` bounds in world space.

One run, one set of numbers. The numbers should decide between the two hypotheses: a corner behind the camera or an oversized component (box numbers will show it), or a page open or a focus mismatch (the state numbers will show it).

**(b) The focus rule for test placements.** PROPOSAL. Keep the in-cone-first rule for play; it is a design choice and not my call. For the test, do not rely on the fallback. Each step should name its target, check the focus equals that target before the picture, and fail on a mismatch. Place each test away from other interactables within reach, or temporarily clear the others. For the "none" case, stand where no interactable is in reach, and confirm `Outlined` is null.

**Changes to constraints or authority:** none that I see. Raising the test's INFO to FAIL changes the test's own rules, so it is for the developer to approve.

STATUS: done
OUTPUTS: none
ISSUES: (1) The Producer should route the measurement proposal (a) to the software job's next brief; the software engineer owns the test script and the HUD code. (2) Developer to decide whether a focus mismatch should fail the test (question above). (3) The talker's class and `DDSightTargetOf` were not read in full; a software or QA reader should confirm their colliding components. (4) The engine's projection behaviour on this build is WEB-sourced only; the measurement run will confirm it.
