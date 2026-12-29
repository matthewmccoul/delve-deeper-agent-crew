I'm a one-question helper with no write access, so this whole reply is my report. I wrote no file, started no helpers and ran no searches: the question is about code, and the code answers it. I didn't open the critical-thinking questions file this time.

---

**Version:** 1 · **Task:** T008-inquiry-systems-analyst-failure-07-1 · **Author:** Development Systems Analyst
**Inputs read:** the inquiry brief; `orchestration/unreal_test.sh` (all of it); `orchestration/unreal_common.sh` (all of it, since that is where the queue lives); `work/T008/analysis/failure_report_07.md`; the qa-look-2 live stream `work/T008/live/T008-qa-look-2__development-qa-tester__20261227T083626Z.jsonl` (its tool calls and results only); `orchestration/invoke_agent.sh` (the timeout lines); `orchestration/allowlists.json`.
**Not read:** the asking job's brief `work/T008/briefs/T008-analyst-failure-07.md`, which does not exist. Its reply log is a single JSON line too long for my tools to show, so I used `failure_report_07.md`, which holds the same findings. I did not read the sw-look-2 or sw-fight-talk streams.
**Evidence:** STATIC for the code, plus the qa-look-2 stream, which is the record of an executed run.

## Summary
No, on both counts. The queue lives in `take_turn()` in `orchestration/unreal_common.sh` (lines 73–103), and `unreal_test.sh` calls it at line 18. It says nothing while a run waits, so it never tells a joining run how many are ahead. And when its wait runs out it does not give up: it prints "going on anyway" and opens the editor regardless. Its default wait is 3,600 s (60 minutes), longer than the 2,400 s QA limit and the 1,500 s nested-run limit. So its own time-out can almost never fire before the agent is killed, and in practice the queue has no limit at all. The fix is small, because the queue already keeps the count on disk. qa-look-2 found it by hand with `ls work/unreal_logs/turn_tickets`. The open question is what "give up" should mean, because the current code was written on purpose to go on anyway.

## What I noticed
- **A count is available but never reported (observed).** Each waiting test leaves a ticket file in `work/unreal_logs/turn_tickets/` named `<nanoseconds>.<pid>` (common.sh line 88). Only the oldest ticket whose process is still alive may go (lines 89–96). The loop sleeps in 2-second steps and prints nothing. Its one message comes after the wait ends (line 102).
  - qa-look-2 started the test in the background. Each time it read the output file, the file was empty (stream lines 3673, 5554, 5651).
  - So it counted tickets itself: three at 08:47 UTC (line 3881, its own included) and four at 09:05 (line 5580).
- **The tickets don't show the whole line (observed in code).**
  - The run holding the editor has already removed its ticket (line 99), so it isn't counted.
  - Builds take no ticket at all. They go first through the `build_waiting.lock` path (lines 80–82, 96), so a build can arrive later and still go ahead of every waiting test.
  - A dead run's ticket stays until another waiter clears it (lines 93–94).
  - So "tickets older than mine" tells a run how many tests are ahead of it, not how long it will wait.
- **The time-out goes on instead of giving up (observed).** After `DD_TURN_WAIT_S` (default 3,600 s), the script prints a note and opens the editor anyway (line 102, then `unreal_test.sh` lines 19–28).
  - The comment at lines 75–76 says this is deliberate. It also records that five editors open at once once blocked the builds.
  - So the only built-in way out of the wait is the one that causes that problem.
- **The wait is longer than the run that waits (observed).**
  - `invoke_agent.sh` line 6: runs started from the chat session get 3,600 s by default, and nested runs get 1,500 s.
  - `failure_report_07.md` line 17: qa-look-2 had 2,400 s.
  - The editor's own limit (`DD_UNREAL_TIMEOUT_S`, 1,200 s) adds to the queue wait.
  - A run cannot shorten the wait itself (inferred). The permission rule is `Bash(orchestration/unreal_test.sh:*)` (allowlists.json lines 18 and 26). A command starting `DD_TURN_WAIT_S=600 orchestration/...` would not match that prefix, and the t008-run-command note shows that even a different prefix gets "requires approval".
- **What it cost qa-look-2 (observed):**
  - First test: queued at 08:41:53 UTC, editor started 08:56:58. About 15 minutes waiting for a 1.5-minute test.
  - Second test: queued at 09:04:13 behind four tickets. The run was killed at its 2,400 s limit (about 09:16) while waiting: exit 137, "killed while Claude Code was shutting down" (line 5673).
  - Its results from the first test survive only because someone else saved them (`analysis/qa-look-2_rows_0358.txt`).
- **What works (observed):** the first-come-first-served order since December 25 behaves as written. qa-look-2's ticket went in turn, and a waiter that dies leaves no stale lock behind (its process ID fails `kill -0` and its ticket is removed). The queue is fair. It is just silent and has no limit.
- **A possible side effect, not checked (inferred).** `run_win_window` passes `9>&-`, so the PowerShell and editor processes don't hold the turn lock. If an agent is killed while its editor is open, its bash process dies and the lock is freed while the Windows editor may still be running. The next test could then open a second editor beside it. I found no record of this; it is a question for whoever owns the script.

## Patterns
This is report 06's problem again: one editor serves more lanes than it can, and the runs waiting for it are timed by limits that don't know the queue exists. Each part makes sense on its own. The queue is fair, going on prevents deadlock, and the run limits stop runaway agents. Together they mean the agent's own time limit is the real queue limit, and when it fires it kills the run without a report (inferred). Raising run limits, as the Producer did for engineer rows (6,000 s), makes the waits longer without making them visible.

## Questions for the developer
1. When the line is too long, should a run (a) stop the test, still exit 0, print a clear line such as `TURN: gave up after N s, K ahead` and `EXIT=125`, and let the agent write its report; or (b) keep today's behaviour of going on with a second editor? Option (a) brings back nothing of the five-editors problem. Option (b) is what the code does now.
2. Should the wait come from the run's own deadline? `invoke_agent.sh` already exports `DD_RUNNER_DEADLINE` (line 193), so `take_turn` could wait only until, say, 5 minutes before the run must end.
3. Should the Producer cap how many editor-using rows the lanes run at once, rather than letting the queue absorb them?

## Proposals
- **PROPOSAL A: say the line's length when a run joins.** After writing its ticket, `take_turn` prints one line: the tests ahead (live tickets older than its own), whether a build is waiting or running, and whether the editor is in use. It repeats that line every minute or two while waiting. A backgrounded run can then read real progress from its output file instead of an empty one. Cost: a few lines of bash. This changes a shared orchestration script, so the user decides.
- **PROPOSAL B: give up cleanly, tied to the run's deadline.** The wait ends at the earliest of `DD_TURN_WAIT_S` or `DD_RUNNER_DEADLINE` minus a margin. When it ends, remove the ticket, open no editor, print `TURN: gave up ...` and `EXIT=125` (the existing refusals print `EXIT=126`).
  - Alternatives: keep "going on anyway" but only for builds; or lower the default to below the shortest run limit (for example 1,200 s) and keep everything else.
  - This changes the script's behaviour and reverses the December 25 choice, so the user decides.
- **PROPOSAL C: a lane-side fix that needs no script change.** QA and engineer briefs say: write your report right after the first test returns, and if the line is two or more tests long, write what you have before queueing again. This is the same as failure report 07's fix 2, and it would have saved qa-look-2's report.
- Either A or B also gives the Producer the number for Question 3.

STATUS: done
OUTPUTS: none
ISSUES:
- `take_turn` (orchestration/unreal_common.sh lines 73–103) never reports how long the line is, and at the end of its wait it opens the editor anyway rather than giving up. Its 3,600 s default is longer than the QA (2,400 s) and nested (1,500 s) run limits, so in practice runs are killed in the queue. Changing it is the user's call (owner: Producer, then user).
- The asking job's brief `work/T008/briefs/T008-analyst-failure-07.md` named in the inquiry does not exist, and its reply log could not be shown by my tools; I relied on `work/T008/analysis/failure_report_07.md` (owner: Producer, for the record).
- Not checked: whether killing an agent while its editor is open frees the turn lock with the editor still running, so that two editors could end up open (owner: Software Engineer or whoever owns the orchestration scripts, via the Producer).
- Not checked: the sw-look-2 and sw-fight-talk streams. That they died in the same queue rests on failure reports 06 and 07, not on my own reading.
