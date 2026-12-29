# Brief: Systems Analyst, run 10 on task T008

The Dev Theatre started you because the task's records have changed since your last run. You are watching how the crew works while the work runs. Follow your role file.

Read, in this order:
1. work/T008/analysis/digest.md (a summary the Dev Theatre wrote a moment ago, with each agent's state at its last check).
2. Run `python3 -I orchestration/live_status.py T008` from the crew folder. It gives the state of each agent run right now, with what each is thinking and saying. This is the live view.
3. work/T008/live/ (one JSON-lines file per run, written as the run goes, with its thinking, messages and tool use). Open a file for detail when the live view raises a question. Read its last part first, since the files are long.
4. agent_design/tests/run_ledger.csv (the rows whose label starts with T008-).
5. work/T008/failures.md (readable) and work/T008/failures.jsonl (the same entries, with evidence paths).
6. The run logs in agent_design/tests/logs/ whose names start with T008-.
7. The briefs and packets that exist under work/T008/ (briefs/ and packets/).

Write your report to work/T008/analysis/systems_10.md and nothing else. Write only inside work/T008/analysis/.
End with STATUS, OUTPUTS and ISSUES, as your role file says.

## Stay on watch (the user's direction)
Do not end after one look. When your report holds what you see now, run `python3 -I orchestration/analyst_wait.py T008` as its own Bash command with the timeout set to 600000. It waits until there is something new. On NEW, look at what changed, add to the same report, and run it again. On NOTHING NEW, run it again. Only on LEAVE, finish your report and end.
