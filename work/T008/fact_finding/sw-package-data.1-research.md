# Report: sw-package-data research (UE 5.8 plugin staging and DirectoriesToAlwaysCook)

## Answer

Neither (a) nor (b) is verified for UE 5.8. Nothing in our files states the 5.8 rule, and no official 5.8 text was found. Packaging has not been run. Treat both as open until a packaged PC build is tested.

## Findings (with sources)

- The game's plugin build file has `RuntimeDependencies.Add("$(PluginDir)/Content/Data");` at DelveDeeperContent.Build.cs line 29. Lines 26-28 say non-asset files are not staged by default. That is the engineer's comment, not a cited source. (n4)
- The folder exists: `Plugins/DelveDeeperContent/Content/Data/watcher_lines.json` (Glob, per n4).
- Runtime reads are by name from `FPaths::ProjectPluginsDir()`: DDRules.cpp:264 and DDChest.cpp:759 (n4). DDGameStore.cpp and DDText.cpp were not checked (n4).
- Job reply `T008-sw-package-data__20261227T073825Z.json` (Grep): the change compiled for the editor target only; Shipping was not built; packaging was not run; (a) and (b) are "Unverified." It says a new `Config/DefaultGame.ini` sets `DirectoriesToAlwaysCook` for /Game/Maps, /Game/T004, /Game/T006, /Game/T007 and /Game/T008. I did not open that Config file, per the folder rule.
- Epic, Module Properties page, which the page title marks as UE 5.9 (WebFetch, my call; n1 cites the same page): RuntimeDependencies are "List of files which this module depends on at runtime. These files will be staged along with the target." The page does not say whether a listed folder stages whole. It is not 5.8.
- Forum reports, not official, not 5.8 (n2, n1):
  - Adding a plugin folder under "Additional Non-Asset Directories to Package" fails with "not in the Game's Content folder" (forum thread 2764023).
  - RunUAT BuildPlugin did not stage RuntimeDependencies, but the editor's Package Plugin flow did (forum thread 662957).
  - UE 5.3 on macOS: RuntimeDependencies were missing from the .app (forum thread 685307).
- DirectoriesToAlwaysCook, not official, from a WebSearch snippet (I did not read the page in full): the 4.26 API docs say entries are relative to the project root, may start with /Game, /Engine or a plugin name, and cook directories even when nothing references them (docs.unrealengine.com/4.26 .../DirectoriesToAlwaysCook/index.html). A forum example uses `+DirectoriesToAlwaysCook=(Path="/Game/...")` under `[/Script/UnrealEd.ProjectPackagingSettings]` (forum thread 263091/4).

## Where the notes disagreed

- n1 says the task never named "our file" and it could not check the format. n4 found the file. n1's "not verified" stands, but its missing-file point is out of date.
- n1 and n2 both cite the same staging behavior (BuildPlugin vs editor). n1 cites thread 265236 as the closest match, and admits the exact report was only in a search snippet. I did not open that thread. Treat this as one unverified forum report.
- n2 says the Build.cs RuntimeDependency approach is "most often reported to work." The only example it gives is one poster's Build.cs line, which was not shown to work on a packaged build. I agree it is unconfirmed.
- n4 says the Build.cs header "PROPOSAL, NOT RUN" looks stale, since the job reply says it compiled. I did not open the file, so this is unresolved and does not change (a) or (b).
- n4 says the job reply claims both `ls` checks passed, while its permission_denials list shows `ls` calls on the game folder were refused. Unresolved.
- n3 cites a 4.27 page for DirectoriesToAlwaysStageAsNonUFS. The URL slug is ambiguous, and I did not open it. This is a different setting anyway.

## Notes status

All four notes (n1 to n4) were present. None is missing.

## Not found

- Official UE 5.8 text on whole-folder staging for RuntimeDependencies. Searched: Epic's 5.8 release notes and packaging pages (n1, n2, n3). Epic's packaging page did not render (n2, n3).
- Official 5.8 format for DirectoriesToAlwaysCook. Only 4.26/4.27 docs and forum examples were found.
- The packaging log and the packaged Plugins folder. The job's build logs (build_20261227T074326Z.log and ..._074413Z.log) were not opened.

## Unsure (my conclusions, not stated by any source)

- A folder listed in RuntimeDependencies may or may not expand to all files under it. The Epic wording only covers listed files.
- The `DirectoriesToAlwaysCook` syntax in the job's Config matches the forum example, but it is unconfirmed for 5.8. The entries point at /Game folders. Plugin Data may need a different route, since the 4.26 docs allow a plugin-name prefix.
- A reasonable next step, if the team wants to test: package a PC build, then check the packaging log and the packaged Plugins folder for watcher_lines.json. This follows one forum post's advice. It is not verified against the docs.
