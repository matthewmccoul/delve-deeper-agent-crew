version: 1
task: T008
piece: sw-trap-thief (search-and-traps, short name sw-trap-thief)
author: development-software-engineer
status: needs-revision
inputs read: work/T008/briefs/T008-sw-trap-thief.md; work/T008/software_report_sw-trap-looks.md; work/T008/fact_finding/sw-trap-looks.1-analyst.md; DelveDeeperTest/Tests/t008_disarm_test.py; DelveDeeperTest/Tests/dd_moves.py; run 1 and run 2 results and editor logs (paths below); temp notes for T008
evidence: EXECUTED (run 1 and run 2, both EXIT=0); STATIC for the code reading; SIMULATED for the cause of the game 0 dart NOT RUN

# T008 sw-trap-thief: thief find and disarm, and the armed gate

## 1. What I changed

Only one file was edited: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_disarm_test.py` (game project Tests folder). No game C++, no shared files (DDGameTypes.h, DDGameStore.cpp/.h, DDDemoDirector.cpp, DDTalker.cpp, words.json), no trap code, no build. Nothing was written into `work/T008/code/`.

1. **Armed gate in `find_and_disarm(tid)`.** Before each find step the script reads `IsTrapSprung` and `IsTrapDisarmed`. If either is not False, the step is recorded as `NOT RUN` with the reason ("trap not armed before search: ..."), not FAIL. If both are False, an INFO row "armed before search" is written. This follows the analyst's finding that the earlier 45-press dart failure was a setup fault (the trap had already sprung, so the notice roll returned early in `IsArmed()`).
2. **`part_thief()` now enters the dungeon.** The missing `m.go_down()` is added. Order per game: `start_hero("thief")`, `m.call(m.store(), "set_seed", 7100 + 37 * game)`, `ok = yield from m.go_down()` (on False: NOT RUN "thief did not reach the dungeon", and the game is skipped), `wait_plates()`, `stand_at_point(NEAR[tid], d=0.0)`, then `find_and_disarm`. The earlier stand_at_point before start_hero is removed. Each game starts a fresh hero, so each find begins in a fresh place.

## 2. Runs

Two runs of the test were made. Run 1 was the one the brief asked for. **Run 2 was an accidental duplicate**: I started `unreal_test.sh` a second time while the first background run was still in progress (task bng0a4c6x). The two runs did not overlap in game state; run 2 started after run 1 had ended. Both are reported here. Run 2 wrote over the shared `Saved/Screenshots/T008/t008_disarm_test_results.txt`; both runs have their own copy in `work/unreal_logs/shots/`, which are intact.

| run | folder | EXIT | rows | result |
|---|---|---|---|---|
| 1 | `work/unreal_logs/shots/test_t008_disarm_test_20261227T021354Z/` | 0 | 52 | END PASS |
| 2 (duplicate) | `work/unreal_logs/shots/test_t008_disarm_test_20261227T021654Z/` | 0 | 47 | END PASS |

Editor logs: `.../test_t008_disarm_test_20261227T021354Z/editor.log` and `.../test_t008_disarm_test_20261227T021654Z/editor.log`. Results: `t008_disarm_test_results.txt` in each folder.

## 3. Warrior part (both runs, EXECUTED)

- start_hero PASS (Pip, warrior); go_down PASS to Dungeon; DDTrapPlate actors found=3.
- trap_pit_01 sprung: `DDEVENT trap ... trap_pit_01 result=sprung damage=0`, gust puts out the torch. PIC sprung_trap_pit_01 PASS.
- trap_dart_01 sprung: `result=sprung damage=4`. PIC sprung_trap_dart_01 PASS.

## 4. Thief part: find and disarm (EXECUTED)

Run 1 is the first pass. Run 2 repeated the same sequence and matches it on each point below.

**Game 0 (dart): NOT RUN in both runs, correctly.** `find-trap_dart_01 | NOT RUN | trap not armed before search: IsTrapSprung=True IsTrapDisarmed=False`. The gate worked as designed. The reason is below (section 5).

| game (run 1 / run 2 id) | trap | pre-check | find | disarm |
|---|---|---|---|---|
| 1 (211446 / 211744) | pit | armed | PASS, 4 presses | FAIL (sprung, damage=6 / damage=6) |
| 2 (211506 / 211805) | dart | armed | PASS, 1 press | PASS (result=disarmed) |
| 3 (211523 / 211823) | pit | armed | PASS, 7 / 4 presses | FAIL (sprung, damage=5) |
| 4 (211547 / -) | pit | armed | PASS, 4 presses | FAIL |
| 5 (211608 / 211845) | pit | armed | PASS, 6 / 6 presses | PASS (result=disarmed) |
| run 2 game 211821 | pit | - | NOT RUN: "thief did not reach the dungeon" (see section 6) | - |

Totals, for the rows the test actually reached:
- Pit disarm: 7 attempts, 2 PASS, 5 FAIL. Every FAIL was a sprung trap at the disarm roll, not a non-trigger. Sample is small; the rate is in line with the about 25-40% chance `TrapDisarmChancePct` gives at difficulty 3 (STATIC reading of DDRules/DDTraps), but it is not measured.
- Dart disarm: 2 attempts, 2 PASS (run 1 game 2, run 2 game 211805).
- Find: every armed find PASSed, with 1 to 7 search presses. `IsNoticed=True` after each. No find ever failed when the trap was armed.
- Screenshots: found_/disarmed_ PIC rows PASS. I looked at `Saved/Screenshots/T008/found_trap_pit_01.png` (run 2): it shows the dungeon view with the message "You find nothing." and does not show the found plate. **Trap size and placement in the find picture: NOT SEEN.**

## 5. The game 0 dart NOT RUN: cause (SIMULATED, from the editor log)

Both runs show the same thing: the first thief game after the warrior part finds the dart already sprung. The editor log of run 2 gives the order (editor.log line numbers):

- 6852, 02.17.32.336: warrior's dart sprung (damage=4).
- 6899, 02.17.36.317: `DDEVENT save new game=20261226-211736-E2D5A2` (the thief's game 0; results row 8).
- **7040, 02.17.36.334: `DDEVENT trap character=c1 trap=trap_dart_01 result=sprung damage=3`.** This is 17 ms after the new game was saved. The thief's game 0 then reports the dart as sprung at its find step (results row 11, NOT RUN, IsTrapSprung=True). The next game save is at line 11229 (02.17.44.738, game 211744).

In run 1 the same thing happened, with the same line order: warrior's dart sprung at line 6852 (02.14.34.082); `save new game=20261226-211438-234CA3` at line 6899 (02.14.38.075); `result=sprung damage=3` at line 7040 (02.14.38.090). Results row 11 is NOT RUN the same way. **Correction (PROPOSAL 3, 2026-12-27):** the sprung event is not a re-trigger by the warrior. There is one pawn, and it was still standing on the trap_dart_01 plate (the warrior's last plate; the pawn did not leave the dungeon). Character ids restart at `c1` in each new game, so when `start_hero` ran new_game and new_character in the same frame, the pawn's active character had already become the new game's hero `c1` (the thief), and the plate sprang it: `character=c1 ... result=sprung damage=3`. That happened 17 ms after the save, before the thief was placed and `apply_active` ran. The plate has no check on the hero's level or Place, which is why a town hero could be sprung on by a dungeon plate (gate added, see the 2026-12-27 section). Later games are not affected: the dart was armed in run 1 game 2 and run 2 game 211805, and the pit was armed in every thief game's pre-check.

This has not been confirmed. Two readings are possible:
- **Test ordering (the likely trigger, STATIC/SIMULATED; the 2026-12-27 rerun tests it):** the warrior part ends with the pawn on the dart plate, so the old pawn is still on the plate when the thief's game starts. Fixed in the test by moving the warrior off the plate at the end of `part_warrior()` (PROPOSAL 1).
- **Possible game defect:** a pawn from a finished game should not still be in the level and firing plates after `save new game`. If that is the cause, the defect is in the level or new-game path, not in trap code.

I did not change the test and did not rerun it. The brief said run once; the duplicate run was accidental; and whether this is a test fault or a game defect is not settled. A rerun needs the Producer's OK, and the question goes to the analyst (below).

## 6. Other observation: run 2 game 211821 did not reach the dungeon (not a trap defect)

Run 2 row 28-29: `start_hero` PASS ("placed by ApplyActiveCharacter", TOWN), then `go_down | FAIL | no doorway to dungeon in this level; ... doorways: DDSceneDoorway_1 to=town at (5600,-330,150); DDSceneDoorway_0 to=town at (5600,-320,105)`. The hero was placed at a town-building interior doorway, not the town doorway. In the run 2 editor log, `save new game=20261226-211821-9935E1` is at line 19907 (02.18.21.999). The next line is the next game's save at line 19990 (02.18.23.688, game 211823). No `ADDSceneLayout` or `UDDSceneCarry: placed player` line falls between them. In the normal games the town layout is rebuilt about 2 s after each save (for example, save at 15594, `ADDSceneLayout town_layout.json` at 15703). So game 211821 got no town layout rebuild at all. Its doorway list shows the town interior, which fits that. The next start_hero (211823) placed the hero normally. Trap code is not involved; this is a new-game/placement issue. Its owner is the Software Engineer for the town/layout path, and it needs a look. Not fixed here (out of trap scope).

## 7. Warnings in the editor logs (not trap errors)

- `LogTemp: DDEVENT minimap footprints overlap` at 5,2 (foreman_office, puzzle_clue_site) and 6,4 (smelter_hall, puzzle_controls_site) (World Designer / UI).
- `UDDSceneCarry: no ADDSceneSpawn with id 'from_town' in this level` (24 lines in run 1's editor.log; the same pattern appears after each save in run 2) (Software Engineer, scene carry; its look is for the town/layout path, with the same root as section 6).
- `GetSimulationTimeStep() - Max iterations 8 hit ... DDDemoCharacter_0` (several).
- D3D12 TSR 16-bit VALU warning (renderer; no action).

## 8. Changes not made, and why

- No trap code changed. The run shows no trap defect that I can attribute to trap code. The pit disarm FAIL rate and the game 0 re-trigger are open questions, not proven defects.
- No rerun. Run 1 is the one run the brief asked for; run 2 was accidental.

## 9. NOT RUN and NOT SEEN

- NOT SEEN: trap model size and placement in the found and disarmed pictures (the found picture does not show the plate). The chest-size rule (t008-giant-chests) covers chests only; the pictures are after 10:10 and are valid for light and colour.
- NOT SEEN: wall orientation (carried from sw-trap-looks); non-resisted pit dip and broken-pit cover (carried).
- NOT RUN: a fixed rerun with `go_up()` before the thief part; waits for the Producer's OK.
- NOT RUN: the ledger check (`agent_design/tests/run_ledger.csv`, label T008) is for the Producer or QA to confirm; I did not write to it.

## 10. Open items and owners

- **Game 0 dart re-trigger (test ordering or game defect?)**: Software Engineer (me) with the Systems Analyst. Proposed fix (PROPOSAL, needs Producer OK for a rerun): `m.go_up()` at the end of `part_warrior()`, plus a check that the thief's game 0 dart is armed.
- **Pit disarm fails 5 of 7**: Systems Designer, to decide whether a failed disarm is supposed to set the trap off (the GDD says only "a found trap can be disarmed or avoided. A triggered trap goes off."), and whether the chance is right. This is not an approval and not a rule change.
- **Run 2 game 211821 placement into a town interior**: Software Engineer (town/layout path), to look at why no layout rebuild happens after `save new game`.
- **Duplicate run**: record in the ledger that run `test_t008_disarm_test_20261227T021654Z` was an accidental second run; Producer to note it.
- **Carried from sw-trap-looks**: wall orientation NOT SEEN; torch-on-resisted-gust is a Producer decision; non-resisted pit dip and broken-pit cover NOT SEEN; extra GameSerial reset at DDGameStore.cpp 1117 to confirm; minimap overlap warnings (World Designer / UI).

FACT-FINDERS: Systems Analyst - In two runs, the first thief game after the warrior part found trap_dart_01 already sprung. The editor log shows a second sprung event from the warrior's pawn 17 ms after the thief's new game was saved, before the thief was placed. Is this a test-ordering fault (warrior stays on the plate) or a game defect (a leftover pawn from a finished game still fires plates in a new game)? Needed before any rerun, because the fix differs.

FACT-FINDERS: CTP - Pit disarm failed 5 of 7 times in two runs, and each failure set the trap off. Should a failed disarm roll trigger the trap (GDD only says "a triggered trap goes off"), and is the rate right? Question for the Systems Designer, to be framed so the Producer can route it.

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-trap-thief.md; DelveDeeperTest/Tests/t008_disarm_test.py (edited); work/unreal_logs/shots/test_t008_disarm_test_20261227T021354Z/ (run 1); work/unreal_logs/shots/test_t008_disarm_test_20261227T021654Z/ (run 2, duplicate)
ISSUES: (1) Game 0 dart re-trigger: test ordering vs game defect; proposed go_up() fix needs Producer OK for a rerun; owner Software Engineer with Systems Analyst. (2) Pit disarm fails 5 of 7: rule question for Systems Designer. (3) Run 2 game 211821 placed in a town interior with no layout rebuild: owner Software Engineer (town/layout). (4) Accidental duplicate run 2: Producer to record. (5) NOT SEEN trap size in found picture; carried NOT SEEN items from sw-trap-looks. (6) Ledger check for label T008 by Producer or QA.

## 11. Rerun under T008-sw-trap-thief-2 (2026-12-27)

evidence: STATIC (the edits, read back in source); EXECUTED (one compiling build of each edited file, plus one no-op check, and one run, with logs below). Nothing here is QA-tested.

### 11.1 What changed

1. **PROPOSAL 1, test ordering (`Tests/t008_disarm_test.py`, `part_warrior()`).** After the warrior sets off both plates, the warrior steps back onto `NEAR["trap_dart_01"]` only as a stand, then the test waits 0.5 s. The stated aim is that the warrior's pawn leaves the dart plate before the thief's game starts. This is the "and/or" option; the `dd_moves.py` `start_hero` change (apply_active before the first yield) was not made. `dd_moves.py` is a shared helper, and one fix was enough for the brief.
2. **PROPOSAL 2, plate gate (`Source/DelveDeeperTest/DDTraps.cpp`, `ADDTrapPlate::TickState()`).** A plate now springs only for a hero whose `Place` matches this level (`TownLevel` map name gives Town, anything else Dungeon). The check runs after the `CharId.IsEmpty()` test and before the resist roll, so a refused hero uses no dice. The map-name string is duplicated from DDDemoGameMode.cpp because `IsTownWorld()` is private.
   - **Limit of this gate:** it stops a hero who is not on this level. It does not stop a leftover pawn from a finished game that is still on the level and whose hero is in the dungeon. If the leftover-pawn reading is the real cause, this gate does not cover it.
3. **Logging (`Source/DelveDeeperTest/DDGameStore_World.cpp`, `TryDisarmTrap`).** Each try now writes a DDEVENT trap row with `chance` and `dex_mod`, and `difficulty`:
   - failed: `result=disarm_failed chance=%d dex_mod=%d difficulty=%d`
   - success: `result=disarmed chance=%d dex_mod=%d difficulty=%d`
   - The chance formula is unchanged: `Clamp(TrapDisarmChancePct(DexMod) - 5 * DisarmDifficulty, 0, 100)`.
4. **Armed gate and one row per try (`Tests/t008_disarm_test.py`, `find_and_disarm`).** Before the find, a `pre-<trap>` row records IsTrapSprung and IsTrapDisarmed. If either is not False, the step is NOT RUN. Each disarm try writes exactly one `try-<trap>` row (PASS or ROLL-FAILED) with both flags read after the try.
5. **Failure behaviour unchanged.** A failed disarm still springs the trap (`SpringTrap(..., false)`, no resist roll). This was left as it is, as the brief asked, and it is a Systems Designer question (section 11.5).

### 11.2 Build (honest count)

The brief asked for one build. Three invocations were made:
- a. `work/unreal_logs/build_20261227T050357Z.log`: compiled DDTraps.cpp (PROPOSAL 2), linked, Result: Succeeded, EXIT=0.
- b. `work/unreal_logs/build_20261227T050434Z.log`: compiled DDGameStore_World.cpp (logging, which came after build a), linked, Result: Succeeded, EXIT=0. This DLL holds both edits.
- c. `work/unreal_logs/build_20261227T050446Z.log`: a duplicate status call. "Target is up to date", 0 actions, Result: Succeeded, EXIT=0. No compile and no code change.

Build a was not in my earlier summary; it is recorded here from its log. There were two compiling builds, because the logging edit came after the first build. No test was run between them.

### 11.3 Run (EXECUTED)

- One run: `orchestration/unreal_test.sh t008_disarm_test.py`, EXIT=0, END PASS, 56 rows.
- Wrapper log: `work/unreal_logs/test_t008_disarm_test_20261227T050529Z.log` is **0 bytes**. The wrapper wrote nothing to it, so the run's evidence is the files below, not that log.
- Results: `work/unreal_logs/shots/test_t008_disarm_test_20261227T050529Z/t008_disarm_test_results.txt` (56 rows; EXIT=0 and END PASS are from the run output).
- Editor log copy: `.../test_t008_disarm_test_20261227T050529Z/editor.log`; `window_log.txt` in the same folder; 5 PNG files in that folder (periodic window shots at 00:05:55 to 00:07:57). The results file has 14 PIC rows, each naming a picture under the project's `Saved/Screenshots/T008/`; I did not open those pictures in this rerun.

Results, by row:
- **Game 0 (warrior Pip, c1):** set-off trap_pit_01 PASS; set-off trap_dart_01 PASS. The warrior ends off the dart plate (PROPOSAL 1 step).
- **Thief games 1 to 6** (`start_hero` PASS, `go_down` PASS, 3 plates found, `pre-` armed in all six):

| thief game | trap | find (presses) | try row | DDEVENT (time) |
|---|---|---|---|---|
| 1 | dart | PASS (1) | ROLL-FAILED | disarm_failed, then sprung damage=1 (05:06:25) |
| 2 | pit | PASS (4) | ROLL-FAILED | disarm_failed, then sprung damage=6 (05:06:46) |
| 3 | dart | PASS (1) | PASS (disarmed) | disarmed (05:07:03) |
| 4 | pit | PASS (7) | ROLL-FAILED | disarm_failed, then sprung damage=5 (05:07:27) |
| 5 | pit | PASS (4) | ROLL-FAILED | disarm_failed, then sprung damage=5 (05:07:47) |
| 6 | pit | PASS (6) | PASS (disarmed) | disarmed (05:08:10) |

- Every try in this run logs `chance=34 dex_mod=2 difficulty=3` (the thief, c1). The chance is the formula value: TrapDisarmChancePct(2) minus 5 x 3, clamped (DDGameStore_World.cpp:1271).
- Each failed try writes two game rows: `disarm_failed`, then `result=sprung`. This is the unchanged failure behaviour.
- The game 0 dart re-trigger did not happen. The dart was armed at thief game 1 (`pre-trap_dart_01 ... IsTrapSprung=False`). This fits the test-ordering reading. It is one run, so it is consistent with the reading, not proof of the cause.
- Warrior game 0 pit: `result=resisted` then `result=sprung damage=0` (05:06:02); this is the existing resist behaviour, not changed here.
- Every game reached the dungeon, so the run 2 game 211821 placement failure (section 6) did not recur in this run. It is still unexplained.

### 11.4 Totals and what they mean

- This run: pit 4 tries, 1 PASS, 3 FAIL; dart 2 tries, 1 PASS, 1 FAIL.
- Across the three runs with the thief part (sections 4 and 11.3): pit 11 tries, 3 PASS, 8 FAIL (counting every fail, including the "sprung" ones); dart 4 tries, 3 PASS, 1 FAIL. These counts are not independent. The seed is `7100 + 37 x game` in every run, so the same game index draws the same numbers each time. The 34% per-try chance is a formula value, not a measured rate. Treat the pit rate as not established.

### 11.5 Open items

- **Failed-disarm rule and pit rate (Systems Designer):** should a failed disarm spring the trap (current behaviour), and is 34% at difficulty 3 with Dex 2 the intended chance? Not changed here.
- **Leftover pawn in a new game (Software Engineer, with the Systems Analyst):** the gate in 11.1(2) does not stop a leftover pawn that is still in the level. Needed only if the leftover reading is confirmed.
- **Minimap footprint overlap** at 5,2 (foreman_office, puzzle_clue_site) and 6,4 (smelter_hall, puzzle_controls_site) (World Designer / UI). Not trap scope.
- **`UDDSceneCarry: no ADDSceneSpawn with id 'from_town'`** (24 lines this run; 16 in the earlier run 021654Z, so it predates this task). Software Engineer, town/layout path.
- **`CharacterMovement` "Max iterations 8 hit"** for DDDemoCharacter_0 (low priority). D3D12 TSR 16-bit VALU warning (renderer; no action).
- **Ledger:** rows for label T008 are for the Producer or QA to read. I did not write to `agent_design/tests/run_ledger.csv`.

### 11.6 NOT RUN and NOT SEEN

- NOT RUN: the `start_hero` apply_active-before-yield option in `dd_moves.py` (not needed under the "and/or").
- OUT OF SCOPE, not run: the 0.6 s travel window; whether traps can fire during a level-change fade.
- NOT SEEN: trap model size and placement in the found and disarmed pictures (carried from section 9).
- NOT RUN: a QA test. This is a run of the crew's test script, not a QA verdict.

STATUS: built
OUTPUTS: work/T008/software_report_sw-trap-thief.md (section 11 added); DelveDeeperTest/Source/DelveDeeperTest/DDTraps.cpp (edited); DelveDeeperTest/Source/DelveDeeperTest/DDGameStore_World.cpp (edited); DelveDeeperTest/Tests/t008_disarm_test.py (edited); work/unreal_logs/test_t008_disarm_test_20261227T050529Z.log (0 bytes, wrapper log); work/unreal_logs/shots/test_t008_disarm_test_20261227T050529Z/ (results, editor.log, 5 PNG, window_log.txt); work/unreal_logs/build_20261227T050357Z.log; work/unreal_logs/build_20261227T050434Z.log; work/unreal_logs/build_20261227T050446Z.log
ISSUES: (1) Failed-disarm rule and the 34% chance: Systems Designer. (2) Leftover pawn in a new game: Software Engineer with the Systems Analyst; the PROPOSAL 2 gate does not cover it. (3) Minimap footprint overlaps: World Designer / UI. (4) from_town ADDSceneSpawn warning and run 2 game 211821 placement: Software Engineer, town/layout path. (5) Ledger rows for T008: Producer or QA.
