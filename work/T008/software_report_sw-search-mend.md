version: 1
task: T008
piece: sw-search-mend (hidden)
author: development-software-engineer
status: built (not seen-working; the Producer marks that after review, and QA tests)
inputs read: work/T008/briefs/T008-sw-search-mend.md; work/T008/qa_report_qa-hid-1.md; work/T008/fact_finding/sw-hid-lines.1-analyst.md; work/T008/fact_finding/qa-hid-1.1-squad.md; work/T008/qa_report_qa-menu-3.md; temp notes t008-*; game source and rules.json (paths in the rows below)
evidence: STATIC for the code reading; EXECUTED for the compile and for the one editor run (logs below); SIMULATED for nothing else

Changes (game tree: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/)

1. rules.json search base 20 -> 35 (Plugins/DelveDeeperContent/Content/Data/rules.json, search block). Nothing else in the block changed. STATIC (read back). The in-game chance 21 is EXECUTED (see the run row).

2. Walk-by notice uses the same path as a search (DDSearch.cpp NoticeTick now calls Store->NoticeHidden and then SpawnStone; DDGameStore_World.cpp NoticeHidden and FindHidden, both shared with SearchHidden). The old notice roll result was discarded; that is fixed. The find path (mark place, search_found XP once via Game.HiddenFound guard, the spot's own line, the stone) is EXECUTED for a search. The walk-by roll itself is NOT RUN (it fires on its own within 4 m and was not forced in the run).

3. Gods' searching bonus (5 x DDWatchers::CheckBonusFor "searching") added to SearchHidden (DDGameStore_World.cpp) and RollSecretDoor. Trap search already had it. STATIC. The run used neutral gods (bonus 0), so the bonus is NOT RUN with a non-zero value.

4. Log line per roll against a hidden place (DDGameStore_World.cpp RollHiddenPlace, through LogEvent):
   DDEVENT search hidden=<id> chance=<n> roll=<r> via=<search|notice> character=<id>
   The brief example had no via= or character=; I added both (extension, for tests only, nothing on screen). EXECUTED: e.g. "DDEVENT search hidden=hid_01 chance=21 roll=48 via=search character=c1" (run log).

5. Message log cleared after load, new game or restored backup: DDGameStore.cpp ForgetRunningGame broadcasts new OnLogCleared (DDGameStore.h); DDDemoHUD.cpp/.h OnStoreLogCleared empties LogLines. EXECUTED: picture qa_sw_after_load shows only the Director's demo line after load (the old "You find nothing" lines are gone). The Director feed is a separate list (DDDemoDirector.cpp Messages) and was not changed; it still shows after load. See ISSUES.

6. A found stone can be used (D-HID-1): DDSearch.cpp ADDSearchStone and DDLoot.cpp ADDLootPile now call Body->SetupAttachment(RootComponent) instead of SetRootComponent(Body) (the base class root Mesh was being detached). EXECUTED: the focus sweep found DDSearchStone_0 at pitch -20; E gave "2 gold tucked away" (gold 20 -> 22).

Compile: EXECUTED. Log work/unreal_logs/build_20261227T122813Z.log: Result Succeeded, 38 actions, exit 0; no warning or error lines found by search. The DLL timestamp was not checked directly (directory access blocked).

Stale comment: DDSearch.h header updated (it said "not compiled"). Comment only.

Editor run: EXECUTED. Command orchestration/unreal_test.sh t008_sw_search_mend_test.py, exit 0. Log work/unreal_logs/test_t008_sw_search_mend_test_20261227T123634Z.log. Rows and pictures: work/unreal_logs/shots/test_t008_sw_search_mend_test_20261227T123634Z/t008_sw_search_mend_results.txt (copy of the game's Saved/Screenshots/T008 results file). Pictures: qa_sw_hid_01_found.png, qa_sw_stone_before.png, qa_sw_stone_after.png, qa_sw_after_load.png (in Saved/Screenshots/T008/ of the game project).

Run results (warrior Brann, WIS 9, INT 9, hid_01, F every 4 s):
- PASS chance on search lines = 21 (35 - 5 WIS - 4 INT - 5 difficulty; gods neutral).
- PASS found on search 3 (roll 11 <= 21); earlier misses at rolls 48 and 33 (hid_01).
- PASS XP 0 -> 10 (one find, search_found).
- PASS stone found and usable: E on DDSearchStone_0, gold +2 (20 -> 22).
- PASS save and load run; picture shows the message log cleared.
- NOT RUN loot pile: no DDLootPile in TownLevel's dungeon at this point (the script said so).
- NOT RUN walk-by notice roll (not forced); gods bonus with a non-zero god value.

Editor log (new this run, read per the rules):
- LogTemp Warning: DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)
- LogTemp Warning: DDEVENT minimap footprints overlap at 6,4 (smelter_hall, puzzle_controls_site)
- LogD3D12RHI Warning: TSR 16-bit VALU disabled on NVIDIA (driver; environment, not this code)
These are from minimap footprint code I did not change. I did not check whether they appeared before this run.

Test-harness note: in the "search 2" row, the log window also repeated the search 1 lines (log flush lag) and one line was cut at "via=". The per-search rolls are separate (12.37.13 and 12.37.17), so the chance check stands. Fix the script's log offset in a later run; not changed now.

NOT RUN list: walk-by notice roll; gods searching bonus non-zero; loot pile pickup (no pile in this run); any QA play-through; the stone's look after taking (the after picture is for QA to judge).

ISSUES:
- Director feed survives load (picture qa_sw_after_load, "Demo: Floor 1 ..." line). The brief says it is separate and not cleared; open question whether it should clear on load. Owner: Producer, to ask the lead; the team decides per the lead's note.
- Minimap footprint overlap warnings (foreman_office / puzzle_clue_site and smelter_hall / puzzle_controls_site). Owner: World Designer or whoever owns the minimap footprints.
- The loot pile was not in this run's level. Owner: QA (needs a loot pile to test item 6 for LootPile).
- FACT-FINDERS: Critical Thinking Pipeline - Should the Director's feed (ADDDemoDirector Messages, max 7) clear on new, loaded or restored games like the store message log now does? It is a design question for the team: it changes what a player sees after a load.
- Harness: log window repeat and truncated line in the test script (see Test-harness note). Owner: software engineer (this crew), a later fix.

OUTPUTS: work/T008/software_report_sw-search-mend.md; Tests/t008_sw_search_mend_test.py (game project); work/unreal_logs/test_t008_sw_search_mend_test_20261227T123634Z.log; work/unreal_logs/shots/test_t008_sw_search_mend_test_20261227T123634Z/t008_sw_search_mend_results.txt; work/unreal_logs/build_20261227T122813Z.log

STATUS: built
