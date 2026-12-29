Version 1 · Task T008-inquiry-systems-sw-holder-aim-2-1 · Author: Development Systems Analyst · Inputs read: brief `work/T008/briefs/T008-inquiry-systems-sw-holder-aim-2-1.md`; `briefs/T008-sw-holder-aim-2.md`; `agent_design/tests/logs/T008-sw-holder-aim-2__20261228T040502Z.json`; `work/T008/software_report_sw-holder-aim-2.md`; `work/unreal_logs/test_t008_holder_aim_test_20261228T041213Z.log` (empty); `DDDemoCharacter.cpp`, `DDDemoInteractable.cpp`, `DDTorchHolder.cpp/.h`, `DDDemoDirector.cpp` (Tick, 1660–1709), `DDDemoGameMode.cpp` (PlaceFromStore and its callers); `Tests/t008_holder_aim_test.py`, `Tests/dd_moves.py` · Evidence: STATIC (reading the code and the report rows) and SIMULATED (working out positions from the logged numbers). Nothing was run, and no screenshot was opened.

## Summary
The sight trace was almost certainly blocked, and the pawn having "not settled" is very unlikely to be the cause. The test put the pawn on the **back side of the wall** the holder hangs on. The logged numbers fit that and nothing else: the pawn was about 6,000 cm away when `stand_at` ran, and it was placed "on the side it is on now". That put it at about (72, 2196), behind the wall face at y≈2250, while the bracket and room are on the +Y side (aim point y=2257, cell centre y=2400). The final logged spot fits a pawn pushed out of the wall further to the −Y side: x stayed 72, and the reach of 112 cm and dot of 0.64 fit only that point. From there the line from the eye to the aim point goes through the wall. `DDTargetInSight` fails, and with no nearest-thing fallback, focus is None. So the holder-aim fix has **not been tested yet**. It hasn't been shown wrong. The better question is why `stand_in_cell` didn't leave the pawn in the holder's cell, because that is what sent `stand_at` to the wrong side.

## What I noticed
- **Focus needs a clear line of sight, and the holder can't block that line itself.** `UpdateFocusLook` (DDDemoCharacter.cpp 983–1165) filters on 2D reach (170 for a holder), |ΔZ|<250, a non-empty prompt, and then `DDTargetInSight`. `DDTargetInSight` (DDDemoInteractable.cpp 78–134) passes only if the ECC_Visibility trace from the camera to the aim point hits nothing, or hits the goal or a tagged sight piece. Every holder part is `NoCollision` (DDTorchHolder.cpp constructor), so the trace can never "hit the holder". It passes only when nothing at all is in the way. Observed (STATIC).
- **Settling doesn't matter here.** Focus is worked out every Tick, and the test reads `GetFocus` 0.4 s after `stand_at`. That is dozens of frames, well past Hold 0.15 s. No code waits for the pawn to settle before setting focus. Observed (STATIC).
- **Where the pawn ended up** (SIMULATED from the report rows):
  - Holder DDTorchHolder_15 at (0,2250,172). The pawn before `stand_at` was at (5783,−2050).
  - `stand_at(h,90)` moves along the direction from holder to pawn: (5783,−4300)/7206 = (0.80,−0.60). That gives the target (72.2, 2196.3), on the −Y side of the wall.
  - The final distance was 112.4 cm, and the dot with the holder's actor forward was 0.64. The holder's out-of-wall axis is local +Y (`HolderFlameOffset(0,10,53.4)`, and the world aim offset is (0,+7,+6)), so the actor's yaw is about 0 and its forward is +X. Then x = 0.64×112.4 = 71.9, which matches the placed 72.2 to within a cm, and y ≈ 2250−86 = 2164.
  - So the pawn moved about 32 cm straight along −Y with x unchanged. That fits a capsule (radius 34) placed overlapping a wall about 50 cm thick and pushed out the far side. Inferred, strong.
- **The test's "forward side" check uses the wrong axis.** `h.get_actor_forward_vector()` is +X for this holder, but the wall normal is local +Y. So "dot 0.64, on the holder's forward side" doesn't show the pawn was in the room. It shows the pawn was 72 cm along the wall. Observed (STATIC).
- **The prompt PASS says nothing about focus.** The test calls `GetPromptText` on the holder actor itself, and `GetPrompt` returns the holder's own sentence whatever the focus is. Observed (STATIC).
- **The teleport doesn't explain the failure.** The question was whether `stand_in_cell` keeps its position after the teleport. It reports only p1, the position after the 0.5 s W walk, which is (5783,−2050), 183 cm moved. It never logs p0, the position right after `set_actor_location`. So the records can't say whether the teleport failed, was undone, or worked and something moved the pawn later.
  - The Director's Tick (1681–1703) moves the pawn only on its first placement and when Z<−800.
  - `DDDemoGameMode::PlaceFromStore` does teleport the pawn to the store's saved position (line 462) from the arrival paths (lines 248, 272, 351). If an arrival or first placement runs after `hero_in_dungeon` returns, it would undo the test's teleport.
  - Not shown, only a lead (inferred, weak to medium).
- **Smaller points** (STATIC):
  - `stand_at` aims pitch from an eye at z+50, but the camera is at +64 (DDDemoCharacter.cpp 76–79). At 90 cm that is a few degrees, inside the 11° window. Not the cause, but it adds error.
  - `stand_at` uses `set_actor_location(..., False, False)`: no sweep, no teleport flag. That is how the capsule could be dropped inside the wall and pushed out to one side.
- **What worked:** the build succeeded. The new `GetOwnAimPoint` gave an aim point 9 cm from the origin and 7 cm out from the wall face, which is about what the brief asked for. Observed (report).

## Patterns
- **A test helper that knows nothing about the map gives wrong answers that look reasonable.** "Stand on the side you are on now" is fine when the pawn is already in the room. It goes wrong when an earlier step leaves the pawn 60 m away. The run then reports a believable failure ("focus None") that blames the code under test. Inferred: this is the same family as the giant-chests note, where the test passed while the picture would have shown the fault.
- **Two checks passed for reasons unrelated to what they claimed to check** (prompt read from the holder, side measured on the wrong axis). They made a run that fell apart at step one look as if it got as far as focus. Inferred.

## Questions I asked
- *What is the evidence for this?* (What): the claim "focus is None, so the aim point is wrong" rested on the pawn being in the room. Nothing logged supports that, and the numbers say the opposite.
- *Where are the areas for improvement?* (Where): the test helpers (`stand_at`, `stand_in_cell`) need fixing more than the holder code does.
- *When is it acceptable or unacceptable?* (When): waiting for the pawn to settle was ruled out. 0.4 s is enough.
- *Who would benefit / be most affected?* (Who): every future focus test that uses `stand_at` after a teleport will hit this. It isn't only a holder problem.
- *Why has it been this way?* (Why): this one found nothing in the records. Nobody wrote down why `stand_at` keeps the current side.

## What I looked into
No helpers were sent and no web searches were made: the answer came from the code and the logged numbers. Two things I couldn't get to:
- The crew-folder test log is empty.
- My tools in this run don't let me open the results txt or the `holder_aim_90` screenshot in `work/unreal_logs/shots/test_t008_holder_aim_test_20261228T041213Z/`. If the screenshot shows bare wall or the dark back of stone, that confirms what I've laid out here.

## Questions for the developer
- None that need you. The team can settle this with one more run.

## Proposals
- **PROPOSAL (test fix, no change to constraints or authority):** in `t008_holder_aim_test.py`, place the pawn using the wall normal rather than "the side it is on now". Take the normal as normalize((aim − holder origin) with z=0), or the holder's `get_actor_right_vector()`. Then:
  - put the pawn at holder + normal×90, at its current Z;
  - set yaw toward the holder, and pitch from the true eye (+64 cm, or the controller's view point);
  - measure the side check against that same normal.
  - Alternative: add an optional `side` argument to `stand_at` in `dd_moves.py`, which every test could use.
- **PROPOSAL:** log the pawn's position straight after each teleport in `stand_in_cell` (p0) and straight after `stand_at`. Also log whether an arrival placement (`PlaceFromStore`/`TryArrival`) fired after `hero_in_dungeon`. That tells us whether the cell teleport is being undone.
- **PROPOSAL:** read the prompt through the pawn's focus (the on-screen prompt) rather than from the holder, so a prompt PASS means focus landed.
- **PROPOSAL (optional, log only):** a console flag that makes `UpdateFocusLook` log which filter turned each candidate down (reach, height, prompt, sight, angle). That one line would have answered this question straight away.
- **PROPOSAL:** keep the holder-aim code as it is until a run with the pawn on the room side shows whether focus lands.

STATUS: done
OUTPUTS: none
ISSUES:
- Software Engineer (next sw-holder-aim brief): the main finding is that the pawn was placed behind the wall, so the sight trace was blocked and the aim fix is untested. Fix the placement and side check in the test, log the pawn's position after each teleport, and read the prompt through focus. Owner: Software Engineer, routed by the Producer.
- Open, nobody could find out: why `stand_in_cell` left the pawn at (5783,−2050) and not in cell (0,3). The p0 position isn't logged. A late `PlaceFromStore` arrival teleport is a possible cause, not confirmed. Owner: Software Engineer.
- Evidence gap: `work/unreal_logs/test_t008_holder_aim_test_20261228T041213Z.log` is empty, and I couldn't open the results txt or the `holder_aim_90` screenshot with this run's tools. QA or the Producer can look at that screenshot and say whether it shows the back of a wall.
- Unchecked risk, small: if a wall's collision is thicker than its visible mesh by more than about 7 cm, the trace could be blocked even from the room side. Check it in the next run if focus is still None with the pawn on the room side.
