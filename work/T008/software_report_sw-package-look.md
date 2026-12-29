Version 0.1 | task T008 | job sw-package-look (piece whole-game) | author development-software-engineer | status: built (compile only; packaged run NOT RUN)
Inputs read: work/T008/briefs/T008-sw-package-look.md; temp notes for T008 (gdd-first, t008-debug-readout, lead-team-decides, 1/8th-walls note); DDAssets.cpp; DDCreatePreview.cpp; DDRules.cpp; DDMenuCreate.cpp; DDMenuStyle.cpp; DDTorchHolder.cpp; DDSceneLayout.cpp; Config/DefaultGame.ini; Build.cs; manifest Manifest_UFSFiles_Win64.txt (Grep only); screenshot shots/cold_25.png (not re-viewed this run).
Evidence labels: STATIC (code and manifest inspection), EXECUTED (one editor compile, log given), NOT RUN (packaged build, editor shots).

## 1. What the purple is
- The flat purple is the empty background of the preview's scene capture, not the sky and not a missing material as such.
- ADDCreatePreview places the body and four part meshes at PreviewLocation() = (0,0,-50000) (DDCreatePreview.cpp). The SceneCaptureComponent2D (SCS_FinalColorLDR, bCaptureEveryFrame false) renders that spot.
- With no body mesh loaded, the capture shows only its clear colour, which is the purple.
- Label: STATIC.

## 2. Why the body and parts do not load in the package
- DDAssets::LoadFirst and DDAssets::MeshAtPath gated each load with FPackageName::DoesPackageExist. That call checks the disk. A cooked build keeps its assets in .pak files, so it returns false for every body and part.
- Result: DDAssets::Skeletal and Mesh return null, so SetLooks (DDCreatePreview.cpp 148–170) and SetSlotMesh (172–198) leave the model empty. The editor works because its files are loose on disk.
- Fix made: both gates now call RegistryHas(), which asks the Asset Registry (GetAssetByObjectPath). DDSceneLayout.cpp already uses this check.
- Label: STATIC for cause and fix. Not confirmed in a packaged run (NOT RUN).

## 3. Changes made
- Source/DelveDeeperTest/DDAssets.cpp (header Version 0.3): added includes AssetRegistry/AssetRegistryModule.h and Modules/ModuleManager.h; added helper RegistryHas() in the anonymous namespace; replaced both FPackageName::DoesPackageExist calls (LoadFirst ~line 68, MeshAtPath ~line 193). Nothing else in the logic changed.
- Config/DefaultGame.ini: added `+DirectoriesToAlwaysCook=(Path="/Game/Props")` (line 11). The torch holder parts (DDTorchHolder.cpp LoadHolderPart, lines 31–40) load /Game/Props/Torch/torch_simple_r3/torch_simple_r3_PLACEHOLDER/StaticMeshes/<Name>. All 13 names exist in the project Content, but /Game/Props was not in the package manifest, so they were not cooked. The fix is the cook list; no asset was made.
- The packaging block already present in DefaultGame.ini (lines 1–9: /Game/Maps, T004, T006, T007, T008) was there when I started. I did not confirm who wrote it.
- No other source file was changed. No asset was made. C:\src\a8_package was not touched.

## 4. Name-based load check (every asset the code loads by name)
- Method: Grep of LoadObject, StaticLoadObject, FObjectFinder, ConstructorHelpers and string paths in Source/DelveDeeperTest, against the manifest (STATIC).
- Engine BasicShapes (Cube, Sphere, Plane, Cylinder, Cone, BasicShapeMaterial): in the manifest.
- /Game/T006/torch_hand (DDDemoCharacter.cpp:89): in the manifest.
- /Game/T004/Wall/M_WallStone (DDDemoDirector.cpp:576): in the manifest.
- /Game/T007/Icons/icon_*: 23 icons in Content; the manifest lists them under T007/Icons (154 entries). A plain-name search found icon_con_key at line 2331.
- /Game/T007/search_stone and hole (DDSearch.cpp 34–36): in the manifest (lines 2823–2824).
- /Game/T007/M_EffectStrip (DDSpell): in the manifest (2588).
- Body and part meshes under /Game/T007/<BodyId> (DDRules.cpp:1355): body_m, body_f and dwarf/yeti body and clothes are in the manifest.
- Sound names (DDSound.cpp and others, 17 names such as snd_hit, snd_coin, snd_town_loop): all 17 are in the manifest under T008/Sounds.
- /Game/Maps/TownLevel and DemoLevel: covered by DirectoriesToAlwaysCook.
- /Game/Props torch holder parts: NOT in manifest before this change; now cooked (see section 3).
- Gap found: none other. Only /Game/Props was missing.

## 5. Build (EXECUTED)
- Editor build by the job: orchestration/unreal_build.sh, log work/unreal_logs/build_20261227T092920Z.log, exit 0, "Target is up to date" (0 actions).
- The 0 actions were correct, because the compile had already happened in build_20261227T092848Z.log: "[1/7] Compile [x64] DDAssets.cpp", "[2/7] Compile DDGameStore_Play.cpp", "[3/7] Compile DDMenuShop.cpp", "[4/7] Compile DDWatchers.cpp", link, "Result: Succeeded". That log also shows "Invalidating makefile ... DefaultGame.ini modified". The DDAssets.cpp object holds the RegistryHas code (Grep of the .obj, STATIC).
- That log was run by a session in this window; I did not note who started it. Another build (build_20261227T093137Z, 38 actions, a UHT pass) was running in the same window when I checked. I did not start a second build.
- Editor log (python3 -I orchestration/editor_log.py): 3 warnings, none from this change: LogD3D12RHI TSR 16-bit VALU (driver note); LogTemp DDEVENT minimap footprint overlaps at 5,2 (foreman_office, puzzle_clue_site) and 6,4 (smelter_hall, puzzle_controls_site). The overlaps are map-data warnings, not in the package path; I did not judge them.
- No C4458 or other new-name warning was in the logs I read.

## 6. Stepper arrows (face, hair, beard, clothes)
- DDMenuCreate.cpp 334–355 uses PickPlain(..., Always(), ...): the code always enables the arrows.
- The screenshot shows unselected arrows in the normal umber (Pick(), DeepUmber fill, Bone text). That reads as the style colour, not a disabled state.
- Not checked in an editor shot (NOT RUN). I have not changed the arrows.

## 7. NOT RUN
- Packaged build and run: the Producer packages again. Nothing here proves the purple is gone.
- Editor shot of the creation page (before/after): not taken.
- Stepper arrow state in an editor shot: not taken.
- Check of the on-screen debug lines: not touched, per the T008 note.
- The per-job name report: this file serves as the name report (the temp note asks for it under the job name); if the Producer wants a separate file, tell me the name.
- Ledger rows (agent_design/tests/run_ledger.csv, label T008): not read in this run.

## 8. Risks
- Asset Registry readiness: GetAssetByObjectPath returns invalid until the registry has finished loading. In a cooked build the registry is ready early, but a load at very early startup could still see no assets. Safer fix: call ARM.Get().WaitForCompletion() once in RegistryHas. Not added, because the brief allows one editor build and the packaged run will show whether it is needed.
- Cooking /Game/Props adds torch holder meshes to the package; they are small placeholders.

## 9. ISSUES
- Producer: package again (the job cannot package). Check the creation page: body, parts, arrows and the purple preview background. Check the log for "[DDTorchHolder] missing part" and "missing" lines from DDAssets.
- Producer: the DefaultGame.ini packaging block was already present at start; origin not confirmed.
- Systems Analyst / Producer: the Asset Registry check is the fix for the packaged load; if the packaged run still shows no body, the next step is WaitForCompletion (see Risks).
- Stepper arrows: unverified as style vs disabled; needs an editor shot (owner: QA or Producer decision).
- Minimap footprint overlap warnings (5,2 and 6,4): existing map-data warnings; owner World Designer, not this job.

FACT-FINDERS: research - Confirm that FPackageName::DoesPackageExist returns false for assets inside cooked .pak files in UE 5.8, and that IAssetRegistry::GetAssetByObjectPath is valid in a packaged build right after startup (is WaitForCompletion needed?). This decides whether the DDAssets fix is complete.

STATUS: built
OUTPUTS: Source/DelveDeeperTest/DDAssets.cpp (header 0.3); Config/DefaultGame.ini (line 11, /Game/Props); work/T008/software_report_sw-package-look.md
ISSUES: see section 9. Packaged run NOT RUN (Producer packages); stepper arrows NOT RUN.
