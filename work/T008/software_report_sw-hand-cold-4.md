version: 1
task: T008
piece: hands
author: development-software-engineer (run label T008-sw-hand-cold-4)
status: built (not seen working; the Producer marks that after review)
inputs read: work/T008/briefs/T008-sw-hand-cold-4.md; work/T008/analysis/ (not re-read this run); DDViewArms.cpp (TintPart, around lines 284-333); Tests/t008_hand_sw3_test.py; temp notes for T008 (debug readout, giant chests, Hobb, job)
evidence labels: code change STATIC; build EXECUTED; test run EXECUTED; picture observations and pixel samples EXECUTED (screenshot, sampled by script, imprecise)

## Change

File: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDViewArms.cpp`, in `TintPart`, skin write.

- `const FLinearColor SkinWrite = SkinTint * SkinDim;` became non-const, followed by: if `bTownHand`, clamp R, G and B each to `FMath::Min(..., 0.96f)`.
- Darker tones are not touched by the clamp (their channels are already below 0.96 in town).
- The mine (`HandBrightness` path), the sleeve (`ClothWrite`), the town light and everything else are unchanged.
- The `hand_tint` DDEVENT log line already prints `skin_write`; it now shows the clamped value.

## Build

- Command: `orchestration/unreal_build.sh`
- Log: `work/unreal_logs/build_20261225T205739Z.log`
- Result: `[1/4] Compile [x64] DDViewArms.cpp`, link of `UnrealEditor-DelveDeeperTest.dll`, `Result: Succeeded`, `EXIT=0`.
- NOT RUN: a timestamp comparison of the DLL against the edit. The sandbox blocked listing the Binaries folder. The link step in the log ran after the compile, which is the evidence I have.

## Test

- Command: `orchestration/unreal_test.sh t008_hand_sw3_test.py`, run once, `EXIT=0`.
- Results file: `Saved/Screenshots/T008/t008_hand_sw3_results.txt` (7 rows, all PASS, END PASS). Rows: start_hero Dara (tone 4, game 20261225-161652-DD0F5D); PIC beside_shopkeeper_dark_hero; start_hero Ada (tone 0, game 20261225-161659-6A4E9B); PIC beside_shopkeeper_light_hero; go_down (TOWN to DUNGEON via DDSceneDoorway_0); PIC mine_light_hero; mine picture went down=True.
- Editor window log: `work/unreal_logs/shots/test_t008_hand_sw3_test_20261225T211631Z/window_log.txt` (editor started 16:16:32 local, loop ended 16:17:25, exited True). Screenshot in the same folder: `shot_16-16-55.png`.
- Wrapper log `work/unreal_logs/test_t008_hand_sw3_test_20261225T211631Z.log` is EMPTY. Not a usable record.
- Shared editor log `Saved/Logs/DelveDeeperTest.log` was overwritten by later runs. The `town=1` hand_tint lines from this run cannot be recovered, so the `skin_write` values written by this run are NOT verified in the log. The clamp is verified by the build and by the pictures only.
- Warnings in the run output, not from this change: `LogD3D12RHI: TSR 16-bit VALU disabled on NVIDIA (driver < 610)`; `LogTemp: DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)` and `at 6,4 (smelter_hall, puzzle_controls_site)`. The overlap is for World / minimap to look at. It is not part of this piece.

## Pictures beside the shopkeeper (looked at by eye and sampled)

Files: `Saved/Screenshots/T008/beside_shopkeeper_light_hero.png` and `beside_shopkeeper_dark_hero.png`. Town in daylight, after the 10:10 chest fix (the pictures were taken after 16:16 local, which is after the fix in the 10:10 build).

By eye: the light hero's (Ada's) hands are closer to neutral grey-white than the blue-white the Producer measured. A faint blue cast remains. The dark hero's hands are brown-grey, as before.

Median colour of sample boxes (script, image opened once; boxes are my estimate of the hand positions):

| Sample | Picture | RGB | B minus R |
|---|---|---|---|
| Light hero, right hand | light | 131, 135, 150 | +19 |
| Light hero, left hand | light | 116, 119, 133 | +17 |
| Dark hero, right hand | dark | 75, 72, 75 | 0 |
| Dark hero, left hand | dark | 64, 61, 63 | -1 |
| Shopkeeper hand (my box) | light | 87, 100, 107 | +20 |
| Shopkeeper hand (my box) | dark | 87, 100, 116 | +29 |

Before (Producer, 3:38 PM): light hero (137, 146, 165), B minus R +28; shopkeeper (119, 115, 123), B minus R +4; dark hero (73, 69, 72).

What this shows, and what it does not:
- The blue cast on the light hero's hand dropped from +28 to +19 on the B minus R measure. It is smaller, not gone.
- The dark hero's hand reads (75, 72, 75), close to the Producer's (73, 69, 72). So my sampling roughly agrees with the Producer's method on that hand. That is a sanity check, not proof.
- My shopkeeper box is not a clean sample of the hand: the same shopkeeper gives different values in the two pictures ((87, 100, 107) against (87, 100, 116)). The shopkeeper comparison is therefore not reliable from my numbers. The Producer's shopkeeper value (119, 115, 123) was taken at a different point.
- The clamp limits what is written to the skin material. The rendered colour also depends on town lighting and the material, so the result is not the write value.

## Left alone (as asked)

Mine path, sleeve, town light, debug readout lines ("Storeroom puzzle", "Quest (Mysterious Figure)"), chests, Hobb, anything else.

## NOT RUN

- DLL timestamp check (see Build).
- Pixel check of the shopkeeper hand with a verified box.
- The `skin_write` values from this run in the editor log (overwritten; see Test).
- The mine picture (`mine_light_hero.png`) was taken by the test but not looked at; it is not part of this brief.
- Style Guide review. Not done by me; this piece goes to the Style Guide Agent.
- No QA test. I have not marked anything tested.

## Open items

- Style Guide Agent: judge whether the light hero's hand now reads as skin in daylight. The remaining blue cast is +19 by my sample; the Producer's bar is "not blue-white". Their judgement decides, not my numbers.
- Producer: re-measure the shopkeeper hand with a verified box, or rely on the Style Guide Agent's look. My shopkeeper box is unreliable.
- World / minimap owner: the two minimap footprint overlaps at 5,2 and 6,4 (warnings in the run output).
- Editor log: the shared log is overwritten by other runs. A future run that needs the `skin_write` value should write its own log line or copy the log at the end of its run.

STATUS: built
OUTPUTS: work/T008/software_report_sw-hand-cold-4.md; work/unreal_logs/build_20261225T205739Z.log; work/unreal_logs/shots/test_t008_hand_sw3_test_20261225T211631Z/window_log.txt; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/t008_hand_sw3_results.txt; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/beside_shopkeeper_light_hero.png; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/beside_shopkeeper_dark_hero.png; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDViewArms.cpp (edited)
ISSUES: (1) Style Guide Agent: judge whether the light hero's hand reads as skin in town daylight; a faint blue cast remains by my sample (B minus R +19, from +28). (2) Producer: my shopkeeper sample box is unreliable; the shopkeeper comparison needs a verified box or the Style Guide Agent's look. (3) World / minimap owner: minimap footprint overlaps at 5,2 and 6,4 in the run output. (4) Editor log overwritten by other runs; this run's skin_write values are not verified in the log.
