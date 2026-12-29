version: 1
task: T008
author role: development-software-engineer (piece: search-and-traps, brief work/T008/briefs/T008-sw-traps.md)
status: needs-revision (built; not seen working)
inputs read: work/T008/briefs/T008-sw-traps.md; work/T008/design/places.md (sections 2, 4, 6); work/T008/design/floor.json (grep); Tests/dd_moves.py; Tests/t008_fallen_test.py; Tests/t008_chest_test.py; the Source and data files listed below; temporary notes t008-*.md
evidence label: EXECUTED for the build and for two test runs (logs and results listed below); STATIC for all code reading and data edits; SIMULATED for the design reasoning.

## What was built (code and data)
1. traps.json: trap_pit_01 (pit, pos [6500,1400,0], difficulty notice 3 / disarm 3 / resist 2, 1d6 damage, drop_cm 60, resist_each_hit false) and trap_dart_01 (dart_volley, pos [4650,2400,0], same difficulty, 2 darts of 1d4, resist_each_hit true). Both PROPOSAL.
2. DDTraps.cpp / DDTraps.h: SetKind; pit and dart mouths (pit: flat slab over the plate; dart: wall mouth, shake only); PlayTriggerEffects per kind; DropHeroToEdge for the pit; ResistsEachHit() getter (fixes a C2248 access error); RollSearch and NoticedPlateNear used by F and E.
3. DDGameStore_World.cpp / DDGameStore.h: SpringTrap damage per kind (gust keeps the flat fail damage; darts roll per hit with their own resist roll); CanPick(); door-lock pick branch refuses non-pickers with words.json chest_cannot_pick.
4. DDRules.cpp / DDGameTypes.h / rules.json: traps damage, resist_each_hit, drop_cm; class can_pick (Thief true, Warrior and Mage false).
5. DDChest.cpp / DDDemoDirector.cpp: a non-picker gets one plain sentence at the start of Pick, no timed job.
6. words.json: chest_cannot_pick added.
7. hidden.json: hid_17 (e54, loose_stone, gold 3, d2), hid_18 (e131, rubble_heap, con_potion, d3), hid_19 (e133, floor_gap, gold 5, d3), hid_20 (e148, loose_stone, wpn_knife, d2). found_line is a placeholder for the Narrative Designer.

## Evidence
- Build: work/unreal_logs/build_20261225T142341Z.log, "Result: Succeeded", EXIT=0. The log says "Target is up to date", so it reused a prior compile; it is NOT proof that the latest edits compiled. A fresh build is still needed (NOT RUN as a fresh compile).
- Test run 1 and 2 (Tests/dd_traps_test.py): Saved/Screenshots/T008/dd_traps_test_results.txt (the file now shows the second run). The warrior and thief heroes started; the warrior reached the dungeon; the script found 3 DDTrapPlate actors but matched neither trap id nor the plate positions, so every set-off and find step is NOT RUN. The GetTrapId call and the location match did not connect in those runs.
- Test run 3 (after the location fallback in plate_for) was started and was stopped at the background time limit before it wrote its results; the results file still shows run 2. NOT RUN.
- Editor log (python3 -I orchestration/editor_log.py, Saved/Logs/DelveDeeperTest_2.log): 3 warnings, none from this piece's code as a failure. Two are "DDEVENT minimap footprints overlap" (foreman_office / puzzle_clue_site; smelter_hall / puzzle_controls_site), which belong to the world and not to traps. The TSR driver warning is a driver notice.
- Pictures: none taken of a trap. NOT RUN.

## NOT RUN (and why)
- Setting off the pit and the dart volley: not reached (plates not matched).
- Finding a trap by search (F) and disarming it (E): not reached.
- Pick at chest_03 with a Warrior and a Thief: the lock step is not in dd_traps_test.py. NOT RUN. The pick rule is STATIC only.
- The four secret rooms: NOT RUN (no test; data rows only).
- The pit drop and the dart damage numbers: NOT RUN; STATIC only.

## Review (STATIC)
- The pit drop: DropCm 60 is clamped to the floor plus the capsule half height, so at floor level no fall is visible. Recorded as an ISSUE for the Systems Designer.
- Darts: each dart has its own resist roll inside SpringTrap. A resisted dart does no damage. The torch goes out whenever a dart trap springs, because the store does not report the hit count.
- Pit resist: the brief gives no pit resist rule. The pit keeps the gust's single pre-resist (torch only). Systems Designer to confirm.
- Non-pickers: one sentence, no roll; magic key, spell and breaking remain.
- Stepping on a plate sets it off (sprung and inert), so set-off and find-and-disarm need separate plates or separate games. A new game may not reset the trap arrays (not read; DDGameStore_World.cpp new_game path is unread). The test does not rely on it.
- Shared files were edited with small edits; another engineer's edits on DDChest.cpp and DDTraps.cpp were kept.

## Gaps in Tests/dd_moves.py
- It has no moves for triggering a trap, searching with F, disarming with E, or picking a lock with R then E. Its find_all helper gave the plates, but the GetTrapId call did not match in the first runs. The gap is reported here; the moves belong to the Software Engineer or whoever owns dd_moves.py.

## Ledger
- agent_design/tests/run_ledger.csv, label prefix T008 (two runs of dd_traps_test.py, one stopped).

## ISSUES
- Software Engineer (me, next step): fresh build; fix the plate match (print the raw GetTrapId value once); re-run dd_traps_test.py; take the set-off, found and disarmed pictures; add the lock step (Warrior and Thief at chest_03).
- Producer: the test needs the editor window time; run 3 was stopped in the queue.
- FACT-FINDERS: Systems Designer - the pit has no resist rule in the brief (it uses the gust's single pre-resist), and a drop of 60 cm is clamped to the floor so no fall is visible. Which rule do you want, and how far should the pit drop?
- Narrative Designer: four placeholder found lines in hidden.json (hid_17 to hid_20).
- World Designer: the dart footprint (x 4450-5150, y 2050-2750) is an assumption in places.md section 2.
- dd_moves.py owner: no trap, search, disarm or pick moves (see above).
