version: 1
task: T008
piece: seer (seed) — brief work/T008/briefs/T008-sw-seer-seed.md (label T008-sw-seer-seed)
author role: development-software-engineer
status: needs-revision
inputs read: work/T008/briefs/T008-sw-seer-seed.md; work/T008/software_report_sw-seer-north.md; agent_design/tests/logs/T008-inquiry-systems-sw-seer-north-1__20261227T010350Z.json; DDSeer.h, DDSeer.cpp, Tests/t008_seer_test.py, Tests/dd_moves.py (project); build logs 030554, 030729 and later 0307xx–0326xx; test log work/unreal_logs/test_t008_seer_test_20261227T030800Z.log; editor log work/unreal_logs/shots/test_t008_seer_test_20261227T030800Z/editor.log; results Saved/Screenshots/T008/t008_seer_test_results.txt; temp notes for T008.
evidence label: EXECUTED for the build (030554) and the test run (030800); STATIC for the code edits and the DLL/log inference; SIMULATED for the cause of the stale DLL (not confirmed by a fresh run).

## Summary

The seer no longer uses the global `GenerateNewSeed` for its readings. One stream is made per reading, seeded from hash(hero, day), with a test-only override `dd.seer.testseed <n>` (0 = off). The code change is built and linked. But the test run did NOT exercise the seed: the running editor did not know the console variable, so every seed call was refused. The "seeds 1000 apart give different readings" row reported PASS, but that PASS is VOID. It is explained by the world changing between days, not by the seed. The brief's requested proof is therefore not yet shown. A fresh run against the current DLL is needed (see ISSUES).

## What changed

- `Source/DelveDeeperTest/DDSeer.cpp` only (no header change, DDGameStore not touched, DDSeer.h unchanged):
  - File level: `#include "HAL/IConsoleManager.h"`, `static TAutoConsoleVariable<int32> CVarSeerTestSeed("dd.seer.testseed", 0, ...)`, `static FRandomStream* GReadingDice`, and an RAII scope `FReadingDiceScope`.
  - `Pool` (god pick) and `MakeHint` (standing and place branches) draw from `GReadingDice` when a reading is in progress; otherwise they make their own stream (DDTalk.cpp callers unchanged).
  - `Read()` now seeds one `FRandomStream` from `HashCombine(GetTypeHash(CharacterId), GetTypeHash(Day))`, hashes in `CVarSeerTestSeed` when it is not 0, and sets the reading-dice scope for the reading.
  - Left unchanged on purpose: `Offer` (its own GenerateNewSeed), `FillRumour` (Hobb's rumours), and other unseeded rolls in other files (DDChest.cpp, DDAmbush.cpp, DDTalker.cpp ~202, DDMenuShop.cpp, DDSceneCreature, DDDemoDirector ~1362, DDTownFigure ~114). Those are for the lead.
- Behaviour change to note: with no test seed, the same hero on the same day now gets the same reading (replayable). Analyst question 2 (same reading after restoring a backup on the same day) is still open for the lead.
- `Tests/t008_seer_test.py`: per day in `kinds_case`, `m.cmd("dd.seer.testseed %d" % seed)` with seed = 7004 + 1000·n, reset to 0 before return; each reading recorded as (seed, kind, thing, hint); new `seed_spread_summary(out)`: NOT RUN if fewer than 2 readings, PASS if at least 2 distinct hint texts, FAIL otherwise. The summary row says "the world also changes between days" as a caveat. Kinds that never come up are NOT RUN, not FAIL (per Analyst Proposal C).

## Build

- `build_20261227T030554Z.log` (bczxr4kh8): Result: Succeeded, 18 actions, 93.79 s, linked `UnrealEditor-DelveDeeperTest.dll`. It did NOT recompile DDSeer.cpp. (EXECUTED)
- `build_20261227T030729Z.log` (bt23cmzxi): my duplicate start, which I should not have made (brief: do not start the same build twice). Failed (OtherCompilationError) at `DDMenuCreate.cpp(27,1): fatal error C1083: Cannot open include file 'Widgets/Layout/SVerticalBox.h'`. That file is not mine and I did not edit it. DDSeer.cpp [2/5] compiled in this run. No link. (EXECUTED)
- Later builds by others (not mine, causes not read): 031018, 031658, 031709, 032128 Failed (OtherCompilationError); 032600 Succeeded and linked the DLL, with no DDSeer compile in its log; 032724 and 032934 Succeeded in about 2 s. (EXECUTED log; the content of the linked DLL is not verified)
- DDTestInput.cpp(174,8) C4996 (InputKey deprecation) warning: not mine.

## Test run (EXECUTED)

- Command: `orchestration/unreal_test.sh t008_seer_test.py` (single run, background, exit 0).
- Log: `work/unreal_logs/test_t008_seer_test_20261227T030800Z.log`; screenshots `work/unreal_logs/shots/test_t008_seer_test_20261227T030800Z/` (7 files); editor log `work/unreal_logs/shots/test_t008_seer_test_20261227T030800Z/editor.log`; results `Saved/Screenshots/T008/t008_seer_test_results.txt`.
- Result: 54 rows, 0 FAIL, 5 NOT RUN, seed-spread row PASS (VOID, see below).
- PASS (unchanged from before): start_hero, read_hero, map cells north up, talk too little, too little gold nothing taken, talk day 0 / same day, same-day refusal nothing taken, PIC-seer_reading, rest_at_inn and talk days 1–15, failed vision days 3, 4, 14, failed vision half price, faction_standing (day 11: threatening, "The bandits are sour toward you. Keep your purse close.").
- NOT RUN: same-day refusal authored line (DDTalker.cpp line 324 posts it but does not set LastSaid/SaidCount); kind monster (day 5: "distance a floor node has more than one layout position; gap=0 (tol 2)"); kind chest (day 6: "no true position for chest chest_01"); kind god_standing ("did not come up in the 16 days tried"); kind body ("no dead hero's body lies in the world (store bodies: 0)").

## The seed-spread PASS is void (EXECUTED evidence)

- The editor log has `Command not recognized: dd.seer.testseed <n>` for all 17 calls: `0` and the 16 seeds 7004 … 22004 (editor.log lines 2295–6171).
- `LogConsoleManager: Warning: Performance warning: Many (31) failed FindConsoleObject() for 'dd.seer.testseed'.` (editor.log line 6024).
- Cause (STATIC + EXECUTED): the editor loaded `Binaries/Win64/UnrealEditor-DelveDeeperTest.dll` at 03.08.14 (editor.log line 1304). That DLL is from build 030554, which did not compile DDSeer.cpp, so it did not contain the `TAutoConsoleVariable`. My earlier note that "the object is current from 021054" was wrong: the object the DLL used predates the CVar code.
- Consequence: the seed never reached `DDSeer::Read`. Every reading in this run came from the hash of (hero, day) alone. The 13 good readings and 12 different hint texts come from the world changing between days (the test ran through days 1–15). The PASS does not show that seeds change readings.
- Not verified: whether the DLL from build 032600 contains the CVar. Glob's ordering suggests `DDSeer.cpp.obj` is newer than `DDSeer.cpp` (a weak signal: Glob sorts by time but I could not read the times), and the source contains the CVar (Grep: DDSeer.cpp lines 21–23 and 747). I could not search the DLL for the string (the search tool cannot match UTF-16 text in the binary, and `stat` on /mnt/c is blocked).

## NOT RUN

- The seed-spread proof itself (readings differ with the seed, with the world held fixed): NOT RUN, the seed was refused. Needs a fresh run.
- Same-day authored refusal line (above).
- Monster and chest true positions (above); god_standing; body.
- Minimap screenshot.
- Same-state replay proof (same hero and day, same reading after a reload): NOT RUN; would need a second hero on the same day.

## ISSUES

1. Owner: Producer. The test run used a DLL without the console variable, so the seed check did not test seeding. The brief allows one re-run only when just the test script changed; here the DLL also changed (build 032600). Ask the lead for permission for one re-run against the current DLL, after checking that the editor loads `UnrealEditor-DelveDeeperTest.dll` built after the CVar edit. Expect "Command not recognized" to be gone if the fix holds.
2. Owner: Producer / lead. Decide whether the store seed (Analyst Proposal B) should drive all gameplay rolls, and whether a seer reading should be the same after reloading a backup on the same day (Analyst question 2). Proposal B was NOT done here.
3. Owner: Producer. Build discipline: I started build bczxr4kh8 and then bt23cmzxi at the same time (disclosed above). The second failed on DDMenuCreate.cpp, which is another engineer's.
4. Owner: other engineers. Unseeded global rolls remain in DDChest.cpp, DDAmbush.cpp, DDTalker.cpp (~202), DDMenuShop.cpp, DDSceneCreature, DDDemoDirector (~1362) and DDTownFigure (~114). Not touched.
5. Owner: lead. Seed-spread check is weak even when working: days also change the world. A same-state proof needs a second hero on the same day.
6. Owner: Producer. Editor log warning `TSR 16-bit VALU is disabled on NVIDIA` (LogD3D12RHI): not mine.

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-seer-seed.md; Source/DelveDeeperTest/DDSeer.cpp (project, edited); Tests/t008_seer_test.py (project, edited); work/unreal_logs/build_20261227T030554Z.log; work/unreal_logs/test_t008_seer_test_20261227T030800Z.log; work/unreal_logs/shots/test_t008_seer_test_20261227T030800Z/editor.log
ISSUES: see the numbered list above (owners named in each item).
FACT-FINDERS: systems-analyst - Is a seed-spread check that passed only because the world changed between days (and whose console seed was never applied) acceptable evidence for the seer's replay rule? Needed before the lead decides on the seed-scope question (ISSUES 2).
