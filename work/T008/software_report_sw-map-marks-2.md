version: 1
task: T008
author: development-software-engineer (Haiku 5.5)
piece: minimap
job: T008-sw-map-marks-2
status: needs-revision
inputs read: work/T008/briefs/T008-sw-map-marks-2.md; work/T008/reviews/ux-map-2.md; work/T008/fact_finding/inquiry-systems-sendback-9.1-research.md; work/inputs/style_guide.md; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDMinimap.cpp; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_minimap_test.py; Saved/Screenshots/T008/map_big.png and map_small.png (new, from run 20261227T013622Z); work/unreal_logs/shots/test_t008_minimap_test_20261227T013622Z/editor.log
evidence labels: STATIC (code and picture inspection), EXECUTED (build log and test run), NOT RUN (chest-beside-hero pictures)

## 1. What changed (DDMinimap.cpp only)

- Palette converted sRGB to linear with `FLinearColor::FromSRGBColor(FColor(...))` for the palette colours named in the brief.
  - ColPanel: Deep umber #2A211B (was a near-grey brown). Alpha now 1.0 (was 0.92).
  - ColStone: Dungeon stone #4A4540 (new; big-map border and unknown ground).
  - ColEdge: Pit black #14110F (edge of glyphs).
  - ColDoorShut: Deep umber #2A211B.
  - ColChest: Old gold #C9A24A.
  - ColUp: Bone #D8CBB0.
  - ColHero: Torch amber #E0A040 (arrow).
  - Unchanged: ColFloor, ColWall, ColDoorOpen, ColText (the words).
- Way down: `EGlyph::Down` added, the mirror of the way-up steps (widest at the top), drawn with the dark edge in Bone. The coral square (ColDown) is removed; no reference to it remains.
- Key row "Way down" added under "Way up" (word is a PROPOSAL; Narrative Designer to confirm).
- Big map: 2 px Dungeon stone border, Deep umber panel, Dungeon stone fill under the unknown ground.
- Not changed: `ArrowRadiusCells` (see section 4).

## 2. Palette values and measured values

Measured from `Saved/Screenshots/T008/map_big.png` (1280x720, Pillow, exact pixel reads; STATIC, inspection of a picture, not a live check):

| Item | Palette (hex, sRGB) | Measured in picture | Note |
|---|---|---|---|
| Panel | #2A211B | #2A211B | exact |
| Border (2 px, x 211-212 at y 300) | #4A4540 | #4A4540 | exact; width 2 px |
| Unknown ground | #4A4540 | #4A4540 | exact |
| Edge of glyphs | #14110F | #14110F | exact (way-up, shut door) |
| Way up glyph | #D8CBB0 | #D8CBB0 | exact |
| Shut door | #2A211B body, #14110F edge | #2A211B, #14110F | exact |
| Hero arrow | #E0A040 | #E0A040 | exact |
| Key: way-down icon (Bone) | #D8CBB0 | #D8CBB0 | exact |
| Key: chest icon (Old gold) | #C9A24A | #C9A24A | exact |

The Way down glyph does not appear on the map in this picture: its cell is not known from the hero's position. Its colours are measured only in the key row. The floor colour (#E5DABF on the map) is not changed.

## 3. Pictures

- `Saved/Screenshots/T008/map_big.png`: NEW (replaced the old picture; confirmed by the Way down row, the Deep umber panel and the Dungeon stone border).
- `Saved/Screenshots/T008/map_small.png`: NEW (confirmed by the run; small-map edge still ColIron, small-map unknown ground still ColPanel).
- `Saved/Screenshots/T008/map_big_beside_chest.png`: NOT PRODUCED (see section 4).

## 4. Build, test and the chest check

- Build: `orchestration/unreal_build.sh`, log `work/unreal_logs/build_20261227T011411Z.log`, ends `Result: Succeeded`, EXIT=0 (EXECUTED). A second build start was made while the first was running; both reported exit 0 and the log shows one successful compile. Harmless duplicate.
- Test: `orchestration/unreal_test.sh t008_minimap_test.py`, run `test_t008_minimap_test_20261227T013622Z`, log `work/unreal_logs/test_t008_minimap_test_20261227T013622Z.log`, results `work/unreal_logs/shots/test_t008_minimap_test_20261227T013622Z/t008_minimap_result.txt`. 17 rows, all PASS; EXIT=0 (EXECUTED). Not a QA pass.
- Chest-beside-hero check: NOT RUN. The brief asks for two pictures (hero two squares from a known chest, then one square), taken before any change. `Tests/t008_minimap_test.py` has no such steps, and the brief's named paths do not include a test file, so I did not write one.
- Finding from the existing picture (STATIC): the editor log shows the known chest is `chest_01` (X 5300, Y 635). It became known at 01.37.24 while the hero stood at about X 5294, Y 1091 to 1124. The list says "Chests known: 1", but no gold chest pixel (#C9A24A) appears anywhere on the map area. Pass 3 draws known chests after the floor, so the only thing that can hide it is the hero arrow, which sits on the hero's cell (about 0.7 cell radius). The chest is about half a cell north of the hero's last logged position. The cell origin is not recorded, so I cannot say whether it shares the hero's cell. This is a strong suspicion, not a confirmed cover. The beside-chest pictures are what decide it.
- Arrow decision: `ArrowRadiusCells` is not changed. The brief says to make the arrow smaller only if the arrow covers the chest, and that needs the picture. If the chest is confirmed under the arrow, the next change is to lower `ArrowRadiusCells` (currently 0.7) and re-take the pictures.

## 5. Notes

- ColPanel alpha changed from 0.92 to 1.0, a side effect of the sRGB palette change. Check with the UX Designer.
- The small map's unknown ground is still ColPanel (Deep umber). The UX note asks for the fog colour on the big map only; a small-map fog fill is a question for the UX Designer.
- "Way down" word: PROPOSAL; Narrative Designer to confirm.
- The Systems Analyst reply `T008-inquiry-systems-sendback-9` was not found in files. Only the research note is on file. The Producer's pixel measurement is the only colour evidence for the DrawRect brightening; DrawText colours were not measured and are unchanged.
- Editor-log warnings from the run: the old minimap footprint overlaps at 5,2 (foreman_office, puzzle_clue_site) and 6,4 (smelter_hall, puzzle_controls_site), owner World Designer; a D3D12 TSR driver warning; a CharacterMovement "Max iterations 8 hit" warning for DDDemoCharacter_0. None is new to this task except the CharacterMovement one, which I have not traced.
- Not tested by me. QA tests.

## 6. NOT RUN

- Chest-beside-hero pictures and `map_big_beside_chest.png` (no test step exists; see section 4).
- Any measurement of DrawText word colours (not in the brief's measure list).

## 7. Open items (ISSUES)

- Producer: request a brief that names `Tests/t008_minimap_test.py` (or a new test file under Tests/) with a `beside_chest(squares, label)` step: find `DDChest` with `find_all`, teleport the hero to the chest plus k x 800 cm, check the landing within 100 cm and in the dungeon, face the chest, press N, `take_picture`. Take the two pictures (k = 2, then k = 1) before any arrow change. Owner: Producer; the Software Engineer then decides `ArrowRadiusCells`.
- Producer: if the sandbox blocks copying pictures into `work/T008/assets/minimap/`, the Producer copies them.
- UX Designer: confirm ColPanel alpha 1.0 and whether the small map needs a Dungeon stone fog.
- Narrative Designer: confirm the word "Way down".

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-map-marks-2.md; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDMinimap.cpp; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/map_small.png; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/map_big.png; work/unreal_logs/build_20261227T011411Z.log; work/unreal_logs/shots/test_t008_minimap_test_20261227T013622Z/t008_minimap_result.txt
ISSUES: (1) map_big_beside_chest.png NOT RUN; no test step exists; the Producer must send a brief naming the test file (see section 7). (2) Known chest chest_01 is not visible on map_big.png; probably under the hero arrow, not confirmed; ArrowRadiusCells waits on the beside-chest pictures. (3) UX Designer: ColPanel alpha 1.0; small-map fog colour. (4) Narrative Designer: "Way down" word (PROPOSAL). (5) Systems Analyst reply T008-inquiry-systems-sendback-9 not located in files.
FACT-FINDERS: systems analyst - Is a known chest (chest_01 at X 5300 Y 635) hidden under the hero arrow on the big map (map_big.png shows "Chests known: 1" and no gold pixel), and is the arrow radius (ArrowRadiusCells 0.7) the right fix, or should the chest be drawn over the arrow? Needed before the arrow is changed, because the brief requires the beside-chest pictures first.
