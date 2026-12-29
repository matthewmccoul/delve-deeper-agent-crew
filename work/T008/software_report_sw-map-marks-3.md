version: 0.1 (interim)
task: T008
job: T008-sw-map-marks-3
piece: maps
author: development-software-engineer
status: needs-revision (interim; updated when the build and run 2 finish)
inputs read: work/T008/briefs/T008-sw-map-marks-3.md; work/T008/software_report_sw-map-marks-2.md; run 1 result work/unreal_logs/shots/test_t008_minimap_test_20261227T020851Z/t008_minimap_result.txt; pictures map_big_on_chest.png, map_big_beside_chest.png, map_big_two_squares.png; DDMinimap.cpp L22-40, L674-693, L758-767; temp notes for T008.
evidence labels: EXECUTED for run 1 (log work/unreal_logs/test_t008_minimap_test_20261227T020851Z.log); STATIC for the edit; SIMULATED for the geometry.

## What the bug is
- Run 1 picture `map_big_on_chest.png` (hero standing on chest_01): the hero arrow covers the whole chest. "Chests known: 1" shows, no gold mark is visible. This is the defect in the brief.
- `map_big_beside_chest.png` (hero 1 square from the chest): the chest shows just above the arrow tip.

## Decision (option b: shrink the arrow)
- Changed `ArrowRadiusCells` in `Source/DelveDeeperTest/DDMinimap.cpp` (L37) from 0.7 to 0.4.
- Reason: the arrow stays in its own square, and the chest box (0.6 cell, drawn in pass 3) shows around the arrow. Drawing the chest over the arrow (option a) would hide the hero's direction on any chest square, and it reverses the draw order that the DrawArrow comment deliberately sets.
- Side effect: DrawSmall uses the same constant, so the small-map arrow also shrinks. Not checked by a picture yet.
- SIMULATED: at radius 0.4 the arrow base half-width is about 0.24 cell plus a 0.08 cell edge, so the chest box is visible at its corners and edges. The picture must confirm this. If the chest is still hidden, fall back to option (a), drawing known chests after DrawArrow.

## Not done yet
- `beside_chest` squares-2 fix: run 1's two-squares row said 1.00 squares, so the picture was not really two squares away. The row is not reliable. Still to do: choose a direction where squares 1 and 2 are both floor, and check the position after about 1.5 s instead of 0.6 s.
- Build: EXECUTED. `orchestration/unreal_build.sh` (task b9aj3cl9r): compiled DDMinimap.cpp, linked UnrealEditor-DelveDeeperTest, "Result: Succeeded", EXIT=0. Log: `work/unreal_logs/build_20261227T021642Z.log`.
- RUN 2 RESULT (EXECUTED): log `work/unreal_logs/test_t008_minimap_test_20261227T022557Z.log`; results and pictures in `work/unreal_logs/shots/test_t008_minimap_test_20261227T022557Z/`; EXIT=0; 23 rows, all PASS. But the PASS flags do not prove the acceptance:
  - `map_big_on_chest.png` (hero on chest_01, squares 0): the arrow is smaller and sits in a dark-edged square, but the chest's gold box and white bar are NOT clearly visible. The "Chests known: 1" line shows. ACCEPTANCE NOT MET on this picture (judged by reading the picture; no pixel check).
  - `map_big_beside_chest.png` (offset (0,1), reported 1.00 squares): not re-read in this run.
  - `map_big_two_squares.png`: the row again reports 1.00 squares at offset (0,1), so the two-squares step did NOT move the hero. The row is wrong.
  - Fallback still open: draw known chests after `DrawArrow` (option a), which needs the chest draw path in DrawShapes/Rebuild; not done.
- Run 2 (last allowed): started in background (task bzh6m3y4e, `orchestration/unreal_test.sh t008_minimap_test.py`). Result to be read when it finishes. It checks the acceptance: a known chest on the big map with the hero on it (squares 0) and beside it (squares 1). The squares-2 row is still NOT reliable (see above) and must be reported as such.

## Editor log warnings from run 1 (read; "new?" for the Producer)
- `TSR 16-bit VALU disabled on NVIDIA`
- `DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site) (x2)`
- `DDEVENT minimap footprints overlap at 6,4 (smelter_hall, puzzle_controls_site) (x2)`
- `GetSimulationTimeStep() - Max iterations 8 hit ... for 'DDDemoCharacter_0'`
These are not from this change. The footprint overlaps concern other glyph footprints.

## NOT RUN
- Run 2 and the two-squares picture check.
- Chest on the small map.
- Secret-door check.
- Any QA pass: QA tests.

## ISSUES
- FACT-FINDERS: Development Systems Analyst - confirm the choice of shrinking ArrowRadiusCells (0.7 to 0.4) rather than drawing the chest over the arrow, and the small-map arrow side effect. Needed because the sw-map-marks-2 Analyst answer is not on disk.
- Software Engineer (next run) - fix the squares-2 positioning in `beside_chest`, run the build and run 2, then finish this report.
- UX Designer - confirm the ColPanel alpha (1.0 vs 0.92) and small-map fog colour (carried from sw-map-marks-2).
- Narrative Designer - confirm "Way down" (carried from sw-map-marks-2).
