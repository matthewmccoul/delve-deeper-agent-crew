version: 1
task: T008 (label T008-sw-package-data-2)
piece: whole-game (packaging fix, build file only)
author role: development-software-engineer
status: built (editor build succeeded; packaging not run by me)
inputs read: work/T008/briefs/T008-sw-package-data-2.md; work/T008/ temp notes (launcher hook); packaging log work/unreal_logs/package_20261227T075649Z.log (last 40 lines); game project Plugins/DelveDeeperContent/Source/DelveDeeperContent/DelveDeeperContent.Build.cs; game source DDRules.cpp, DDChest.cpp (runtime path reads, found by Grep); UnrealBuildTool ModuleRules.cs (RuntimeDependencyList.Add doc: "May include wildcards"; default stage type NonUFS)
evidence label: STATIC (inspection of files and UBT source); EXECUTED for the one editor build (log path below)

## What was wrong

The trial packaging compiled and cooked with no errors and stopped at staging. The build file listed `$(PluginDir)/Content/Data` as one runtime dependency. Unreal's copy step treated it as a single file, logged "Skip copying file ... because it doesn't exist", retried it four times, and failed the build (AutomationTool ExitCode=1). The log's last lines show `BUILD FAILED`.

## What changed (one file)

`Plugins/DelveDeeperContent/Source/DelveDeeperContent/DelveDeeperContent.Build.cs`, the `RuntimeDependencies` line (was line 29):

- was: `RuntimeDependencies.Add("$(PluginDir)/Content/Data");`
- now: `RuntimeDependencies.Add("$(PluginDir)/Content/Data/*");`

The comment above it was updated to say why (files or wildcards, not a folder). The stage type is left at the default, NonUFS, so the files are staged as loose files on disk. The loaders read them from disk with `FFileHelper::LoadFileToString` under `FPaths::ProjectPluginsDir()`, so loose files are the right kind.

Why `/*` and not a folder path or a list of names: the `ModuleRules.cs` doc comment on `RuntimeDependencyList.Add` says the path "May include wildcards". The folder holds 29 files, all `.json` or `.csv`; the `*` pattern stages every one of them and a future data file too, without a second edit. (Not checked: the exact expansion rule of the wildcard in the UAT staging step. The packaging run will show it.)

## Runtime read check (every path the game reads by name)

Grep over `Source/` for `ProjectPluginsDir`, `ProjectContentDir`, `LoadFileToString`, `DataFolder`, `kChestDataRel`:

| Where | Path read | Under Plugins/DelveDeeperContent/Content/Data? |
|---|---|---|
| DDRules.cpp:264 | `ProjectPluginsDir() + DDRulesFile::DataFolder + "/" + FileName` (DataFolder = `DelveDeeperContent/Content/Data`, DDRules.cpp:23) | yes, every rule and text file |
| DDChest.cpp:56, 759 | `ProjectPluginsDir() + kChestDataRel` (`DelveDeeperContent/Content/Data/chests.json`) | yes |
| DDGameStore.cpp:38, 904 | save files under `ProjectSavedDir()/SaveGames/DD` | no, and not meant to be: saves are written at run time, not shipped |
| DDTestInput.cpp:443 | screenshots under `ProjectSavedDir()/Screenshots/T008` | no; a test helper, not shipped data |

There is no `DDText.cpp` that reads by path (the old comment in the build file named it; no match in Source/). So all shipped data reads go through the folder `Content/Data`, and the wildcard covers all of them.

## Checks

| Check | Result | Evidence |
|---|---|---|
| Editor build accepts the build file (`orchestration/unreal_build.sh`, once) | Succeeded, EXIT=0 | EXECUTED: work/unreal_logs/build_20261227T083254Z.log |
| Packaging again | NOT RUN by me; the Producer runs it | - |

Build result: SUCCEEDED. `orchestration/unreal_build.sh` (one run, EXIT=0). Log: `work/unreal_logs/build_20261227T083254Z.log`. The log shows "Invalidating makefile for DelveDeeperTestEditor (DelveDeeperContent.Build.cs modified)", "Result: Succeeded", no error lines. So UBT accepted the new line. The editor build does not stage files; it is the packaging run that proves the wildcard.

## Open items

- NOT RUN: packaging (the Producer runs it). Its log will show whether the wildcard stages the 29 files into `Saved/StagedBuilds/Windows/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data`.
- NOT RUN: that the packaged game loads the rules and chests from that folder. Nobody has run the packaged game.
- Nothing else changed. `C:\src\a8_package` was not touched.

ISSUES: none open for this piece beyond the packaging run and the packaged-game check above; owner: Producer (packaging), QA (running the packaged game).
