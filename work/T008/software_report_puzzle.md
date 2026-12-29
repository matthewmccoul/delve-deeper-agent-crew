version: 1
task: T008
piece: puzzle
author: development-software-engineer (standard work, job "puzzle")
status: needs-revision (carving step not passed in play; the other steps passed in the test; per-step message lines not seen in play)
inputs read: work/T008/briefs/T008-sw-puzzle.md; work/T008/design/places.md (section 5); storeroom_puzzle.json; DDPuzzleComponent.h/.cpp; DDDemoDirector.cpp (puzzle parts); DDDemoCharacter.cpp 631-690; DDDemoInteractable.cpp 17-69; DDSceneCarry.cpp 55-79; Tests/dd_moves.py (use only, not edited); work/T008/analysis/ (grep: no note on the carving focus gate); temporary notes for T008 (hook).
evidence labels: STATIC (code and data read), EXECUTED (editor runs with logs below), SIMULATED (none used for claims here).

## 1. Goal and what was asked
Finish the one puzzle that guards the storeroom door e08: three controls where places.md section 5 puts them (Pick rack, Ore cart, Furnace), a carving that can be read, a line for each step, and e08 opening on solve. Words in data, not code. Debug lines ("Storeroom puzzle" / "Quest (Mysterious Figure)") left alone. Play it once: wrong order, right order, save and load, one picture of the carving being read, one picture of the open storeroom.

## 2. Changes made
| File | Change | Who |
|---|---|---|
| `Source/DelveDeeperTest/DDDemoDirector.cpp` (control spawn block, about lines 420-434) | `ControlSpots` fixed to places.md section 5: Pick rack at (4550, 2950, 40), Ore cart at (4600, 3200, 40), Furnace at (4800, 3200, 40). Pick and Furnace had been swapped. One-line comment added. | me (only game-code edit in this job) |
| `Tests/storeroom_puzzle_test.py` (in the project, not the crew folder) | New test script for this job. Uses `dd_moves` (not edited). Writes rows to `Saved/Screenshots/T008/storeroom_puzzle_results.txt`. Known small item: a DeprecationWarning about TRACE_TYPE_QUERY1 (harmless). | me |

Not changed (data and components already complete): `storeroom_puzzle.json` (controls ctl_pick, ctl_cart, ctl_furnace; solution in that order; opens_edge e08; persistence fields; obj_carving readable and repeatable; str.label.* and str.carving.text strings); `DDPuzzleComponent` (plugin); `HandleDoorOpened` (opens e08, hides seal, logs, marks door open); save/load through `DDSceneCarry` (`PuzzleText`).

Placement check (STATIC): carving SpawnInteractable at (3760, 1262, 80), matching section 5 XY. Controls are spawned as Control kind with names from `str.label.*` ("Pick rack", "Ore cart", "Furnace").

## 3. Builds (EXECUTED)
- `work/unreal_logs/build_20261225T180326Z.log`: Target up to date, Succeeded, EXIT=0. The ControlSpots edit is in the build at about 18:03 UTC (the 18:03 build run, logs 180319Z to 180329Z).
- Earlier failure, not mine: `work/unreal_logs/build_20261225T175437Z.log` (EXIT=6): `DDDemoHUD.cpp(505,39)` could not access private `ADDDemoCharacter::NoPageOpen`. Another agent made it public in `DDDemoCharacter.h`; the later build passed.

## 4. Play results (EXECUTED)
Latest full run: `orchestration/unreal_test.sh storeroom_puzzle_test.py` in the background, exit 0. Results: `Saved/Screenshots/T008/storeroom_puzzle_results.txt` (18 rows and END). Log: `work/unreal_logs/test_storeroom_puzzle_test_20261225T222146Z.log` (run name by time; the log's EXIT line was not found by grep, the test completed with exit 0 per the task output).

| # | Step | Result | Note |
|---|---|---|---|
| 1 | start_hero | PASS | Puzzle, warrior |
| 2 | go_down | PASS | into the Dungeon |
| 3 | objects | PASS | 4 of 4 found |
| 4 | puzzle_loaded | PASS | idle, door closed |
| 5 | read_carving | **FAIL** | hero never has the carving in focus (see section 5) |
| 6 | pick_rack_first | PASS | from 150 cm; prompt "E  Use Pick rack"; progress [] -> [ctl_pick], partial |
| 7 | furnace_wrong | PASS | prompt "E  Use Furnace"; progress reset to [], idle |
| 8 | wrong_order_resets | PASS | progress [] after the wrong press |
| 9 | read_carving_again | **FAIL** | same as step 5 |
| 10 | pick_rack_solve | PASS | progress [ctl_pick] |
| 11 | ore_cart_solve | PASS | from 150 cm; "E  Use Ore cart"; progress [ctl_pick, ctl_cart] |
| 12 | furnace_solve | PASS | progress all three, state solved, door_open True |
| 13 | solve_opens_e08 | PASS | e08 open = True |
| 14 | stand_in_front | PASS | DDFloorDoor_5 at 200 cm |
| 15 | PIC-storeroom_open | PASS | `Saved/Screenshots/T008/storeroom_open.png`: door open, interior seen at normal scale; prompt "E  Close door"; debug line "solved, door: open (via puzzle), progress ctl_pick > ctl_cart > ctl_furnace"; message log "The storeroom door opens." Viewed; OK. Taken after the 10:10 chest fix. |
| 16 | save_game 1 | PASS | debug_save True |
| 17 | load_game 1 | PASS | Loaded debug_1 |
| 18 | save_load_holds | PASS | progress, solved state and door e08 open are the same before save and after load |

Earlier runs (EXECUTED, logs): `work/unreal_logs/test_storeroom_puzzle_test_20261225T185045Z.log` (import error, fixed with a fallback import); `..._190302Z.log` (puzzle never advanced; old check read the object's prompt, not the look target: a false PASS, now fixed); `..._205657Z.log` (my edit made go_down a plain call; reverted); `..._211516Z.log` (carving and Pick rack focus failed at four distances); `..._215218Z.log` (run 5, carving FAIL, others PASS); `..._215917Z.log` (run 6, same as run 5, with trace diagnostic "hit nothing" at all 12 positions).

## 5. The open problem: the carving never takes focus
- Every position tried for the carving (150, 120 and 190 cm, at four bearings) gives the prompt "E  Read the carving" when read from the object, so the object is not empty-prompt. Its z-difference (pawn 100, object 80) is under 250. Distance is under the reach of 280. So the gates in `DDDemoCharacter.cpp` 642 pass, and the focus loop fails at the sight test (`DDDemoCharacter.cpp` 648, `DDTargetInSight` in `DDDemoInteractable.cpp` 30-69). Other controls in the same room pass at 150 cm.
- Test probe: a line trace from the camera view point to the carving at z+25 on the visibility channel hits nothing at every position. The game's sight test should give the same answer for the same eye and point. It does not, or the carving is excluded by something else. Two things differ: the game aims at the middle of the carving's colliding bounds (`GetComponentsBoundingBox(false)`, falling back to all parts), and the game's trace may meet a part of the object the probe does not see.
- At bearings 270 the pawn fell or was placed at a different height (z -22 and -409), so those positions do not count. At bearing 0 the focus is e19 (a door), not the carving. The owner of the focus code should look.
- The brief says not to edit shared game code without the owner. I did not. Rule: the test keeps read_carving and read_carving_again as FAIL. No fake pass.
- The carving picture (`carving_read`) was NOT taken; the step that would show it cannot be reached.
- A note on the rule: the test's walls are at 1/8 height (temporary). The sight rule is assumed at full height. The test result above does not depend on wall height, because the probe found no solid hit even with the short walls; with full walls the sight test would be stricter, not looser. So the wall height is not the cause here. This is an analysis, not a measured result.

## 6. Final gap table (puzzle only)
| Requirement (places.md section 5 / GDD) | Status | Evidence |
|---|---|---|
| Carving in foreman's office, visible, readable, repeatable | partial: spawned at the right place; not focusable in test | STATIC: DDDemoDirector.cpp carving spawn; EXECUTED: results rows 5, 9 |
| Pick rack, Ore cart, Furnace at section 5 spots | implemented (spot order fixed) | STATIC: ControlSpots; EXECUTED: rows 6, 10, 11, 12 |
| Wrong order resets progress only; unlimited retry | implemented | EXECUTED: rows 7, 8 |
| A line for each step | partial: strings are in data; per-step lines not seen in play (the picture shows only the door message) | STATIC: storeroom_puzzle.json strings and DDDemoDirector use message; EXECUTED: storeroom_open.png shows "The storeroom door opens." only |
| Door e08 opens on solve | implemented | EXECUTED: rows 12, 13, 15 |
| Save and load keep the puzzle | implemented | EXECUTED: rows 16 to 18 |

## 7. NOT RUN
- Read the carving in play (blocked, section 5). Picture of the carving being read: not taken.
- Playing the puzzle from a fresh save after load (only load of debug_1 tested).
- The debug lines were not judged (user's note: test/debug, do not count).
- Ledger: `agent_design/tests/run_ledger.csv` has no row for `T008-sw-puzzle` (grep returned nothing). Not written by me; the Producer or the Dev Theatre should add one.

## 8. Other open items (uninvestigated)
- Minimap footprint overlap warnings (foreman_office / puzzle_clue_site at 5,2; smelter_hall / puzzle_controls_site at 6,4). Not this job's; found in Dev Theatre digests.
- One `unreal.log` "exception set" error seen in run 2 only (not repeated).
- Editor log check (`python3 -I orchestration/editor_log.py`): 2 warnings, neither about this task (D3D12 TSR 16-bit on NVIDIA driver below 610; LogObjectTools reference gathering). No puzzle error.
- `work/T007/packets/unfinished.md`, Puzzle row (line 30): updated to the played status (Pick rack, Ore cart, Furnace, e08 and save/load verified; carving not focusable in test, not yet read).

## 9. Ask
FACT-FINDERS: CTP - The carving (obj_carving at 3760,1262,80, foreman's office) never takes focus in play, although its prompt is non-empty, it is within 280 cm and 250 cm height, and a camera-to-object visibility probe finds no solid hit at 120, 150 and 190 cm from four bearings. Other controls in the same room focus fine. Please check the focus sight gate (DDDemoCharacter.cpp 642-650; DDTargetInSight in DDDemoInteractable.cpp 30-69; the carving's bounds used as aim point) and the carving actor's components; the owner of the focus code should add a one-line log of the hit actor in that gate, so the next run shows why.

STATUS: needs-revision
OUTPUTS: work/T008/software_report_puzzle.md; work/T007/packets/unfinished.md (Puzzle row); Source/DelveDeeperTest/DDDemoDirector.cpp (ControlSpots); Tests/storeroom_puzzle_test.py (project); Saved/Screenshots/T008/storeroom_puzzle_results.txt; Saved/Screenshots/T008/storeroom_open.png; work/unreal_logs/build_20261225T180326Z.log; work/unreal_logs/test_storeroom_puzzle_test_20261225T222146Z.log
ISSUES: (1) carving never takes focus in play, owner: focus code (DDDemoCharacter.cpp / DDDemoInteractable.cpp), and the FACT-FINDERS line above; (2) carving_read picture not taken, owner: me, after (1); (3) ledger row for T008-sw-puzzle missing, owner: Producer; (4) minimap footprint overlap warnings, owner: World Designer / Dev Theatre; (5) QA must test the puzzle; not marked seen-working.
