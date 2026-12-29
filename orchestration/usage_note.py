#!/usr/bin/env python3
"""usage_note.py: the spending note the launcher puts in every run's prompt. No agent is used.

  python3 -I orchestration/usage_note.py <task-prefix> [<approved-budget-usd>]

<task-prefix> is DD_TASK_PREFIX (for example T002-), or empty when the run has no task.
<approved-budget-usd> is DD_TASK_BUDGET_USD, or empty when no budget is set.

Two records are read. The ledger (agent_design/tests/run_ledger.csv) gives the recorded cost of each run in the
task, with the same reader the budget guard uses. The task's live streams (work/<task>/live/*.jsonl) give each API
request's token counts. The estimate prices each request at Claude Haiku 5.5 list prices, per million tokens: a
request whose prompt (input, cache writes and cache reads together) is over 100,000 tokens pays the higher rates on
every token of that request. Each request is counted once, using the largest count seen on any of its stream lines.

Standard library only. It prints a short note and exits 0.
"""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "orchestration"))
import ledger_total  # noqa: E402  (its main is guarded, so importing it only defines total() and rows())

TIER = 100_000
RATES = {  # USD per million tokens, Claude Haiku 5.5, from the pricing page
    "up_to": {"input": 0.10, "output": 0.50, "write_5m": 0.125, "write_1h": 0.20, "read": 0.01},
    "over": {"input": 0.50, "output": 2.50, "write_5m": 0.625, "write_1h": 1.00, "read": 0.05},
}
COUNTS = ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")


def task_of(prefix):
    return prefix[:-1] if prefix.endswith("-") else prefix


def merge(reqs, key, msg):
    """Fold one record's usage into the request it belongs to, keeping the largest count seen for each field."""
    usage = msg.get("usage") or {}
    split = usage.get("cache_creation") or {}
    rec = reqs.setdefault(key, {"model": "", "5m": 0, "1h": 0, **{c: 0 for c in COUNTS}})
    if msg.get("model"):
        rec["model"] = msg["model"]
    for c in COUNTS:
        rec[c] = max(rec[c], int(usage.get(c) or 0))
    rec["5m"] = max(rec["5m"], int(split.get("ephemeral_5m_input_tokens") or 0))
    rec["1h"] = max(rec["1h"], int(split.get("ephemeral_1h_input_tokens") or 0))


def requests(task):
    """One record per API request in the task's live streams.

    A request starts with a stream_event message_start, which names its id. Its final output count is on the
    message_delta event that follows it. Assistant lines repeat the same id and counts, so they add nothing new.
    """
    reqs = {}
    for path in sorted(glob.glob(os.path.join(ROOT, "work", task, "live", "*.jsonl"))):
        current = None
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    obj = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(obj, dict):
                    continue
                if obj.get("type") == "stream_event":
                    ev = obj.get("event") or {}
                    if ev.get("type") == "message_start":
                        msg = ev.get("message") or {}
                        current = msg.get("id")
                        if current:
                            merge(reqs, current, msg)
                    elif ev.get("type") == "message_delta" and current:
                        merge(reqs, current, ev)
                elif obj.get("type") == "assistant":
                    msg = obj.get("message") or {}
                    if msg.get("id"):
                        merge(reqs, msg["id"], msg)
    return reqs


def request_cost(rec):
    """USD for one request, and whether its prompt was over the tier."""
    prompt = rec["input_tokens"] + rec["cache_creation_input_tokens"] + rec["cache_read_input_tokens"]
    rates = RATES["over" if prompt > TIER else "up_to"]
    write_1h = min(rec["1h"], rec["cache_creation_input_tokens"])
    write_5m = rec["cache_creation_input_tokens"] - write_1h
    cost = (
        rec["input_tokens"] * rates["input"]
        + rec["output_tokens"] * rates["output"]
        + write_5m * rates["write_5m"]
        + write_1h * rates["write_1h"]
        + rec["cache_read_input_tokens"] * rates["read"]
    ) / 1_000_000
    return cost, prompt > TIER


def estimate(task):
    total, priced, over, other = 0.0, 0, 0, 0
    for rec in requests(task).values():
        if "haiku" not in rec["model"]:
            other += 1
            continue
        cost, is_over = request_cost(rec)
        total += cost
        priced += 1
        over += 1 if is_over else 0
    return total, priced, over, other


def main(argv):
    prefix = argv[0] if argv else ""
    budget_text = argv[1] if len(argv) > 1 else ""
    lines = ["Usage note for this run. A script wrote it from the task's records; no agent did."]
    if not prefix:
        lines.append("This run has no task (DD_TASK_PREFIX is not set), so no task totals are shown.")
        print("\n".join(lines))
        return 0

    task = task_of(prefix)
    spent = ledger_total.total(prefix)
    runs = ledger_total.rows(prefix)
    lines.append(f"Task {task}: {len(runs)} runs in the ledger, ${spent:.2f} spent so far (the recorded cost).")

    budget = None
    if budget_text:
        try:
            budget = float(budget_text)
        except ValueError:
            budget = None
    if budget is not None:
        lines.append(
            f"Approved budget ${budget:.2f}; ${budget - spent:.2f} left. "
            f"A run is refused once the ledger total reaches ${budget:.2f}."
        )
    else:
        lines.append("There is no dollar budget. The launcher paces the crew by tokens (orchestration/token_pace.py) and slows it down by itself.")

    est, priced, over, other = estimate(task)
    if priced == 0 and other == 0:
        lines.append("No live streams for this task yet, so there is no estimate.")
    else:
        extra = f"; {other} requests on other models were left out" if other else ""
        lines.append(
            f"Estimate at Haiku 5.5 list prices from the live streams: ${est:.2f} over {priced} requests, "
            f"{over} of them with prompts over 100,000 tokens (those pay the higher rate on every token of the request)"
            f"{extra}. The streams do not hold every model call a run makes, so this is lower than the recorded cost "
            f"above; use the recorded cost."
        )
    lines.append("This note does not include the run it is written for, which has not finished.")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
