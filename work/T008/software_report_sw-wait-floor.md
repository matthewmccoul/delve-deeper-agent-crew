version: 1
task: T008
piece: sw-wait-floor (done-list item 9: "The wait after death depends on the floor, and its length reaches the judges")
author: development-software-engineer
status: built-in-part; build BLOCKED by another lane's files (link not reached); not tested
inputs read: work/T008/briefs/T008-sw-wait-floor.md; demo_done_list.md; GDD 02 Game Mechanics (Death, Time, Waiting); 03 AI Architecture; work/T008/design/day-rules.md sections 3 and 5; the game source files named in the brief
evidence label: STATIC (code and data inspected and edited); compile step for my files only (see Build)

## What was built (code and data)
1. Wait length depends on floor. `DDRules.cpp` `FDDRules::WaitDays(Rng, FloorNo)`: base and roll are scaled by `death.wait_floor_growth_pct` for each floor deeper than 1. Floor 1 is unchanged: 6 + d6 (7 to 12 days).
2. `DDRules.h`: new `WaitFloorGrowthPct = 100` field; `WaitDays` takes the floor number.
3. `rules.json` (`Plugins/DelveDeeperContent/Content/Data/rules.json`, death section): `"wait_floor_growth_pct": 100` (PROPOSAL). Loader line added in `DDRules.cpp` (`GetInt(Death, TEXT("wait_floor_growth_pct"), ...)`).
4. `DDGameStore_World.cpp` `ChooseWait`: `OutDays = FDDRules::Get().WaitDays(Rng, DemoFloorNo);` with `DemoFloorNo = 1` (the demo has one floor).
5. `DDGameStore_World.cpp` `AdvanceDay`: `DDWatchers::AssessAll(*Hero, Game.Day, Days);` so the whole advance's length reaches the judges. A Wait passes its full length once; a rest passes one day.
6. Judges' request carries the length: `DDWatchersAll.h` `DDJudge::FReport::DaysAdvanced` (default 1); `DDWatchers.h` `FDDWatcherRequest::DaysAdvanced` (default 1); `AssessAll(Hero, Day, DaysAdvanced = 1)`; `JudgeOne` and `AssessOne` take it and set it.
7. `DDWatchersAll.cpp` stand-in judge: when `DaysAdvanced > 1`, the reason text gets "away N days". The score is not changed by this line.

Score behaviour is unchanged on purpose. The stand-in absence term already reads days since the watcher last saw the hero, which for a Wait equals its length. The new field is for the record and the reason text.

## Decision record
`work/T008/design/decisions-wait-floor.md` (team decision; numbers are PROPOSAL; growth per floor is a placeholder because the GDD gives no per-floor curve).

## Build
- Ran `orchestration/unreal_build.sh` three times (the brief's limit: retry only when the failure is in files I did not touch, waiting 2 to 3 minutes between tries).
  - Attempt 1: log `work/unreal_logs/build_20261227T083715Z.log`, EXIT=6. Error in `DDGodsAct.cpp(58,17)`: `StartsWith` not a member of `UE::TSharedString<TCHAR>`. Not my file.
  - Attempt 2: log `work/unreal_logs/build_20261227T085543Z.log`, EXIT=6. Error in `DDSceneLayout.cpp(707,39)`: `ADDDemoDirector::NodeLocation` is private. Not my file.
  - Attempt 3: log `work/unreal_logs/build_20261227T090937Z.log`, EXIT=6. Errors in `DDTownFigure.cpp` (`OreKeyHere`, `OfferHeardKey`, `GetWorld`, `Hero` undeclared). Not my file; looks mid-edit.
- In the three logs, my files show no error lines: `DDRules.cpp`, `DDGameStore_World.cpp`, `DDWatchers.cpp` (and `DDWatchersAll.cpp` in attempts 1 and 2) compiled with no error and no C4458 in the log. The link step was never reached, so no `UnrealEditor-DelveDeeperTest.dll` was produced. This is compile evidence only.
- Another lane edited `DDWatchers.cpp` on disk during my work. I kept its changes and checked that my edits are still present (grep).

## Checks
- STATIC: my edits found by grep at the sites listed above; the only callers of `AssessAll`, `JudgeOne`, `AssessOne` and `WaitDays` are the ones updated.
- STATIC: `rules.json` death section read back after the edit (it has the new key).
- Compile (see Build): my files had no error lines.

## NOT RUN
- Link and editor run: NOT RUN - blocked by `DDGodsAct.cpp`, `DDSceneLayout.cpp`, `DDTownFigure.cpp` (other lane). No `unreal_test.sh` run, so no screenshot.
- The wait's length on the in-game day counter and in the message log: not run.
- The morning page: belongs to sw-morning-words, not this piece. Not touched.
- The Anthropic judging path does not yet write `DaysAdvanced` into its prompt (no prompt builder reads the days fields). The stand-in judge is the one that reads it.
- Floors 2 and later: TBD. Unreachable in the one-floor demo.

## Open ISSUES
- Build is blocked for the whole module by other-lane files: `DDGodsAct.cpp` (StartsWith), `DDSceneLayout.cpp` (private NodeLocation), `DDTownFigure.cpp` (OreKeyHere, OfferHeardKey, GetWorld, Hero). Owner: the lane working on those files (the Producer to route). I will rebuild once they compile.
- Growth per floor (100%) is a placeholder. Owner: Systems Designer, with the lead's decision if it matters before a second floor.
- Anthropic judge prompt does not carry `DaysAdvanced`. Owner: AI Integration Engineer when the real prompt is built.

FACT-FINDERS: CTP - Please question the wait-after-death decision in work/T008/design/decisions-wait-floor.md: one 7-to-12-day advance for a Wait, the floor scaling (doubling per floor, PROPOSAL, no approved curve), and the length reaching the judges only as a reason line, not a score change. Ask whether a 9.5-day average and the absence term (capped at 3 blocks) make a Wait too cheap or too harsh for the done-list item. Needed before the decision is treated as settled.

STATUS: needs-revision (code and data built; build blocked by other-lane files; runtime NOT RUN)
OUTPUTS: work/T008/software_report_sw-wait-floor.md; work/T008/design/decisions-wait-floor.md; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDRules.h; DDRules.cpp; DDGameStore_World.cpp; DDWatchers.h; DDWatchers.cpp; DDWatchersAll.h; DDWatchersAll.cpp; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/rules.json; build logs work/unreal_logs/build_20261227T083715Z.log, build_20261227T085543Z.log, build_20261227T090937Z.log
ISSUES: (1) Build blocked by other-lane files DDGodsAct.cpp, DDSceneLayout.cpp, DDTownFigure.cpp; owner: Producer to route to that lane. (2) Growth per floor placeholder (100%); owner: Systems Designer. (3) Anthropic judge prompt does not carry DaysAdvanced; owner: AI Integration Engineer. (4) Team decision to be reviewed once: see the FACT-FINDERS line above (CTP).
