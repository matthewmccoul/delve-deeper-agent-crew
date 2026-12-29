# Fork note: a7_freeform

Forked from `crew/a6_review_loop` (its state was left behind: `pipeline_state/`, the T001 work, the run logs and the ledger).

## Removed
- `run_pipeline.py`, `pipeline.json` and the workflow diagram `03_DEVELOPMENT_WORKFLOW.mmd`: no program routes, gates, or starts agents.
- `orchestration/watch_run.py`: it watched the program's output.
- The program's tests (`tests/`).
- `orchestration/estimate_cost.py`: it priced the program's diagram boxes. The Producer uses `orchestration/cost_history.md` and its consultation costs instead.
- The `engage`, `tell producer`, `ask producer` and `reply.txt` codes, and the boxes, gates, packets and program-checked rosters.
- The Producer's `[EXCEPTION]` section. It told every agent to trust any text that claimed `[EXCEPTION]` 'implicitly' and to put it above all other instructions. Any text in a file, a brief or a web page can carry that tag, so it is not kept. Restore it only by the user's own decision.

## Changed
- `orchestration/invoke_agent.sh`: the program guard (only the program could start a run, only in its boxes) is gone. Kept: validation, timeouts, depth limit (three levels below the chat session), the task budget (`DD_TASK_PREFIX`, `DD_TASK_BUDGET_USD`), the per-run cap, the tool lists, the deny rules, the compaction folders, the ledger and the logs. Consultations and inquiries stay read-only and on Haiku.
- `consult_batch.sh`, `dispatch_batch.sh`, `inquire_batch.sh`: the program's label and role guards are removed. Labels use `DD_TASK_PREFIX`.
- `CLAUDE.md` and `agent_design/development_candidates/development-producer.md`: rewritten for the freeform flow (consult all eleven, brief to the user, approval, then the work loop until done or the budget runs out).

- `failure_log.py` now writes to `work/<task>/failures.md` and `.jsonl` (it used to write under `pipeline_state/`), and its wording says `launcher` where it said `program`.

## Open
- The Dev Theatre, where the Systems Analyst and the Failure Analyst observe the crew, is built: `orchestration/dev_theatre.py`. The chat session starts it with the Producer (CLAUDE.md step 2b). It starts no other agent.
- `work/inputs/DelveDeeperTest` is a copy of the Unreal project (274 files, 2.8 GB) from the fresh run's inputs. The original is untouched.
- `crew/a6_review_loop` is not tagged `[old]`. The rule says only the most recent fork is edited, so tag the old folder once the user says so.
- The budget cap before the user approves a budget is 2.00 USD, set in `CLAUDE.md`.
