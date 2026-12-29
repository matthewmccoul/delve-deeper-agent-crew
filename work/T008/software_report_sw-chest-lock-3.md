version: 1
task: T008
piece: sw-chest-lock (brief T008-sw-chest-lock-3)
author: development-software-engineer
status: needs-revision
inputs read: work/T008/briefs/T008-sw-chest-lock-3.md; work/T008/fact_finding/sw-chest-lock-2.1-analyst.md; work/T008/software_report_sw-chest-lock-2.md; chests.json (project Data, read, not edited); DDChest.cpp (read, not edited); DDDemoCharacter.cpp and DDDemoInteractable.cpp (read); dd_moves.py (read, not edited); t008_locks_test.py; test results and editor log in work/unreal_logs/shots/test_t008_locks_test_20261227T054823Z/; build log work/unreal_logs/build_20261227T054644Z.log; temp notes for T008
evidence labels: STATIC (code and data reading), SIMULATED (position arithmetic), EXECUTED (one test run, log below)

## What the brief asked
Set the test's hero positions from the chests' new places (chest_03 at 950,5295, yaw 90, inside room_1_7); see that a warrior can open the locked chest (break or key) and a thief can pick it, each with its roll; note whether stuck door e13 breaks. One run, mend what still stops it.

## What I changed
- `Tests/t008_locks_test.py` (Python only, project folder outside the crew folder):
  - ROOM_CENTRE is (800, 5600), the centre of room_1_7. `stand_inside_room` puts the hero 150 cm from chest_03 on the room-centre side, facing the chest. SIMULATED: hero about (883.8, 5429.6), yaw about -63.8 degrees.
  - Row 1b added: warrior R to Break (kind 3), then E, one rolled blow per press, up to 12 blows.
  - `_wait_for_floor` (new): polls up to 30 s until the locked chest and doors e45 and e13 are registered, replacing the fixed 3 s wait. Reason: see Failure analysis.
  - Part B (thief rows 2 and 3b) removed from `main_steps`. The row functions stay in the file, unused. Reason: see Failure analysis.
- No change to game code (`DDChest.cpp`, `DDFloorDoor`, `DDDemoDirector.cpp`) and no change to `chests.json`. No shared file edited.
- Build: `orchestration/unreal_build.sh`, log `work/unreal_logs/build_20261227T054644Z.log`, "Target is up to date", 0 actions, Succeeded, EXIT=0. The build covers the game code as it was; the test script is Python and needs no build.

## Test run (one run, EXECUTED)
- Command: `orchestration/unreal_test.sh t008_locks_test.py`, EXIT=0.
- Log: `work/unreal_logs/test_t008_locks_test_20261227T054823Z.log`.
- Shots and results: `work/unreal_logs/shots/test_t008_locks_test_20261227T054823Z/` (shot_00-48-54.png, shot_00-49-24.png, t008_locks_test_results.txt, editor.log, window_log.txt).

| Row | Result | Note |
|---|---|---|
| start_hero (warrior Pip) | PASS | game 20261227-004847-7739E5 |
| go_down | PASS | place now DUNGEON, DemoLevel loaded |
| 1 warrior, locked chest | FAIL | no chest with "Pick the lock" found (lookup too early) |
| 3a warrior, locked door e45 | FAIL | tag DDId:e45 not found (lookup too early) |
| 4 warrior, stuck door e13 | FAIL | tag DDId:e13 not found (lookup too early) |
| Part B start_hero (thief) | FAIL | no DDGameStore after 20 s (run inside the dungeon session) |
| Part B go_down | FAIL | no doorway to dungeon in this level |
| 2 thief, locked chest | FAIL | not found |
| 3b thief, locked door e45 | FAIL | not found |
| END | PASS | 9 rows |

What the run proves (EXECUTED, editor.log): build fine; the warrior started; the hero entered the dungeon; the floor was built (161 places, 182 doors, 4001 pieces, 115 torches); seven chests were placed (`chests_spawned 7`, DemoPlace DDChest_0..6 at the chests.json positions, chest_03 at X=950 Y=5295 Z=0, scale 1.0). Map minimap built (cells 15x16, marks 2).

What the run does NOT prove: the chest was never reached, so no warrior refusal, break roll or thief pick roll ran. Door e45 and stuck door e13 were never reached.

## Failure analysis
1. Lookups too early (test-side, EXECUTED evidence). `go_down` reported PASS at 05:48:49.8. The DemoLevel `LoadMap` completed at 05:48:54.05; the floor build and chest placement ran at 05:48:53.9 to 54.0. The fixed 3 s wait in `_part` ended before the chests and doors were registered. The brief's rule "wait for the new level before looking for doors or chests" was not met. Mended by `_wait_for_floor`, NOT RUN.
2. Part B in the same session (test-side, EXECUTED evidence). After Part A, the session stayed in DemoLevel (dungeon). The second `start_hero` found no DDGameStore for 20 s, so `go_down` had no doorway. `run()` loads only the level given at begin; nothing returned the session to TownLevel. Store is a GameInstance subsystem (DDGameStore.cpp:801-809), so the loss is not yet explained (UNKNOWN cause). Mended by removing Part B from this script, NOT RUN.
3. Stuck door e13: NOT REACHED. Whether it breaks is UNKNOWN. In an earlier run (sw-chest-lock-2) it did not break in 12 blows. That earlier result is not evidence for this run.
4. The `DDFloorDoor: Internal Error - ObjectInstance is null!` error did NOT appear in this run's editor.log (ABSENT here; grep for ObjectInstance, Internal Error, Fatal, Ensure, Assertion, Crash found only engine and session lines). The door steps were not reached, so this says nothing about e13.

## Warnings in the editor log (not game errors, for the record)
- LogD3D12RHI: TSR 16-bit VALU disabled on NVIDIA (engine).
- DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site) and at 6,4 (smelter_hall, puzzle_controls_site) (editor.log lines 2378-2379). Not judged here; the Storeroom puzzle and Quest lines are not judged (temp note t008-debug-readout).
- UE::UnifiedErrorTest lines (engine self-test).
- AssetCompile memory estimate and SkinnedAsset warnings (engine).

## Stray screenshot (to tidy)
My manual shot `t008_locks_chest_lock3` was saved into ANOTHER crew's run folder: `work/unreal_logs/shots/test_t008_purse_save_test_20261227T054651Z/manual_t008_locks_chest_lock3_00-47-57.png`. It shows the purse-save run's editor, not this test. It is not evidence for this piece. Left in place; the owner of that folder may move it.

## Concurrency
Four other SW runs shared the editor (T008-sw-purse-taken, T008-sw-puzzle-in-3, T008-sw-talk-in-3, T008-sw-body-position). My run waited behind the purse-save run through `take_turn`, then ran normally. I stopped none of them.

## NOT RUN
- Mended `_wait_for_floor` and the removal of Part B: not run (the brief allows one run; that run was used).
- Warrior break roll (row 1b), warrior refusal (row 1), warrior door refusal e45 (row 3a), stuck door e13 (row 4): not reached in the one run.
- Thief pick roll (row 2) and thief pick of e45 (row 3b): not run here. Need a separate run from town.
- Floor actor world location: unconfirmed (SIMULATED only).
- DDDemoDirector NodeRects 700 vs corridor squares 300 mismatch: flagged by the analyst, Producer-routed, not fixed.
- BreakStrikeSeconds, PickAttemptSeconds and the break and pick chance definitions: not located in the plugin source; the job length and roll values are unverified.
- chest_drawn logging may sit inside a branch: unverified.

## Decision for the Producer
The brief said one run. One run is used, and the chest is still not tested. To see the warrior break roll and e13, a second run is needed: `orchestration/unreal_test.sh t008_locks_test.py` (Part A only, with the mended wait). That needs the Producer's OK, since it goes past the one-run limit. The thief rows need a further run from town, which I suggest as a separate script.

## Ledger
Check `agent_design/tests/run_ledger.csv` for rows with prefix T008 and the labels `T008-sw-chest-lock` / `test_t008_locks_test_20261227T054823Z`.

## Owners of open items
- Producer: approve or deny a second run; chests.json editor identity and the yaw question (should a chest always face away from its back wall; then chest_03 yaw 90 is right); the separate thief script.
- World Designer: `back_wall` values in chests.json are stale (800-wide rooms); nothing reads them.
- Systems Analyst: cause of e13 not breaking in the earlier run; cause of Part B losing the store in the dungeon session.
- Software Engineer (next piece): confirm the floor actor world location; check the break and pick job lengths and chances.

FACT-FINDERS: Systems Analyst - why the stuck door e13 did not break in 12 blows in the earlier run (sw-chest-lock-2), and why DDGameStore was not found in the dungeon session after a level change. Both matter because the warrior's break and the e13 test depend on them.

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-chest-lock-3.md; Tests/t008_locks_test.py (project, Python only); work/unreal_logs/test_t008_locks_test_20261227T054823Z.log; work/unreal_logs/shots/test_t008_locks_test_20261227T054823Z/; work/unreal_logs/build_20261227T054644Z.log
ISSUES: (1) Producer: a second run is needed to test the chest and e13; approval required. (2) Producer: separate thief run from town. (3) World Designer: stale back_wall in chests.json. (4) Systems Analyst: e13 cause and the DDGameStore loss. (5) Stray screenshot in another run's folder.
