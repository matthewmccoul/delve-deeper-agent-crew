piece: saving

**The packaged game has no dungeon in it.** `DemoLevel` was not cooked, so the packaged game cannot open the dungeon. This job comes before everything else: two small edits and one build.

**What was seen (the package built at 1:17 PM Eastern today, with the mend from sw-load-place in it):**
- `DemoLevel` appears nowhere in the package's file lists (Manifest_UFSFiles_Win64.txt, FinalCopyWin64_UFSFiles.txt, IoStoreCommands.txt, in `/mnt/c/Users/matth/AppData/Roaming/Unreal Engine/AutomationTool/Logs/C+Program+Files+Epic+Games+UE_5.8/`). `TownLevel` does. The source copy, `/mnt/c/src/a8_package/DelveDeeperTest/Content/Maps/`, has both.
- `Config/DefaultGame.ini` lists `/Game/Maps` under `DirectoriesToAlwaysCook`, and its comment says that this brings in DemoLevel. It did not.
- Ada's dungeon save still puts her in the town (pictures: `/mnt/c/src/a8_package/shots/load_check_1323/`), now at another spot, and her save keeps the right place.
- My reading, not proven: the travel asks for DemoLevel, Unreal cannot find it and opens the default map, TownLevel, again. That fresh town then ran its arrival step with a game running, which wrote the town over the save. It fits all that was seen, and it is why the editor never showed the fault. The Critical Thinking Pipeline had found that the first explanation does not hold on a fresh start: `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sw-load-place.1-ctp.md`.

**Do this:**
1. Make the package cook both maps by name. The usual way is `MapsToCook` in the same section of `Config/DefaultGame.ini`, one line for `/Game/Maps/DemoLevel` and one for `/Game/Maps/TownLevel`. Check the exact form against the engine's own source or config files (`ProjectPackagingSettings.h`), and correct the comment that is wrong.
2. Keep the guard from sw-load-place in `DDDemoGameMode.cpp`: it kept the save whole when the travel failed. If the travel fails, an error line in the log is enough.
3. Look once through the code for anything else that is opened or loaded by name and lies outside the folders on the always-cook list, and add what is missing.
4. In `DDDemoHUD.cpp` ~989 the message log hides the speaker tags "Demo" and "Log" from the player. Hide "Info" in the same way. (sw-afflictions-2 has finished its edit in that file; read it before you write.)
5. Build. No editor test is needed for 1: I make the package and check in it, with Ada's save, that the dungeon opens and that E at the descent wins.

Write `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/software_report_sw-dungeon-in-package.md`, at most 12 lines, and end with the STATUS line. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
