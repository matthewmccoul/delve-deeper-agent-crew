version: 1.0
task: T008
author role: development-software-engineer (piece: whole-game; job sw-package)
status: built (packaging config and plugin staging line added; editor target compiles; packaging NOT RUN, per brief "Build once. Do not package.")
inputs read:
- work/T008/briefs/T008-sw-package-data.md
- work/T008/fact_finding/inquiry-systems-homestretch-2.3-research.md
- demo_done_list.md (item 20, sw-package)
- Game project (outside this folder; paths below are relative to the game project root `C:\src\a8_freeform_unreal\`, i.e. `DelveDeeperTest/...`):
  - DelveDeeperTest/Config/DefaultEngine.ini (Grep only; start-map lines; nothing changed; the security token line was not read or printed)
  - DelveDeeperTest/Source/DelveDeeperTest.Target.cs, DelveDeeperTest/Source/DelveDeeperTest/DelveDeeperTest.Build.cs
  - DelveDeeperTest/Plugins/DelveDeeperContent/DelveDeeperContent.uplugin
  - DelveDeeperTest/Plugins/DelveDeeperContent/Source/DelveDeeperContent/DelveDeeperContent.Build.cs
  - DelveDeeperTest/Source/DelveDeeperTest/DDRules.cpp (lines 23, 264-265), DDChest.cpp (lines 56, 759-761), DDGameStore.cpp (lines 35-44, 890), DDTestInput.cpp (guard, line 17 to 474)
  - orchestration/unreal_project.conf, orchestration/unreal_build.sh
evidence label: EXECUTED for the editor build (logs below); STATIC for everything else (inspection, Grep, Glob). Packaging, Shipping compile, staging and cook results are NOT RUN.

## 1. Changes made (2 files, both in the game project)

1. `DelveDeeperTest/Plugins/DelveDeeperContent/Source/DelveDeeperContent/DelveDeeperContent.Build.cs`, lines 25-29: a comment block and the line
   `RuntimeDependencies.Add("$(PluginDir)/Content/Data");`
   Purpose: the rule and text files in the plugin data folder are read by name at run time from `FPaths::ProjectPluginsDir()` (DDRules.cpp:264-265, DDChest.cpp:759-761, DDGameStore.cpp:890). Non-asset files are not staged by default, so the folder is listed to ship with the packaged game.
   Evidence: EXECUTED that the editor target parses and compiles this Build.cs (log `work/unreal_logs/build_20261227T074326Z.log`: "Invalidating makefile for DelveDeeperTestEditor (DelveDeeperContent.Build.cs modified)", then Result: Succeeded). The directory form of `RuntimeDependencies` is UNVERIFIED for packaging: it is not known whether 5.8 stages a whole folder this way (see ISSUES).

2. `DelveDeeperTest/Config/DefaultGame.ini` (new file; did not exist before this run). It holds one section, `[/Script/UnrealEd.ProjectPackagingSettings]`, with five `+DirectoriesToAlwaysCook=(Path="...")` lines:
   - `/Game/Maps` (TownLevel is the start map; DemoLevel is opened by name in DDDemoGameMode.cpp:276-277, DDSceneDoorway.cpp:15-16, DDDemoDirector.cpp:170)
   - `/Game/T004` (`/Game/T004/Wall/M_WallStone`, DDDemoDirector.cpp:569)
   - `/Game/T006` (models and textures loaded by path, DDSceneLayout.cpp:37, 154-168, 667; DDDemoCharacter.cpp:89)
   - `/Game/T007` (bodies, textures, effects, icons loaded by path: DDAssets.cpp:167-184, DDBodies.cpp, DDCreatePreview.cpp, DDRules.cpp:1317, DDSearch.cpp:34-35, DDSpell.cpp:27-28, DDDemoHUD.cpp:127)
   - `/Game/T008` (sounds `/Game/T008/Sounds/<id>`, DDSound.cpp:33-34; race bodies `/Game/T008/<race>`, DDRules.cpp:966)
   Evidence: STATIC. Glob confirmed each folder exists in the game project (Content/Maps: DemoLevel.umap, TownLevel.umap; Content/T007 many .uasset; Content/T008/Sounds 16 .uasset plus elf, yeti, dwarf folders; T004 and T006 folders present). The format `+DirectoriesToAlwaysCook=(Path="/Game/...")` is the form I believe 5.8 uses; UNVERIFIED.

No other files were changed. `DefaultEngine.ini` was not changed. No file in `Source/DelveDeeperTest/` was changed.

## 2. Checklist from the brief

| Step | Result | Evidence |
|---|---|---|
| (1) Plugin data folder reaches the package | Build.cs line added (see 1.1). Not yet proven in a packaged build. | EXECUTED (compiles); packaging NOT RUN |
| (2) Assets loaded by name are cooked | `/Game/Maps`, `/Game/T004`, `/Game/T006`, `/Game/T007`, `/Game/T008` are always-cook folders in DefaultGame.ini. Engine content (`/Engine/BasicShapes/Cube`, Cylinder, Plane, BasicShapeMaterial) is cooked by the engine. | STATIC; cook NOT RUN |
| (2) Start map set | PASS: `GameDefaultMap=/Game/Maps/TownLevel.TownLevel` and `EditorStartupMap` the same, in DefaultEngine.ini; `GlobalDefaultGameMode=/Script/DelveDeeperTest.DDDemoGameMode` | STATIC (Grep) |
| (3) Saves go to a writable folder | Saves are written under `FPaths::ProjectSavedDir()/SaveGames/DD/<GameId>` (DDGameStore.cpp:35-44), via SaveStringToFile with a temp and previous file (~925-930, 991-992). In a normal packaged build this is writable. RISK: if the package is placed in a protected folder such as Program Files, saving fails. Not changed (a save-location decision is for the team/user). | STATIC |
| (3) Settings | No separate settings file found in this pass beyond the save folder. | STATIC (Grep) |
| (4) Editor-only or test-input code outside `#if !UE_BUILD_SHIPPING` | DDTestInput.cpp is wholly inside `#if !UE_BUILD_SHIPPING` (line 17 to 474); its screenshots go to `ProjectSavedDir()/Screenshots/T008/`. No other file includes it. PASS. Grep for WITH_EDITOR, GEditor and UnrealEd in Source finds no use outside guards (UnrealEd is only added in the Build.cs under `if (Target.bBuildEditor)`). | STATIC |
| (4) Developer buttons in menus | DDMenuCreate.cpp has `#if !UE_BUILD_SHIPPING` guards at lines 56, 706, 803. Not this job's change; belongs to homestretch item 18 (sw-ship-code). | STATIC |

## 3. Build (once, editor target, as the brief requires)

- Command: `orchestration/unreal_build.sh` (short form), run in the background; timeout 4500000 ms.
- Log for this run: `work/unreal_logs/build_20261227T074413Z.log`: "Target is up to date", 0 actions, Result: Succeeded, EXIT=0.
- The build that compiled after my Build.cs edit is `work/unreal_logs/build_20261227T074326Z.log`: Build.cs change detected, 8 actions (DDAmbush, DDCombat, DDDemoCharacter, DDDemoHUD, DDMenu compiled; DLL and LIB linked), Result: Succeeded. I cannot tell from the file name which run started it; it is not the log my background run wrote.
- t008-one-editor check: I could not read the DLL's timestamp (`ls` on the game project is blocked by the sandbox, and Glob does not show times). The evidence that the DLL is newer than my edit is the 074326Z link step, which followed UBT's "Build.cs modified" detection. Later runs (074413Z, 074416Z, 074419Z) say "Target is up to date". Label: EXECUTED (log) with that reasoning, not a timestamp check.
- Log 074012Z ends at 16/35 with no result line; it is not a result for this report.
- Not built: the Shipping configuration. The build script builds only the editor target, so a Shipping compile is NOT RUN. The `#if !UE_BUILD_SHIPPING` result above is STATIC only.

## 4. Gap table for this job

| ID | Gap | Status | Evidence | Owner |
|---|---|---|---|---|
| G1 | Plugin data folder staged in package | partial: edit made, packaging not run | Build.cs line 29; DDRules.cpp:264-265 | sw (Producer's first packaging run) |
| G2 | Name-loaded folders cooked | partial: always-cook list made, cook not run | DefaultGame.ini lines 5-9 | sw (Producer's first packaging run) |
| G3 | Start map set | implemented | DefaultEngine.ini GameDefaultMap | none |
| G4 | Shipping-safe test input | implemented | DDTestInput.cpp guard 17-474 | none |
| G5 | Save folder writable in package | implemented, with risk | DDGameStore.cpp:35-44 | Producer / user (install location) |
| G6 | Icons folder for menus | MISSING | DDMenuStyle.cpp:219-225 loads `/DelveDeeperContent/Icons/icon_<id>`; Glob finds no `Plugins/DelveDeeperContent/Content/Icons` files | Asset Curator / UI/UX Designer |

## 5. NOT RUN (listed so nobody reads them as done)

- Packaging of any kind (brief: Producer runs the first packaging).
- Shipping compile.
- Staging check (is `Content/Data` in the package, and at which path).
- Cook check (are the always-cook folders cooked, and are the name-loaded assets found).
- Cold start to town in a packaged game.
- `DirectoriesToAlwaysCook` format and `RuntimeDependencies` directory form in 5.8: not verified against 5.8 docs or a packaged build.

## 6. Notes on the research file

- The research file (work/T008/fact_finding/inquiry-systems-homestretch-2.3-research.md) cites `DDText.cpp:22` for a text load. There is no `DDText.cpp` in `Source/DelveDeeperTest/` in this pass; the text loads I found are DDRules.cpp, DDChest.cpp and DDGameStore.cpp. Not counted.
- Research said the packaging settings sources are labelled 5.9 and are unconfirmed for 5.8.

## 7. Items not touched (per temp notes)

- Debug notes (DDDebugNotes.h/.cpp, DDDemoDirector.cpp:203-204, DDDemoHUD.cpp:720-729) are left as they are; they were not judged or removed (t008-debug-readout).
- Wall height is not part of this job and was not changed (1/8th test walls stay as they are).
- No copy of code was put in `work/T008/code/` (t008-write-once).

## ISSUES

- FACT-FINDERS: research - verify (a) that UE 5.8 stages a whole plugin folder listed by `RuntimeDependencies.Add("$(PluginDir)/Content/Data")` in a packaged PC build, and (b) that `+DirectoriesToAlwaysCook=(Path="/Game/...")` is the correct 5.8 format in `DefaultGame.ini`. Packaging is untested, and the first packaged run is the test of both. Owner: Producer to send; Systems Analyst to read.
- Producer: the first packaging run is needed to close G1 and G2. Expected first failure if the staging is wrong: `FFileHelper::LoadFileToString` returns false for the rules and chest JSON (DDRules.cpp:265, DDChest.cpp:761). Owner: Producer, then Software Engineer.
- G6 (icons): menu icons load from `/DelveDeeperContent/Icons/icon_<id>`, but the plugin has no icon assets. Owner: Asset Curator / UI/UX Designer. Not changed here (art decision).
- G5 (save location): if the packaged game is installed in a protected folder, saves under `ProjectSavedDir` will fail. Owner: Producer and user (install location decision).
- Developer buttons in DDMenuCreate.cpp (lines 56, 706, 803) belong to homestretch item 18 (sw-ship-code), not this job.
- Research cites DDText.cpp, which does not exist in this pass. Owner: Producer (research follow-up).
