version: 1
task: T008
job: T008-sw-hobb-rumor (piece: day)
author: development-software-engineer
status: needs-revision
inputs read: work/T008/briefs/T008-sw-hobb-rumor.md; temp notes t008-debug-readout, t008-giant-chests, t008-hobb (SessionStart hook); DDWatchers.cpp (HobbRumour, FillUsefulRumour, GRumourTurn, HobbLine); DDTalker.cpp; DDSeer.h/.cpp; seer_lines.json; watcher_lines.json (hobb_teague.hobb_bands); npc_dialogue.json (Hobb subjects); Tests/t008_day_play_test.py; build and test logs listed below.
evidence label: EXECUTED (build and test run in the editor; logs listed below). The rumour wording and turn order are STATIC plus the test rows.

## Brief items

1. **Hobb says a rumour from his stage, taking turns.** Already in place before this stretch of work, and it runs in the test:
   - `DDWatchers::HobbRumour` picks the pool from Hobb's band and keeps a turn cursor (`GRumourTurn`, keyed by character and band) so the lines alternate.
   - The `hobb_rumour` subject in `DDTalker.cpp` uses that line when non-empty and falls back to the generic five in `npc_dialogue.json` when empty.
   - Test evidence: the first-day ask on neutral said "They say the old storeroom is locked tight for a reason." (a line from the neutral vague pool). The friend ask said "Word is the bandits are counting their coin more than usual." (the friendly vague pool).
   - **Gap, not fixed (see ISSUES):** `FillUsefulRumour` always returns false, so no useful line is ever said. Friendly has useful lines authored but skipped; allied has no vague line and its pool is empty, so an allied Hobb falls back to the generic lines. This does not match "one from the stage he is at". Filling `{what}`, `{direction}` and `{distance}` needs `DDSeer` (`MakeHint`, `Pool`) and a `{what}` noun table in `seer_lines.json`. Both files are outside this brief, so I did not edit them.

2. **Empty the "not finished" note.** Done in source before this stretch. In `npc_dialogue.json` the Hobb rumour subject's `unfinished` field is `""`. The only "not finished" left in the data is the healer's `(Healing is not finished yet.)` at line 134, which is not this brief's note and was left alone. `Tests/t006_talk_test_result.txt` is an old result record; not edited.

3. **Two rows in `Tests/t008_day_play_test.py`.** The two rows are present in the file: `rumour first day` (lines 112–115) and `rumour friend` (lines 138–145; FAILs if Hobb is not friendly, rather than skipping). Both rows were already in the file when this stretch began, and I made no edit to the test file in this stretch. I cannot confirm from this session who wrote them. Both rows PASS in the run (below).

## Code changes by me
None. No game code, no shared file, no test file was edited in this stretch. The only changes are this report.

## Build
- `orchestration/unreal_build.sh` — "Target is up to date", 0 actions, Result: Succeeded, EXIT=0. Log: `work/unreal_logs/build_20261227T000610Z.log`. The binary matches the current source.

## Test (EXECUTED)
- `orchestration/unreal_test.sh t008_day_play_test.py` — EXIT=0. Log: `work/unreal_logs/test_t008_day_play_test_20261227T000927Z.log`. Results: `Saved/Screenshots/T008/t008_day_play_test_results.txt` (copy in `work/unreal_logs/shots/test_t008_day_play_test_20261227T000927Z/`).
- Rows: 46 rows, all PASS except INFO rows (start score, ignored nights). Rumour rows: `rumour first day` PASS, `rumour friend` PASS. Coin rows, `warmer` (neutral to friendly, 45 to 61), `cooled` (61 to 59), `save and load` (score 59 both sides), `second hero score` (Bren 45 to 49, Ada unchanged) all PASS.
- Screenshot `hobb_talking.png` (`Saved/Screenshots/T008/`): Hobb's coin and greeting lines in the dialogue box, at Day 4, 17 gold. It does not show a rumour line, so it is not evidence for the rumour rows; the rows are judged by the script's text check.
- Editor log: the only warning is `LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00` (driver, not our code). The `LogTemp: Error test: UE::UnifiedErrorTest::...` block is the engine's own startup self-test; no project source contains that name. No new errors from our code.
- Debug readout lines ("Storeroom puzzle", "Quest (Mysterious Figure)") were not judged, per the temp note.

## NOT RUN
- A rumour from a useful line (friendly second line, neutral useful line, allied). Blocked by the gap above.
- An allied Hobb: not tested; the pool is empty and the generic fallback would play.
- A rumour picture (the screenshot shows the coin/greet lines only).
- Any other test beyond `t008_day_play_test.py`.

## Final gap table (for this brief)
| Item | State |
|---|---|
| Rumour from stage, taking turns (vague) | implemented; EXECUTED |
| Rumour from stage (useful lines, friendly and allied) | missing: useful lines skipped; allied falls back to generic |
| Empty "not finished" note | implemented (STATIC) |
| Two test rows | present; both PASS in run |

## ISSUES
- Useful rumour blanks not filled. Owner: Producer. Decision needed on widening scope to `DDSeer.cpp/.h` and `seer_lines.json`. Proposal (PROPOSAL, not an approved rule): add a `{what}` noun table in `seer_lines.json` (ore_lift → "the ore lift", chest → "a chest", hidden → "a hidden thing", boss → "the bandit boss", stairs_up → "the way back up", body → "a body", monster → "a monster"); direction and distance from the seer's own words with zero blur; pass the World to `HobbRumour` (the store reaches World through `UDDGameStore::Get(GetWorld())` elsewhere).
- Allied Hobb has no rumour (empty pool, falls back to generic). Owner: Producer and Narrative Designer (vague allied lines or a decision on the fallback).
- Test rows: I cannot confirm who wrote them; they are in the file and pass. Owner: Producer, for the record.
- FACT-FINDERS: research - Which seer data already names the hobb rumour blanks ({what}/{direction}/{distance}) and how the seer fills them, so that the useful-rumour fill can reuse it rather than duplicate it. Needed before the scope decision above, because it decides whether `DDSeer` needs a new entry point or only a new noun table.
- Ledger: rows labelled `T008-sw-hobb-rumor` in `agent_design/tests/run_ledger.csv` (not checked in this stretch).

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-hobb-rumor.md; work/unreal_logs/build_20261227T000610Z.log; work/unreal_logs/test_t008_day_play_test_20261227T000927Z.log; work/unreal_logs/shots/test_t008_day_play_test_20261227T000927Z/
ISSUES: (1) Useful rumour lines unsaid; needs Producer decision on DDSeer.cpp/.h and seer_lines.json scope. (2) Allied Hobb falls back to generic lines; Producer and Narrative Designer. (3) Who wrote the two test rows is unconfirmed; Producer for the record. FACT-FINDERS: research - which seer data and fill path the hobb rumour blanks should reuse, before the scope decision in (1).
