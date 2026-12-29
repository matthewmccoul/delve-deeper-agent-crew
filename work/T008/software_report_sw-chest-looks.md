# T008 software report: chest looks (sw-chest-looks)

Version: 1.0
Task: T008
Piece: chest looks (brief `work/T008/briefs/T008-sw-chest-looks.md`)
Author role: development-software-engineer
Status: built (not seen-working; the Producer marks that after review)
Inputs read: brief T008-sw-chest-looks; temp notes for T008 (debug readout, giant chests, Hobb, job, run command, small jobs, test scripts, walls, one editor, side-by-side); `work/T008/assets/chests/build_log.txt`; `Tests/t006_import.py`; `Tests/t007_import.py`; `Tests/t008_chest_look.py`; `DDChest.cpp` (read only, not edited); editor logs and screenshots listed below.
Evidence label: EXECUTED for the import and the asset listing; STATIC for the picture review; NOT RUN for the rest (see section 5).

## 1. What was done

The new chest meshes (base, lid, hoard) replace the old ones in the game's first-lookup folders. They have the same names, sizes and pivots as the old ones. The old `_PLACEHOLDER` assets were left in place, as the brief asks.

- Source: `work/T008/assets/chests/chest_base_PLACEHOLDER.glb`, `chest_lid_PLACEHOLDER.glb`, `chest_hoard_PLACEHOLDER.glb`.
- Imported to:
  - `/Game/T007/chest_base/chest_base/StaticMeshes/chest_base` (+ Materials x5, Textures x5)
  - `/Game/T007/chest_lid/chest_lid/StaticMeshes/chest_lid` (+ Materials x4, Textures x4)
  - `/Game/T007/chest_hoard/chest_hoard/StaticMeshes/chest_hoard` (+ Materials x5, Textures x5)
- These are the paths the game tries first (`DDAssets.cpp`, line 167: `/Game/T007/<Id>/<Id>/StaticMeshes/<Id>`). The old paths (`.../<Id>_PLACEHOLDER/...`, line 168) were not touched.
- Import log: `work/unreal_logs/test_t008_chest_import_20261225T204534Z.log` (EXIT=0). Import result: `Tests/t008_chest_import_result.txt` ("RESULT: ALL IN"; nanite off; collision removed on all three; bounds base 95 x 60 x 50 cm, lid 90 x 57 x 12 cm, hoard 83 x 48 x 39 cm).
- Asset listing (the check that the import is really there): `work/unreal_logs/test_t008_chest_list_20261225T205041Z.log` (EXIT=0), result file `Tests/t008_chest_list_result.txt`. It shows the new assets at the paths above, and the old `_PLACEHOLDER` assets still present. A duplicate listing run (`..._205202Z.log`) gave the same result (EXIT=0).

`DDChest.cpp` was not edited. `kModelScale = 1.f`, `kModelTurn (0, 180, 0)` and `kLidOpenRoll = 105.f` are unchanged. No C++ changed, so no build was needed. The content import is the build (`NOT RUN - no code change needed`).

## 2. Project files I created (outside the crew folder, in the project)

- `Tests/t008_chest_import.py`: the importer. It reuses `Tests/t006_import.py` (executed, with `import_glb` replaced). Each GLB is first copied byte for byte to `Saved/T008_import/<name>.glb` (size-checked), because the importer names the folder after the file stem: a copy named `chest_base_PLACEHOLDER.glb` gave the wrong path. It uses its own manifest key (`T008-v2 /Game/T007/<name>`) so the stamps of the failed runs cannot skip it.
- `Tests/t008_chest_import_manifest.json`: import manifest.
- `Tests/t008_chest_list.py`: read-only listing of the chest folders.
- Result files: `Tests/t008_chest_import_result.txt`, `Tests/t008_chest_list_result.txt`.
- Scratch copies: `Saved/T008_import/`.

These are project-side test files, not crew files. They are named here for review. Each is written once.

## 3. Wrong runs, cleared (for the record)

- Import run 1 (`work/unreal_logs/test_t008_chest_import_20261225T181229Z.log`): the log was EMPTY, and its result file said "ALL IN". The editor listing showed no new assets, so that "ALL IN" is WRONG and must not be cited.
- Import run 2 (`..._194944Z.log`): imported to `/Game/T007/<name>/<name>/StaticMeshes/<name>_PLACEHOLDER/StaticMeshes/<name>`. The game does not look there. Cleared by run 3 (the stem fix in section 2).
- Import run 3 (`..._204534Z.log`): the correct import (section 1).

## 4. Look test (picture review)

Run: `orchestration/unreal_test.sh t008_chest_look.py`, twice (see section 6). Both runs EXIT=0. Logs: `work/unreal_logs/test_t008_chest_look_20261225T211030Z.log` and `..._211819Z.log`. Screenshots: `work/unreal_logs/shots/test_t008_chest_look_20261225T211030Z/shot_16-10-54.png` and `..._211819Z/shot_16-18-44.png`. The two pictures the test saves are `Saved/Screenshots/T008/chest_look_shut.png` and `chest_look_open.png` (Windows path `C:\src\a8_freeform_unreal\DelveDeeperTest\Saved\Screenshots\T008\`). They were overwritten by the second run, so they come from `..._211819Z`.

What the pictures show (STATIC, my reading of the two frames):

- Shut (prompt "Entry hall chest, by the gallery door   E Open the chest", 20 gold): the chest sits in the entry hall at a normal size. Its body reads as a chest about one metre wide at about two metres from the camera, with iron bands and a lock plate. It is NOT giant. The earlier pictures (before the import) showed a large orange plank close to the camera; that is gone.
- Open (prompt "... (open)", 22 gold; log lines "The lid creaks up.", "You find 2 gold.", "You find Healing potion."): the lid is up at the back, as a dark plank at the right of the frame, away from the camera. The lid opens to the right, at a plausible angle.
- The big orange slab at the lower left is in both the old and new pictures; it is the player's own arm or held item, not the chest. I did not judge it.
- The gold hoard is NOT visible in the open picture: the inside of the chest is dark and no gold shows. This may be the camera angle. NOT VERIFIED.
- The "Debug Notes" panel is a test note and was not judged (temp note t008-debug-readout).

What this does NOT prove: the pictures show a normal-sized chest, but they do not prove by themselves that the actor loads the new mesh rather than the old one. The change from the old look is consistent with the new mesh; I did not query the actor's mesh in the editor (no such check was run).

## 5. NOT RUN

- Glint flash on lid open: NOT RUN (one frame cannot show a 1.2 s flash; needs a timed capture or a play-through check by QA).
- Open sound (`Content/T008/Sounds/snd_chest_open.uasset`): NOT RUN (the sound is not played or checked).
- Build / compile: NOT RUN (no C++ changed).
- Check that the actor uses the new mesh (query of the mesh on the chest actor in play): NOT RUN.
- QA test: NOT RUN (QA tests; I do not mark my own work tested).
- The hoard inside the open chest: NOT VERIFIED (not visible in the picture).

## 6. Mistakes I made (own)

- Overlapping listing runs: I started `t008_chest_list.py` more than once. The run at `..._190356Z` and the run at `..._205202Z` overlapped runs that were already going. All finished with EXIT=0 and the same content. Read-only, no harm, but the rule says start the same test only once.
- A second look run: I ran `t008_chest_look.py` a second time by mistake (`..._211819Z`), when I meant to only read the first. It finished EXIT=0. This second run overwrote `Saved/Screenshots/T008/t008_chest_look_results.txt` and the `chest_look_shut.png` / `chest_look_open.png` files of the first run. The first run's results are only in `work/unreal_logs/test_t008_chest_look_20261225T211030Z.log` and its shot. Both runs show the same behaviour in the pictures.

## 7. Editor-log warnings (read as the rule asks)

From the logs of this piece's runs (`Saved/Logs/DelveDeeperTest.log`):

- `LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00.` (not from this piece; known, driver-related).
- `LogObjectTools: Warning: Detected inconsistencies between reference gathering algorithms. Switching 'Editor.UseLegacyGetReferencersForDeletion' on...` (new in the import run; not from my code; it appeared when the wrong-path copies were deleted. For the Producer and the World Designer.)
- `LogTemp: Warning: DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)` and `at 6,4 (smelter_hall, puzzle_controls_site)` (in the look runs; not from this piece; for the World Designer).

## 8. Open points and the next step

- Asset naming: the new textures are named `<name>_texture_N` and the old ones `<name>_PLACEHOLDER_texture_N`; the materials have the same names in both folders. The game refers to the assets by path, so this should be fine, but it should be noted.
- The GLBs were rebuilt after my first look at them (sizes changed; the triangle counts match `build_log.txt`: base 852, lid 2048, hoard 15072). The import used the current files (320000 / 347156 / 1110612 bytes, as in `build_log.txt`).
- The old `_PLACEHOLDER` assets were kept, as the brief says. Removing them is a later decision for the Producer.
- A picture review by a fresh pair of eyes is still wanted: the hoard, the lid and the mesh the actor uses.

FACT-FINDERS: QA Tester - check the new open-chest picture (`Saved/Screenshots/T008/chest_look_open.png`) for whether the gold hoard shows inside, and check (in play) that the chest actors use the new `/Game/T007/<name>/<name>` meshes and that the Glint flash and the open sound run; the import and listing are done (EXECUTED), but the in-play check is not.

## 9. Ledger

Rows to look at in `agent_design/tests/run_ledger.csv`, label prefix `T008-sw-chest-looks` (no row seen yet for this piece; the other T008 rows are `T008-sw-chests` and `T008-sw-hobb`).

STATUS: built
OUTPUTS: work/T008/software_report_sw-chest-looks.md; project (outside crew): Tests/t008_chest_import.py, Tests/t008_chest_list.py, Tests/t008_chest_import_result.txt, Tests/t008_chest_list_result.txt, Tests/t008_chest_import_manifest.json, Saved/T008_import/; logs: work/unreal_logs/test_t008_chest_import_20261225T204534Z.log, test_t008_chest_list_20261225T205041Z.log, test_t008_chest_look_20261225T211030Z.log, test_t008_chest_look_20261225T211819Z.log
ISSUES: (1) in-play check that the actors load the new meshes, the Glint flash and the open sound: NOT RUN, owner QA Tester; (2) the hoard is not visible in the open picture: owner QA Tester / World Designer; (3) my two overlapping listing runs and my second look run: own mistakes, reported in section 6; (4) the old `_PLACEHOLDER` assets are kept; removal is the Producer's decision; (5) the editor-log warnings in section 7 for the Producer and the World Designer.
