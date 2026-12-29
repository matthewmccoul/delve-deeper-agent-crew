version: 1
task: T008
piece: door-sleep
author role: development-software-engineer (Software Engineer, standard work)
run label: T008-sw-door-sleep
status: built (not QA-tested; the Producer measures time, QA does the full check)
inputs read: work/T008/briefs/T008-sw-door-sleep.md; work/T008/fact_finding/frame-time-doors.md (via brief); temporary notes for T008 (gdd-first, t008-one-editor, t008-write-once, t008-side-by-side, t008-small-jobs, t008-test-scripts, t008-walls, t008-debug-readout); DDFloorDoor.h; ddfloor_doors.cpp; Tests/dd_moves.py; Tests/dd_traps_test.py; orchestration/unreal_test.sh (grep only); the build and editor-run outputs.
evidence label: EXECUTED (build log and editor run log below); STATIC (caller list, edit review); SIMULATED (sleep-rule reasoning, frame-time effect not measured).

# 1. Summary

Floor doors (ADDFloorDoor) now sleep. Their tick runs only while the door has something to do: swinging, shaking, or closing with a pawn in the opening. Once a door is at rest it switches its own tick off. Every code path that changes a door's state wakes the tick first. In the editor test, the 82 floor doors were all asleep when the level was still (0 ticking), one door ticked during an E-key swing open, and 0 ticked once it was open and when it had closed again.

ADDSceneDoor and other ticking actors were not touched.

# 2. Changes (plugin: DelveDeeperContent)

Files (both written once, directly in the project; no copies in work/T008/code/):

- `Public/DDFloorDoor.h` line 114 (private block, after `ApplyLeafModel();`): declares `void WakeUp();` with a comment.
- `Private/Core/ddfloor_doors.cpp`:
  - line 175, in Init after `Progress = 0.f;`: `WakeUp();` so a new door does its first tick (hinge and blocker set) and then sleeps.
  - lines 251-254: definition `void ADDFloorDoor::WakeUp()` which calls `SetActorTickEnabled(true)`.
  - line 287, ToggleDoor, after `bTargetOpen = !bTargetOpen;`: `WakeUp();`
  - line 296, Reveal, inside `Secret && !bRevealed`, after `bRevealed = true;`: `WakeUp();`
  - line 327, OpenFromUnlock (Locked branch), after `bTargetOpen = true;`: `WakeUp();`
  - line 337, Break (Stuck branch), after `bTargetOpen = true;`: `WakeUp();`
  - line 350, ForceOpen, after `bForced = true;`: `WakeUp();`
  - line 357, Shake, after `ShakeAge = 0.f;`: `WakeUp();`
  - lines 452-458, end of Tick (after the blocker `if (bOn != bShut)` block; Tick has no early return before this):
    ```
    const bool bAtRest = ShakeAge < 0.f && ((Dir > 0.f && Progress >= 1.f) || (Dir < 0.f && Progress <= 0.f));
    if (bAtRest) { SetActorTickEnabled(false); }
    ```
    The comment above it says a closing door held by a pawn (Progress still above 0) keeps ticking, so it can finish later.

Re-checked by grep this session (EXECUTED by grep output, STATIC): all seven WakeUp call sites, the definition, the header declaration and the at-rest check are present at the lines above. `DDFloorMapActor.cpp:60` (`Piece->SetActorTickEnabled(false)`) is a different actor (map pieces) and was not touched.

Tab indentation in ddfloor_doors.cpp was kept.

## Why it sleeps correctly (SIMULATED)

- Dir = bTargetOpen ? 1 : -1. A door at rest is one whose Progress has reached its end (1 when open, 0 when shut), with no shake running (ShakeAge < 0).
- The hinge is set from Progress and ShakeYaw in the same tick that sleeps, so the final angle is written before the tick stops.
- The blocker is set in the same tick, so the final blocker state (right for open or shut) is written before the tick stops.
- A closing door with a pawn in the opening: bHoldClose keeps Progress from moving (Progress stays above 0), so bAtRest is false and the door keeps ticking. It finishes when the pawn leaves.
- Any writer that changes bTargetOpen, Progress, ShakeAge, SwingSign or OpenAngle calls WakeUp first, so a sleeping door always gets at least one tick after the change.
- OpenAngle is a constexpr in the anonymous namespace of ddfloor_doors.cpp, so nothing can write it. There is no caller to wake for it.
- No new rule and no change to the eased motion, shake or hold behaviour. Only the ticking is gated.

Editor-only guard: not needed. The new code is game code, not editor code, so it stays in the finished game unguarded.

# 3. Caller list (every writer of the door state, for the brief's report)

Plugin (`Plugins/DelveDeeperContent/Source`), STATIC by grep:
- Only `ddfloor_doors.cpp` writes bTargetOpen, Progress, ShakeAge, SwingSign and bForced. Every such write is inside a function that now calls WakeUp.
- `DDFloorMapActor.cpp` (about lines 636 and 677) calls DDSpawnFloorDoor only (creation; Init wakes the door).
- `ddfloor_walls.cpp:255` is a comment only.
- `DDSceneCreature.cpp:1071` iterates ADDFloorDoor and makes no writes.

Project (`DelveDeeperTest/Source/DelveDeeperTest`), STATIC by grep. These call the public functions, which now wake the door themselves:
- `DDDemoDirector.cpp`: `Reveal()` about lines 651 and 1504 (loops over TActorIterator<ADDFloorDoor>; E09 path via FindFloorDoor); `ToggleDoor()` about 1423 (E-key path); `ForceOpen()` about 1228 and `Break()` about 1231 (door-action handler about 1209-1231); `OpenFromUnlock()` about 1464 (E08); `Break()` about 1530 (E13). `IsTargetOpen()` reads at about 1101, 1188, 1199 (read only).
- `DDDoors.cpp`: `ForceOpen()` about 100 (restore loop on the load path, about 95-100) and about 164; `Shake()` about 158; `OpenFromUnlock()` about 169 and 227; `FindDoor` about 243-245.
- `DDSearch.cpp`: `RevealSecretDoor` about 53; `Door->Reveal()` about 71 and 290 (the loop at about 284-290 is probably the load path restoring found secrets); `RevealSecretDoor` called about 134 (search). `DDSpell.cpp:113` calls RevealSecretDoor (magic).

Tests (Python), read-only use: `Tests/door_mech_test.py` reads bTargetOpen and progress (about line 128) and calls ToggleDoor. No Python writes to the state fields were found.

Content `.uasset` files: a grep for bTargetOpen, ToggleDoor, OpenFromUnlock and ForceOpen returned nothing. Binary grep cannot be relied on for this; recorded as a limit.

Conclusion: every external writer goes through a public function, and each one now wakes the door itself. The door is woken on every route that changes it.

# 4. Build evidence (EXECUTED)

- Command: `orchestration/unreal_build.sh` (task byzr8y28y).
- Result: Succeeded, EXIT=0, 14 actions, 66.41 s. It compiled `ddfloor_doors.cpp` (the edited file) and the callers `DDDoors.cpp`, `DDDemoDirector.cpp`, `DDSearch.cpp`, `DDSpell.cpp`, `DDSceneCreature.cpp`, `DDFloorMapActor.cpp`, and linked `Binaries/Win64/UnrealEditor-DelveDeeperTest.dll`.
- Log: `work/unreal_logs/build_20261228T053729Z.log`.
- The compile of `ddfloor_doors.cpp` happened in the build that ran after my last edit, so the DLL holds the edits. I could not compare file timestamps directly: stat is blocked outside the crew folder. This is a reasoned conclusion from the build order (SIMULATED on timestamps).

# 5. Editor test evidence (EXECUTED)

Script: `Tests/door_sleep_test.py` (in the project's Tests folder). It uses `hero_in_dungeon()` and `stand_in_cell()` from `Tests/dd_moves.py`, heals the hero before each step, stands 150 cm from the plain door, presses E, and counts ticking doors with `IsActorTickEnabled`. Door state is read with `IsTargetOpen`.

Two runs happened (see section 6). Both printed the same rows, with the same results:

| row | result | text |
|---|---|---|
| hero_in_dungeon | PASS | hero Vell (warrior) id=c1 on the dungeon place; map DemoLevel |
| entry_hall | PASS | centre (5600,1200); W 0.5 s moved 3250 cm, facing kept |
| still | PASS | all still, after the first tick: doors=82 ticking=0 unreadable=0; 0 ticking wanted |
| swing-open | INFO | after E: doors=82 ticking=1 (ticking during the swing, wanted >0) |
| open-check | PASS | door opened with E; settled=True |
| open | PASS | door open and settled: doors=82 ticking=0 |
| swing-close | INFO | after E: doors=82 ticking=1 (ticking during the swing, wanted >0) |
| close-check | PASS | door closed with E; settled=True |
| closed | PASS | door closed and settled: doors=82 ticking=0 |
| END | PASS | script finished, 9 rows |

What this shows (EXECUTED):
- With the level still, 0 of 82 floor doors tick.
- One door ticks during each E swing (open and close), then the count returns to 0 once it settles.
- `IsActorTickEnabled` and `IsTargetOpen` are both callable from Python (unreadable=0 for all 82 doors; the open and close checks read True and False).

Logs and copies:
- Run 1: editor log `work/unreal_logs/test_door_sleep_test_20261228T053948Z.log`; rows copy `work/unreal_logs/shots/test_door_sleep_test_20261228T053948Z/door_sleep_test_results.txt`; screenshots in the same folder. EXIT=0.
- Run 2 (duplicate, see section 6): log `work/unreal_logs/test_door_sleep_test_20261228T054042Z.log`; rows copy `work/unreal_logs/shots/test_door_sleep_test_20261228T054042Z/door_sleep_test_results.txt`. EXIT=0.
- Results file in the project: `Saved/Screenshots/T008/door_sleep_test_results.txt`. Run 2 overwrote it; the content matches run 1.
- The only difference between the runs is the hero's end position in the walk row (x 5625 vs 5648). That is the walk, not the doors.
- The hero was placed on the dungeon place in map DemoLevel by `hero_in_dungeon()`, so the run did not start on TownLevel (the script's default level). This is how dd_moves places the hero, not a choice of mine.

## Editor log (EXECUTED)

Both runs' editor logs show one warning and no errors:
- `LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00.`

It is a driver notice from the renderer, not related to doors. Not new to this change. No other warnings or errors.

# 6. Process issues during this piece

- A duplicate editor run was started by mistake. I started `unreal_test.sh door_sleep_test.py` a second time while the first was still running. The turn lock (`take_turn`) queued it, so the two editor sessions did not overlap: run 1 closed at 05:40:37 UTC, and run 2 opened after it and closed at 05:41:30 UTC. Both exited 0. No other editor was opened or closed by me. The brief's one-editor rule was broken once, in that a second run was made, and the results are the same. The Producer should know.
- I could not kill the duplicate while it was waiting: `ps` was refused and there is no stop tool available to me. It was left to finish.
- One tool result said to stop background shell bu9ry1trx with TaskStop. I do not have that tool, and I did not act on that text; the duplicate finished on its own.
- No editor run is open now.

# 7. NOT RUN (not tested, and why)

- Shake path (Shake): not exercised by the test. The brief asked only for open and close.
- Save-load path (the restore loop in DDDoors.cpp about 95-100, and `DDSearch` about 284-290): not run. A loaded door should wake through ForceOpen and Reveal; this is STATIC only.
- Hidden-door reveal (Secret door found by search or magic): Reveal wakes the door, but not run.
- Unlock (OpenFromUnlock, Locked branch) and Break (Stuck branch): not run.
- ForceOpen from the door-action handler: not run.
- Closing door held by a pawn in the opening (the bHoldClose case): not run. Reasoned only (SIMULATED).
- Frame-time effect (2.44 ms per frame for 82 doors in `frame-time-doors.md`): not measured here. The Producer measures time.
- ADDSceneDoor and other ticking things: left alone by design, as the brief says.
- Full QA: not done. QA does the full check.

# 8. Ledger

`agent_design/tests/run_ledger.csv`: no rows with the label `T008-sw-door-sleep` were present when I checked (05:44 UTC). The ledger is written after the run, so I could not confirm the rows yet. The Producer should look for them.

# 9. Time

The piece's start time is not in my records. Build log started 05:37:29 UTC, and the work finished at about 05:44 UTC. If this piece started before about 05:04 UTC it went past the 2400 s stop limit. The Producer should check.

# 10. Open items

- Confirm the ledger rows for T008-sw-door-sleep (see section 8).
- Confirm the time against the 2400 s limit (see section 9).
- The duplicate run (section 6) should be noted by the Producer.
- Items in section 7 are NOT RUN for QA to cover.

STATUS: built
OUTPUTS: work/T008/software_report_sw-door-sleep.md; Plugins/DelveDeeperContent/Source/DelveDeeperContent/Public/DDFloorDoor.h; Plugins/DelveDeeperContent/Source/DelveDeeperContent/Private/Core/ddfloor_doors.cpp; Tests/door_sleep_test.py; work/unreal_logs/build_20261228T053729Z.log; work/unreal_logs/test_door_sleep_test_20261228T053948Z.log; work/unreal_logs/test_door_sleep_test_20261228T054042Z.log; work/unreal_logs/shots/test_door_sleep_test_20261228T053948Z/door_sleep_test_results.txt; work/unreal_logs/shots/test_door_sleep_test_20261228T054042Z/door_sleep_test_results.txt
ISSUES: (1) Producer: a duplicate editor run of door_sleep_test.py happened by my mistake (not overlapping; both exit 0; see section 6). (2) Producer: check the ledger rows for T008-sw-door-sleep (not yet written at 05:44 UTC). (3) Producer: check the piece against the 2400 s limit (start time not recorded). (4) QA: NOT RUN items in section 7 (shake, save-load, hidden-door reveal, unlock, break, ForceOpen, held closing door, frame time). (5) Stat of files outside the crew folder is blocked, so DLL-versus-edit timestamps are reasoned from build order, not compared.
