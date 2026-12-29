# Failure report 09, T008

Written by development-failure-analyst, run T008-analyst-failure-09, 2026-12-28 at about 06:35 UTC.
Brief: `work/T008/briefs/analyst-failure-09.md`. This report follows `failure_report_08.md`, which covered entries up to #26.

## Summary
There are four new entries, #27 to #30 (STATIC, `failures.jsonl` lines 27 to 30). None of them is lost work or a loop that isn't converging. Every one repeats something an earlier report already named. #27 is the analyst's short name being refused a fifth time. #28 is a Systems Analyst watch run reaching its 4-hour limit a third time. #29 and #30 are two QA runs the Producer stopped by hand. #29 was started before a change to the thing it would test. #30 gave way in the editor to the lead's own torch sound test. Neither stopped run has a ledger row. No entry comes from the crew being stuck deciding instead of building. Holder-aim and door-sleep are both being built and tested in the editor, and door-sleep comes from the lead's own words.

## Groups

### G1: QA runs stopped by hand, sequencing and editor sharing (#29, #30; pattern, cheap, not a design fault in the work)
- **#29 qa-holder-aim** (EXECUTED, the live file names and their start times): the QA run started at 04:02:35 UTC, in the same second as the inquiry `T008-inquiry-systems-sw-holder-aim-1`. That inquiry's answer (`fact_finding/sw-holder-aim-1-systems-analyst.md`, Proposal 1) made the Producer move the aim point, in `T008-sw-holder-aim-2` at 04:05:02. The QA brief (`briefs/T008-qa-holder-aim.md` line 3) still said "nothing in the game is changed for now". So the run was stopped about 2.5 minutes in. No QA editor log has a time inside that run (`work/unreal_logs/`: the holder-aim logs are at 04:09 and 04:12, which is sw-holder-aim-2, and at 04:19, which is qa-holder-aim-2). qa-holder-aim-2 then ran in full, cost $3.20 (ledger line 2059), and approved (`reviews/qa-holder-aim.md` line 70).
  - **Judgement:** this is the same shape as #21: a tester started at the same moment as the question that could change what it tests. It cost little, and the piece was approved. It is the second time, so it is a pattern (SIMULATED): a QA run is started while an inquiry about the same piece is still open.
- **#30 qa-door-sleep-3** (EXECUTED): the run had written `Tests/qa_door_sleep_3_test.py` (live stream line 3398). It started `orchestration/unreal_test.sh qa_door_sleep_3_test.py` (line 3668), and its editor log `test_qa_door_sleep_3_test_20261228T062647Z.log` is empty. The lead's `torch_mic_test` ran seven times between 06:13 and 06:29 UTC (seven logs in `work/unreal_logs/`), and the Producer stopped the QA run at 06:28:39 so that the lead's test could have the editor (`.stopped` file). The brief's one check (save and load, `briefs/T008-qa-door-sleep-3.md` lines 5 to 10) is still not run. The Producer says it will start the check again.
  - **Judgement:** a one-off, caused by having one editor. The lead's test rightly went first. The only cost is the run's reading and script writing up to the stop. The script is on disk, so a restart can reuse it.
- **Both:** neither run has a ledger row (EXECUTED, `agent_design/tests/run_ledger.csv` searched: rows exist for qa-holder-aim-2, qa-door-sleep and qa-door-sleep-2, and none for qa-holder-aim or qa-door-sleep-3). This is report 08 G2 again. Stopped runs leave no cost behind. Five stopped runs since report 08's count now have no row.

### G2: the short analyst name, refused a fifth time (#27, with #1, #4, #16 and #22; pattern, small design problem)
- **Evidence:** STATIC, entry #27 names `development-systems-analyst` for `T008-inquiry-systems-homestretch2-1`. EXECUTED: the same label ran under the long name `development-development-systems-analyst`, with its live file starting 15:37:43 and its first event at 15:38:03, and it has a ledger row (line 1954).
- **Judgement:** as in report 07 G3. The retry comes within seconds and nothing is lost, but every time it adds a failure entry. The name `development-development-systems-analyst` is the likely cause, in the agent file name under `.claude/agents/` and in the launcher's agent list (SIMULATED). Report 06 fix 4 has still not been taken up.

### G3: a Systems Analyst watch run timed out a third time (#28, with #17 and #23; expected shape, record gap)
- **Evidence, EXECUTED:** ledger line 1956 shows `T008-analyst-systems-08`, exit 124, turns and cost empty, limit 14400 s. STATIC: `systems_08.md` is there.
- **Judgement:** the same as report 06 G3 and report 08 G3. A watch run ends at its limit by design, gets logged as a failure, and has no cost. This is the third time.

### Still open from earlier reports
- The leftover probe files from the preview chain (report 08, fix 3). I did not check whether they were deleted.
- Editor sharing: #30 is the first failure entry caused by sharing the one editor since the queue timeouts in report 07. The digest notes the Systems Analyst is tracking editor contention (`digest.md` line 22).

## Proposed fixes
These are for the user to decide. I chose none of them.
1. **Write a ledger row for a run stopped by hand** (report 08, fix 1, again). Reason: five stopped runs now have no cost recorded, so the $301.15 total undercounts.
2. **Rename the Systems Analyst agent, or have the launcher accept the short name as an alias** (report 06 fix 4, again). Reason: this is the fifth refusal for the same name.
3. **Settle watch-run timeouts** (report 06 G3, a third time). Either the watch run ends itself before its limit, or a timeout on a watch run is logged as its normal end, with its cost. Reason: this is the third time something that is not a failure has been logged as one.
4. **Hold a QA run until an inquiry already open on the same piece has answered.** This could be a line in the Producer's role file or in a lane's order. Reason: #21 and #29 are the same early start. Each was cheap, but each adds a failure entry and a run that has no row.

## Not checked
- The full streams of qa-holder-aim and qa-door-sleep-3. I read their briefs, stop notes, file writes, test commands and test log times only.
- Whether qa-door-sleep-3's script is right, or whether its check has been restarted (it had not been at 06:32 UTC).
- The lead's torch sound test itself: whether it worked, and why it ran seven times.
- `systems_08.md` and the homestretch2 inquiry's findings. I checked only that they exist and ran.
- `orchestration/invoke_agent.sh` and `.claude/agents/` for the cause of G2 and of the missing ledger rows.

STATUS: built
OUTPUTS: work/T008/analysis/failure_report_09.md
ISSUES:
- The door-sleep save-and-load check (`briefs/T008-qa-door-sleep-3.md`) is still not run. The Producer said it would start it again after the lead's torch sound test (owner: Producer).
- Stopped runs still leave no ledger row. Five are missing so far (owner: user, for `orchestration/invoke_agent.sh`).
- The short Systems Analyst name was refused a fifth time, and watch-run timeouts are logged as failures a third time. Both are for the user to decide, as earlier reports also said (owner: user).
- FACT-FINDERS: Development Systems Analyst - the same three launcher record gaps have now come back in reports 06, 07, 08 and 09: stopped runs write no ledger row, watch-run timeouts are logged as failures with no cost, and the short name "development-systems-analyst" is refused. Please trace each one to its line in orchestration/invoke_agent.sh or .claude/agents/, so the user can be given one concrete fix for each instead of the same proposal again.

## In plain words
Four new things went wrong, and none of them was serious or cost real work. Two testers were stopped early. One was about to test a wall torch holder that was being changed a few minutes later, so it was stopped and a fresh tester checked the new version, which passed. The other was stopped so your own torch sound test could use the game editor first. Its door check will be started again.

The other two are old repeats. A helper was turned away because its long name was typed short. That has now happened five times, and it was fixed within seconds each time. Another helper ran until its time ran out, as it always does, and that got counted as a failure for the third time.

Nothing here needs you right away. Three small record problems keep coming back: stopped workers have no cost written down, the helper's name is easy to get wrong, and helpers that finish on time get counted as failures. You may want to decide whether to have them fixed, so the failure list shows only real failures and the cost total is complete.
