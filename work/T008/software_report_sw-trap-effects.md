version: 1
task: T008
job: T008-sw-trap-effects
piece: search-and-traps
author role: development-software-engineer
status: built (not tested; QA tests)
inputs read: work/T008/briefs/T008-sw-trap-effects.md; work/T008/fact_finding/sw-trap-thief-2.1-analyst.md; work/T008/packets/sheets/sw-trap-thief-2.1.md; game DDGameStore_World.cpp (trap section); DDTraps.cpp (TickState, Spring, PlayTriggerEffects); rules.json (trap_torch); traps.json; the build log; the test log and results; editor log; sprung_trap_pit_01.png
evidence label: STATIC (code), EXECUTED (build and one test run, logs below)

## What was asked
Every sprung line read "gust puts out the equipped torch". Make the gust, the pit and the darts each do their own effect and say their own line. Build once, run once. Sloppy is allowed; no game rule may be left out.

## What changed (two files, written once each, small edits)
1. `Source/DelveDeeperTest/DDGameStore_World.cpp`
   - New static helper `TrapEffectText(GustEffect, Type, bResisted)` placed just before `SpringTrap`.
     - pit: resisted "pit: hero catches the edge, no fall, no harm"; not resisted "pit: floor drops out, view dips, hero climbs out".
     - dart_volley: "dart_volley: two darts from the wall, each with its own resist roll".
     - gust: not resisted returns the rules.json text unchanged ("gust puts out the equipped torch"); resisted "gust: wind blows, torch stays lit".
   - The sprung LogEvent row now calls `TrapEffectText(...)` instead of `*Tuning.TrapEffect`.
   - Mechanics unchanged: gust torch-out and wind stay in `PlayTriggerEffects`; pit damage and resist stay in `SpringTrap`; dart per-hit resist stays in `SpringTrap`.
2. `Source/DelveDeeperTest/DDTraps.cpp`
   - In the level gate of `TickState`, a refused trap now logs one `DDEVENT trap ... result=refused_place hero_place=...` row (analyst proposal 1).
   - Known imprecision: if `GetCharacter` fails, `Hero` is the default value, so `hero_place` may be wrong in that rare case. Accepted for a rough build; the row is a log line only.

Not changed: DDGameTypes.h, DDGameStore.cpp/.h, DDDemoDirector.cpp, DDTalker.cpp, words.json, rules.json, traps.json, DDRules.cpp/.h, Tests/.

## Build (EXECUTED)
- Command: `orchestration/unreal_build.sh` (run once, background).
- Log: `work/unreal_logs/build_20261227T052127Z.log`. Result: Succeeded; EXIT=0; "Target is up to date", 0 actions.
- The build log does not show a compile of my two files. The compile evidence is indirect: the editor DLL (`Binaries/Win64/UnrealEditor-DelveDeeperTest.dll`) is newer than my edits (Glob), and the test run below prints the new effect strings, so the DLL the editor loaded contains the change.

## Test (EXECUTED, one run)
- Command: `orchestration/unreal_test.sh t008_disarm_test.py` (run once, background). Script finished; EXIT=0. The EXIT code only means the script finished; the checks are read from the results file below.
- Test log: `work/unreal_logs/test_t008_disarm_test_20261227T052342Z.log`
- Results: `work/unreal_logs/shots/test_t008_disarm_test_20261227T052342Z/t008_disarm_test_results.txt` (56 rows; all PASS, INFO, or ROLL-FAILED).
- ROLL-FAILED is the script's label for a failed disarm roll that springs the trap (chance 34%, dex_mod 2, difficulty 3). It is a game result, not an error.
- Sprung rows read from the editor log (`DDEVENT trap` lines):
  - 05:24:16 trap_pit_01 result=resisted, then `result=sprung damage=0 effect=pit: hero catches the edge, no fall, no harm`
  - 05:24:21 trap_dart_01 `result=sprung damage=4 effect=dart_volley: two darts from the wall, each with its own resist roll`
  - 05:24:39 trap_dart_01 disarm_failed (chance 34), then `sprung damage=1 effect=dart_volley: ...`
  - 05:25:00 trap_pit_01 disarm_failed, then `sprung damage=6 effect=pit: floor drops out, view dips, hero climbs out`
  - 05:25:41 trap_pit_01 `sprung damage=5 effect=pit: floor drops out, view dips, hero climbs out`
  - 05:26:01 trap_pit_01 `sprung damage=5 effect=pit: floor drops out, view dips, hero climbs out`
- No sprung row in this run shows "gust puts out the equipped torch" on a pit or dart. Each pit and dart row shows its own effect text.
- No `refused_place` row appeared in this run, so that log line is not exercised (STATIC only).

## NOT RUN
- Gust (trap_02). The existing test does not step on trap_02, so neither the gust row nor the torch-out or wind behaviour was exercised. Its effect text is STATIC only.
- The `refused_place` log line (no refusal occurred).
- The same-level place gap from the analyst report (hero placed while the pawn stands on an armed plate); not addressed in code, not tested.

## Screenshot check
- `Saved/Screenshots/T008/sprung_trap_pit_01.png` (the test's own picture, taken after the resisted pit): the on-screen messages read "You shrug it off. It does not take hold." then "The trap goes off. The floor drops out from under you, a little way, and you climb out at the pit's edge." The mechanic in the log for that same trigger is resisted, no fall, no harm (damage 0). See issue 1.
- The picture shows closed boards and no broken pit or cover. The broken-pit cover and the camera dip were NOT SEEN in any picture.
- The town picture from the editor (`shot_00-25-10.png`) is the editor's start view and does not show a trap.
- The debug readout lines ("Storeroom puzzle", "Quest (Mysterious Figure)") were left as they are.

## Editor log (read after the run)
- `DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)` (x7) and `at 6,4 (smelter_hall, puzzle_controls_site)` (x7): not from this change.
- `LogCharacterMovement: GetSimulationTimeStep() Max iterations 8 hit ... Walking` (several): not from this change.
- `LogTemp: UDDSceneCarry: no ADDSceneSpawn with id 'from_town' in this level.` (x24): not from this change.
- `LogD3D12RHI TSR 16-bit VALU disabled`: driver warning.

## Review notes
- Log-only changes; no game rule changed. Damage, resist and dip logic are the same as before this job.
- The pit's resisted on-screen line (words.json `trap_sprung_pit`, Narrative-owned) says the floor drops out, which contradicts the resisted mechanic. I did not write or change the text.

## Open items and owners
1. Pit resisted line contradicts the mechanic (issue 1 above). Owner: Narrative Designer, through the Producer. Needs a resisted-pit line (or a rule decision on what a resisted pit shows). The on-screen text is not mine to write.
2. Gust not run; its on-screen and torch behaviour is unverified. Owner: QA Tester, or a test that steps on trap_02 (Software Engineer, next task).
3. Torch on a resisted gust: the rules.json text says the gust puts out the torch; the mechanic keeps the torch lit when resisted (code, `PlayTriggerEffects`). This is the carried Producer decision; no change made.
4. Traps during a level-change fade, and the same-level apply-without-wait gap from the analyst report. Rule question for the developer through the Producer; not decided here.
5. Broken-pit cover and camera dip: NOT SEEN. Owner: QA Tester (picture of a non-resisted pit).
6. Ledger: check `agent_design/tests/run_ledger.csv` for label prefix `T008-sw-trap-effects`.

STATUS: built
OUTPUTS: work/T008/software_report_sw-trap-effects.md; game source: Source/DelveDeeperTest/DDGameStore_World.cpp, Source/DelveDeeperTest/DDTraps.cpp; build log work/unreal_logs/build_20261227T052127Z.log; test log work/unreal_logs/test_t008_disarm_test_20261227T052342Z.log; results work/unreal_logs/shots/test_t008_disarm_test_20261227T052342Z/t008_disarm_test_results.txt
ISSUES: (1) Narrative Designer, via Producer: resisted-pit on-screen line says the floor drops out, contradicting the no-fall mechanic. (2) QA Tester: gust (trap_02) NOT RUN; broken-pit cover and dip NOT SEEN. (3) Producer: torch on a resisted gust decision still open. (4) Developer, via Producer: traps during level-change fade and the same-level gap. (5) The minimap overlap and SceneCarry warnings in the editor log are not from this change; owner to be named by the Producer.
