version: 1
task: T008
author: development-software-engineer (piece: minimap, run T008-sw-map-marks-4)
status: built (build EXECUTED; test run EXECUTED; not QA-tested)
inputs read: work/T008/briefs/T008-sw-map-marks-4.md; work/T008/software_report_sw-map-marks-3.md; work/T008/fact_finding/sw-map-marks-2.1-analyst.md; temp notes t008-* (debug readout does not count; giant-chest fix in DDChest.cpp at the 10:10 build; Hobb Teague naming); DDMinimap.h, DDMinimap.cpp, t008_minimap_test.py, DDMenuCreate.cpp (line 27 only)
evidence label: STATIC (code edits), EXECUTED (build and test, logs below), visual judgement by eye (pictures, not QA)

## What the piece did
1. **Chest visible over the hero's square.** Known chests are no longer in the cached `Shapes` list. They go to a separate cached `ChestShapes` list, which is drawn after the hero arrow in both `DrawSmall` and `DrawLarge` (crew choice, per the brief; UI/UX may change it).
   - `DDMinimap.h`: `DrawShapes(AHUD*, const TArray<FDDMinimapShape>& List, ...)` now takes the list first; new member `TArray<FDDMinimapShape> ChestShapes`.
   - `DDMinimap.cpp`: `ChestShapes.Reset()` in `BuildFloor` and `Rebuild`; `AddChestRect` writes to `ChestShapes`; pass 3 known chests use `DrawParts(Parts, GlyphEdgeCells, AddChestRect)`; way up/down marks stay in `Shapes`. `DrawSmall` and `DrawLarge` call `DrawShapes(Shapes)`, then `DrawArrow`, then `DrawShapes(ChestShapes)`.
2. **Arrow size set back.** `ArrowRadiusCells = 0.7f` (was 0.4 in map-marks-3). `DDMinimap.cpp:37`.
3. **Two-squares test step fixed** (`Tests/t008_minimap_test.py`, `beside_chest`): settle wait 1.5 s before the landing check, before the picture and before the final gap read. The PASS rule now needs the final gap to match the wanted squares within 0.25 (`at_place = placed and (squares == 0 or abs(gap - squares) <= 0.25)`).

## Out-of-piece change (NOT made by me)
- `DDMenuCreate.cpp` line 27 had `#include "Widgets/Layout/SVerticalBox.h"`, which failed the first build (`build_20261227T030729Z.log`, the run before this session's summary). I tried to change it to `Widgets/SBoxPanel.h`, but my Edit was refused because the file had changed since I read it. Another engineer had by then changed line 27 to `#include "Widgets/Layout/SBoxPanel.h"`, which also failed my next build (`build_20261227T031658Z.log`, error C1083 on that path). When I re-read the file again, line 27 read `#include "Widgets/SBoxPanel.h"`, which matches `DDMenu.cpp:26` and `DDMenuStyle.cpp:16`. The build that followed (`build_20261227T032724Z.log`) succeeded. I did not edit the file myself.
- So the only change to `DDMenuCreate.cpp` is someone else's, and I have not verified who made it. The Producer should check which engineer touched it and confirm it is intended.

## Build
- Run 1: `work/unreal_logs/build_20261227T031658Z.log`: FAILED, EXIT=6 at `DDMenuCreate.cpp(27,1)` (missing include). My files were not reached.
- Run 2: `work/unreal_logs/build_20261227T032724Z.log`: `Result: Succeeded`, EXIT=0, "Target is up to date", 0 actions. Because nothing was compiled in this run, I checked that the current binary contains my edits: `Binaries/Win64/UnrealEditor-DelveDeeperTest.pdb` holds the symbol `ChestShapes` (Grep count 1). Evidence: EXECUTED (build), STATIC (symbol check).

## Test run (one run)
- Log: `work/unreal_logs/test_t008_minimap_test_20261227T034026Z.log` is 0 bytes, though the wrapper printed its name; the wrapper's own output is in the run's background output (`tasks/bs17ucooa.output`, EXIT=0). Shots and results: `work/unreal_logs/shots/test_t008_minimap_test_20261227T034026Z/` (`t008_minimap_result.txt`, `editor.log`, `window_log.txt`, 4 screenshots).
- Result file: 25 rows, END PASS, EXIT=0. Key rows:
  - `beside chest map_big_on_chest`: PASS, 0.00 squares (wanted 0), offset (0,0).
  - `beside chest map_big_beside_chest`: PASS, 1.00 squares (wanted 1), offset (0,1).
  - `beside chest map_big_two_squares`: PASS, 2.00 squares (wanted 2), offset (1,0). The first two offsets did not land (INFO rows) and the test retried before it landed.
  - `save and load`, `second hero, same game`: PASS.
- Pictures viewed by eye, at full size (`Saved/Screenshots/T008/`), all taken after the 10:10 chest fix:
  - `map_big_on_chest.png`: the gold chest icon sits over the hero's arrow in the same square, at a readable size; the arrow tip still shows around it.
  - `map_big_beside_chest.png`: the chest is one cell north of the arrow, the arrow tip points into it.
  - `map_big_two_squares.png`: the chest is two cells west of the arrow ("Passage 9,1").
- This is my reading of the pictures, not a QA result.

## Editor log
- `python3 -I orchestration/editor_log.py` after the test: 4 different warnings, all already known from run 1. No new warnings.
  - `LogD3D12RHI: TSR 16-bit VALU is disabled on NVIDIA ...` (known)
  - `LogTemp: DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)` (x2, known)
  - `LogTemp: DDEVENT minimap footprints overlap at 6,4 (smelter_hall, puzzle_controls_site)` (x2, known)
  - `LogCharacterMovement: GetSimulationTimeStep() - Max iterations 8 hit` (known)

## NOT RUN
- No QA test. Nothing here is "tested"; QA decides.
- No small-map picture was checked for the chest-over-arrow look (only the big map was judged).
- No change to the ColPanel alpha or the small-map fog colour (carried ISSUES).

## ISSUES
- UI/UX Designer: confirm the same-square look (chest drawn over the hero arrow, arrow at 0.7). The brief says this is a crew choice that UI/UX may change.
- Producer: `DDMenuCreate.cpp` line 27 was changed by another engineer during this run; find out who, and confirm the change is wanted. My include edit was refused and not made.
- Carried: UI/UX to confirm ColPanel alpha (1.0 vs 0.92) and the small-map fog colour; Narrative to confirm the "Way down" label.
- Carried (editor warnings, known, not new): TSR 16-bit VALU; DDEVENT minimap footprint overlaps at 5,2 and 6,4; GetSimulationTimeStep max iterations.

STATUS: built
OUTPUTS: work/T008/software_report_sw-map-marks-4.md; Source/DelveDeeperTest/DDMinimap.h; Source/DelveDeeperTest/DDMinimap.cpp; Tests/t008_minimap_test.py (project folder /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/); logs work/unreal_logs/build_20261227T032724Z.log; test run work/unreal_logs/shots/test_t008_minimap_test_20261227T034026Z/ (result, editor.log, shots; the named .log file is empty)
ISSUES: UI/UX Designer (same-square chest look); Producer (DDMenuCreate.cpp line 27 changed by another engineer, confirm); carried items above.
