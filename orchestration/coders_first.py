#!/usr/bin/env python3
"""The Software Engineer hands code to the coders (the lead, December 28, 2026).

A hook on the engineer's own runs. It stops him writing a code file himself until two batches of coders in this
same job have been sent at that file. Contracts and everything that is not code are his to write at any time.

    coders_first.py settings <file>    add the hook to a run's settings (invoke_agent.sh does this)
    coders_first.py check              the hook itself: reads the tool call on stdin
"""
import csv, datetime, json, os, re, shlex, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CODE = {".cpp", ".h", ".hpp", ".c", ".cs", ".py", ".usf", ".ush", ".js"}
NEEDED = 2


def tries(name):
    """Batches of coders this job has sent whose brief names the file."""
    since = float(os.environ.get("DD_RUNNER_STARTED") or 0)
    prefix = os.environ.get("DD_TASK_PREFIX", "") + "coder-"
    found = set()
    with open(ROOT / "agent_design/tests/run_ledger.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["agent"] != "development-coder" or not row["label"].startswith(prefix):
                continue
            at = datetime.datetime.strptime(row["utc_ts"], "%Y%m%dT%H%M%SZ").replace(tzinfo=datetime.timezone.utc)
            brief = ROOT / row["brief"]
            if at.timestamp() >= since and brief.is_file() and re.search(
                    rf"(?<![\w.]){re.escape(name)}(?!\w)", brief.read_text(encoding="utf-8", errors="replace")):
                found.add(re.sub(r"-\d+$", "", row["label"]))
    return len(found)


def check():
    path = Path(json.load(sys.stdin).get("tool_input", {}).get("file_path", ""))
    if path.suffix.lower() not in CODE or "contracts" in path.parts:
        return
    n = tries(path.name)
    if n >= NEEDED:
        return
    why = (f"{path.name} is code, so it goes to a coder first (the lead's rule). Coder batches sent at it in this job: {n}. "
           f"Write a piece brief that names {path.name} and send it with orchestration/dispatch_batch.sh. If the coder gets "
           f"it wrong, send it back with what to change. After {NEEDED} failed batches you may write it yourself.")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                             "permissionDecisionReason": why}}))


def settings(run_settings):
    data = json.loads(Path(run_settings).read_text(encoding="utf-8"))
    data.setdefault("hooks", {}).setdefault("PreToolUse", []).append({"matcher": "Write|Edit", "hooks": [
        {"type": "command", "command": f"python3 -I {shlex.quote(str(Path(__file__).resolve()))} check"}]})
    Path(run_settings).write_text(json.dumps(data, indent=2), encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        check()
    elif len(sys.argv) == 3 and sys.argv[1] == "settings":
        settings(sys.argv[2])
    else:
        raise SystemExit("usage: coders_first.py check | settings <file>")
