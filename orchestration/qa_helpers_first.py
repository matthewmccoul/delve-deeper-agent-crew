#!/usr/bin/env python3
"""The QA Tester judges, and its helpers run the tests, write them and read the logs (the lead, December 28, 2026).

A hook on the QA Tester's own runs. It stops it doing its helpers' work until two of their tries in this same job have failed.
Looking at pictures, reading short files and writing its answer are always its own.

    qa_helpers_first.py settings <file>    add the hook to a run's settings (invoke_agent.sh does this)
    qa_helpers_first.py check              the hook itself: reads the tool call on stdin
"""
import csv, datetime, json, os, re, shlex, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NEEDED = 2


def failed_tries():
    since = float(os.environ.get("DD_RUNNER_STARTED") or 0)
    prefix = os.environ.get("DD_TASK_PREFIX", "") + "qa-"
    n = 0
    with open(ROOT / "agent_design/tests/run_ledger.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if not row["agent"].startswith("development-qa-test-") or not row["label"].startswith(prefix):
                continue
            at = datetime.datetime.strptime(row["utc_ts"], "%Y%m%dT%H%M%SZ").replace(tzinfo=datetime.timezone.utc)
            if at.timestamp() < since:
                continue
            try:
                said = str(json.loads((ROOT / row["log"]).read_text(encoding="utf-8")).get("result") or "")
            except (OSError, ValueError):
                said = ""
            n += row["exit"] != "0" or bool(re.search(r"STATUS:[\s*`]*(blocked|needs-revision)", said))
    return n


def why_not(call):
    tool, given = call.get("tool_name"), call.get("tool_input", {})
    path = Path(str(given.get("file_path", "")))
    if tool == "Bash" and re.search(r"unreal_(test|build|shot)\.sh|editor_log\.py", str(given.get("command", ""))):
        return "Running the game and reading its log is your test runner's job. Send it a short brief with orchestration/qa_batch.sh run"
    if tool in ("Write", "Edit") and path.suffix.lower() == ".py":
        return "Test scripts are your test writer's job. Send it a short brief with orchestration/qa_batch.sh write"
    if tool in ("Read", "Grep") and (path.suffix.lower() in (".log", ".jsonl") or str(given.get("path", "")).lower().endswith((".log", ".jsonl"))):
        return "Going through a log is your test runner's job. Send it your question with orchestration/qa_batch.sh run"
    return None


def check():
    why = why_not(json.load(sys.stdin))
    if why and failed_tries() < NEEDED:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
              "permissionDecisionReason": f"{why} <batch-name> <brief.md>. If two of their tries fail in this job, you may do it yourself."}}))


def settings(run_settings):
    data = json.loads(Path(run_settings).read_text(encoding="utf-8"))
    data.setdefault("hooks", {}).setdefault("PreToolUse", []).append({"matcher": "Bash|Write|Edit|Read|Grep", "hooks": [
        {"type": "command", "command": f"python3 -I {shlex.quote(str(Path(__file__).resolve()))} check"}]})
    Path(run_settings).write_text(json.dumps(data, indent=2), encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        check()
    elif len(sys.argv) == 3 and sys.argv[1] == "settings":
        settings(sys.argv[2])
    else:
        raise SystemExit("usage: qa_helpers_first.py check | settings <file>")
