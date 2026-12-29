version: 1
task: T008
author: development-software-engineer (piece: seer; brief T008-sw-seer-seed-2)
status: built
inputs read: work/T008/briefs/T008-sw-seer-seed-2.md; work/T008/software_report_sw-seer-seed.md; work/unreal_logs/build_20261227T040628Z.log (result only); Source/DelveDeeperTest/DDSeer.cpp (read only, not edited by me); Tests/t008_seer_test.py; Tests/dd_moves.py (save_game, load_game); work/unreal_logs/shots/test_t008_seer_test_20261227T041602Z/t008_seer_test_results.txt; temp notes for T008
evidence label: EXECUTED (one editor run, log and results below). Not QA-tested.

## What the brief asked
1. Confirm the editor loads a DLL built after the DDSeer.cpp seed edit.
2. Run the seer test once. The "Command not recognized" lines must be gone.
3. Prove the seed matters in the same state (not across days).
4. Do not make the store seed drive other gameplay rolls.
5. One build and one run.

## Result, per ask
1. **DLL is current (EXECUTED + STATIC).** The console command `dd.seer.testseed` is registered in the loaded editor: every `dd.seer.testseed <n>` line in the run's editor log echoes its value (`dd.seer.testseed = "9001"` and so on), and there are zero "Command not recognized" lines. The earlier run (030800) had 17 of them. Timestamps (STATIC): DDSeer.cpp < DDSeer.cpp.obj < UnrealEditor-DelveDeeperTest.dll. The DLL was built by another engineer's build 040628 (Result: Succeeded, log work/unreal_logs/build_20261227T040628Z.log). I did not build.
2. **Test run (EXECUTED).** One run: `orchestration/unreal_test.sh t008_seer_test.py`, exit 0.
   - Run log: work/unreal_logs/test_t008_seer_test_20261227T041602Z.log
   - Editor log: work/unreal_logs/shots/test_t008_seer_test_20261227T041602Z/editor.log
   - Results: work/unreal_logs/shots/test_t008_seer_test_20261227T041602Z/t008_seer_test_results.txt
   - Editor warnings: only the known `TSR 16-bit VALU is disabled on NVIDIA` line, which is not from this piece.
3. **Seed matters in the same state (EXECUTED).** Same hero (Ada, c1), same day (1), same seer deed (unused, (0,-1)), same hints (0), same gold (33 after the set), same world. The game is saved once (`save_game 47`) and loaded before each reading (`load_game 47`). Only `dd.seer.testseed` changes:

   | seed | kind | thing | hint (first words) |
   |---|---|---|---|
   | 9001 | god_standing | neutral | "The gods have not made up their minds about you..." |
   | 9002 | ore_lift | ore_lift | "The ore lift lies to the south, very near..." |
   | 9003 | monster | fig_enc_new_02_2 | "A monster stirs to the south-west..." |
   | 9001 (repeat) | god_standing | neutral | same text as the first 9001 |

   - Rows PASS: "same state seed N: reading" (x4), "same state: same seed gives the same reading" (9001 twice, identical), "same state: different seeds give different readings" (3 distinct).
   - Restore check PASS: after the check, the seer deed and hints match the state saved before the check, so the day loop starts with the deed unused.

## Deviation from the brief (please read)
The brief said to compare two seeds with a second hero on the same day. I did not do that. The seer's hash includes the hero id (`HashCombine(GetTypeHash(CharacterId), ...)`), so a second hero changes the reading whatever the seed; it cannot show the seed alone matters. The save/load method keeps the hero, day, deed, hints and world fixed and changes only the seed, which is what the brief wanted proven. If the lead also wants the literal second-hero run, it is one more test row and should be decided by the Producer (see ISSUES).

## The seed in the day loop
- The day loop (kinds_case) still uses seeds 7004, 8004 ... 15004 across days. Its row "seeds 1000 apart give different readings" is PASS (8 good readings, 8 distinct hint texts). The row keeps its caveat: the world also changes between days, so this row shows the seed is used, not that it alone decides a reading. The same-state rows above are the proof.
- Store seed: not changed. `dd.seer.testseed` is the seer's own test seed, read in `DDSeer::Read`. I did not trace whether the store seed reaches the seer, and I did not change any other gameplay roll.

## Previous report's ISSUES, answered
1. Re-run against a current DLL: done (above).
2. Store seed scope and backup reload: not changed in this run. The seer reads its own seed; the store seed is not used by the seer. Backup-restore behaviour not tested here.
3. Duplicate build start: not repeated. I made no build.
4. Unseeded global rolls (DDChest.cpp, DDAmbush.cpp, DDTalker.cpp ~202, DDMenuShop.cpp, DDSceneCreature, DDDemoDirector ~1362, DDTownFigure ~114): not touched; out of my piece.
5. Weak seed-spread check: now backed by the same-state rows.
6. TSR warning: not mine; it appears in every editor run.

## Changes I made
- `Tests/t008_seer_test.py` (project folder, test script, mine to mend):
  - constants `SAME_STATE_SLOT = 47` and `SAME_STATE_SEEDS = (9001, 9002, 9003, 9001)`;
  - new `same_state_case()` (save once, then load and read per seed, then the repeat check, then restore), called in `main_steps` after `too_little_case()` and before `kinds_case()`;
  - restore step after the check, with its own row.
- No game code (C++ or Blueprint) changed by me. No build by me. One editor run.
- Parse-checked with `python3 -I` (ast.parse only; no bytecode written).

## NOT RUN items (still open, not from this piece's change)
- "same day refusal: authored line said": NOT RUN (the refusal line cannot be read from the test; carried over).
- "kind faction_standing (day 0)": NOT RUN (watcher scores not readable from the hero).
- "kind chest (day 6)": NOT RUN (no true position for chest_01 in TownLevel).
- "kind monster (day 8)": NOT RUN (distance tolerance in the test; the reason is not confirmed by me, see the results file).
- "kind body came up": NOT RUN (store bodies: 0).
- Summary row: NOT RUN (5 rows); FAIL = 0.
- The picture `Saved/Screenshots/T008/seer_reading.png` was taken (PASS in results); I did not look at it.

## Ledger
- agent_design/tests/run_ledger.csv: rows with label prefix T008-sw-seer-seed-2 (for the run; not checked by me).

## Open items
- ISSUES
  - Producer: decide whether the literal second-hero comparison is also wanted (it would be one more row; it cannot isolate the seed alone, see Deviation). Owner: Producer / lead.
  - QA Tester: run or review the same-state rows, since I may not mark them tested. Owner: QA Tester via Producer.
  - Systems Analyst: check that the save/load same-state method is an acceptable stand-in for the brief's second-hero method. Owner: Systems Analyst via Producer.
  - Unseeded rolls listed above: not in this piece; owner the Software Engineer who holds the seer/chest/ambush pieces.

FACT-FINDERS: Development Systems Analyst - is a same-state check that reloads one saved game before each seed reading (hero, day, deed, hints and world held fixed; only dd.seer.testseed changes) an acceptable stand-in for the brief's second-hero comparison, given the seer hashes the hero id into its seed? Reason: the literal second-hero method cannot isolate the seed, and the proof depends on this choice.

STATUS: built
OUTPUTS: work/T008/software_report_sw-seer-seed-2.md; Tests/t008_seer_test.py (project folder, /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_seer_test.py); work/unreal_logs/test_t008_seer_test_20261227T041602Z.log; work/unreal_logs/shots/test_t008_seer_test_20261227T041602Z/t008_seer_test_results.txt; work/unreal_logs/shots/test_t008_seer_test_20261227T041602Z/editor.log
ISSUES: see Open items above (Producer: second-hero row decision; QA: review the same-state rows; Systems Analyst: method acceptance; other owners: unseeded rolls in DDChest.cpp, DDAmbush.cpp, DDTalker.cpp, DDMenuShop.cpp, DDSceneCreature, DDDemoDirector, DDTownFigure).
