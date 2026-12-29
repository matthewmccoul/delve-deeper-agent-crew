# Failure report 02, T008 (analyst-failure-02)

Read as of about 20:52 UTC on 2026-12-25. Times come from the written_at fields in the live streams. Bash was not available to me, so I could not read the clock directly.

## Summary

The log has three entries. Two are one-off failures: a guard refusal for an inactive agent (#1) and a run stopped by hand after reading an old results file (#2). The third is a timeout (#3). Eleven runs in the brief, plus the timed-out sw-map-play run, were flagged as quiet in the digest. The digest's "no output for 12 minutes" was true at 19:22 UTC, but at 20:50–20:52 UTC nine of those runs are still writing, so none of them is stalled. Two runs have finished: curator-chests-3 (success) and sw-fetch (blocked by a build error). The most important finding is that several runs have now lasted far longer than the 4500 s limit by their file-name start times. The run that timed out (sw-map-play) started about seven hours before its stop. That does not fit the 4500 s description in entry #3, so the limit's real behaviour needs checking before anyone relies on it.

## Groups

**G1. The quiet-run alarm fires on runs that are waiting in a long command (pattern, STATIC + EXECUTED).**
- Entries: none. This comes from the digest (work/T008/analysis/digest.md) and the brief.
- Evidence (EXECUTED): sw-chest-looks is in a Bash "sleep 100" and then a wait, with heartbeat lines at 20:50:38 and 20:51:08 (live file T008-sw-chest-looks…175558Z.jsonl, lines 9991–9996). sw-rest-ambush is in "sleep 240", with a heartbeat at 20:51:03 (…165927Z.jsonl, lines 26138–26143). sw-talk-hooks is in a "wait three minutes" command, with heartbeats at 20:50:59 and 20:51:29 (…185010Z.jsonl, lines 11110–11115).
- Judgement: the alarm counts only normal output lines. It does not count the heartbeat lines the launcher writes during a long command, so a run that is waiting for the editor looks stalled. The curator-chests-3 "stall" was a long run that then finished at 20:49:11 with success. Treat the alarm as a false positive until it counts heartbeats as activity. Not a stalled run.

**G2. Runs are lasting past the 4500 s limit, and the timeout did not match the start times (pattern and an unexplained discrepancy; EXECUTED + STATIC).**
- Entry #3 (EXECUTED in the log): sw-map-play stopped at 20:50:26 under the 4500 s launcher limit, exit 124. Its stream file starts at 13:50:17 (…135017Z). That is about seven hours, not 75 minutes. Its last line (29304, 20:50:25.652) is a status line, and the stop came one second later.
- Other runs are past 4500 s by their file-name start times and still writing at 20:51–20:52: sw-rest-ambush (started 16:59, last write 20:51:03), sw-seer-more (started 17:50, last write 20:52:01, line 43643), sw-puzzle (started 17:50, last write 20:51:21), sw-chest-looks (started 17:55), sw-qa-wholegame-2 (started 17:52, last write 20:50:25 with a compaction starting), sw-races (started 19:09, last write 20:51:36).
- Also EXECUTED (…135017Z line 29300): a rate-limit event at 20:47:56 showed the five-hour window at 0.97 (warning threshold 0.9). Token pace is set so the work slows to a crawl at the cap. This may explain the long waits. It is SIMULATED until checked against the pace logs.
- Judgement: either the 4500 s limit is measured per command or per something other than the run, or the file-name time is not the launch time. Either way the timeout that stopped sw-map-play has not been applied to runs of the same age. This is a design or launcher question, not a single failure. I did not read the launcher, so I cannot say which.

**G3. A blocked build, from two pieces working on the same code at once (one-off so far, EXECUTED + STATIC).**
- Evidence: sw-fetch ended at 20:50:43 with STATUS: blocked (…185455Z.jsonl, line 11507). Its editor build failed with exit 6 (work/unreal_logs/build_20261225T190256Z.log). The cause is DDViewArms.cpp line 314 calling ADDDemoGameMode::IsTownWorld, which is private in DDDemoGameMode.h line 33. The sw-fetch run did not rebuild or test. Its test file Tests/t008_fetch_test.py was never run.
- The owner of that call is sw-hand-cold-3, which is still running and has not reported the fix (live file …185458Z.jsonl, last write 20:51:05).
- Also in the sw-fetch result: three Bash calls were denied (wc -l, ls -la and git status on the project folder; permission_denials in the result line). These are EXECUTED. They look like the short-form-only rule in the T008 notes.
- Judgement: a dependency between two parallel pieces that was not sequenced. Not yet a pattern; watch it. The blocked result is not in the failure log (STATIC: work/T008/failures.md has three entries).

**G4. A run was stopped by hand after reading a stale results file (one-off, EXECUTED).**
- Entry #2: sw-haggle-2 was stopped at 18:45:29. Its test passed at 1:19 PM, but it read a results file from 9:06 AM. The stopped marker (…170311Z.stopped) says the Producer closed the job from the results.
- Judgement: the results file was not replaced, or was not checked for its run, before the run read it. The test harness does not stamp a run id into its results, so a stale file looks like a new one. A risk for any test that writes to a fixed results name.

**G5. A guard refusal for an inactive agent (one-off, STATIC).**
- Entry #1, 11:29:17: development-systems-analyst, "agent not active", brief work/T008/briefs/T008-collision-map.md. Nothing in the other records repeats it. Not checked further.

**G6. Runs that finished in the window (EXECUTED).**
- curator-chests-3: success, STATUS built, done 20:49:11, cost $0.0311. Its "stall" was a long run (G1).
- sw-fetch: blocked (G3).
- Other runs in the window that finished were not read by me.

**Not a group: sw-puzzle, sw-talk-hooks, sw-races, sw-seer-more and sw-rest-ambush are active.** They are not stalled by any measure I can see. Their scripts are not reviewed here (see Not checked).

## Proposed fixes (for the user to decide)

1. **Count heartbeats as activity in the stall alarm (G1).** Reason: nine of the flagged runs were alive when checked. The current rule sends a false stall report for every long wait.
2. **Confirm how the 4500 s limit is measured before deciding anything about it (G2).** Reason: sw-map-play was stopped after about seven hours, while several runs of the same age keep going. Ask the Research team to read the launcher's timing code and the stream start times (see ISSUES). Only then decide whether to keep the limit, change how it counts, or accept the longer runs.
3. **Decide how to handle the token pace while several long runs are live (G2).** Reason: the five-hour window was at 97% at 20:47 and the pace rule slows work at the cap. The lead's rule is to keep more than one lane going. The user should decide whether to hold new starts until the window resets, or keep going at the slow pace.
4. **Sequence pieces that touch the same class or header (G3).** Reason: sw-fetch depends on a call that sw-hand-cold-3 owns. Either the owner of a shared header lands first, or the Producer tells the parallel piece to wait. This is a planning rule, not a bug.
5. **Stamp each results file with its run id and time, and clear old ones before a test (G4).** Reason: a stale results file passed for a fresh one and stopped a run that was about to pass.
6. **Ask the Producer to log the sw-fetch blocked build in the failure log (G3).** Reason: the failure log does not show it. I cannot write to the log.

## Not checked

- The launcher (orchestration/invoke_agent.sh) and allowlists were not read. The 4500 s behaviour is therefore not confirmed.
- The reports work/T008/analysis/systems_01.md and failure_report_01.md were not read.
- The scripts of sw-puzzle, sw-talk-hooks, sw-races and sw-seer-more were not read beyond their last lines. I did not check whether they will pass.
- The last results of sw-map-play were not read beyond its final status line.
- The sw-qa-wholegame-2 run was not read after its compaction started at 20:50:25.
- Other finished runs in the window (curator-chests-2, curator-races, sw-hand-cold-2, sw-outline-2 and the sys-*, narr-* and style-* runs) were not read.
- Whether sw-hand-cold-3 has fixed the IsTownWorld call was not checked (it is still active).
- No live file was checked for the rate-limit pace log; the 97% figure is from one stream line.

## STATUS: built
OUTPUTS: work/T008/analysis/failure_report_02.md
ISSUES:
- Producer: confirm the 4500 s limit in the launcher and whether runs past it are still allowed (G2). Owner: user, after the check.
- Producer: sw-hand-cold-3 owns the fix for the private IsTownWorld call that blocks sw-fetch (G3). Owner: sw-hand-cold-3's piece.
- Producer: log the sw-fetch blocked build and the sw-map-play timeout in the failure log if they are not there (G3, G2).
- Digest owner: stop counting a run as quiet when its heartbeats are recent (G1).
- FACT-FINDERS: research - Please find how the launcher (orchestration/invoke_agent.sh and its timeout settings) measures the 4500 s limit, and whether a run's start time in its live file name is its launch time. It matters because sw-map-play was stopped after about seven hours while other runs of the same age still run, and I could not check the launcher myself.

## In plain words

Most of the alarms in this batch were false. Nine of the eleven runs that looked stuck were still working. They were waiting for a long test to finish, and the alarm does not count that waiting as activity. Two runs have finished: one passed, and one stopped because it could not build. Another run was stopped by hand after it read an old test result. One run was stopped by the time limit.

The time limit does not match what we see. The run that was stopped had been going for about seven hours, and other runs of that age are still going. Before deciding anything about the limit, someone needs to check how it is counted. The blocked build comes from two jobs working on the same code. The job that owns the broken part is still working on it.

The user needs to decide three things: whether the time limit should stay as it is, whether new jobs should wait while the usage window is nearly full, and whether jobs that share code should always run in a set order. Nothing needs a decision right now about the alarm; it only needs to count waiting as activity.
