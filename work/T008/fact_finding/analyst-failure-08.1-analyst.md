I've finished. Here are my findings.

---

**Version** 1 · **Task** T008 · **Author** Development Systems Analyst (inquiry helper, read-only) · **Inputs read:** the inquiry brief; `orchestration/invoke_agent.sh` lines 150–207; `orchestration/stop_run.sh`; `orchestration/log_summary.py` lines 1–60; `orchestration/live_run.py` lines 28–55; `orchestration/token_pace.py` lines 362–389; the `.stopped` lines in `orchestration/crew_records.py`; `agent_design/tests/run_ledger.csv` (searched for sw-preview); `work/T008/failures.md` entries #24–#26; the file list in `work/T008/live/` and `agent_design/tests/logs/` · **Evidence:** STATIC (reading the code and records). Nothing was run.

## Summary
No. When the Producer stops a run with `orchestration/stop_run.sh`, `invoke_agent.sh` writes no ledger row. The row is written only when the launcher reaches the end of its script, and the stop kills the launcher before it gets there. The records match this: sw-preview-3, -4 and -6 each have a live stream, a `.stopped` note and a failure-log entry, but no result log and no ledger row. Their cost is missing from the recorded $205.84. My guess is that it's small, well under a dollar, but I couldn't measure it. The better question is whether a stopped run should still get a ledger row. Right now nothing in the crew's records connects "stopped" to "money spent".

## What I noticed
- **Where the row comes from (observed).** `log_summary.py` appends the ledger row. `invoke_agent.sh` calls it at line 201, after the agent process exits, and only after `live_run.py result` at line 200 has made the result log. The script has no `trap`, so nothing records the run if the launcher itself is killed.
- **What the stop does (observed).** `stop_run.sh` line 8 finds two processes: the `bash … invoke_agent.sh` process and the `token_pace.py run` process. Line 13 sends SIGTERM to each of them and to all their children. So the launcher is killed along with the agent. A non-interactive bash with no trap ends at once on SIGTERM, so lines 200–206 never run. That means no result log, no ledger row, and no "exit" entry in the failure log.
- **The records agree (observed).** `agent_design/tests/logs/` has no `T008-sw-preview-3*`, `-4*` or `-6*` file. If line 200 had run, it would have created a log file even if the run had no result, because it opens the file with `"x"`. So in all three cases the launcher died before line 200. The ledger has rows for sw-preview, -2, -5 and the two inquiries, but none for 3, 4 or 6 (`run_ledger.csv` lines 1865–1908).
- **A second gap behind the first (observed).** Suppose the launcher did survive. Claude Code killed by SIGTERM wrote no `"type":"result"` line in any of the three streams (I searched: 0 matches). `total_cost_usd` comes only from that line. So `log_summary.py` would have written a row with cost `None` and zero tokens. Keeping the launcher alive is not enough on its own to get the cost.
- **What does work (observed).** The stop leaves a clear trail: a `.stopped` file holding the reason, a `stopped-by-hand` entry in the failure log (`failures.md` #24–#26), and `crew_records.py` marks the job "stopped with no closing reply". The *fact* of the stop is well recorded. Only its *cost* goes missing.

## Patterns
This is one cause behind all three cases, not three separate ones. It will happen on every hand stop, and the stops are becoming a habit: on Dec 27 one preview job was relaunched three times as the Producer found new causes. The time-limit path is different. There `token_pace.py run` terminates only the child, returns 124, and the launcher goes on to write the row (inferred from lines 381–388 and 197–203). So "stopped by hand" is the only way a run ends that leaves no ledger row.

## Questions I asked
- *What is the size of the gap?* (inferred, not measured) All three ran on `claude-haiku-5-5`. The streams hold 22, 281 and 44 `"type":"assistant"` events. Those include partial messages, so they overstate the number of turns. For comparison, sw-preview-5 (the same agent and work, 92 turns) cost $0.126 and sw-preview took 171 turns for $0.242. sw-preview-4 ran about 25 minutes and is probably $0.1–0.3. The other two are probably a few cents each. That is a guess from comparable runs, not a measured figure.
- *Who else counts cost?* `usage_note.py` already estimates from the live streams, so stopped runs are probably in that estimate even though the ledger leaves them out (inferred from the launcher note's wording; I did not read `usage_note.py`).
- *Is there anything wrong with the ledger itself?* I found nothing. It's working as designed. The design just never considered a launcher that gets killed.

## Questions for the developer
- Should a hand-stopped run get a ledger row, even an estimated one, so the recorded total includes every run? Or are the live-stream estimate and the failure-log entry enough?

## Proposals
- **PROPOSAL A (smallest):** `stop_run.sh` sends SIGTERM only to the `token_pace.py run` process and its children, not to the `invoke_agent.sh` bash process. The launcher then gets to lines 200–201 and writes a row with exit code 143. Without a result line, the cost would still be empty. Once that's in place, `log_summary.py` could fill in the cost from the usage fields in the live stream.
- **PROPOSAL B:** `stop_run.sh` writes the ledger row itself after the kill, using a cost estimated from the live stream's usage fields and marked as estimated.
- **PROPOSAL C:** add a `trap` in `invoke_agent.sh` that writes the row on TERM.
- Changes to `orchestration/` are out of agents' reach (CLAUDE.md, "Limits that stay"), so whichever is chosen is the Producer's or the user's change. I flag it as a change to the cost-recording method, which the user decides. None of these changes the token-pace limits.

STATUS: done
OUTPUTS: none
ISSUES: The ledger leaves out runs stopped by hand (sw-preview-3, -4, -6 so far), so the recorded T008 total is understated, probably by well under $1 (inferred, not measured). Owner: Producer, to choose Proposal A, B or C, or none, and send it to the user, since it changes how cost is recorded. Not checked: the exact missing cost (that needs `python3` on the three live streams; this helper has no Bash), and how `usage_note.py` treats stopped runs.
