version: 1
task: T008
label: T008-sw-chest-lock
piece: sw-chest-lock
author: development-software-engineer
status: needs-revision (chest still does not open in the run; build failed in a file outside this piece)
inputs read: work/T008/briefs/T008-sw-chest-lock.md; work/T008/software_report_sw-locks-2.md; temp notes in force for T008 (gdd-first, t008-walls, t008-debug-readout, t008-giant-chests, t008-hobb, t008-town-daylight, t008-job, t008-one-editor); DDChest.cpp; DDDemoCharacter.cpp (interact path, focus loop); DDDemoInteractable.cpp (DDTargetInSight, BuildActionPrompt); chests.json; floor1_map_16.json; dungeon_layout.json; DDFloorMapActor.cpp; ddsquare_layout.h; Tests/t008_locks_test.py
evidence labels: STATIC (inspection and reasoning), EXECUTED (build and test runs, logs cited)

## What this piece set out to do
Brief: "Locked chests do not answer E. Make a locked chest open: by a thief picking, by a magic key, or by breaking."

## Diagnosis (STATIC)
- E goes to `ADDDemoCharacter::Interact()`. It acts only on the current Focus. The focus loop skips any candidate that fails `DDTargetInSight`, a trace from the camera eye to the chest's box centre. If the trace hits a wall first, there is no focus, and E does nothing.
- The previous test (sw-locks-2) stood the hero at (901, 5307) inside room_1_7. chest_03 stands at (950, 5165) in the passage c_1_6 to room_1_7, south of the room's south wall (y 5250). That wall sits between hero and chest, so the chest was never focused. The chest's own action code (Pick / Break / Magic, Thief-only pick) was therefore never reached in that run. The failure was in the test's positioning, not in the chest's rules.
- Walls are treated at full reference height (wall top +410, eye +110). The sightline stops at the wall, as the temp note t008-walls requires.

## Change made this run
- `Tests/t008_locks_test.py` (project Tests folder, outside the crew folder): `ROOM_CENTRE` changed from (800, 5600) to (800, 5100), the passage centre south of room_1_7, with a comment explaining why. The hero now stands about 150 cm from chest_03 in the passage, facing it, so the chest is in sight.
- No game source file was changed in this run. `DDChest.cpp` and the other game code are as the previous run left them.
- No `chests.json` placement change. That is a World Designer decision (see ISSUES).

## Build (EXECUTED)
- `orchestration/unreal_build.sh`, log `work/unreal_logs/build_20261227T051146Z.log`, EXIT=6.
- Result: Failed (OtherCompilationError). The failing compile is `DDTalker.cpp`, not this piece: C4458 "declaration of 'Label' hides class member" (DDTalker.cpp line 171) and "declaration of 'Kind' hides class member" (line 460), both treated as errors. My piece does not touch DDTalker.cpp.
- The editor test ran against the binary that existed before this build (the failed build did not replace it), so the test result reflects the previous compiled game code plus my test-positioning change. Whether that binary holds the current DDChest.cpp is not confirmed.

## Test results (EXECUTED)
Run: `orchestration/unreal_test.sh t008_locks_test.py`, one run (background, task bto2k69x9). Log: `work/unreal_logs/test_t008_locks_test_20261227T051558Z.log` (EXIT=0 from the wrapper). Results: `Saved/Screenshots/T008/t008_locks_test_results.txt` (in the project, copy also in `work/unreal_logs/shots/test_t008_locks_test_20261227T051558Z/`).

| Row | Result | Detail |
|---|---|---|
| start_hero (warrior) | PASS | Pip, warrior, id c1 |
| stand_inside_room | PASS | chest 950,5165; hero 812.4,5105.4 (the passage, as changed) |
| 1 warrior, locked chest | FAIL | refused=False, still_locked=True, pick_job=False |
| 3a warrior, locked door e45 | PASS | refused=True, still_shut=True |
| 4 warrior, stuck door e13 | FAIL | blows=12, broken=False, break_logged=False |
| 2 thief, locked chest | FAIL | tries=12, failed_tries=0, opened_on_try=0, open_action=False |
| SCRIPT | FAIL | "DDFloorDoor: Internal Error - ObjectInstance is null!" after row 2; rows 3b and the thief's later rows did not run |

Screenshot `Saved/Screenshots/T008/row1_chest_warrior.png` (EXECUTED): the hero is in "Passage 1,6", and the prompt reads **"E Open door"** on a door ahead. The chest shows no prompt.

Reading of the result (STATIC, from the screenshot and `DDDemoCharacter.cpp` lines 624–690):
- The focus loop keeps only one candidate. Anything in the 35° view cone wins over anything outside it, then the smaller angle to the view centre wins. The door ahead is the focus, so E opens the door, and the chest is never the focus. So the sight-blocking hypothesis above is NOT confirmed. Two causes fit the picture, and this run cannot tell them apart: (a) the door is in the cone and nearer the view centre than the chest; (b) the chest fails `DDTargetInSight` (the trace from the eye hits the passage or niche wall first).
- The thief's 12 presses never reached a pick: the focus stayed on the door, so `failed_tries=0` means no pick was tried, not that picks failed.
- So the chest fix is NOT verified. No game rule was shown to be wrong, but the chest's Pick / Break / Magic path has not run in any test yet.

## Editor log (EXECUTED)
`python3 -I orchestration/editor_log.py`: 0 different warnings and errors.

## NOT RUN
- Screenshot by `orchestration/unreal_shot.sh`: refused each time ("no Unreal test window is open"). The run's own screenshots (13 files) are in `work/unreal_logs/shots/test_t008_locks_test_20261227T051558Z/`.
- Rows 3b (thief, locked door e45) and the thief's stuck-door row did not run because of the SCRIPT error.
- The fix to the stuck door e13 (`DDDemoDirector.cpp` ~line 501) is unchanged from sw-locks-2 and not verified.
- Magic key path and break path are not separately exercised beyond what the test rows cover.

## Evidence summary
- STATIC: sight-blocking diagnosis; chest action rules read from DDChest.cpp and DDDemoCharacter.cpp.
- EXECUTED: build (EXIT=6, DDTalker.cpp errors); editor log (0 warnings and errors); test run (see below).

## ISSUES
- Build broken by DDTalker.cpp (C4458 shadowed members, `Label` and `Kind`). Owner: Software Engineer, whoever owns DDTalker.cpp. Fix by renaming the locals. This blocks a clean rebuild of the game, so the current DLL may not match the source.
- Chest still does not respond to E (row 1, EXECUTED). The focus is a door ("E Open door"). Whether the chest is out of sight (placement in or behind a wall) or outranked by the door in the view cone is not yet known. The next step is a read-only trace, not a game-rule change. If the chest is out of sight, the placement in `chests.json` (chest_03, chest_04) is a World Designer decision, via the Producer. Not changed here.
- Test script crash after row 2: "DDFloorDoor: Internal Error - ObjectInstance is null!". Owner: Software Engineer (door code or the test's door handling). Not diagnosed here.
- Editor log of this run: `LogPython: dd_moves: no world for command dd.key E 0.1 (x3)`, from the E presses after the crash. Owner: Software Engineer (test). The other warnings are the same as before.
- Stuck door e13: focus=none on every press in sw-locks-2. May be the same sight-blocking mechanism. Not in my scope; unchanged.
- Editor log warnings from other runs, not touched: minimap footprint overlap for foreman_office / puzzle_clue_site and smelter_hall / puzzle_controls_site; LogCharacterMovement max iterations for DDDemoCharacter_0; UDDSceneCarry "no 'from_town'" (x4).
- FACT-FINDERS: Development Systems Analyst - In the T008 locks run (row 1, screenshot row1_chest_warrior.png), the hero stands in passage 1,6 about 150 cm from the locked chest at (950,5165), facing it, and the prompt is "E Open door", not the chest. Is the chest out of sight (its niche or the passage's east wall blocks DDTargetInSight), or is a door in the 35-degree view cone outranking it in the focus loop (DDDemoCharacter.cpp 624-690)? And the stuck door e13 has focus none on every press: same cause? Needed before the next locks run.

## Ledger
Label prefix to check: `T008-sw-chest-lock` in `agent_design/tests/run_ledger.csv`.
