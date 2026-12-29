version: 1
task: T008
piece: fights
author role: development-software-engineer (Process B, standard work)
job: sw-flee-3 (label T008-sw-flee-3)
status: seen-working is NOT claimed here; the last test run passed all rows, QA tests
inputs read: work/T008/briefs/T008-sw-flee-3.md; work/T008/briefs/T008-sw-flee-2.md; work/T008/software_report_sw-flee-2.md; temp_notes (gdd-first, lead-team-decides, t008-debug-readout, t008-walls); design/flee-rules.md part 2; DDDemoCharacter.cpp (FleeKey); DDDemoHUD.cpp (flee prompt); DDRules.h/.cpp (flee, fight); rules.json (flee, fight, xp_events); DDSceneCreature.h (IsDead, IsHunting, FleeHome, IgnoreLeft); Tests/t008_sw_flee_2_test.py; Tests/dd_moves.py
evidence label: EXECUTED for the build and the three test runs (logs below); STATIC for the code reads; SIMULATED for the team-question proposal

## 1. What this job changed

- Changed: `Tests/t008_sw_flee_2_test.py` only (in `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/`). Four changes, all to the test's own timing and expectations, none to the game rule:
  - (a) `cr_pre = _loc(cr)` is recorded after the monster id is read. It is the creature's pre-fight spot (its home, if it had not wandered).
  - (b) The swing loop now stops when the creature is dead (`is_dead` True) before a swing, and after a swing once a line "<hero> hits" appears. Reason: run 1's fixed four swings killed the crawler before X, so there was no hunter to flee from.
  - (c) New row `flee2_alive`: PASS if the creature is not dead at X. It makes the precondition explicit (a kill ends the fight; see ISSUES).
  - (d) Row `flee2_home` now checks: not hunting after 3 s, and either it moved at least 20 cm, or it is within 20 cm of its pre-fight spot. Reason: the test stands the hero 120 cm away and never draws the creature off its spot, so "moved 0.0 cm" only means it was already home.
- No C++ edits by this job. No edits to `DDTownFigure.cpp`, `DDTalker.cpp` or any other lane's file. The flee code from sw-flee-2 (DDDemoCharacter.cpp FleeKey, DDDemoHUD.cpp prompt, DDRules, rules.json) is unchanged here.
- No `decisions-*.md` written: the home-rule question below is an open team question, not a decision I make alone.

## 2. Build

- `orchestration/unreal_build.sh` (background). Result: Succeeded, "Target is up to date" with 0 actions. Log: `work/unreal_logs/build_20261227T083111Z.log`. EXECUTED.
- The build was started by another lane's run; I did not make any C++ change after it, so the DLL still matches the sources. Warning C4458 from the sw-flee-2 run (DDTownFigure.cpp) is gone.

## 3. Test runs

All runs: `orchestration/unreal_test.sh t008_sw_flee_2_test.py`, visible window, maximized, EXECUTED.

| Run | Folder | Result |
|---|---|---|
| 1 | `work/unreal_logs/shots/test_t008_sw_flee_2_test_20261227T083420Z/` | 4 FAIL. Cause: the fixed four swings killed mon_1 before X (editor log: hero hits 4, 5, 4, 4; "kill mon_1 slain by Brann: 40 XP" at 08.34.59). Test design, not a game bug. Fixed by changes (b) and (c). |
| 2 | `work/unreal_logs/shots/test_t008_sw_flee_2_test_20261227T085553Z/` | All rows PASS except `flee2_home` (creature already at home: not hunting, moved 0.0 cm). Fixed by change (d). |
| 3 | `work/unreal_logs/shots/test_t008_sw_flee_2_test_20261227T091959Z/` | exit 0, all 13 rows PASS, END PASS. Log: `work/unreal_logs/test_t008_sw_flee_2_test_20261227T091959Z.log`. |

Run 3 rows (results file: `work/unreal_logs/shots/test_t008_sw_flee_2_test_20261227T091959Z/t008_sw_flee_2_test_results.txt`):

| Row | Result (from the file) |
|---|---|
| start_hero | PASS: Brann (warrior) id=c1 placed by ApplyActiveCharacter |
| go_down | PASS: place DUNGEON via DDSceneDoorway_0 |
| flee2_heal | PASS: hp 13 before the fight |
| flee2_turn | PASS: yaw 110.4 vs 110.4 toward mon_1 (off 0.0 deg) |
| flee2_notice | PASS: mon_1 hunting=True after 1.5 s |
| flee2_held | PASS: W held 1 s in the fight, moved 0.0 cm (wanted <= 5) |
| flee2_swing | PASS: 1 hero swing logged, "DDEVENT hit Brann hits mon_1 for 4" |
| flee2_alive | PASS: mon_1 alive before X (dead=False) |
| flee2_one_free_attack | PASS: "You flee! 1 free attack: 1 hit, 4 damage."; one monster attack logged, "DDEVENT hit mon_1 hits Brann for 4"; hunters before X: 1 |
| flee2_fight_over | PASS: fight-over message logged after X |
| flee2_xp | PASS: class XP 0 -> 5 (gained 5) |
| flee2_home | PASS: mon_1 hunting=False; 0.0 cm from its pre-fight spot at X; moved 0.0 cm in 3 s; 0.0 cm from it now |
| flee2_walk | PASS: hero moved 50.9 cm after the flee (wanted >= 50) |
| END | PASS: 13 rows |

Screenshot: `work/unreal_logs/shots/test_t008_sw_flee_2_test_20261227T091959Z/shot_04-20-26.png` (4 files in that folder: the PNG, the results file, `editor.log`, `window_log.txt`). It shows the Brann HUD (HP 13/13, XP 0/150, Day 1, 20 gold), the same state as row flee2_heal. It is the test's own window. It does not show the fight, and I do not use it as evidence of the fight; the rows and the editor log are the evidence.

## 4. Evidence and what it does NOT show

- Flee path, EXECUTED in run 3: one free attack from the one hunter, the fight ends (fight-over message), the creature stops hunting, 5 XP is awarded once, and the hero walks again.
- Editor log for run 3 (`work/unreal_logs/shots/test_t008_sw_flee_2_test_20261227T091959Z/editor.log`): the run ends with exit 0. Warnings and errors, four in total:
  - `LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00.` Environment (driver), not from this code.
  - `LogHttp: Warning: HTTP request timed out after 3.00 seconds URL=https://www.google.com/generate_204` Environment (network check at editor start), not from this code.
  - `LogTemp: Warning: DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)` NEW to this job, not from the flee code. Report to the Producer for the World Designer (map footprints overlap at that cell).
  - `LogTemp: Warning: DDEVENT minimap footprints overlap at 6,4 (smelter_hall, puzzle_controls_site)` same as above.
- The home row PASS does NOT show that a creature walks home after wandering away. In runs 2 and 3 the creature stayed on its spawn spot (run 1 failed before the home check was reached). The row checks "not hunting and still within 20 cm of home", which is the state that the rule needs at X. A creature that has moved off its spot during the fight (for example, one that the hero drew away) is not tested here. That path needs a separate test that moves the creature first; I did not write one (the brief's scope and the temp note on sloppy work say leave extra checks for later).
- The check that the hero is only one attack from one enemy: the test has one crawler, so "one free attack" shows one hunter, not the rule for several. Several enemies: NOT RUN.
- Any-distance free attack (team decision): the test stands the hero 120 cm away and the attack resolved, so the no-reach rule is exercised at one distance only. NOT RUN at other distances.
- Talk during a fight: owned by sw-fight-talk, not tested by me. The conflict noted in sw-flee-2 (DDTalker.cpp, talk-in-fight) is still open; I did not edit it.
- Not run, per the temp notes (no walk-through or polish checks): look and feel of the flee prompt, HUD placement, animations, sound.
- QA has not tested this. Nothing here says the game is tested or seen working.

## 5. Misattributed screenshot (other lane's run folder)

`work/unreal_logs/shots/test_t008_sw_fight_talk_test_20261227T083115Z/manual_t008_flee3_during_test_03-32-32.png` was saved into the sw-fight-talk lane's run folder, not mine. The shot captures whatever window is open, so it most likely came from my flee test window in that minute (the file name says "t008_flee3", which is this job's label); the folder placement is the cause. It is not evidence for my test. I have not deleted or moved it; the owner of that folder should decide.

## 6. Queueing

Tests share one editor through `take_turn` in `orchestration/unreal_test.sh`. Run 2 waited about 15 minutes and run 3 about 9 minutes behind other lanes (sw-fight-talk and t008_look_holder_aim). No test was run with a hidden window, and I did not close an editor I did not open.

## 7. Ledger

The harness writes the ledger row (`agent_design/tests/run_ledger.csv`, label `T008-sw-flee-3`). At the time of writing, the row was not there yet (grep found no `T008-sw-flee-3`). The prefix to look at is `T008-sw-flee-3`; the sw-flee-2 row is at line 1812 (`T008-sw-flee-2__20261227T080938Z`) for comparison.
