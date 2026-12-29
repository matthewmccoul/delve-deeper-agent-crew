piece: first start

A first-time player cannot start the game. QA filled in a valid form on the creation page and pressed Begin; no hero was made (`work/T008/qa_report_qa-menu-2.md`). The Producer read the code and the cause is there: `UDDGameStore::NewCharacter` (`DDGameStore_Play.cpp` 150) returns false when `bHasGame` is false. At start `ADDDemoGameMode::TryArrival` (`DDDemoGameMode.cpp` 199-207) opens the creation page with no game, and `DoBegin` (`DDMenuCreate.cpp` 654) never makes one. Only the New Game button does (`DDMenu.cpp` 269 and 610).

1. Begin makes a new game first when there is none, the same way the New Game button does, and then the hero. A refused form must not leave an empty game behind.
2. If Begin is refused for any reason, the page says so in words. It never just sits there.
3. Starting the game with a saved game on disk: read what happens now. From the code it looks as if the creation page opens then too, and Esc does not leave it, so a returning player cannot reach their save. Decided by the Producer for the team: with at least one saved game, the game opens on Save & Load, where New Game and Load both are; with none, it opens on the creation page.

Then one short test, by the menus' own buttons (`dd.click`, `dd.type`): start with no saved game, make a hero, Begin, stand in town with that hero. Start again with that save: Save & Load is there, Load brings the hero back. Do not delete the saved games that are on disk: move them aside for the test and put every one back after it, or use a test save folder if the store has one.

Leave a `dd.click` way to the DEX and INT "+" and a `dd.type` that replaces the name out of this job, unless you need them. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Report: `work/T008/software_report_sw-first-start.md`. Other engineers have files open in the same tree: save whole edits at once, and check that your files were in the build that you test. `unreal_test.sh` waits its own turn for the editor. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
