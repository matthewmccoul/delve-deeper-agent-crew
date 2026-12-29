#!/usr/bin/env python3
"""No naps (the lead, December 28, 2026: "coordinate with fable to eliminate this waiting issue").

A hook on every run. An agent can't hear that its job is done while it is inside a sleep it started itself. On The Orb
that cost 14 of 31 minutes. This refuses a long sleep, or a loop that sleeps, and says what to do instead.

    no_naps.py settings <file>    add the hook to a run's settings (invoke_agent.sh does this)
    no_naps.py check              the hook itself: reads the tool call on stdin
"""
import json, re, shlex, sys
from pathlib import Path

LONGEST = 20
UNIT = {"": 1, "s": 1, "m": 60, "h": 3600, "d": 86400}
SLEEP = re.compile(r"(?:^|[;&|(\n]|\b(?:do|then|else|exec|command|time)\s)\s*sleep\s+([^;&|)\n#]+)")
LOOP = re.compile(r"(?:^|[;&|(\n])\s*(?:while|until|for)\b")


def nap(command):
    """Seconds asleep, or None when the command does not sleep. A length that can't be read counts as long."""
    found = SLEEP.findall(command)
    if not found:
        return None
    total = 0
    for args in found:
        for a in args.split():
            m = re.fullmatch(r"(\d+(?:\.\d+)?)([smhd]?)", a)
            if not m:
                return float("inf")
            total += float(m[1]) * UNIT[m[2]]
    return float("inf") if LOOP.search(command) else total


def check():
    seconds = nap(str(json.load(sys.stdin).get("tool_input", {}).get("command", "")))
    if seconds is None or seconds <= LONGEST:
        return
    why = ("No naps: while you sleep you can't hear that your job is done. If a job of yours is running in the background, "
           "end your step now with one line saying what you are waiting for. That is not quitting: the notice wakes you the "
           "moment the job ends, and you carry on from there. Next time, run a build or a test in the foreground with a "
           "timeout of 4500000. It comes back the second it is done.")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                             "permissionDecisionReason": why}}))


def settings(run_settings):
    data = json.loads(Path(run_settings).read_text(encoding="utf-8"))
    data.setdefault("hooks", {}).setdefault("PreToolUse", []).append({"matcher": "Bash", "hooks": [
        {"type": "command", "command": f"python3 -I {shlex.quote(str(Path(__file__).resolve()))} check"}]})
    Path(run_settings).write_text(json.dumps(data, indent=2), encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        check()
    elif len(sys.argv) == 3 and sys.argv[1] == "settings":
        settings(sys.argv[2])
    else:
        raise SystemExit("usage: no_naps.py check | settings <file>")
