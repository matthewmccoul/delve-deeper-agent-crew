# Failure report 08, T008

Written by development-failure-analyst, run T008-analyst-failure-08, 2026-12-27 at about 12:40 UTC.
Brief: `work/T008/briefs/analyst-failure-08.md`. This report follows `failure_report_07.md`, which covered entries up to #22.

## Summary
There are four new entries, #23 to #26 (STATIC, `failures.jsonl` lines 23 to 26). #23 is the Systems Analyst's watch run reaching its 4-hour limit. This is the same thing as #17: a watch run that never ends itself, not lost work. Its report, `systems_07.md`, is there. #24, #25 and #26 are three runs in a row on the character creator preview that the Producer stopped by hand. Each was stopped because the Producer or an analyst learned something new that changed the brief, so a new run took over. The chain is getting somewhere. The magenta figure is fixed (sw-preview-5, built, EXECUTED test), and sw-preview-7 holds the three faults still left. Stopping and replacing runs is cheap one at a time, but it leaves gaps in the records: the three stopped runs have no ledger row at all. No entry comes from the crew being stuck deciding instead of building. All three preview runs were building or measuring a page the lead asked for by name.

## Groups

### G1: the preview chain, stop-and-replace as the way a brief gets changed (#24, #25, #26; pattern, converging, not a design fault in the work)
- **Evidence, STATIC** (briefs `T008-sw-preview-2.md` through `-7.md`): seven runs on one page since about 10:31 UTC, all from the lead's entry "the character creator is dim, cloudy and blue".
  - #24 sw-preview-3 was stopped after about 1 minute, while still only reading, because the Producer had a new measurement (the green channel at 0 across all 91,184 pixels, in brief `-4` line 8).
  - #25 sw-preview-4 ran about 25 minutes. Its brief was added to three times while it ran (lines 25, 27 and 29: at 6:57, 7:10 and 7:17 AM Eastern). Its probe made `probe_page.png`, which is what let the Producer find the cause, the magenta default `FSlateColor` (brief line 30). It wrote only a probe test script (EXECUTED, two `Write` calls to `t008_sw_preview_probe_test.py` in its live stream), and then it was stopped so that sw-preview-5 could make the fix.
  - sw-preview-5 fixed the magenta: built, with an EXECUTED test (`software_report_sw-preview-5.md` lines 1 to 5).
  - #26 sw-preview-6 was stopped about 2.5 minutes in, before it changed any file, because an inquiry (`fact_finding/sw-preview-5.1-analyst.md`) found a third fault, the sRGB-to-linear colour sum. sw-preview-7 now holds all three faults (brief `-7` lines 5 to 7) and is running.
- **Judgement:** this is a loop that is converging. Each restart was caused by a real finding, and each new brief is narrower than the last. Two stops came before any file changed. The way it is done is a pattern, though. When a brief changes, the Producer stops the run and starts a new one rather than steer the run already going. sw-preview-4 also shows that a running agent may not see lines added to its brief later (SIMULATED: I did not check whether it re-read them). That may be why stopping is used. It costs little each time, but it adds a failure entry and an orphaned run each time.
- **Left behind (STATIC, `software_report_sw-preview-5.md` line 8):** `t008_sw_preview_probe_test.py`, which calls the removed `ProbeNow` and must not be run, and an empty `DDCreatePreviewProbe.cpp`. The report asks the Producer to delete it.

### G2: stopped runs leave no ledger row (#24, #25, #26; record gap, small design problem)
- **Evidence, EXECUTED** (`agent_design/tests/run_ledger.csv`, searched for the run labels): sw-preview-5 has a row (line 1907). sw-preview-3, -4 and -6 have none.
- **Judgement:** this is like the timeout gap in report 06 G3 and report 07, but worse: a timed-out run gets a row with an empty cost, and a stopped run gets no row at all. sw-preview-4's 25 minutes of work is not counted anywhere in the recorded cost. The file involved is probably `orchestration/invoke_agent.sh`, where a run that is stopped exits without writing its ledger row (SIMULATED).

### G3: the Systems Analyst's watch run timed out again (#23, with #17; expected shape, record gap)
- **Evidence, EXECUTED:** ledger line 1891 shows exit 124, with turns and cost empty and the limit at 14400 s. STATIC: `systems_07.md` is there, and it was added to while on watch.
- **Judgement:** the same as report 06 G3. Watch runs don't end themselves, so every one of them is logged as a failure and has no cost. Report 06's proposal has not been taken up. This is the second time.

### Still open from earlier reports
- I have not read whether the editor queue limit (report 07, fixes 1 and 2) was taken up. No new queue timeouts were logged after #20.
- The short analyst name (report 07, G3) has not come back since #22.
- To watch: the digest shows sw-fight-view-1 unsure whether its edits were in the binary, because a shared build reported "Target is up to date". sw-preview-5 also started a build twice by mistake (its report, line 4). Several engineers building one tree still causes doubt about what was built. This is not a failure entry yet.

## Proposed fixes
These are for the user to decide. I chose none of them.
1. **Write a ledger row for a run that is stopped by hand, with what it used up to the stop.** Reason: three runs this hour left no cost and no row, so the recorded cost undercounts.
2. **Decide whether a brief change should stop the run or steer it.** One way to steer is a short note the running agent is told to re-read, like the temp-note hook. Reason: three of the four new entries are restarts for a changed brief. Each one is a real failure entry, which makes the log harder to read for actual failures.
3. **Have the Producer delete the obsolete probe test and the empty probe source.** Reason: a later QA or engineer run could pick up `t008_sw_preview_probe_test.py` and run a test that cannot work.
4. **Settle watch-run timeouts** (report 06 G3, again). Either the run ends itself before its limit, or a timeout on a watch run is logged as its normal end, with its cost. Reason: this is the second time the same non-failure has been logged as a failure.

## Not checked
- The full streams of sw-preview-3, -4 and -6. I read the stop reasons, the briefs, and the `Write` calls of -4 only.
- Whether sw-preview-4 re-read the lines added to its brief.
- `fact_finding/sw-preview-5.1-analyst.md`, which I know only through brief -7.
- Whether the probe files have already been deleted.
- `orchestration/invoke_agent.sh`: why a stopped run writes no ledger row.
- sw-preview-7's result. It is still running.

STATUS: built
OUTPUTS: work/T008/analysis/failure_report_08.md
ISSUES:
- Three stopped preview runs have no ledger row, so the recorded cost undercounts. A change to the launcher is the user's call (owner: Producer, then user).
- An obsolete probe test (`Tests/t008_sw_preview_probe_test.py`) and an empty `DDCreatePreviewProbe.cpp` are still in the game tree (owner: Producer).
- Watch-run timeouts are still logged as failures with no cost (report 06 G3). Owner: user, for the launcher or the analyst role file.
- FACT-FINDERS: Development Systems Analyst - check whether orchestration/invoke_agent.sh writes any ledger row when the Producer stops a run by hand, because sw-preview-3, -4 and -6 (stopped today, 11:52 to 12:30 UTC) have no row in run_ledger.csv, so their cost is missing from the task's recorded total.

## In plain words
Four new things went wrong, and none of them is serious. One was a helper that keeps an eye on the team. It ran until its time was up, as it always does, and that gets counted as a failure even though it finished its work. The other three were the same thing: the team kept stopping a worker who was fixing the colours on the character creation screen, because each time they learned something new and gave the job to a fresh worker with better directions. That is going well. The pink figure is fixed, and one worker now has the last three problems.

There is one catch. When a worker is stopped this way, nothing records what it cost, so the money total is a little low. Two leftover test files from the colour hunt should also be thrown away so nobody runs them by mistake.

You may want to decide two things. Should stopped workers still have their cost written down? And should a worker get new directions while it is running, instead of being stopped and replaced?
