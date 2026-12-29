v1 | T008 | development-software-engineer | piece: search-and-traps (sw-locks-2) | status: needs-revision
Inputs read: work/T008/briefs/T008-sw-locks-2.md; work/T008/software_report_sw-locks.md; Tests/t008_locks_test.py; Tests/dd_moves.py (read only, not edited); Source/DelveDeeperTest/DDDemoCharacter.cpp, DDDemoInteractable.cpp, DDChest.cpp, DDDemoDirector.cpp; Saved/Screenshots/T008/t008_locks_test_results.txt (run 2).
Evidence label: EXECUTED for the build and run 2 results below; STATIC for code edits; SIMULATED for the diagnoses. Nothing here is QA-tested.

## What the brief asked
Find why E at locked chest_03 and stuck door e13 does nothing, fix it, remove the readout. Stop limit: two test runs. Both runs are used.

## Work done
1. Runtime readout (temporary, now REMOVED). It logged focus, sight-trace hit and hero position on each E press. Removed from DDDemoCharacter.cpp (helper and call). `Grep T008READOUT` in Source: zero hits.
2. Fault e13 (EXECUTED, run 1 readout): focus=none on all 12 presses. The candidate was the stuck-door marker (DDDemoInteractable_9), with no LinkedDoor, so the sight goal was the marker itself. The trace hit DDFloorDoor_10 (the door leaf), so the leaf blocked its own sight line. inSight=0.
   Fix applied (STATIC): DDDemoDirector.cpp, after the StuckDoor SpawnInteractable call (~line 501): `StuckDoor->LinkedDoor = FindFloorDoor(TEXT("e13"));` inside `if (StuckDoor)`, with a T008 comment. The Kind checks for the prompt and BreakTarget are unchanged.
   Result in run 2 (EXECUTED, results file): row 4 FAIL, blows=12 broken=False break_logged=False. The fix did NOT make the stuck door break. Whether focus now sets was not logged (readout removed before run 2). The fix is unverified and may be incomplete.
3. Fault chest_03 (SIMULATED, run 1 log): stand_in_front(chest, 150) kept the hero's side of the chest; the hero spawns outside the room, so he was placed in the void at (1050.4,5053.5), fell through the floor and respawned at spawn.
   Fix applied (STATIC): Tests/t008_locks_test.py, new `stand_inside_room(chest, 150)` places the hero 150 cm from the chest on the room-centre side (room_1_7 centre (800,5600)), facing the chest; used in row_chest_warrior and row_chest_thief. This does not touch dd_moves.py.
   Result in run 2 (EXECUTED): `stand_inside_room` PASS, hero at (901.1,5306.8), which is inside the room. Row 1 still FAIL: refused=False still_locked=True pick_job=False. Row 2 still FAIL: tries=12 failed_tries=0 opened_on_try=0. So the positioning is now right, but E at the chest still produces no refusal and no pick message. The cause is NOT yet found.

## Run 2 results (EXECUTED)
Results: Saved/Screenshots/T008/t008_locks_test_results.txt (copy in the run's shots folder). Task output: /tmp/claude-1000/-home-matth-ELVTR-AI-Dev-Course-crew-a8-freeform/16f3c8a2-a6dc-495b-afa7-de2cc961cf37/tasks/bmolmwq5w.output (EXIT=0).
- 1 warrior, locked chest: FAIL (refused=False still_locked=True pick_job=False)
- 3a warrior, locked door e45: PASS (refused=True still_shut=True)
- 4 warrior, stuck door e13: FAIL (blows=12 broken=False break_logged=False)
- 2 thief, locked chest: FAIL (tries=12 failed_tries=0 opened_on_try=0 open_action=False)
- 3b thief, locked door e45: PASS (unlocked_on_try=2 leaf_moved=True)
- END: 17 rows.
Build (EXECUTED): work/unreal_logs/build_* from the run (Result: Succeeded, EXIT=0; DDDemoCharacter.cpp and DDDemoDirector.cpp recompiled; no error lines).

## NOT RUN / open
- Why E at chest_03 does nothing even with the hero inside the room. Candidates, not checked: chest focus or its prompt gating (InitChest position/yaw, height gate |Me.Z-CandLoc.Z| >= 250), or the chest's own sight target. The readout that would show this was removed before run 2.
- Whether the e13 link fix sets focus (no readout in run 2). A readout run would need a third test run, which the brief does not allow.
- Editor popups were not checked in screenshots.
- Unrelated warnings in editor log (run 2 task output): minimap footprint overlap (foreman_office/puzzle_clue_site, smelter_hall/puzzle_controls_site); LogCharacterMovement max iterations for DDDemoCharacter_0; UDDSceneCarry no 'from_town' x4. Not touched.

## Ledger
agent_design/tests/run_ledger.csv, label prefix T008-sw-locks-2 (not checked by me; tokens nearly exhausted).

FACT-FINDERS: Development Systems Analyst - sw-locks-2 used both test runs. The e13 link fix did not make the stuck door break, and E at chest_03 gives no refusal or pick message even with the hero inside room_1_7 (901,5307). Please say what to check next, within one more run's budget, for the chest focus path (DDDemoInteractable/DDChest focus gating) and the e13 focus after the link fix. Team: Development Systems Analyst.

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-locks-2.md; Source/DelveDeeperTest/DDDemoDirector.cpp (e13 link, STATIC); Source/DelveDeeperTest/DDDemoCharacter.cpp (readout removed); Tests/t008_locks_test.py (stand_inside_room)
ISSUES: (1) e13 stuck door still does not break after the link fix; owner: development-software-engineer with Systems Analyst. (2) chest_03 E gives no refusal or pick message with the hero in the room; cause unknown; owner: development-software-engineer with Systems Analyst. (3) Both need a readout run, which exceeds this brief's two-run limit; Producer to decide a new brief. (4) Build and test evidence is run-only, not QA-verified.
