version: 1
task: T008
author: development-software-engineer (piece: whole-game, brief sw-package-assets-1)
status: built
inputs read: work/T008/briefs/T008-sw-package-assets-1.md; DefaultGame.ini; Manifest_UFSFiles_Win64.txt; work/T008/goal/asset_path_scan.md; DDFloorMapActor.cpp; DDDemoDirector.cpp; DDCreatePreview.cpp; DDMenuPack.cpp; DDMenuCreate.cpp; DDTestInput.cpp; temp_notes (T008)
evidence: EXECUTED (build log, test log, editor.log, screenshots); STATIC (code edits, ini and manifest reads)

## The ten lines

1. Path-loaded assets scanned against the last package manifest (4,713 entries): 30 path references; all folder-level refs are covered by existing `DirectoriesToAlwaysCook` lines (`/Game/Maps`, `/Game/Materials`, `/Game/T008`). No `DefaultGame.ini` line added. (STATIC: work/T008/goal/asset_path_scan.md)
2. The blue checkered tilted slab and the blue disc are NOT named. No town or floor spawn in the code matches them (purse cube, boss cylinder, descent cube, stone start platform do not match). Left open; see ISSUES.
3. `dd.preview.lightscale` default changed 0.15 -> 0.1 in `DDCreatePreview.cpp` (CVar default, ~line 66). Built in the EXECUTED build. The palest face hue was not measured by me; the Producer's measurement (211,186,167 at 0.1) stands.
4. Character page: a 48-pixel spacer (`SBox`, HeightOverride 48) added under the last row of the `SScrollBox` in `DDMenuPack.cpp` (~line 292-303). Built (EXECUTED).
5. Character page at scroll end (run 6, EXECUTED): the Mana line reads "Mana 4 / 4" in full. The line below, "Miss chance 36%", is cut at the window's bottom edge. See ISSUES.
6. White specks on the shirt: left unchanged. The creation preview's parts (face, hair, beard, clothes) are leader-posed to the body on the same lighting channel; no simple hide-the-body mechanism was found, and a scale push-out would be an untested hack.
7. Build: `orchestration/unreal_build.sh`, Succeeded, EXIT=0; compiled DDCreatePreview.cpp and DDMenuPack.cpp; linked the editor DLL. Log: `work/unreal_logs/build_20261227T144315Z.log`. A comment-only edit to DDCreatePreview.cpp came after this build and was not rebuilt.
8. Test run 6 (the one that counts): `Tests/t008_sw_package_assets_1_test.py`, run folder `work/unreal_logs/shots/test_t008_sw_package_assets_1_test_20261227T151258Z/`. Creation page, palest human (skin 0), darkest human (skin 4), Yeti at the new default light, then Good, four STR points, Warrior, name, Begin (accepted), in-game menu, Character tab, scroll to end. Shots 001-005 saved. Editor log confirms each step; the script's PASS rows mean "command sent" only.
9. Test scripts fixed for this run: the test buys four STR points and picks Warrior before Begin (Warrior needs STR 12, rules.json). The in-game "Character" tab matched whole, not part.
10. Test runs 1-5 failed on harness or script choices (missing module, missing "Yes", timing, alignment, class). None was a game fault. Run 6 is the first with Begin accepted and the Character page reached.

## Missing assets (what the scan found)

- `/DelveDeeperContent/Icons/%s.%s` (plugin has no Icons folder). `DDMenuStyle.cpp` (IconPath / ItemPicture, ~215-225) falls back to a plain shape by design. This is missing art, not a cook fault. Owner: Asset Curator.
- The blue checkered tilted slab and the blue disc: not in the code's spawn list; source not identified. Owner: open (see ISSUES).
- Nothing else missing from the package manifest among the path-loaded assets.

## Commands and results

- Build: `orchestration/unreal_build.sh`, EXIT=0 (EXECUTED).
- Test: `orchestration/unreal_test.sh t008_sw_package_assets_1_test.py`, exit 0 (EXECUTED). Log: `work/unreal_logs/shots/test_t008_sw_package_assets_1_test_20261227T151258Z/editor.log`.
- Editor log scan: `python3 -I orchestration/editor_log.py`: one new warning, `LogD3D12RHI: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00.` Not from this work.

## NOT RUN

- Packaging (no package cook run; `DirectoriesToAlwaysCook` and `RuntimeDependencies` in 5.8 not verified).
- Palest-face hue measurement at 0.1 (not measured by me).
- White-speck fix (not attempted).
- Rebuild after the DDCreatePreview.cpp comment-only edit.

## ISSUES

- Blue checkered slab and blue disc: unnamed. FACT-FINDERS: CTP - the package shows a blue checker and a blue disc that the editor build does not spawn in TownLevel; which source (floor map registration, a demo actor, or a stale cook) puts them in the package, and which file should be checked first?
- Character page spacer: the Mana line is whole at scroll end, but "Miss chance 36%" is cut at the bottom edge. The spacer (48) may be too small for that line, or the line is clipped by the panel. No before/after picture exists, so the spacer's effect is not isolated. Owner: Producer, to decide whether to raise the spacer (one rebuild) or leave it.
- Icon art missing from the project (`/DelveDeeperContent/Icons`): Asset Curator.
- Packaging unverified (5.8 `DirectoriesToAlwaysCook` / RuntimeDependencies); packaging not run.
- `dd.click` PASS rows mean "command sent"; the editor log is the proof of each step.
- DDDemoDirector.h:143 stale comment ("cube actors with M_TintedGrid"): not edited; cosmetic.
- White specks left unchanged (see line 6).
- Test scripts: Begin needs alignment, class and name; the creation page's Warrior/Thief need STR/DEX minimums. Report to QA as test-script notes.

## Outputs

- `Source/DelveDeeperTest/DDCreatePreview.cpp` (light default 0.1)
- `Source/DelveDeeperTest/DDMenuPack.cpp` (Character spacer)
- `Tests/t008_sw_package_assets_1_test.py` (test script)
- `work/unreal_logs/build_20261227T144315Z.log`
- `work/unreal_logs/shots/test_t008_sw_package_assets_1_test_20261227T151258Z/` (editor.log, results, shots)
- `Saved/Screenshots/T008/t008_sw_package_assets_1_00{1..5}_*.png` (in the project)
- `work/T008/goal/asset_path_scan.md`

STATUS: built
OUTPUTS: work/T008/software_report_sw-package-assets-1.md; Source/DelveDeeperTest/DDCreatePreview.cpp; Source/DelveDeeperTest/DDMenuPack.cpp; work/unreal_logs/build_20261227T144315Z.log; work/unreal_logs/shots/test_t008_sw_package_assets_1_test_20261227T151258Z/
ISSUES: slab and disc unnamed (FACT-FINDERS CTP line above); spacer may clip "Miss chance" line (Producer decides); icon art missing (Asset Curator); packaging unverified (not run); DDCreatePreview.cpp comment edit not rebuilt; white specks left.
