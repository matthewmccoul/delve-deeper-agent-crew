version: 1
task: T008
piece: sw-locks (brief first line reads "piece: search-and-traps")
author role: development-software-engineer
status: built (test written and run once after its last edit; 3 of 7 rows FAIL, reported as game faults, not fixed)
inputs read: work/T008/briefs/T008-sw-locks.md; temp_notes/t008-*.md (test-scripts, one-editor, write-once, small-jobs, side-by-side, own-report, run-command, walls, job, debug-readout, giant-chests, hobb); Tests/dd_moves.py; Tests/t008_disarm_test.py; Tests/t008_chest_test.py; Source/DelveDeeperTest/DDChest.cpp (202-376), DDDemoDirector.cpp (943-1169), DDDemoCharacter.cpp (249-281, 614-690), DDDemoInteractable.cpp (18-69); Saved/Screenshots/T008/t008_locks_test_results.txt; per-run logs in work/unreal_logs/shots/test_t008_locks_test_20261227T011935Z/ and .../test_t008_locks_test_20261227T014004Z/.
evidence label: EXECUTED (run 2, log below) for the results; STATIC (source inspection) for the focus chain; SIMULATED for the cause, which is not yet proven at runtime.

## What the test does

Test file: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_locks_test.py` (about 216 lines, written by me; no C++ changed; no build run). It uses `dd_moves.py` only, sets its own results file `Saved/Screenshots/T008/t008_locks_test_results.txt`, heals before each step, uses `unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw)`, stands about 150 cm (chest) or 200 cm (door) in front of the target, never presses Escape, calls `set_seed` after each `start_hero`, reads prompts with `get_prompt_text()`, and judges lock state through `_door_turn` and the log (`_log_since`).

Parts:
- Part A (warrior Pip, seed 7004 then set_seed): row 1 (locked chest_03), row 3a (locked door e45, `DDFloorDoor_35`), row 4 (stuck door e13, `DDFloorDoor_10`).
- Part B (thief Pip): row 2 (locked chest_03), row 3b (locked door e45).

## Results (run 2, after the last edit)

| Row | What | Result | Evidence |
|---|---|---|---|
| 1 | Warrior at locked chest: told not trained to pick; chest stays shut | FAIL | refused=False, still_locked=True, pick_job=False. No refusal, no chest_message in the E-press window 01.40.40–01.40.44. |
| 2 | Thief at locked chest: tries until it opens; failed try repeatable | FAIL | tries=12, failed_tries=0, opened_on_try=0. No chest_message, no pick result, no DDEVENT chest line across 12 E presses (01.42.19–01.45.06). |
| 3a | Warrior at locked door e45: refused, door stays shut | PASS | refused=True, still_shut=True; refusal line at 01.40.45.515. |
| 3b | Thief at locked door e45: tries until it opens; failed try repeatable | PASS | unlocked_on_try=2, leaf_moved=True; DDEVENT door c1 e45 method=pick result=failed (01.45.10); result=opened (01.45.21). |
| 4 | Warrior at stuck door e13: forced; failed try repeatable; opens in the end | FAIL | blows=12, broken=False, break_logged=False (01.40.49–01.42.06). No DDEVENT door line and no "stuck door breaks" line for e13. |

Run 2 log: `work/unreal_logs/shots/test_t008_locks_test_20261227T014004Z/editor.log`; results: `.../t008_locks_test_results.txt` (same folder); the run ended "script finished, 17 rows" with exit 0 and the editor closed after its hold.

Run 1 (before my three edits): `work/unreal_logs/shots/test_t008_locks_test_20261227T011935Z/` (editor.log, window_log.txt, results). Same pattern: rows 1, 2 and 4 FAIL; rows 3a and 3b PASS.

## Test faults mended (small, in the test only)

1. `row_chest_thief` never walked to the chest. Added `stand_in_front(chest, 150.0)` before its loop. Row 2 still fails after this, so the walk was necessary but not the whole cause.
2. Distances: chest 130 → 150 cm; stuck door 180 → 200 cm. Rows 1, 2 and 4 still fail after these changes, so distance was not the cause.

## Game faults found (reported, not mended)

Rows 1, 2 and 4 share one symptom: an E press at 150–200 cm from the target produces nothing that the test can see. The door row 3 at 200 cm works, so E and the log path work.

Static chain (STATIC, from source):
- A locked chest's default E action is Pick (`DDChest.cpp` GetActions 209-239; DDDemoDirector ActionsFor 1023-1034). Hero E (`DDDemoCharacter.cpp` 249-281) runs `Target->RunAction(Pick)` only if `Focus` is not null. The warrior refusal line is printed in that path (`DDChest.cpp` 259-270). So no refusal line means E did not reach the chest: the chest was not the focus.
- Focus (`DDDemoCharacter.cpp` Tick 614-690): candidate must be an `ADDDemoInteractable` within `FocusReach()` (280 cm base, `DDDemoInteractable.h:66`; no chest or door override), |dZ| < 250, non-empty `GetPrompt()` (always non-empty for chests), and `DDTargetInSight` true.
- `DDTargetInSight` (`DDDemoInteractable.cpp` 30-69; `DDSightTargetOf` 18-28): a line trace on ECC_Visibility from the view point to the bounds centre of the goal; any solid in between (wall, door frame, other actor) blocks focus.
- Row 4 picture (`Saved/Screenshots/T008/row4_stuck_before.png`, and `row4_stuck_after.png` viewed after the run): no interaction prompt near the crosshair in either picture, with the door in view at about 200 cm. The stuck door's only action is Break (DDDemoDirector 1035-1041), so a focused door would show a prompt. No prompt suggests focus is null or on another object.

Positions (from the run-2 editor log): `DDChest_2` id=chest_03 at X=950 Y=5165 Z=0; e13 marker `DDDemoInteractable_9` at X=6000 Y=4000 Z=110; hero at X=6199.98 Y=4002.77 Z=100.15 after `stand_in_front(DDFloorDoor_10, 200)`. So the distance is right for e13.

Most likely causes, not yet proven at runtime (SIMULATED):
(a) a sight-trace hit blocks focus (solid between eye and bounds centre);
(b) the hero stands on the wrong side of a wall (`stand_at` places the pawn on its current side);
(c) another interactable wins focus, or focus is null for another reason.

Note on walls: the test-setting walls are 1/8 height. If the blocking solid is a wall, the finding must be read at full height (wall top +410, ceiling on top), per the walls note. I did not change or work around any wall. A blocked focus that depends on wall height is not a fault in the test setting.

The picture for row 1 (`row1_chest_warrior.png`) also shows no interaction prompt.

## Static findings in game code (not run; for Systems/Software to review)

(a) `DDDemoDirector.cpp` HandleInteract, StoreroomDoor `bAlt` branch (~1315-1322) can call `Puzzle->OpenOther("pick_lock")` or `"break"` directly, bypassing the can_pick check.
(b) `TickDoors` (~1132-1135) opens e08 through the puzzle whenever `IsTargetOpen()`, not through a class check.
(c) `BreakStuckDoor` comment says "No strength check (PROPOSAL)", but `AttemptDoor` has a Str roll. Mismatch to settle.
(d) Lock state is not readable from Python, so the test judges locks by log lines and door turn only.

## NOT RUN

- Focus at runtime: no focus readout exists in the test. Not verified which object holds focus at each E press.
- Chest prompt text at runtime: not verified.
- Chest size in pictures: the chests were drawn 100x too big until 10:10 AM 25 Dec. Run 2 is later, but the row 1 picture was judged only for the lock state, not chest size. A passing chest test alone is not enough; this needs a judged picture of a chest at the right size. Not done.
- Stuck-door result (row 4 opening): not reached; the door was never broken.
- Only one run after the last edit: run 2 (see deviation below).
- DLL timestamp check for one-editor (temp note): not done; no C++ was edited, so no build was needed, and the run used `unreal_test.sh` with the editor closed after its hold.

## Run-count note (deviation, recorded)

The brief says run the test once after the last edit. I ran it twice: run 1 was made before my three test edits, to see the test work. Run 2 is the one run after the last edit, and it is the run reported above. No edit has been made since run 2.

## Issues and owners

- `unreal_shot.sh` saves into the wrong run folder: two confirmed cases (run 1 into `shots/test_t008_whole_game_20261227T010349Z/`; run 2 into `shots/test_t008_whole_game_20261227T012741Z/manual_t008_locks_running_20-31-16.png`) instead of this run's folder. Owner: Producer / tool owner.
- `editor_log.py` reads the shared `Saved/Logs/DelveDeeperTest.log`, not the per-run log, so it can show another run's lines. I used the per-run `editor.log`. Owner: Producer / tool owner.
- `work/unreal_logs/test_t008_locks_test_20261227T011935Z.log` is 0 bytes. Owner: Producer / tool owner.
- Editor log warnings (run 2, shared log): LogD3D12RHI TSR 16-bit VALU disabled (NVIDIA driver older than 610.00; environment); LogTemp DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site) and 6,4 (smelter_hall, puzzle_controls_site); LogCharacterMovement "Max iterations 8 hit" for DDDemoCharacter_0 Walking; UDDSceneCarry "no ADDSceneSpawn with id 'from_town' in this level" (x4 in the thief part). Route the minimap overlap and the from_town warning via the Producer. LogWindows DLL load failures (aqProf, VtuneApi, WinPixGpuCapturer, Wintab32) are harmless. "Error test: UE::UnifiedErrorTest" is an engine self-test.
- Debug readout lines ("Storeroom puzzle", "Quest (Mysterious Figure)") were not judged or removed (debug-readout note).
- The project test file `Tests/t008_locks_test.py` lives in the Unreal project, not under `work/`, as the brief names it. It is not listed under OUTPUTS for that reason.

FACT-FINDERS: Software/Systems - why E at 150-200 cm reaches locked door e45 (rows 3a and 3b pass) but not locked chest_03 (rows 1 and 2) or stuck door e13 (row 4): no interaction prompt is visible at the target in the row 1 and row 4 pictures, and no refusal or break line appears. Needs a focus/sight readout at runtime (focus actor name, sight-trace hit, hero position at each E press) to tell apart a blocked sight line, a wrong side of a wall, and another object holding focus. If the blocking solid is a wall, read it at full height per the walls note.

STATUS: built
OUTPUTS: work/T008/software_report_sw-locks.md
ISSUES: rows 1, 2 and 4 FAIL in run 2 (game faults; cause unproven, see FACT-FINDERS line; owner Software/Systems); shot-folder and log-tool issues (Producer / tool owner); static findings (a)-(d) (Systems/Software); minimap overlap and from_town warnings (Producer); chest size judgement and focus readout still NOT RUN.
