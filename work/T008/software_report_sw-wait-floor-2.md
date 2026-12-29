version: 1
task: T008
piece: sw-wait-floor-2 (rest)
author role: development-software-engineer
status: built
inputs read: work/T008/briefs/T008-sw-wait-floor-2.md; work/T008/design/decisions-wait-floor.md; work/T008/analysis/systems_07.md (lines ~400-406); work/T008/fact_finding/sw-wait-floor.1-ctp.md; work/T008/software_report_sw-wait-floor.md; DDWatchers.cpp (JudgeOne); DDWatchersAll.cpp; Tests/dd_moves.py; Tests/t008_after_death_test.py; Tests/t008_day_play_test.py; npc_dialogue.json (hobb subjects); temp notes for T008
evidence label: EXECUTED (editor run, log below) for the wait and inn-night path at 10 days; STATIC for the code fix and the 7 to 9 day arithmetic (not run)

## What was built

1. **Fix in `JudgeOne`** (`Source/DelveDeeperTest/DDWatchers.cpp`, lines ~867-881). A deed heard since the last night now sets the last sighting to the first day of the absence, never earlier than the greeting day:
   - `bHeardSinceLastNight` is set when any deed count rose since the snapshot.
   - `LastSeen = FMath::Max(State.GreetDay, Day - FMath::Max(1, DaysAdvanced) + 1)` when a deed was heard. Otherwise `LastSeen = State.GreetDay`, as before.
   - One rest (DaysAdvanced = 1) gives `LastSeen = Day`, the same as the old behaviour.
   - Result: a wait of N days gives `DaysSinceSeen = N - 1`. N = 10 gives 9/3 = 3, so `absence -3`. N = 7 to 9 gives 2, so `absence -2`. The numbers are the team's (decisions-wait-floor.md); nothing else was changed.
   - No live LLM judge or prompt was built. The stand-in judge (`FDDStandInMind`) is the only judge in the run.
2. **New test** `Tests/t008_wait_floor_test.py` (own helpers; it does not import `t008_after_death_test.py`, which runs its steps at import). It writes `Saved/Screenshots/T008/t008_wait_floor_test_results.txt`.

No other project source was changed in this piece. The earlier wait-floor changes (WaitDays floor scaling, `wait_floor_growth_pct`, `AssessAll(..., DaysAdvanced)`) are from the earlier job and are unchanged here.

## Build

- `work/unreal_logs/build_20261227T095052Z.log`: `Result: Succeeded`, `Target is up to date`, 0 actions. The DLL is newer than the sources, so the build tool counts the `JudgeOne` fix (in `DDWatchers.cpp`) as compiled. The fix text is confirmed in the source by Grep (lines 867-881). I could not read file times directly (`stat` is blocked outside the crew folder), so this rests on the build tool's up-to-date check, not on a compile I watched.
- Earlier builds in this job, for the record: `build_20261227T093137Z.log` failed in other lanes' files (`DDGameStore_Play.cpp` `MeleeMissPctOf`, `DDMenuPack.cpp`). `build_20261227T093727Z.log` failed in `DDGameStore.cpp` (`MorningSnapshot`). Both are in other lanes' work, not mine. The later build is clean.

## Run (EXECUTED)

- Command: `orchestration/unreal_test.sh t008_wait_floor_test.py` (visible editor, Dec 27 09:55 run).
- Editor test log: `work/unreal_logs/test_t008_wait_floor_test_20261227T095517Z.log`.
- Screenshots: `work/unreal_logs/shots/test_t008_wait_floor_test_20261227T095517Z/` (5 files; the run's own pictures, not judged here).
- Rows (`Saved/Screenshots/T008/t008_wait_floor_test_results.txt`), all PASS:
  - Brann (warrior) started; `hobb` raised to 60 (start score 45, so 15 above; the brief asked for at least 3 above).
  - Coin given to Hobb on the death day; no greeting that day.
  - Hero walked to the dungeon and was killed by monster mon_1 (hp 0).
  - `choose_wait` returned 10 days; the day went 1 -> 11 (the wait advanced the day by its length).
  - Hobb's judging line: `DDEVENT watcher hobb 60 -> 60 (STAND-IN: gave:coin x1 +3, absence -3, away 10 days; move +0.)`. The reason contains `absence -3` and `away 10 days`.
  - Sela (warrior) started; one inn night: day 1 -> 2 (one day); no `away` line after the night.
- Editor log: `Saved/Logs/DelveDeeperTest.log`; `python3 -I orchestration/editor_log.py` read after the run. New warnings in this run:
  - `LogTemp: DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)` and `at 6,4 (smelter_hall, puzzle_controls_site)`. Map footprint overlap, not from this piece. Owner: World Designer / layout lane. Not fixed by me.
  - `LogCharacterMovement: Max iterations 8 hit ... 'DDDemoCharacter_0'`. Movement warning during the walk to the dungeon; not from this piece.
  - `LogD3D12RHI: TSR 16-bit VALU disabled on NVIDIA ...`. Driver notice only.

## Observation for the Systems Designer (not changed)

With a coin gift (+3) and a 10-day absence (-3), Hobb's score stayed at 60 (60 -> 60). The absence term cancels the gift exactly. This is the decided numbers working as written, not a bug. It is noted so the Systems Designer can confirm the balance is what they want.

## Not run (NOT RUN)

- Wait of 7, 8 or 9 days (should give `absence -2`). Arithmetic only (STATIC).
- Greeting on the death day with absence (`LastSeen = GreetDay` path when a greeting is later than the wait start). Not run.
- Wait with no deed heard (`LastSeen = GreetDay` unchanged). Not run.
- Anthropic judge path (DaysAdvanced not serialised; AI Integration Engineer's open item).
- Ledger row in `agent_design/tests/run_ledger.csv` with prefix T008: not written by me; the launcher records runs. Check it there.
- Nothing here is QA sign-off. QA tests.

## Issues

- FACT-FINDERS: systems analyst - please read the run at `work/unreal_logs/test_t008_wait_floor_test_20261227T095517Z.log` and this report, and confirm whether a coin gift cancelled by a 10-day absence (60 -> 60) is the balance the team wants.
- Map footprint overlap warnings (foreman_office/puzzle_clue_site, smelter_hall/puzzle_controls_site): owner World Designer.
- Build of other lanes' files (`MeleeMissPctOf`, `MorningSnapshot`) earlier in the job: owner the lanes that own those files; not fixed here.

STATUS: built
OUTPUTS: work/T008/software_report_sw-wait-floor-2.md; Source/DelveDeeperTest/DDWatchers.cpp (JudgeOne fix, in project folder /mnt/c/src/a8_freeform_unreal/DelveDeeperTest); Tests/t008_wait_floor_test.py (project folder); work/unreal_logs/build_20261227T095052Z.log; work/unreal_logs/test_t008_wait_floor_test_20261227T095517Z.log; Saved/Screenshots/T008/t008_wait_floor_test_results.txt (project folder)
ISSUES: see Issues above (Systems Analyst question; World Designer on map footprint overlap; other lanes' build errors earlier in the job)
