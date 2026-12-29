piece: hidden

Four small changes to searching, decided for the team (`packets/crew-decisions.md`, last entry). The Systems Designer's reasons are in the `result` of `agent_design/tests/logs/T008-inquiry-search-rate__20261227T110645Z.json`; the Systems Analyst's reading of the code is `fact_finding/sw-hid-lines.1-analyst.md`.

1. `rules.json` "search": base 20 becomes 35. Nothing else in that block changes.
2. `DDSearch.cpp` 375 throws away the result of `RollNotice`. When it succeeds, do what a successful search does: mark the place, give `search_found` XP once, say its own line, show the stone. One shared path for both, not a copy.
3. `SearchHidden` (`DDGameStore_World.cpp` 1321) and `RollSecretDoor` (1428) add the gods' "searching" bonus the way `RollTrapSearch` does.
4. A log line for each roll against a hidden place: the spot, the chance and the roll. For tests only, never on screen.

5. Not about searching, but small and in the same files: after a load or a restored backup the message log still shows lines from after it ("The dark takes you", "body lies at the healer's") though the hero is alive (`work/T008/qa_report_qa-menu-3.md`). A load or a restore clears the message log.

6. A found stone cannot be used: E never reaches it (D-HID-1, `work/T008/qa_report_qa-hid-1.md`). `ADDSearchStone` replaces the root part it inherits from `ADDDemoInteractable` (DDSearch.cpp 141), and the old part is left at the world origin, so the aim point lies some 23 m away. `ADDLootPile` does the same (DDLoot.cpp 82), so what a dead creature drops may be out of reach too. Keep the inherited root in both and hang the new parts on it. If `fact_finding/qa-hid-1.1-squad.md` is there, it names any other class with the same fault: mend those too. Check: the hero aims at the stone, presses E and has 2 gold more; the hero aims at a dead creature's loot, presses E and has it.

Then one short run: a warrior with WIS 9 and INT 9 by hid_01 presses F once every 4 seconds until a find or 25 searches; the log shows a chance of 21. For the walk-by find, a way for tests to force the roll is fine. `Tests/t008_qa_hid_1_test.py` may be there to start from. Report in ten lines: `work/T008/software_report_sw-search-mend.md`.

Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Other engineers have files open in the same tree: save whole edits at once, and check that your files were in the build that you test. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
