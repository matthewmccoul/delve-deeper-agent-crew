# Report: clean packaged UE 5.8 Shipping build, Delve Deeper (inquiry-systems-homestretch-2)

## Answer

Nobody on the crew has packaged this project, and no 5.8-specific official cook setting was confirmed. Epic's pages we could reach are labelled 5.9. The settings below are UE5-general. The main risk is the plugin's data files: the code loads them from disk at runtime, and nothing we found puts them into the package. Expect a first-run failure until this is tested.

## Findings (with sources)

- Shipping is set in Project Settings > Packaging, or through File > Package Project or a Launcher profile. Shipping "disables console commands, stats, and profiling tools." Epic packaging page, via n1 and n2 (https://dev.epicgames.com/documentation/en-us/unreal-engine/packaging-your-project; labelled 5.9).
- A project-only C++ build can use the Shipping Game target. Epic build-configurations page, via n1 (https://dev.epicgames.com/documentation/unreal-engine/build-configurations-reference-for-unreal-engine?lang=en-US).
- Game Default Map must be set, or the packaged game shows a black screen. Epic packaging page, via n1.
- Only assets referenced by levels or code are cooked by default. Plugin paths such as `/PluginName/Folder` are accepted for "Additional Asset Directories to Cook" and "Directories to never cook." I fetched the Epic UProjectPackagingSettings page myself (https://dev.epicgames.com/documentation/unreal-engine/API/Developer/DeveloperToolSettings/UProjectPackagingSettings). It is labelled 5.9.
- Both "Additional Non-Asset Directories to Copy" and "...to Package" say their paths are "relative to your project Content directory." The page does not mention plugin paths. So these fields cannot point at the plugin's folder directly. I checked this myself on the same page.
- The game reads its rules and chest data from disk at runtime: `FPaths::ProjectPluginsDir()` plus the data folder, loaded with `FFileHelper::LoadFileToString`. Sources: DDRules.cpp:264-265, DDChest.cpp:759-761, DDGameStore.cpp:890, and DDText.cpp:22 in the plugin. Data lives in `Plugins/DelveDeeperContent/Content/Data` (n4, DDGameTypes.h:68, DDRules.h:2).
- A grep of the project's Source tree found no `RuntimeDependencies` in any .Build.cs or source file. The only matches are in generated Binaries `.target` files. Forum workaround (not official): add `RuntimeDependencies.Add(...)` in the plugin's .Build.cs, which the project does not appear to have (n3, forum thread 2764023).
- Test code is compiled out of Shipping. `#if !UE_BUILD_SHIPPING` guards DDTestInput.cpp:17–474 and DDMenuCreate.cpp:56, 706, 803. I confirmed these with my own grep.
- The game's code has no `WITH_EDITOR` or `WITH_EDITORONLY_DATA` guards. The grep above found none in Source. So editor-only code cannot be the cause of a Shipping compile failure here, unless the plugin source has such guards (not checked).
- The DelveDeeperTest.Build.cs lists the plugin, `DelveDeeperContent`, as a public module dependency, so the plugin is compiled code as well as content (DelveDeeperTest.Build.cs:8).
- Known first-run failure reports for brand-new 5.8 projects (not official): delete Intermediate, .vs, Saved, and the .sln, then regenerate; one user removed `r.Mobile.VirtualTextures=False` from DefaultEngine.ini (n1 and n2, forum thread 2725168, May–June 2026).
- Known NeverCook error for 5.8.1 with MetaHuman and Take Recorder (not official; Aug 2026). Probably not relevant, since this project has no MetaHuman and its plugin is custom (n2, forum thread 2741570).

## Where the notes disagreed

- n1 says the non-asset "to Package" field is Content-relative, and n3 says it rejects plugin folders. I checked the Epic page: both claims are true. n4 says "to Copy" is the usual route for runtime JSON. The Epic page says "to Copy" is also Content-relative, so that forum suggestion does not solve the plugin problem.
- n2 says the official packaging page returned almost no text. n1 quotes it. I did not re-fetch it, so this stays unresolved.
- n1 quotes a 4.26 `Build.h` forum post on which preprocessor macros are set per configuration. n1 says it is not verified for 5.8.
- n4 says a packaged build without the `DD_ANTHROPIC_API_KEY` environment variable takes a stand-in path. It is not in the cook question, and we did not check it.

## Not found

- An official 5.8 packaging or cook page. The pages we reached are labelled 5.9.
- Any packaging log, packaged-run record, or first-run failure report for this project.
- Whether `ProjectPluginsDir()` resolves to a real path inside a packaged build. Nothing we read confirms it.
- The project's Config folder and Target.cs files (not opened, by rule).
- An official statement that plugin Content JSON is not cooked or staged by default.

## Unsure (our inference, no source states it)

- Plugin JSON under Content is probably not an asset, so it is probably not cooked or staged by default. If so, a packaged build would fail on first run, with `LoadFileToString` returning false. This is the most likely first-run failure and it is untested.
- The fix is probably to stage the data folder through the plugin's .Build.cs `RuntimeDependencies`, or through DefaultPakFileRules.ini. Neither is verified for 5.8.
- The homestretch-2 reply says no packaged build exists and none has been run (n4, log `T008-inquiry-systems-homestretch-2__20261227T073022Z.json`, item 20). We did not read the Producer check it cites.

## Notes read

All four notes were present: n1, n2, n3, and n4. None is missing.
