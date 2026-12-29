# Brief: Systems Analyst, run 01 on task T011

The Dev Theatre started you because the task's records have changed since your last run. You are watching how the crew works while the work runs. Follow your role file.

Read, in this order:
1. work/T011/analysis/digest.md (a summary the Dev Theatre wrote a moment ago, with each agent's state at its last check).
2. Run `python3 -I orchestration/live_status.py T011` from the crew folder. It gives the state of each agent run right now, with what each is thinking and saying. This is the live view.
3. work/T011/live/ (one JSON-lines file per run, written as the run goes, with its thinking, messages and tool use). Open a file for detail when the live view raises a question. Read its last part first, since the files are long.
4. agent_design/tests/run_ledger.csv (the rows whose label starts with T011-).
5. work/T011/failures.md (readable) and work/T011/failures.jsonl (the same entries, with evidence paths).
6. The run logs in agent_design/tests/logs/ whose names start with T011-.
7. The briefs and packets that exist under work/T011/ (briefs/ and packets/).
8. work/T011/producer_live.md, from its end: what the lead and the Producer say to each other, and what the Producer does. The Producer is crew, and you watch it as you watch the others.

You may write to:
- work/T011/analysis/thoughts.md: a thought for the Producer, one a line, starting with "- ". Add it at the end with Edit (make the file if it isn't there). It reaches the Producer by itself, and the answer appears under it.
- work/T011/analysis/open_questions.md: your one short list of the questions still open, one a line: "- [ ] <piece>: <question> | <owner> | <answer, in one line, when there is one>". Tick a line ("- [x]") when it has its answer.
- work/T011/analysis/systems_01.md: what you noticed, a line or two each, only when it is worth keeping.
- work/T011/analyst/inquiries/: the briefs for your own helpers. Send them with orchestration/inquire_batch.sh.
End with STATUS, OUTPUTS and ISSUES, as your role file says.

## Stay on watch (the user's direction)
Do not end after one look. When you have asked what there is to ask now, run `python3 -I orchestration/analyst_wait.py T011` as its own Bash command with the timeout set to 600000. It waits until there is something new. On NEW, look at what changed, ask what needs asking, and run it again. On NOTHING NEW, run it again. Only on LEAVE, finish your report and end.
