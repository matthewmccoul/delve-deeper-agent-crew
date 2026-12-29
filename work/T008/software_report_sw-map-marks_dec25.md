version: 1
task: T008
piece: minimap (sw-map-marks)
author role: development-software-engineer (Haiku 5.5)
status: built
inputs read: work/T008/briefs/T008-sw-map-marks.md; work/T008/reviews/ux-map.md; work/inputs/style_guide.md; work/T008 temporary notes (in force at start); Tests/t008_minimap_test.py; DDMinimap.cpp/.h; DDDemoDirector.cpp; DDDemoHUD.cpp; words.json (ui.help.keys); build log work/unreal_logs/build_20261225T220036Z.log; test log work/unreal_logs/test_t008_minimap_test_20261225T221533Z.log; editor log (python3 -I orchestration/editor_log.py)
evidence label: EXECUTED for the build exit code, the test run and the pictures; STATIC for the code reading; SIMULATED for nothing.

## Result

All five brief items are in the code. The editor build exits 0. The T008 test ran once and passed its 17 rows. I looked at both pictures and they show the new marks. This is the builder's check, not QA's: I have not claimed it is tested.

Pictures (both taken after the 10:10 AM chest fix, so they count):
- `Saved/Screenshots/T008/map_small.png` and `map_big.png` in the DelveDeeperTest project folder.
- Run folder: `work/unreal_logs/shots/test_t008_minimap_test_20261225T221533Z/` (test result `t008_minimap_result.txt`, editor log `editor.log`).

## Copy to the task assets: NOT DONE (blocked by the sandbox)

The brief asks me to copy the two pictures byte for byte to `work/T008/assets/minimap/small_2.png` and `big_2.png`. Both `cp` calls were refused: the sources sit outside the crew folder, and the sandbox asks for approval to read them. I did not work around it.
- Source: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/map_small.png` -> `work/T008/assets/minimap/small_2.png`
- Source: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/map_big.png` -> `work/T008/assets/minimap/big_2.png`
Owner: the Producer, or the lead, to approve the copy or make it. Please check the sizes match after copying.

## What changed (per brief item)

1. Hero arrow (`DDMinimap.cpp`, `DrawArrow`, used by both maps). Now a filled amber triangle (Torch amber #E0A040) with a Pit-black edge (#14110F). It is drawn after the marks, so it sits on top when a chest or the stairs share the hero's square. Triangle filled with one-pixel rows (`FillTriangle`), because AHUD has no triangle call. EXECUTED: visible in both pictures.
2. Shapes, not colour alone.
   - Way up: three outlined Bone (#D8CBB0) steps, replacing the pale blue square. EXECUTED: visible on both maps and in the key.
   - Known chest: small chest in Old gold (#C9A24A) with a dark edge, lid, seam and lock. EXECUTED: visible on the small map and in the key.
   - Shut door: a Deep-umber bar with a Bone line across it, thicker than the open doorway (WallT x 2 against x 1.5). The open doorway stays the pale bar, unchanged. EXECUTED: visible on the big map and in the key.
3. Key on the big map under "Chests known": five rows, each mark beside its word: You, Way up, Chest, Doorway, Shut door. EXECUTED: the picture shows all five with their marks, no overflow in this room.
4. "N map" added to the status line in `DDDemoHUD.cpp` (line 543) and to the Keys help text in `words.json` (`ui.help.keys`, after the Tab line). EXECUTED: the status line in map_small.png shows "... T torch  N map" inside its box. The help page text is NOT RUN (not opened in a picture; see below).
5. Location line (`DDDemoDirector.cpp`, `GetStatusLines`): the place is now the whole room under the hero, by the map's `PlaceName` rule, not the centre-only rule. The rest of the box is unchanged. The brief's line numbers 1482-1486 point at the start of `GetStatusLines`; the placement code was around lines 1482-1498. STATIC for the rule. EXECUTED only as far as the line shows room names ("Mine mouth from town" at the doorway; "Entry hall" once inside).

Way down (the coral square) is NOT in the brief's shape list or its key, so it keeps the coral square. Coral (0.95, 0.45, 0.35) is not on the palette, and it is colour-only. I left it and flag it below.

## Build

- `orchestration/unreal_build.sh`: EXIT=0, log `work/unreal_logs/build_20261225T220036Z.log`. The log says "Target is up to date" with 0 actions, so this run did not compile my files. The earlier failing run (`build_20261225T215202Z.log`) was caused by another engineer's DDChest work, not by my files; that is now fixed. My files were compiled by an earlier build (`Intermediate/.../DDMinimap.cpp.obj.rsp` exists, and Unreal Build Tool found every source up to date). The new key and arrow appearing in the test pictures confirms the running binary has my minimap code. Evidence label for the compile: EXECUTED (build exit) plus inference (up-to-date check); not a fresh compile log line.
- Editor log after the test: new warnings are
  - `LogTemp: Warning: DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)`, twice.
  - `LogTemp: Warning: DDEVENT minimap footprints overlap at 6,4 (smelter_hall, puzzle_controls_site)`, twice.
  These come from the room footprint data, not from my code. Owner: whoever sets the footprints (the World Designer's data, or the Systems side). Not mine to fix.
  - `LogCharacterMovement: Warning: GetSimulationTimeStep() - Max iterations 8 hit ...` (once, `DDDemoCharacter_0`). Not from my code; noted.
  - `LogD3D12RHI` TSR 16-bit warning: driver notice, not ours.

## Test run

`orchestration/unreal_test.sh t008_minimap_test.py`: EXIT=0, all 17 rows PASS (start hero, rest, go down, picture map_small, fog, walk, picture map_big, save and load, go up, second hero, same game). The test does not check secret doors; NOT RUN.

## NOT RUN

- The copy of the two pictures into `work/T008/assets/minimap/` (see above).
- The help text in `words.json`: JSON validity not checked by a program, and the help page not opened in a picture.
- Secret doors on the maps (not covered by the test; judge in pictures).
- The key layout with many marks in one room (the picture shows five entries fitting; a room with many chests is not checked).
- The DDDemoDirector compile line (it was compiled in the first failed run, which stopped at step 3/9 for other reasons; the later build's up-to-date result is the evidence).

## ISSUES

- Copy of the two pictures into `work/T008/assets/minimap/` is blocked by the sandbox; owner: Producer or lead (see sources and destinations above).
- Way down is a coral square (off-palette, colour-only, not in the brief's shape list or key). Owner: UX Designer to decide the shape, or approve the coral. FACT-FINDERS: UX Designer - confirm the way-down shape and whether coral is allowed; the style guide's palette has no coral.
- Minimap footprint overlap warnings at 5,2 and 6,4 (room footprint data). Owner: World Designer or whoever sets the footprints.
- Build did not recompile this run; my code is compiled by an earlier build (up-to-date check). A fresh build would give a clean compile log line; owner: Producer if a log line is required.
- Help text (`words.json` `ui.help.keys`) not validated as JSON and not seen in a picture. Owner: software engineer (me) on the next run, or QA.

## Ledger rows to look at

`agent_design/tests/run_ledger.csv`, label prefix T008 (the build and test runs of this piece).

STATUS: built
OUTPUTS: work/T008/software_report_sw-map-marks.md; source in the DelveDeeperTest project (DDMinimap.cpp, DDDemoDirector.cpp, DDDemoHUD.cpp, Plugins/DelveDeeperContent/Content/Data/words.json); pictures in the project at Saved/Screenshots/T008/map_small.png and map_big.png (copies to work/T008/assets/minimap/ NOT DONE)
ISSUES: see the ISSUES list above (copy blocked by sandbox, owner Producer/lead; way-down coral off-palette, owner UX Designer; footprint overlap warnings, owner World Designer; help text JSON not validated)
FACT-FINDERS: UX Designer - confirm the way-down (stairs) shape and whether coral is allowed; the style guide palette has no coral, and the shape must not rely on colour alone.
