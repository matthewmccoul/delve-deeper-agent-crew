All three are traced to code now, and the ledger rows match. Writing the reply.

**Version:** 1 · **Task:** T008-inquiry-systems-failure-09-1 · **Author:** Development Systems Analyst (one-question helper) · **Inputs read:** the inquiry brief; `work/T008/analysis/failure_report_09.md`; the failure-09 reply log (searched); `work/T008/failures.md` and `failures.jsonl`; `orchestration/invoke_agent.sh`, `stop_run.sh`, `live_run.py`, `log_summary.py`, `token_pace.py` (lines 365–388), `analyst_wait.py`, `dev_theatre.py` (lines 306–374), `request_desk.py` (lines 304–339), `usage_note.py` (searched); `.claude/agents/` (file list); `agent_design/tests/run_ledger.csv` (searched) · **Evidence:** STATIC (I read the code and records). The fixes are SIMULATED: none was run or tested.

## Summary
Each of the three gaps traces to a specific place in the code, and none of them is in the game. (1) Runs stopped by hand get no ledger row: `stop_run.sh` kills the launcher's own bash process, so `invoke_agent.sh` never gets to lines 205–206, where the row is written. (2) Watch runs that time out show no cost because the cost is only read from the stream's final "result" line (`live_run.py`, `log_summary.py`), and a run that is killed never writes one. They are logged as failures because nothing in `analyst_wait.py` knows about the run's time limit, so a watch run on an active crew always runs into its 4-hour limit. (3) The short name is refused at `invoke_agent.sh` line 109 because the agent file is called `development-development-systems-analyst.md`. No script uses the short name: all five refusals were hand launches, and the Producer's role file never gives the exact name. The more useful question is why this came back four times. The failure reports labelled each gap "owner: user" with a proposal but no file or line, so nobody could act on it. That handoff is the real problem.

## What I noticed
**Gap 1: runs stopped by hand get no ledger row (observed in the code and confirmed in the ledger).**
- `orchestration/stop_run.sh` line 8 collects the PID of the `bash … invoke_agent.sh` process as well as `token_pace.py run`.
- Lines 12–13 then send TERM to the whole process tree, the launcher's bash included.
- `invoke_agent.sh` sets no `trap`. A bash script with no trap that gets TERM while waiting on a child dies at once. So lines 205 (result log), 206 (`log_summary.py`, the ledger row) and 207–211 never run.
- The ledger agrees. Stopped runs `T008-sw-haggle-2`, `T008-sw-preview-3`, `T008-sw-preview-4` and `T008-qa-run-a` have no rows. `T008-sw-toll` has a row only from a later run (`__20261227T000128Z`).
- The failure log still gets its entry, because `stop_run.sh` line 14 writes it.

**Gap 2: watch-run timeouts have no cost and are logged as failures (observed).**
- *No cost.* `token_pace.py` `run()` terminates claude at the limit and returns 124. Claude is killed before it writes a `type: "result"` line. `live_run.py` `result()` (lines 32–47) then writes an empty log, and `log_summary.py` lines 39–45 turn that into a row with blank cost and turns, and 0 tokens.
  - Ledger lines 1783, 1891 and 1956 (`T008-analyst-systems-06/07/08`) show exactly that: `124,,,,0,,,`.
  - The same thing happens to every timed-out run, not only watch runs. Entries #3, #18, #19 and #20 are engineer and QA runs.
- *Logged as a failure.* `invoke_agent.sh` lines 207–208 log any exit code of 124 or 137 as `timeout`.
  - `dev_theatre.py` line 372 starts the watch run with `--timeout 14400`.
  - Its brief (line 363) says to leave only on LEAVE.
  - `analyst_wait.py` says LEAVE only when the Producer's final report is written (line 54) or after 15 minutes with no crew activity (line 60).
  - Nothing there reads `DD_RUNNER_DEADLINE`. A watch run on a busy crew therefore always ends by being killed. The timeout is the normal way it ends, and it is recorded as a failure.

**Gap 3: the short name is refused (observed).**
- `invoke_agent.sh` line 109: `[[ -f "$ACTIVE/${AGENT}.md" ]] || … "agent not active"`. The only file is `.claude/agents/development-development-systems-analyst.md`.
- Every script uses the long name: `dev_theatre.py` line 61, `request_desk.py` line 324, `allowlists.json` line 19, `models.json` line 23.
- The refused briefs (`T008-collision-map.md`, `T008-inquiry-systems-sendback-7.md`, `-deaths.md`, `-wait-ctp.md`, `-homestretch2-1.md`) were therefore hand launches, almost certainly by the Producer (inferred: its chat transcript is not in the crew folder).
- The Producer's role file never names the agent file. My search for `development-development` and `-analyst` in `.claude/agents/development-producer.md` found nothing.
- Where the doubled name comes from (inferred): `allowlists.json` line 4 has `definition-development-systems-analyst`. The definition-stage name already held "development-", and promotion added the prefix a second time. `crew_chat.py` line 29 even uses `development-systems-analyst` as the short display name, so the short form is what people naturally say.

**What works:** the failure log itself. Every gap was caught each time and grouped correctly across four reports. Detection is fine. Nothing was ever done about what it found.

## Patterns
These are one kind of fault three times over: the **record-keeping step runs after the thing that can be interrupted, and assumes a clean ending**. Writing the ledger row, reading the cost and logging the failure all assume claude finished normally and the launcher lived to see it. The exception is the name refusal, a naming slip compounded by a role file that doesn't say the name.

The gaps came back four times (inferred) because the failure analyst's proposals said what should be true ("write a ledger row for stopped runs") without saying where the change goes, and its owner was "user". The user does not read the launcher, and the Producer had nothing concrete to pass on.

## Questions I asked
- *Why is this a failure at all?* A watch run is told to stay until told to leave, and nothing ever tells it in time. Calling its timeout a failure means the design is being judged by a rule the design itself breaks. That points the fix at `analyst_wait.py`, not the logging.
- *Who benefits, and does it matter for the demo?* Nobody playing the game. It matters for the cost record: three 4-hour Opus watch runs are recorded at $0. So the "$319.39 spent" figure is low by an amount nobody has measured. I could not measure it either: this run has no Bash.
- *Why does it keep coming back?* See Patterns: a proposal with no file and line in it has no route to anyone who can make the change.
- *Is there already something to reuse?* Yes. `usage_note.py` already rebuilds usage per request from the live streams (`merge()`, `requests()`, de-duplicated by message id). Gap 2 can reuse that.

## What I looked into
No helpers and no web search. Everything above comes from reading the repository. I am highly confident in the code paths. I am moderately confident that bash dies immediately on TERM with no trap. That is standard behaviour for a non-interactive shell, but I did not run it here.

## Questions for the developer
- Should a watch run that ends at its limit count as a normal end? Or would you rather it leave on its own about 10 minutes early and write its last word?
- For runs that never reach a result, is a cost rebuilt from token counts good enough, with the dollar figure marked "estimated" or left blank? Today `usage_note.py` prices only Haiku requests.
- Should the Systems Analyst's agent file be renamed? That touches `allowlists.json`, `models.json`, `dev_theatre.py`, `request_desk.py` and old ledger rows. Or is an alias in the launcher enough?

## Proposals
**PROPOSAL 1: give stopped runs a ledger row.** In `orchestration/invoke_agent.sh`, just before line 196 (`set +e`), add `trap ':' TERM INT HUP`.
- With a trap set, bash survives the TERM, waits for its child to exit, and runs lines 205–206. Children start with default signal handling again, so claude still stops.
- At line 209, add a branch so a hand stop is not logged twice: `elif [[ $RC -eq 143 && -e "${LIVE%.jsonl}.stopped" ]]; then :`. `stop_run.sh` has already logged it.
- Alternative: in `stop_run.sh` line 8, drop the `invoke_agent.sh` match and kill only the `token_pace.py run` tree. That is simpler, but a run still waiting at `token_pace.py gate` (line 73) could then not be stopped at all.
- Not a constraint change: `invoke_agent.sh` is listed under "Limits that stay", but this changes record keeping only. The user should still approve any edit to the launcher.

**PROPOSAL 2: record the tokens of runs that end with no result.**
- In `orchestration/live_run.py` `result()`, when no result line is found, write a stand-in object rather than an empty log:
  - `is_error: true` and a `result` saying "stopped or timed out; tokens rebuilt from the live stream";
  - `usage` summed over the assistant messages, de-duplicated by message id, reusing `usage_note.merge`;
  - `total_cost_usd` left null, or an estimate if the user wants one.
- `log_summary.py` needs no change, because it already reads `usage`.
- This fixes every timed-out or stopped run, not just watch runs.

**PROPOSAL 3: let watch runs leave before their limit.** In `orchestration/analyst_wait.py`, inside the loop near line 54, print `LEAVE: your time limit is near…` when this is true:

`DD_RUNNER_DEADLINE + slowed_since(DD_RUNNER_STARTED) − now < 600`

Use `token_pace.slowed_since`, as `invoke_agent.sh` line 86 does, so time spent crawling is counted.
- Inferred: the Bash tool passes the claude process's environment on, so `analyst_wait.py` should be able to see both variables. Check this first.
- Alternative: special-case labels with `-analyst-systems-` at `invoke_agent.sh` line 207, so RC 124 is logged as `watch-ended`. That is cheaper, but the run still gets no last word.

**PROPOSAL 4: stop the short-name refusals.** Do the cheapest fix first and add the alias if needed.
- (a) Cheapest, not a code change: add one line to the Producer's role file, or a temporary note, giving the exact name `development-development-systems-analyst`.
- (b) An alias in `invoke_agent.sh` after line 27: `[[ "$AGENT" == development-systems-analyst ]] && AGENT=development-development-systems-analyst`.
- (c) Rename the agent file everywhere. That is the cleanest result, but it touches six files and breaks the agent-name history in old ledger rows.
- Changing a role file goes through the Producer. Changing the launcher needs the user.

STATUS: done
OUTPUTS: none
ISSUES:
- Proposals 1–3 change `orchestration/invoke_agent.sh`, `stop_run.sh`, `live_run.py` and `analyst_wait.py`. These files are under "Limits that stay", so the user decides and the Producer routes them (owner: user, via Producer).
- Proposal 4a is a one-line change to the Producer's role file or a temporary note (owner: Producer).
- The cost of the three watch runs recorded at $0 (`T008-analyst-systems-06/07/08`) and of the four or more stopped runs with no row is not measured. It could be rebuilt from their live streams with `python3`, which this run did not have (owner: next Systems Analyst watch run).
- How the failure analyst writes proposals: when an item is a code gap, it should name the file and line, so the same item does not come back again (owner: Producer, for the failure analyst's brief).
