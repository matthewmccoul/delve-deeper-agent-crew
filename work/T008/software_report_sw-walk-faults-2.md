version: 1
task: T008
author role: development-software-engineer (run label T008-sw-walk-faults-2, piece whole-game)
status: needs-revision (fault 2 partly evidenced; faults 3 and 4 not reached)
inputs read: work/T008/briefs/T008-sw-walk-faults-2.md; work/T008/software_report_sw-walk-faults.md; work/T008/qa_report_qa-wholegame-3.md; work/T008/fact_finding/sw-walk-faults.1-research.md (not used further); DDTestInput.cpp; DDCreatePreview.cpp (280-283, SDDTurnView is an SImage, not a hider); DDMenuCreate.cpp; DDMenu.cpp; DDTalker.cpp (build-time errors); Tests/t008_whole_game.py; editor logs test_t008_whole_game_20261227T012741Z and test_t008_back_after_death_test_20261227T052735Z; screenshot Saved/Screenshots/T008/talk_figure.png; temp notes for T008 (gdd-first, t008-debug-readout, t008-giant-chests, t008-hobb, and the other T008 directions)
evidence labels: STATIC (code read), EXECUTED (build and test logs below)

## Edits this run
- `Source/DelveDeeperTest/DDTestInput.cpp`, `DdClick`: when no button matches, log a test-only diagnostic line `dd.click: diag walked=N textblocks=N windows=N texts:[...]` (first 40 visible text blocks). Test harness only; no game rule touched. Keep or remove later.
- No game code changed by me this run.

## Build (cycle 1 and retry)
- Attempt 1: FAILED, not on my file. `DDTalker.cpp` lines 171 and 460: C4458 (local `Label` and `Kind` hide class members), warnings promoted to errors. By the time the retry ran, another agent had already renamed them (`LabelText`, `LineKindText`). Log: `work/unreal_logs/build_20261227T051201Z.log`.
- Attempt 2: Succeeded, EXIT=0, EXECUTED. Log: `work/unreal_logs/build_20261227T052110Z.log`. Only DDGameStore_World.cpp and DDTraps.cpp are listed as recompiled; DDTestInput.cpp is not in that list even though I edited it before this build. So it is unconfirmed whether the diagnostic is in the DLL. Not verified: the DLL contents (ASCII search misses the UTF-16 string; `ls` is blocked outside the crew folder). The diagnostic line did not appear in the test log, which is consistent with it being absent, but it is also consistent with the path not being hit.

## Test run (cycle 2)
- `Tests/t008_back_after_death_test.py`, log `work/unreal_logs/test_t008_back_after_death_test_20261227T052735Z.log`, run folder `work/unreal_logs/shots/test_t008_back_after_death_test_20261227T052735Z/`, editor log in the same folder.
- EXECUTED: `creation Back: returns to the death page | PASS | is_open=True page=death` (editor.log line 7051). `dd.click: clicked 'Back' for 'Back'` at line 7047. The creation page was reached through "New character" (line 6986 PASS), and the creation-page Back was found and clicked. No "no button 'Back'" line appeared, so the diagnostic did not fire.
- EXECUTED: "death: New character opens creation | PASS", "creation Back: the dead hero is still dead | PASS". Then the same run went on through Switch, Neutral, Warrior, +, Begin (all clicked).
- Editor warnings in this run (from the editor log): LogD3D12RHI TSR 16-bit warning; two DDEVENT minimap footprint overlaps (foreman_office/puzzle_clue_site at 5,2; smelter_hall/puzzle_controls_site at 6,4); LogCharacterMovement max-iterations warning for DDDemoCharacter_0. I did not compare these with earlier logs, so I do not know whether they are new; they are listed for the World Designer to look at.

## Per fault
1. Town figure says nothing: NOT A GAME FAULT (STATIC + EXECUTED from earlier run). `talk_figure.png` shows the figure's line in the message feed and the prompt "E Accept the task / R Something else". QA's 0->0 comes from `dd_moves.talk()` reading `get_said_count` on ADDTownFigure, which has no such function. Fix belongs to the test: read the message count or LastMessageText before and after E. Not changed this run.
2. Clerk page stays open after Back: PARTLY EVIDENCED. The creation page's Back is found and closes it correctly on the death path in this build (EXECUTED, above). The clerk path (from `DDServiceTown` `Menu->Open("creation")`) was NOT re-run; the whole-game failure (editor.log 10555: "no button 'Back'", then "still open after Back") is unexplained. Cause not found; not claimed fixed. Next test: re-run the whole-game clerk step (or a clerk-only script) and read the new diag line.
3. Death in the mine records the town hall as its spot: NOT REACHED. Root cause (STATIC, from earlier run): `Character.SpotId` is set only at creation (`DDGameStore_Play.cpp:208`); move helpers pass the stored SpotId (`DDDemoGameMode.cpp:401`, `DDSceneCarry.cpp:45`); `DDSceneDoorway.cpp` town-to-mine switch does not set the room. Fix direction: read the current room id (`DDAmbush.cpp:183`, `NodeIdAt` at `DDDemoDirector.cpp:679`) and write it through `MoveCharacter` on room change. Whether a room spot is a rule change is open (see ISSUES).
4. Boss turns to the hero: NOT REACHED. The edit in `DDSceneCreature.cpp` (Tick: `TurnToward` while hero within 2500 cm) built in an earlier run. The QA result (yaw 0, bearing -90) predates it. No test was run this run; the doorway-and-beside-the-boss check is still to do.

## NOT RUN
- Clerk-path Back (whole-game script), fault 3 fix, fault 4 yaw check, resting and boss-fight walkthrough (QA WG3-10). Two build-and-test cycles used; stop limit reached.
- Drop rates, toll price, gold income, road choice (WG3-2, WG3-3): out of scope per brief. I did not review WG3-1 (loot pile) against the brief; it is not in the brief's list, so the Producer should say whether it is mine.

## ISSUES
- Software Engineer (next run): fault 3 fix. Needs a yes/no from the Producer or Systems Designer on whether the room a character died in is recorded as a spot (it is a rule about where a body is found; GDD "Death" section does not name the spot).
- Software Engineer (next run): fault 2 clerk path re-test; keep or remove the `dd.click diag` line.
- Software Engineer (next run): fault 4 yaw test; the build of the edit exists.
- QA Tester: fault 1 check should read the message count, not `get_said_count`, on the town figure.
- World Designer: new minimap footprint overlaps at 5,2 and 6,4 (log warnings above).
- Producer: the DDTalker.cpp C4458 build errors came from another agent's edit in progress; they were fixed before the retry.
- FACT-FINDERS: not requested in this run; the crew's own record above is enough for the next run to start.

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-walk-faults-2.md; Source/DelveDeeperTest/DDTestInput.cpp (diagnostic); work/unreal_logs/build_20261227T052110Z.log; work/unreal_logs/test_t008_back_after_death_test_20261227T052735Z.log; work/unreal_logs/shots/test_t008_back_after_death_test_20261227T052735Z/
ISSUES: see the list above (fault 3 rule question; faults 2 clerk path, 4 not confirmed; QA fault 1 check; World Designer minimap overlaps).
