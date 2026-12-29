version: 2 (supersedes the earlier report of this piece)
task: T008
author role: development-software-engineer (piece: search-and-traps, brief work/T008/briefs/T008-sw-traps.md)
status: needs-revision
inputs read: work/T008/briefs/T008-sw-traps.md; work/T008/design/places.md (sections 2, 4, 6); work/T008/design/floor.json; GDD 02 (Systems, Encounter Choices: Search, Traps, Doors) and 04 (Saving); Source/DelveDeeperTest/DDTraps.cpp/.h, DDRules.cpp, DDGameStore_World.cpp, DDChest.cpp, DDDemoDirector.cpp; Plugins/DelveDeeperContent/Content/Data/traps.json, rules.json, hidden.json, words.json; Tests/dd_moves.py (read only); Tests/dd_traps_test.py (mine); Saved/Screenshots/T008/dd_traps_test_results.txt; Saved/Screenshots/T008/t008_disarm_test_results.txt (another engineer's); one picture (found_trap_pit_01.png).
evidence labels: STATIC (code and data read), EXECUTED (build and one editor run, logs below), SIMULATED (the explanations marked as such). Nothing here is "tested": QA tests.

## What was built (STATIC)
- traps.json: trap_pit_01 (type pit, pos [6500,1400,0], plate 90 cm, difficulty notice 3, disarm 3, resist 2, damage 1d6, drop 60 cm, status PROPOSAL); trap_dart_01 (type dart_volley, pos [4650,2400,0], same difficulty, damage 2d4 with each hit resisted by its own roll, status PROPOSAL). trap_02 (gust) unchanged.
- DDTraps.cpp: SetKind per kind; pit: DropHeroToEdge (pawn moved beyond the plate edge; Z clamped to floor); dart: mouth "trap_dart" on the wall side, shake only; pit: mouth "trap_pit", drop, shake. Found traps are shown with the gust's plate and edge strips and a mouth model.
- DDGameStore_World.cpp SpringTrap: per-kind damage (dice from traps.json, each dart hit gets its own resist roll). CanPick: Class->bCanPick. Door-lock branch: a non-picker gets chest_cannot_pick and no roll.
- rules.json: can_pick true for Thief only (warrior, mage false). DDRules.cpp reads it (GetBool) and the traps damage/resist_each_hit/drop_cm fields.
- DDChest.cpp (Pick action) and DDDemoDirector.cpp (StartPick): non-pickers get the one sentence (words.json chest_cannot_pick: "You have not been trained to pick locks.") before any timed job starts. A failed pick can be tried again (no lock-out in code).
- hidden.json: hid_17 (e54, loose stone, gold 3), hid_18 (e131, rubble heap, con_potion), hid_19 (e133, floor gap, gold 5), hid_20 (e148, loose stone, wpn_knife). found_line for each is a placeholder: "[placeholder: found line for hid_NN, Narrative Designer to write]".

## Build (EXECUTED)
- `orchestration/unreal_build.sh`: log work/unreal_logs/build_20261225T170647Z.log. A full compile (36 steps, including DDTraps.cpp and DDSearch.cpp); Result: Succeeded; EXIT=0. This replaces the earlier "up to date" build at 14:23 UTC, which compiled nothing new.

## Test run (EXECUTED)
- `orchestration/unreal_test.sh dd_traps_test.py`; rows: Saved/Screenshots/T008/dd_traps_test_results.txt (24 rows; summary FAIL).
- Warrior (game 20261225-114145-F00182): set-off trap_pit_01 PASS (IsTrapSprung=True); set-off trap_dart_01 PASS (True). Both traps spring.
- Thief (game 20261225-114203-4EBC4F): pit noticed after 1 search press (PASS); disarm trap_pit_01 FAIL (IsTrapDisarmed=False). The diag rows show the pit sprung after the disarm (thief-end: sprung=True), which fits a failed disarm roll, since a failed disarm springs the trap (SIMULATED from the code: TryDisarmTrap; the E key reaching Interact is consistent with this but not separately logged).
- Dart: find FAIL after 45 presses. Cause found by the new diagnostic: the dart was ALREADY SPRUNG when the thief's game started (diag-thief-start: trap_dart_01 sprung=True; trap_pit_01 sprung=False). A sprung plate is not armed, so RollNoticeFromSearch cannot notice it. So the search chance is not the cause of this failure.
- Lock step: NOT RUN (not written; no chest-action helper in dd_moves.py).
- Summary row: FAIL rows = disarm-trap_pit_01, find-trap_dart_01; NOT RUN = lock-warrior, lock-thief.

## Picture (EXECUTED, looked at once)
- found_trap_pit_01.png (thief, pit room "Collapsed gallery"): the hero faces a wall; the trap is NOT visible in the picture. The message log shows three lines "The trap goes off. A blast of grit and stale air hits you full in the face." These are the shared gust wording (see open item 2). The other five pictures are saved but NOT looked at.

## Findings and open items
1. OPEN, possible game bug (Software Engineer, store owner): a new game (thief) starts with trap_dart_01 already sprung, while trap_pit_01 is reset. Trap state is saved per game (TrapsSprung/TrapsDisarmed); the new_game reset path was not read. Cause not known. Owner: store owner; to check the new_game path first.
2. OPEN (mine): the shared LogEvent and message text say "effect=gust puts out the equipped torch" and "the trap goes off ... blast of grit and stale air" for every trap kind. The pit and the darts need their own text. Not fixed in this round; owner: me, next round, with words from the Narrative Designer.
3. OPEN, design (PROPOSAL, FACT-FINDERS Systems Designer): the brief gives no pit resist rule, so the pit keeps the gust's single pre-resist. Drop: DropCm 60 is clamped to the floor, so no visible fall; the drop feel needs the Systems Designer.
4. Dart torch: a dart trap always puts the torch out (the store does not report a hit count), because darts skip the pre-resist. Design choice, to report.
5. Disarm chance for a thief is about 34% at average Dex (35 + 7*DexMod - 15), and a failed disarm springs the trap, so each game gets one disarm try. The other engineer's t008_disarm_test.py rows (6 dart disarm FAILs; repeated thief sections in the same editor session) fit this. Not confirmed as a bug; not my script's result.
6. dd_moves.py has no trap, search, disarm or pick moves (owner: Producer / Tests owner).
7. Secret rows hid_17-20 use placeholder found lines (Narrative Designer). hidden.json top-level task/author still T007.
8. Editor log: no DDEVENT trap or search lines found in Saved/Logs/DelveDeeperTest.log for this run; the log was not read as proof (EXECUTED evidence is the results file and the build log). Earlier minimap overlap warnings (5,2 and 6,4) belong to World/UI.
9. World Designer to check the dart footprint (x 4450-5150, y 2050-2750; places.md section 2 ASSUMPTION).

## NOT RUN
- Lock pick with a Warrior (expect chest_cannot_pick) and with a Thief (retry on failure): not written and not run.
- Pictures for sprung_trap_dart_01, found_trap_dart_01, disarmed_trap_pit_01, sprung_trap_pit_01: saved, not looked at.
- Secret doors e54, e131, e133, e148: not walked.
- Door-pick sentence via the director: not run.

## Ledger
- agent_design/tests/run_ledger.csv: label prefix T008 (sw-traps and dd_traps_test rows).

## Next
- Fix item 2 (own text per kind) and the test's lock step; find the new_game trap reset; re-run dd_traps_test.py once; look at each picture before claiming it.

STATUS: needs-revision
OUTPUTS: work/T008/software_report.md; Tests/dd_traps_test.py; Saved/Screenshots/T008/dd_traps_test_results.txt; work/unreal_logs/build_20261225T170647Z.log; Saved/Screenshots/T008/{sprung,found,disarmed}_trap_*.png (saved; one looked at)
ISSUES:
- New-game trap state: trap_dart_01 already sprung at a new thief game start (owner: Software Engineer, store; check new_game reset).
- Shared gust wording on pit and dart events and messages (owner: Software Engineer, next round).
- Pit resist rule and drop feel (FACT-FINDERS: Systems Designer - the brief gives no pit resist rule, the pit uses the gust's single pre-resist; DropCm 60 is clamped to the floor, so no fall is visible; what should the pit feel like?).
- Lock pick step not written or run (owner: Software Engineer, next round).
- dd_moves.py has no trap, search, disarm or pick moves (owner: Producer / Tests owner).
- hid_17-20 placeholder found lines; hidden.json top-level task/author still T007 (owner: Narrative Designer; Software Engineer).
- World Designer to check the dart footprint (places.md section 2 assumption).
- Another engineer's t008_disarm_test.py ran in the same editor session and repeated thief sections (owner: Producer to confirm).
- Editor log minimap footprint overlap warnings (5,2 and 6,4): World/UI, not this piece.
