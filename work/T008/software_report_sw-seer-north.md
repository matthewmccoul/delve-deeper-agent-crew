version: 2
task: T008
piece: seer (sw-seer-north: seer compass to the map's north-up way; per-kind pick proposal; seed spacing in the test)
author role: development-software-engineer
status: built (editor build EXIT=0, log work/unreal_logs/build_20261227T001416Z.log); seer test run once, EXIT=0, 0 FAIL, 4 NOT RUN rows. Not QA-tested: QA tests.
inputs read: work/T008/briefs/T008-sw-seer-north.md; work/T008/packets/stopped_jobs_dec25.md; work/T008/fact_finding/sw-seer-more.1-analyst.md; work/T008/software_report_sw-seer-north.md (previous version); the temp notes for T008; Source/DelveDeeperTest/DDSeer.cpp (CompassIndex, Read), DDSeer.h, DDMinimap.cpp (DrawShapes 642-659, DrawArrow 661-682, DrawSmall 684-705); Plugins/DelveDeeperContent/Content/Data/dungeon_layout.json and floor1_map_16.json (cells); Tests/t008_seer_test.py.
evidence labels used below: STATIC (inspection of files and arithmetic), SIMULATED (reasoned), EXECUTED (run, with log path).

## What is in the code now

1. `Source/DelveDeeperTest/DDSeer.cpp`, `CompassIndex` (the direction the seer names). Checked again this run (STATIC, lines 313-324).
   - Old formula: `atan2(dY, dX)`, which made north = +X. That disagreed with the map.
   - Now: the map's way. DDMinimap draws north up with +X to the right (east) and +Y down (south); north = -Y, west = -X. The bearing runs clockwise from north: `FMath::Atan2(dX, -dY)` (FMath takes (Y, X), so the first argument is east and the second is north). Index = RoundToInt(bearing / 45) % 8, with 0 north, 1 north_east, 2 east, 3 south_east, 4 south, 5 south_west, 6 west, 7 north_west.
   - Distances are unchanged: BFS walk from the mine mouth (`WalkSteps`, from town_entrance; `Entrance()` falls back to from_town only if town_entrance has no position).

2. `DDSeer.cpp`, `DDSeer::Read()`, good-reading branch (lines ~641-669). PROPOSAL for the Systems Designer to review, not an approved rule: the seer first picks a kind with an equal chance for each kind that has something to tell (`Kinds` -> `PickedKind`), then one thing of that kind (`OfKind` -> `Thing`). Blur, `MakeHint`, the deed and the log line are unchanged. `Pool()` is unchanged. Weights per kind are for the Systems Designer to set.

3. `Tests/t008_seer_test.py`:
   - `dir_index` mirrors the new formula, `atan2(dx, -dy)`.
   - `map_cell_check(lay)` (new): on the map's own grid cells, from town_entrance (7,0), the storeroom (5,4) must read south_west and the boss room (8,6) must read south. The world positions from dungeon_layout must give the same answers through the same formula.
   - Each kinds-loop reading sets the store's seed to `SEED_BASE + SEED_STEP * n` (7004, then 1000 apart). See ISSUE 1: this does not drive the seer's dice.

## The arithmetic (STATIC)

- Map cells (floor1_map_16.json; grid x = right, grid y = down = south):
  - town_entrance (7,0) -> storeroom (5,4): dx = -2, dy = +4. Bearing = atan2(-2, -4) = about 203.6 degrees -> index 5 = south_west. The map shows left and down.
  - town_entrance (7,0) -> boss_room (8,6): dx = +1, dy = +6. Bearing = atan2(1, -6) = about 170.5 degrees -> index 4 = south. The map shows one right and six down.
- World (dungeon_layout): from_town (5600,0,0); storeroom at dX = -1400, dY = +3200 -> about 203.6 -> south_west. Boss room (6400,4800,0): dX = +800, dY = +4800 -> about 170.5 -> south. World and map agree.
- The old formula gave the opposite north-south reading on the map, which is the defect the brief asked to fix.

## Build

- Attempt 1: `orchestration/unreal_build.sh`, log `work/unreal_logs/build_20261227T000236Z.log`, EXIT=6. Errors were in `Source/DelveDeeperTest/DDViewArms.cpp` (lines 328, 348, 349: `SetTownSkin` not found; `BladeMetallic` and `BladeRoughness` undeclared). That is another engineer's file, in progress at the time. I did not edit it.
- Attempt 2: `orchestration/unreal_build.sh`, log `work/unreal_logs/build_20261227T001416Z.log`, EXIT=0. "Target is up to date", "Result: Succeeded". EXECUTED (build). "Target is up to date" means the build covered the current source, which includes the DDSeer.cpp change; I made no source edits in this run.

## Test run (EXECUTED)

- Command: `orchestration/unreal_test.sh t008_seer_test.py`, run once, in the background, alone.
- Log: `work/unreal_logs/test_t008_seer_test_20261227T001515Z.log`. Run folder: `work/unreal_logs/shots/test_t008_seer_test_20261227T001515Z/` (results copy, editor.log, window_log.txt, 3 screenshots). Results also at `Saved/Screenshots/T008/t008_seer_test_results.txt`.
- Exit code 0. Editor log: one new warning, `LogD3D12RHI: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00` (driver note, not from this code).
- Rows: 43. PASS: most, including `map cells north up` (storeroom south_west, boss_room south, world agrees), `failed vision` gold and deed rows, `same day refusal`, `kind god_standing` and `kind faction_standing` (authored lines match stage and band), `PIC-seer_reading`. FAIL: 0. NOT RUN: 4.
- Hint direction check on a live reading: the `kind monster (day 0)` row shows hint dir south_east, code dir south_east, true dir south_east (blur +0, match), with logged position 6650,2150 against layout 6650,2150 (gap 0). The row is still NOT RUN because one floor node has more than one layout position, so distance could not be settled from here.
- Kinds seen across the run: chest, faction_standing, god_standing, hidden, monster. The kind-first pick gives more than one kind (the proposal is working in the test; the weights are not yet set).

## NOT RUN

- Minimap screenshot against the seer's words (analyst's request). NOT RUN: the test window's screenshot (`seer_reading.png`) shows the seer and HUD only, with the map closed. Taking one would need a second editor run, which the brief's "run once" and the one-editor note do not allow. The minimap orientation is STATIC only: DDMinimap.cpp draws north up (DrawShapes, DrawArrow, DrawSmall).
- `same day refusal: authored line said`: DDTalker posts the line but does not set LastSaid or SaidCount, and a refusal writes no log line; cannot be read from here.
- `kind chest (day 2)`: no true position for chest_02 (its authored place is not a DDChest actor in TownLevel, where this test runs).
- `kind body came up`: no dead hero's body in the world (store bodies: 0).
- Summary row: NOT RUN because of the four rows above.
- Kind weights (equal per kind, pending the Systems Designer).
- QA review of gameplay: not done here.

## ISSUES

1. Seeding (owner: Producer, with the Systems Analyst to decide; touches shared code). The test's `set_seed` changes the store's stream only. `DDSeer::Read()` builds its own dice with `FRandomStream Rng; Rng.GenerateNewSeed();` (DDSeer.cpp ~610-611), so 1000-apart seeds do not change the seer's rolls. The brief's spacing is in the test as asked, but it does not vary the seer's readings. A fix would have the seer draw its seed from the store's stream through a new `DDGameStore` accessor. That is a shared file (side-by-side note), so I did not change it.
2. Kind weights (owner: Systems Designer). The equal-per-kind pick is a PROPOSAL. Needs review and a decision on weights.
3. Minimap screenshot (owner: Producer, to decide if wanted: one extra editor run). Orientation is STATIC only until then.
4. DDViewArms.cpp (owner: the engineer who was editing it). Build attempt 1 failed in that file; attempt 2 passed. Not mine; recorded so it is not lost.
5. Hint distance ambiguity in the test (owner: AI/test author, optional). A floor node with more than one layout position makes the `kind monster` distance check NOT RUN. Direction matched.

## Ledger

Rows with label prefix `T008-sw-seer-north` in `agent_design/tests/run_ledger.csv`, if the launcher wrote them.

Not QA-tested: QA tests.

STATUS: built
OUTPUTS: work/T008/software_report_sw-seer-north.md; Source/DelveDeeperTest/DDSeer.cpp (CompassIndex, Read); Tests/t008_seer_test.py; work/unreal_logs/build_20261227T001416Z.log; work/unreal_logs/test_t008_seer_test_20261227T001515Z.log; work/unreal_logs/shots/test_t008_seer_test_20261227T001515Z/
ISSUES: see the ISSUES section above (1 seeding, Producer/Systems Analyst; 2 kind weights, Systems Designer; 3 minimap screenshot, Producer; 4 DDViewArms.cpp, its owning engineer; 5 test distance ambiguity, optional)
