piece: whole-game

Get the game ready to be packaged (item 20 of `demo_done_list.md`, in the crew folder). Read `work/T008/fact_finding/inquiry-systems-homestretch-2.3-research.md` first.

The likely first failure: the game loads its rules from loose files in `Plugins/DelveDeeperContent/Content/Data` (DDRules.cpp 264, DDChest.cpp 759, DDGameStore.cpp 890, DDText.cpp 22), and nothing puts that folder into a package.
1. Make the package carry that folder where `FPaths::ProjectPluginsDir()` finds it, for example with `RuntimeDependencies` in the plugin's `.Build.cs`.
2. Check that anything the code loads by name (maps, models, textures, sounds, from C++ or from the data files) will be cooked, and add the folders to the packaging settings if not. Check that the game's start map is set.
3. Check that saves and settings go to a folder a packaged game may write to.
4. Look for code outside `#if !UE_BUILD_SHIPPING` that needs the editor or the test input.

`Config/DefaultEngine.ini` holds a SecurityToken: never repeat it, in a reply or a file. Change it only with small Edits.

Build once. Do not package: the Producer runs the first packaging as soon as this is in. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
