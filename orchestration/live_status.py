#!/usr/bin/env python3
"""live_status.py: what each agent run of one task is doing right now (standard library only).

Usage: python3 -I orchestration/live_status.py <task> [--stall-minutes N]

Reads work/<task>/live/*.jsonl, the live stream the launcher writes while each run goes. For each run it says whether the
run has finished (and what it cost), how long since it last wrote anything, how much it has thought so far, its latest
tool use, and the end of what it is thinking and saying now. It changes nothing. The Dev Theatre imports runs(),
format_rows() and report(). A run that has not finished and has written nothing for --stall-minutes (default 10) is
shown as quiet: it may be a long command, or a stall.
"""
import argparse
import datetime
import json
import pathlib
import re
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
STALL_MINUTES = 10
TAIL = 240
FINISHED_SHOWN = 20
ORDER = {"running": 0, "quiet": 1, "stopped": 2, "finished": 3}


def alive():
    """Labels of the runs whose launcher is alive, or None when that cannot be told."""
    try:
        sys.path.insert(0, str(HERE))
        import crew_records
        return crew_records.alive()
    except Exception:
        return None


def live_folder(task):
    return ROOT / "work" / task / "live"


def split_name(path):
    """label__agent__UTCstamp.jsonl -> (label, agent, stamp). Split from the right, so labels may hold dashes."""
    parts = path.stem.split("__")
    if len(parts) < 3:
        return path.stem, "?", ""
    return "__".join(parts[:-2]), parts[-2], parts[-1]


def start_time(stamp):
    try:
        when = datetime.datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
    except ValueError:
        return None
    return when.replace(tzinfo=datetime.timezone.utc).timestamp()


def clock(ts):
    return datetime.datetime.fromtimestamp(ts, __import__("zoneinfo").ZoneInfo("America/New_York")).strftime("%I:%M:%S %p Eastern")


def ago(seconds):
    seconds = int(seconds)
    if seconds < 120:
        return f"{seconds} s"
    return f"{seconds // 60} min"


def tidy(text, limit=TAIL):
    text = re.sub(r"\s+", " ", text or "").strip()
    return text[-limit:] if len(text) > limit else text


def describe_tool(block):
    name = block.get("name") or "tool"
    inp = block.get("input") if isinstance(block.get("input"), dict) else {}
    for key in ("file_path", "path", "pattern", "command", "url", "query", "description"):
        if inp.get(key):
            return f"{name} ({tidy(str(inp[key]), 160)})"
    return name


def read_run(path):
    """One pass over a live stream: what it holds so far."""
    run = {"events": 0, "thinking": [], "text": [], "tool": None, "result": None}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                obj = json.loads(line)
            except ValueError:
                continue
            if not isinstance(obj, dict):
                continue
            run["events"] += 1
            kind = obj.get("type")
            if kind == "stream_event":
                delta = (obj.get("event") or {}).get("delta") or {}
                if delta.get("type") == "thinking_delta":
                    run["thinking"].append(delta.get("thinking") or "")
                elif delta.get("type") == "text_delta":
                    run["text"].append(delta.get("text") or "")
            elif kind == "assistant":
                for block in (obj.get("message") or {}).get("content") or []:
                    if isinstance(block, dict) and block.get("type") == "tool_use":
                        run["tool"] = describe_tool(block)
            elif kind == "result":
                run["result"] = obj
    return run


def runs(task, stall_minutes=STALL_MINUTES, now=None):
    """One record per live stream of the task, with the state of that run."""
    now = time.time() if now is None else now
    folder = live_folder(task)
    found, going = [], alive()
    if not folder.is_dir():
        return found
    for path in sorted(folder.glob("*.jsonl")):
        try:
            info = path.stat()
        except OSError:
            continue
        label, agent, stamp = split_name(path)
        run = read_run(path)
        result = run["result"]
        age = now - info.st_mtime
        if result is not None:
            state = "finished"
        elif going is not None and label not in going and age > 20:
            state = "stopped"      # its launcher is gone and it left no closing reply
        elif age >= stall_minutes * 60:
            state = "quiet"
        else:
            state = "running"
        found.append({
            "name": path.name,
            "file": path.relative_to(ROOT).as_posix(),
            "label": label,
            "agent": agent,
            "started": start_time(stamp),
            "age": age,
            "events": run["events"],
            "state": state,
            "why": path.with_suffix(".stopped").read_text(encoding="utf-8").strip() if path.with_suffix(".stopped").is_file() else "",
            "cost": result.get("total_cost_usd") if result else None,
            "is_error": bool(result.get("is_error")) if result else False,
            "tool": run["tool"],
            "thinking_chars": sum(len(t) for t in run["thinking"]),
            "thinking_tail": tidy("".join(run["thinking"])),
            "text_tail": tidy("".join(run["text"])),
        })
    return found


def format_rows(rows):
    """Plain-English lines, one block per run: running and quiet runs first, then the newest finished runs."""
    if not rows:
        return ["No live streams yet. Each run's stream appears in the task's live folder when the run starts."]
    lines = []
    finished_shown = 0
    for r in sorted(rows, key=lambda r: (ORDER[r["state"]], -(r["started"] or 0))):
        when = f"started {clock(r['started'])}" if r["started"] else "start time not in its name"
        if r["state"] == "finished":
            finished_shown += 1
            if finished_shown > FINISHED_SHOWN:
                continue
            cost = f", cost ${float(r['cost']):.4f}" if isinstance(r["cost"], (int, float)) else ""
            err = ", ended with an error" if r["is_error"] else ""
            lines.append(f"- {r['label']} ({r['agent']}): finished; {when}{cost}{err}.")
            continue
        if r["state"] == "stopped":
            finished_shown += 1
            if finished_shown <= FINISHED_SHOWN:
                lines.append(f"- {r['label']} ({r['agent']}): stopped with no closing reply{': ' + r['why'] if r['why'] else ''}; {when}.")
            continue
        if r["state"] == "quiet":
            status = f"no new output for {ago(r['age'])}, not finished (a long command, or a stall)"
        else:
            status = f"running, last output {ago(r['age'])} ago"
        lines.append(f"- {r['label']} ({r['agent']}): {status}; {when}; "
                     f"thinking so far {r['thinking_chars']:,} characters.")
        if r["tool"]:
            lines.append(f"  Latest tool use: {r['tool']}.")
        if r["thinking_tail"]:
            lines.append(f"  Thinking now: \"...{r['thinking_tail']}\"")
        if r["text_tail"]:
            lines.append(f"  Saying now: \"...{r['text_tail']}\"")
    return lines


def report(task, stall_minutes=STALL_MINUTES, now=None):
    now = time.time() if now is None else now
    rows = runs(task, stall_minutes, now)
    head = f"Live status for task {task} at {clock(now)}: {len(rows)} run(s)."
    return "\n".join([head] + format_rows(rows))


def main(argv):
    ap = argparse.ArgumentParser(description="What each agent run of one task is doing right now.")
    ap.add_argument("task", help="the task id, for example T001")
    ap.add_argument("--stall-minutes", type=int, default=STALL_MINUTES,
                    help="minutes with no output before an unfinished run is shown as quiet (default 10)")
    a = ap.parse_args(argv)
    if not re.fullmatch(r"[A-Za-z0-9._-]+", a.task):
        sys.exit(f"bad task id: {a.task}")
    print(report(a.task, a.stall_minutes))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
