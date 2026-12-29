piece: new-game

A player who starts a second game without closing the program must get a fresh one. The QA Tester found that it keeps the last game's storeroom puzzle: in the new game the storeroom door e08 shows no prompt and can't be used, though the records say it is closed (`work/T008/qa_report_qa-old-door-1.md`, D-T008-OD1). The cause as they read it: `UDDSceneCarry::bHasStash` is never cleared.

1. Clear what `UDDSceneCarry` carries when a new game starts, and when another saved game or a backup is loaded: it must hold only what belongs to the game that is running.
2. Read the other game-instance subsystems and static values for the same fault, everything that a game leaves behind in memory: quest text, torches, the message log, chests and piles, floats, the fight, the watchers' pending night. Mend what you find in the same build. `sw-search-mend` clears the message log on load; leave that one to it.
3. A failed lock pick says "The pick snaps off in the lock. Something else will have to open it.", and the next pick still works. The rule is right and the words are wrong: "The lock holds. You can try again." Put it in the words file.

One build. One run of `Tests/t008_olddoor_e08_test.py`, which plays three games in one session and shows the fix by itself. Then load the first of the three again: its storeroom door is still open. Report in ten lines: `work/T008/software_report_sw-new-game-1.md`.

Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Other engineers have files open in the same tree: save whole edits at once, and check that your files were in the build that you test. `unreal_test.sh` waits its own turn. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
