# What ended all crew runs at once on Dec 26

## Answer
Not found. No file, log or doc records what ended the runs at about 12:17, 13:22 and 22:16 UTC on Dec 26. The clearest shared route is in our own code: the launch chain sends SIGTERM/SIGINT/SIGHUP from a wrapper to every agent child. Whether that fired is unproven. Treat the batch running now as exposed until the cause is known.

## Note check
- n1 to n4 are all present. None is missing.
- The brief path in the task (work/T008/briefs/T008-analyst-failure-04.md) does not exist. I took the task text from the reply log's ISSUES field instead.

## Findings
- The failure analyst's reply reports the deaths: about 12:17, 13:22 and 22:15:51 to 22:16:27 UTC. Eight runs died, each stream stopped within seconds of the others, and the checker counted 0 agent processes. Cause is listed as unknown; its guess is not evidence. (agent_design/tests/logs/T008-analyst-failure-04__20261227T010350Z.json, "result" field)
- The job ended at written_at 2026-12-27T01:07:15Z, which is 8:07 PM Eastern on Dec 26. (same file, "written_at")
- Launch chain: the Producer starts the Dev Theatre and lanes as background Bash jobs from the chat session (agent_design/development_candidates/development-producer.md, lines 153-154). Monitors end after 30 minutes (same file, line 156). Each run goes through orchestration/invoke_agent.sh line 195, which calls token_pace.py run.
- token_pace.py line 368 sets PDEATHSIG = SIGTERM on the claude child, so the child gets SIGTERM if the wrapper dies. Lines 369-370 forward SIGTERM, SIGINT and SIGHUP from the wrapper to the child. (orchestration/token_pace.py)
- Claude Code docs, per n1 (undated, fetched 2026-12-27): background commands run until they exit, stop or time out. A Monitor stops when the session ends. The docs do not say what happens on terminal or WSL teardown.
- Microsoft's WSL systemd page, per n3 (not opened by me): systemd services do not keep WSL alive. wsl --shutdown, per a search snippet in n1, ends all distros and the VM.

## Where the notes disagreed
- Does setsid protect a job? n2 reports one claudeissues post saying yes and another saying cleanup reaches setsid children. n3 says a group kill beats setsid. Not resolved; none of these pages was opened.
- Does a session end kill background jobs? n2 cites GitHub issue 25188 (nohup'd jobs were SIGTERM'd when a session ended or compacted) and says agent view keeps sessions alive. n1 says background commands run until they exit. These describe different setups. None is confirmed for this crew.
- Batch end time: n4 says the streams stop near 13:22. The reply says quiet-minute figures suggest writes until about 13:58. Not resolved.

## Not found
- Any WSL restart, reboot, logout or chat-session end at those times. n4 searched the crew's non-stream files (line 11). Not checked: Windows event log, WSL uptime, and the stream tails at 12:17 and 22:16 (n4 line 12).
- Whether dev_theatre.py kills lanes on SIGTERM (n4 line 7; not checked).
- The live Producer file under .claude/agents. I did not open it, because it sits in a .claude folder. I used the candidate copy, which may differ.

## Unsure (my reasoning, not in any source)
- The times do not fit a fixed 30-minute Monitor cycle. qa-wholegame-3 started at 12:12 and died at 12:17. The 22:04 batch died at 22:16.
- Every run died within seconds, so one shared signal or teardown is more likely than separate crashes. The PDEATHSIG path would fit, but only if the wrapper died or was signalled. No file shows that.
- Before relying on the next batch, record each wrapper's PID and parent, and check WSL uptime and the Windows event log at the next death time.

## Added by the Producer, 1:50 AM Eastern, December 27: the Windows event log
Windows logged the WSL network port being removed at 8:24:28 AM and 5:18:18 PM Eastern on Dec 26, about two minutes after the second and third deaths. That is what WSL shutting down looks like. It comes after the deaths, so WSL may have closed because nothing was left running in it; it does not show the cause. Nothing like it was logged within three minutes of the first death (7:17 AM). The cause is still not known.
