piece: saving

**A game saved in the dungeon loads into the town when it is loaded from the start page, and the save is then overwritten with the town.** The player loses their place. Find the cause and mend it.

**What was seen (the packaged game built at 10:22 AM Eastern today, run at 12:31 PM):**
- The save: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/WinSave/DD/20261227-122410-3DA3BD/autosave`: Ada, `"place": 1` (dungeon), position 6376, 5432, 2, yaw 81.9, bandits allied. Keep this folder as it is; work on a copy.
- The game was started fresh with only that save. It opened Save & Load, "Load autosave" was pressed, then Yes. Fifteen seconds later Ada stood in the town square. Pictures: `/mnt/c/src/a8_package/shots/load_fault_1231/` (win_1 to win_4).
- The autosave then said `"place": 0`, position 0, -500, 0, yaw 90. That is the town's default spawn, exactly.
- In the editor, `t008_qa_win_save_test.py` loaded the same save correctly, but that hero was already in the dungeon with a game running. The start page is what differs.

**What I read in the code, as a lead and not as the answer.** `ADDDemoGameMode::ApplyActiveCharacter` (DDDemoGameMode.cpp ~291) should travel to the dungeon after 0.6 seconds. But 0, -500, 0 is what `TryArrival` (~160-250) writes: `TryPlaceArrival` with the town's default spawn, then `SaveHeroPlace`. So it looks as if `TryArrival` ran in the town after the load, when a game was running and the hero's place was the dungeon. I have not found why it was still running, nor why the travel did not show. The menu pauses the game (DDMenu.cpp 348, 409), and timers stand still while it is paused.

**What must be true after the mend:**
1. Start with no running game, load a dungeon save from the start page: the hero stands in the dungeon at the saved place and facing, and the autosave keeps it.
2. The same for a town save: town, at its saved place.
3. No arrival code ever writes the town's default spawn over a loaded hero's place.
4. A new game from the start page still begins in the town square.

**Test** 1, 2 and 4 in the editor from the real start page, the way a player does it: no running game, the page open, press the buttons (`m.click`). The harness may load or make a hero by itself; make sure it does not here. Read the autosave after each. One picture of the hero in the dungeon after step 1. I will then check it in the packaged game with Ada's save.

sw-afflictions-2 is working in the same tree (DDDemoHUD.cpp, DDGameStore_World.cpp, Tests/dd_moves.py): keep out of those files if you can, and read before you write if you can't. Builds and tests take turns by themselves. Write `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/software_report_sw-load-place.md`, at most 15 lines, with the cause, and end with the STATUS line. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
