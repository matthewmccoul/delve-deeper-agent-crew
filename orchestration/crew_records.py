#!/usr/bin/env python3
"""crew_records.py: reads what the crew's jobs left on disk (standard library only). It writes nothing and starts nothing.

The request desk, the work order and the lanes each use it on their own. None of them needs another one to be running:
whatever they show is worked out again from the saved replies every time.

    python3 -I orchestration/crew_records.py <task>            every job: when it ended, its piece, how it ended
    python3 -I orchestration/crew_records.py <task> <piece>    only the jobs on one piece
"""
import datetime as dt
import json
import pathlib
import re
import subprocess
import sys
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOGS = ROOT / "agent_design" / "tests" / "logs"
EASTERN = ZoneInfo("America/New_York")
REVIEWERS = ("development-critic", "development-style-guide", "development-qa-tester", "development-systems-designer")
# A helper works for the agent that started it and answers only to that agent (the lead, December 28, 2026). None of its words go to the Producer.
HELPERS = {"development-coder": "development-software-engineer", "development-qa-test-runner": "development-qa-tester",
           "development-qa-test-writer": "development-qa-tester", "development-inquiry-helper": "development-development-systems-analyst"}
STATUS = re.compile(r"STATUS:[\s*`]*(built|seen-working|done|blocked|needs-revision)", re.I)
REVIEW = re.compile(r"^[\s*#>`-]*REVIEW:[\s*`]*(approve|reject)[\s*`:.,-]*(.*)$", re.I | re.M)
PIECE = re.compile(r"^\s*piece:\s*([a-z0-9][a-z0-9._-]*)\s*$", re.I | re.M)


def clock(ts, day=False):
    """A time in US Eastern, the only zone the crew's notes use."""
    when = dt.datetime.fromtimestamp(ts, EASTERN)
    return when.strftime("%b %-d, %-I:%M %p" if day else "%-I:%M %p")


def ago(seconds):
    minutes = int(seconds // 60)
    if minutes < 60:
        return f"{minutes} minute{'' if minutes == 1 else 's'}"
    return f"{minutes // 60} h {minutes % 60:02d} min"


def alive():
    """The labels of the jobs that are running now: the launcher is there, or the agent itself outlived it."""
    out = subprocess.run(["ps", "-eo", "args"], capture_output=True, text=True).stdout
    found = set()
    for line in out.splitlines():
        words = line.split()
        for i, word in enumerate(words):
            if word.endswith("invoke_agent.sh") and i and words[i - 1].endswith("bash") and i + 3 < len(words):
                found.add(words[i + 3])
            if word.endswith("token_pace.py") and words[i + 1:i + 2] == ["run"] and "--label" in words[i:i + 8]:
                at = words.index("--label", i) + 1
                found.update(words[at:at + 1])
    return found


def piece_of(task, label):
    """The piece a job is on, from the first lines of its brief. None when the brief does not say."""
    for folder in ("briefs", "review_briefs"):
        brief = ROOT / "work" / task / folder / f"{label}.md"
        try:
            found = PIECE.search(brief.read_text(encoding="utf-8", errors="replace")[:1500])
        except OSError:
            continue
        if found:
            return found[1].lower()
    return None


def reply_of(log):
    try:
        return str(json.loads(log.read_text(encoding="utf-8", errors="replace")).get("result") or "")
    except (OSError, ValueError, AttributeError):
        return ""


def jobs(task, helpers=False):
    """Every job of a task, oldest first. state: running, stopped (no closing reply), or ended."""
    now, out = alive(), []
    for live in (ROOT / "work" / task / "live").glob("*.jsonl"):
        parts = live.stem.split("__")
        if len(parts) < 3:
            continue
        label, agent, stamp = "__".join(parts[:-2]), parts[-2], parts[-1]
        if not helpers and ("-analyst-" in label or "-consult-" in label or agent in HELPERS):
            continue
        try:
            began = dt.datetime.strptime(stamp, "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.timezone.utc).timestamp()
        except ValueError:
            continue
        log = LOGS / f"{label}__{stamp}.json"
        reply = reply_of(log) if log.is_file() else ""
        note = live.with_suffix(".stopped")
        state = "ended" if reply else ("running" if label in now and not log.is_file() else "stopped")
        ended = None if state == "running" else (log if log.is_file() else live).stat().st_mtime
        status, review = STATUS.findall(reply), REVIEW.findall(reply)
        out.append({"label": label, "short": label.removeprefix(task + "-"), "agent": agent, "began": began, "ended": ended,
                    "state": state, "reply": reply, "log": log, "live": live, "piece": piece_of(task, label),
                    "status": status[-1].lower() if status else "",
                    "review": review[-1] if review and agent in REVIEWERS else None,
                    "why": note.read_text(encoding="utf-8").strip() if note.is_file() else ""})
    return sorted(out, key=lambda j: j["began"])


def how(job):
    """How a job stands, in a few plain words."""
    if job["state"] == "running":
        return "running since " + clock(job["began"])
    if job["state"] == "stopped":
        return "stopped with no closing reply" + (f": {job['why']}" if job["why"] else "")
    if job["review"]:
        return {"approve": "approved", "reject": "rejected"}[job["review"][0].lower()] + (f": {job['review'][1].strip()[:200]}" if job["review"][1].strip() else "")
    return job["status"] or "ended without a status word"


def failed(job):
    """A job whose followers should wait for the Producer: it stopped, it is blocked, or it is a review that sent the piece back."""
    if job["review"] and job["review"][0].lower() == "reject":
        return True
    return job["state"] == "stopped" or (job["state"] == "ended" and job["status"] in ("blocked", "needs-revision"))


def main(argv):
    if len(argv) not in (1, 2):
        sys.exit(__doc__)
    for j in jobs(argv[0]):
        if len(argv) == 1 or j["piece"] == argv[1]:
            print(f"{clock(j['ended'] or j['began'], True)} | {j['piece'] or '(no piece)'} | {j['short']} | {how(j)}")


if __name__ == "__main__":
    main(sys.argv[1:])
