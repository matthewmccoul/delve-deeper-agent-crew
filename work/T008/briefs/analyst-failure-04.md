# Brief: Failure Analyst, report 04 on task T008

The Dev Theatre started you because a run has written nothing for a while and has not finished. Follow your role file.

Read work/T008/failures.md (readable) and work/T008/failures.jsonl (the same entries, with evidence paths). Open the evidence paths for the entries that matter. work/T008/analysis/digest.md has the counts and each agent's state at the Dev Theatre's last check. The live streams of this task's runs are in work/T008/live/, one file per run, written as the run goes.

These runs have written nothing for a while and have not finished. Find out from each live stream whether it is stalled or only in a long command. The files are long: use Grep to find the last entries, then Read around them.
- T008-qa-wholegame-3 (development-qa-tester): live stream work/T008/live/T008-qa-wholegame-3__development-qa-tester__20261226T121224Z.jsonl; no output for 730 minutes, not finished.
- T008-qa-wholegame-3 (development-qa-tester): live stream work/T008/live/T008-qa-wholegame-3__development-qa-tester__20261226T220427Z.jsonl; no output for 131 minutes, not finished.
- T008-sw-fewer (development-software-engineer): live stream work/T008/live/T008-sw-fewer__development-software-engineer__20261226T131801Z.jsonl; no output for 665 minutes, not finished.
- T008-sw-fewer (development-software-engineer): live stream work/T008/live/T008-sw-fewer__development-software-engineer__20261226T220426Z.jsonl; no output for 131 minutes, not finished.
- T008-sw-hand-5 (development-software-engineer): live stream work/T008/live/T008-sw-hand-5__development-software-engineer__20261225T225304Z.jsonl; no output for 1469 minutes, not finished.
- T008-sw-hand-5 (development-software-engineer): live stream work/T008/live/T008-sw-hand-5__development-software-engineer__20261226T131803Z.jsonl; no output for 664 minutes, not finished.
- T008-sw-hand-5 (development-software-engineer): live stream work/T008/live/T008-sw-hand-5__development-software-engineer__20261226T220427Z.jsonl; no output for 131 minutes, not finished.
- T008-sw-seer-north (development-software-engineer): live stream work/T008/live/T008-sw-seer-north__development-software-engineer__20261225T225306Z.jsonl; no output for 1469 minutes, not finished.
- T008-sw-seer-north (development-software-engineer): live stream work/T008/live/T008-sw-seer-north__development-software-engineer__20261226T131802Z.jsonl; no output for 664 minutes, not finished.
- T008-sw-seer-north (development-software-engineer): live stream work/T008/live/T008-sw-seer-north__development-software-engineer__20261226T220426Z.jsonl; no output for 131 minutes, not finished.

Write your report to work/T008/analysis/failure_report_04.md and nothing else. Write only inside work/T008/analysis/.
End with STATUS, OUTPUTS and ISSUES, as your role file says.
