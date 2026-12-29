piece: new-game

A second game in one session still gets the first game's storeroom puzzle. The Producer read the cause in the log and the code. Your start: `work/T008/software_report_sw-new-game-1.md`.

The cause. `ForgetRunningGame` clears the stash when the new game is made, and that works. But the hero is still standing in the old game's level. In the 7:25 AM Eastern run (`Saved/Logs/DelveDeeperTest.log`, or its backup): the new game is made at 12:25:29, and at 12:25:30 comes "stashed quest (65 chars) and puzzle (107 chars)". Leaving the dungeon stashes the old Director's opened puzzle, now into the new game. The next visit restores it, so the storeroom is solved and e08 has nothing to offer, while the store says it is closed. A player meets the same thing: New Game or Load in the dungeon goes through `ADDDemoGameMode::ApplyActiveCharacter`, which calls `StashDungeon` or `StashTown` (`DDDemoGameMode.cpp` 331-338). A second fault beside it: when the loaded hero stands on this same level (`Hero.Place == Here`), only the pawn is moved, and the old game's doors, chests, creatures and puzzle stay as they were.

The mend:
1. A level remembers which game it was built for: the game's id, set when the level has started and restored its state. For a level that starts before there is any game (the creation page over the town), the first game made or loaded there takes it.
2. `StashDungeon`, `StashTown`, `CarryTripToStore` and `SaveHeroPlace` write only when that id is the running game's id. Otherwise they write nothing, and say so in one log line.
3. After New Game, Load, debug load and a restored backup, if the level belongs to another game, open the right level afresh, the same one included, so that nothing of the old game is left standing. A switch between two heroes of the same game stays as it is.

One build. One run of `Tests/t008_olddoor_e08_test.py`, three games in one session, with one step added at the end: load the first game again and read that its e08 is open and that the third game's is as it was left. Report in ten lines: `work/T008/software_report_sw-new-game-2.md`.

Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Other engineers have files open in the same tree: save whole edits at once, and check that your files were in the build that you test. `unreal_test.sh` waits its own turn. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
