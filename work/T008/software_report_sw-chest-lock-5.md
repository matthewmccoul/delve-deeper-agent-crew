Report v1 | Task T008 | piece: sw-chest-lock-5 | Author: development-software-engineer | Status: built (test script written and run once; no game code changed) | Evidence: EXECUTED (one editor launch, log paths below)

Inputs read:
- work/T008/briefs/T008-sw-chest-lock-5.md (the brief)
- work/T008/software_report_sw-chest-lock-4.md (prior run)
- temp notes in force for T008: gdd-first (lead, Dec 26: sloppy is fine, game rules are not skipped), t008-test-scripts (a mistake in a test script is mine to mend and re-run, one-launch limit still stands), t008-one-editor, t008-giant-chests, t008-walls (1/8 walls are a test setting only)
- /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_thief_pick_test.py (written this run)
- /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/dd_moves.py (helpers)
- /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDChest.cpp (lines 209-239 chest actions; pick job; FinishLockJob)
- /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDChest.h (line 75: GetChestId is not a UFUNCTION)
- orchestration/unreal_test.sh, orchestration/unreal_common.sh (one launch, take_turn queue)

## Goal of this run
A thief, started fresh in town, walks to the locked chest_03 in the dungeon and picks it (the Part B pick job). One launch. Mend only what stops the pick.

## What was run
- Command: `orchestration/unreal_test.sh t008_thief_pick_test.py` (background, timeout 4500000), stamp 20261227T061701Z.
- Launch log: work/unreal_logs/test_t008_thief_pick_test_20261227T061701Z.log (EXIT=0).
- Editor log copy: work/unreal_logs/shots/test_t008_thief_pick_test_20261227T061701Z/editor.log
- Results file: work/unreal_logs/shots/test_t008_thief_pick_test_20261227T061701Z/t008_thief_pick_results.txt
- Game log: Saved/Logs/DelveDeeperTest.log (lines cited below).
- Screenshots: 4 files in the run's folder (row before/after PNGs in Saved/Screenshots/T008/ and the 30 s saver frames). I did NOT open or view them in this report; they are not evidence here.

## Results (EXECUTED)
| Row | Result | Detail |
|---|---|---|
| start_hero | PASS | Pip, thief, id=c1, game=20261227-011725-A07C22; placed by ApplyActiveCharacter |
| go_down | PASS | start TOWN; doorway DDSceneDoorway_0; place now DUNGEON |
| wait for chest | PASS | waited 0.5 s; nearest locked chest 0.0 cm from 950,5295 (chest_03 position) |
| stand_inside_room | PASS | chest 950.0,5295.0; hero 883.8,5429.6 |
| PIC-row2_chest_thief_before | PASS | screenshot taken |
| 2 thief, locked chest chest_03 | PASS | tries=1 failed_tries=0 job_stopped=0 refused=False picked_on_try=1 open_action=True action_kind_before=2 (2 = Pick) |
| PIC-row2_chest_thief_after | PASS | screenshot taken |
| END | PASS | script finished, 7 rows |

Game-log confirmation (DelveDeeperTest.log):
- Line 6322 (06:17:34): `DDEVENT chest_known chest_03`
- Line 6427 (06:17:40): `DDEVENT chest_message Info The lock gives way.` (the success line from UDDChestSubsystem::Say; this is the pick job's success path)

What this shows: a thief from a fresh town start walked into the dungeon session, the pick job started on the default Pick action (action_kind_before=2), and the lock gave way on the first roll. The chest then showed the "Open the chest" action.

What this does NOT show (NOT RUN):
- The failed-pick branch ("The pick slips. The lock holds.", chest_pick_failed) and the retry loop. Only one roll was made, and it succeeded.
- The job-stopped branch (walking more than 400 cm away cancels the job, chest_job_stopped).
- Any loot from the chest (the script checks the action name only, not the contents or gold).
- The chest_picked event by name: the grep for `chest_picked` in the game log found nothing; the success is confirmed by the chest_message line above, not by a chest_picked line.
- The door pick row (3b), the warrior rows 1/1b/3a/4 (not in this run), the shot taken while the window was open (unreal_shot.sh refused during the take_turn wait; no shot was taken from an open window).
- Walkthrough of the sightline or hidden-room behaviour (test setting, not in scope).

## Teardown check
- 06:17:20 and 06:17:23: level set-up for Untitled and TownLevel (LogWorld CleanupWorld, bSessionEnded=true; normal level change at start).
- 06:17:28 (line 2214): BeginTearingDown UEDPIE_0_TownLevel, when the dungeon level loads (the town-to-dungeon change; go_down row).
- 06:17:40: pick success logged, while the DemoLevel session is up.
- 06:17:43 (line 6458): BeginTearingDown UEDPIE_0_DemoLevel, about 3 s after the pick, and the results file already has the END row. My reading (INFERRED, not proven) is that this is the script ending PIE after its last row, not a mid-test drop. This is the same kind of message the analyst flagged in runs 051558Z and 054823Z, where the cause was unknown. Open; see ISSUES.
- 06:17:49 to 06:17:52: normal exit (LogExit: Preparing to exit, Editor shut down, Exiting).

Editor-log warnings (from the run's editor.log tail; these are not new defects from this run):
- TSR 16-bit VALU disabled on NVIDIA (display setting; benign).
- Minimap footprint overlaps at 5,2 (foreman_office, puzzle_clue_site) and at 6,4 (smelter_hall, puzzle_controls_site). Known from earlier runs; the minimap is not part of this check.
- Start-up DLL notices (aqProf.dll, VtuneApi.dll not found): profiling tools, benign.

## Fixes this run
None. No game code, no test helper and no data file was changed in this run. The script ran as written, and the pick succeeded, so nothing stopped the pick. Nothing was mended, and no second launch was made.

## Corrected diagnosis (carried from the earlier context, now partly confirmed)
The earlier idea that E on a locked chest only runs Interact and needs R first was WRONG. E on the default Pick action (action index 0) starts the pick job. The thief needs no R press. This run confirms it (action_kind_before=2, pick job started, success logged).

## Ledger
agent_design/tests/run_ledger.csv: the rows for T008-sw-chest-lock to -4 are there (lines 1722, 1728, 1742, 1750). The row for this run (T008-sw-chest-lock-5) was NOT yet in the ledger at the time of writing; the launcher writes it when the run closes. Check it there.

## ISSUES
- Producer / lead: the one-launch limit is spent. The Part B thief pick is EXECUTED once, first-roll success only. The failed-pick and retry branches, the job-stopped branch and chest loot are NOT RUN. A new brief is needed before any of them is claimed.
- Systems Analyst (open from the sw-chest-lock-3 run): is the 06:17:43 BeginTearingDown of UEDPIE_0_DemoLevel the script closing PIE after its END row, or a mid-session drop? The results file says END PASS; the log cannot show the order of those two events by itself.
- Owner: development-software-engineer, next turn. Shell process check (`tasklist.exe`, to confirm no other editor was open during this launch) was DENIED by the Bash allowlist ("requires approval"), so the check is NOT RUN. The take_turn queue in unreal_common.sh is the only guard; the lead should confirm no other editor was open.
- Open from earlier runs (unchanged): the floor `Floors` array never filled (DDFloorMapActor.cpp:673); chests.json has a stale back_wall on chest_03 (World Designer); NodeRects 700 vs 300 (DDDemoDirector.cpp:354-378); floor actor origin assumed (0,0,0); stand_at keeps current Z (QA helper owner).

FACT-FINDERS: Systems Analyst - Is the 06:17:43 PIE teardown in the T008 thief pick run (DelveDeeperTest.log lines 6458-6459; results file END PASS) the script closing PIE after its last row, or a mid-session drop like the unknown cause in runs 051558Z and 054823Z? It matters because the thief pick result is only trustworthy if the session held through the pick.

STATUS: built
OUTPUTS: work/T008/software_report_sw-chest-lock-5.md; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_thief_pick_test.py; work/unreal_logs/shots/test_t008_thief_pick_test_20261227T061701Z/t008_thief_pick_results.txt; work/unreal_logs/shots/test_t008_thief_pick_test_20261227T061701Z/editor.log; work/unreal_logs/test_t008_thief_pick_test_20261227T061701Z.log; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Logs/DelveDeeperTest.log (lines 6322, 6427, 6458-6459)
ISSUES: see the ISSUES section above (Producer/lead: the failed-pick, job-stopped and loot branches are NOT RUN and need a new brief; Systems Analyst: the 06:17:43 teardown question; development-software-engineer: the shell process check was denied and is NOT RUN; the T008-sw-chest-lock-5 ledger row is pending).
