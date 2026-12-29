#!/usr/bin/env python3
"""dev_theatre.py: the Dev Theatre, where the Systems Analyst and the Failure Analyst observe one task's crew (standard library only).

Why "theatre": here it means an operating theatre, not a stage show. In a surgical operating theatre, the surgical team works at the table, and the observers sit above it in a gallery, where they can see everything the team does. The observers do not operate, and they do not decide how the surgery goes. They watch closely, write down what they see, and raise the alarm when something goes wrong.

The Dev Theatre works the same way. The patient is one task's work. The surgical team is the Producer and the crew's agents, who do the work. The observers in the gallery are the Systems Analyst, who watches how the crew works, and the Failure Analyst, who watches what keeps going wrong. Neither one changes the work or decides anything for the crew. Each writes a report for the Producer to read, and the Dev Theatre starts them when the work changes, when failures build up, or when a run goes quiet.

Usage:  python3 -I orchestration/dev_theatre.py <task> [options]
Options: --interval S (seconds between checks, default 180, i.e. 3 minutes)
         --quiet-checks N (stop after N checks in a row with no agent activity, default 5)
         --failure-threshold N (default 3)     --analyst-timeout S (default 1200)
         --stall-minutes N (an unfinished run with no output this long counts as stalled, default 10)
         --once (one check, then exit)         --dry-run (print what it would do; write nothing, start nothing)

Each check:
  1. Measures agent activity: the total size of the task's live streams, work/<task>/live/*.jsonl, plus the total size
     of the Unreal build and test logs in work/unreal_logs/. Each run writes its stream as it goes, thinking included, and
     a build writes its log as it runs, so the total grows while an agent thinks, writes, runs a command or a build runs.
  2. If that has not changed for --quiet-checks checks in a row, it writes a last digest and stops.
  3. Counts the task's work: ledger rows and failure-log entries whose label starts with "<task>-" and does not
     contain "-analyst-" (the analysts' own runs are not work, so they do not start each other).
  4. Reads the live streams (orchestration/live_status.py) for what each run is doing now. A run that has not
     finished and has written nothing for --stall-minutes is stalled, unless an Unreal build or test log was written to within that time; each stalled run is reported once. The analysts'
     own runs are shown in the digest but never count as stalled, so one analyst cannot start another.
  5. Writes work/<task>/analysis/digest.md: runs, cost against the budget, failures, agents right now, latest reports.
  6. Starts the Systems Analyst when the work has new rows or new failures since its last run, or when a run has
     newly stalled.
  7. Starts the Failure Analyst when at least --failure-threshold new failures have built up since its last run, or
     when a run has newly stalled.

Analysts start only through orchestration/invoke_agent.sh, so the budget, nesting, tool and time limits all apply.
A start the launcher refuses is logged, and nothing is retried until new work, new failures or a new stall appears.
It also stops after a check that finds work/<task>/packets/report.md written since it started, and after the analyst
run in progress when it receives SIGTERM or SIGINT.

Files in work/<task>/analysis/: dev_theatre.pid (removed on a clean stop), dev_theatre_state.json, dev_theatre.log, digest.md.
"""
import argparse
import copy
import csv
import datetime
import json
import os
import pathlib
import re
import signal
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import editor_log  # noqa: E402  (same folder; standard library only)
import failure_log  # noqa: E402  (same folder; standard library only)
import live_status  # noqa: E402  (same folder; standard library only)
import producer_talk_live  # noqa: E402  (same folder; standard library only)
import token_pace  # noqa: E402  (same folder; standard library only)

LEDGER = ROOT / "agent_design" / "tests" / "run_ledger.csv"
SYSTEMS = "development-development-systems-analyst"
FAILURE = "development-failure-analyst"
ANALYST_MARK = "-analyst-"
STALL_REASON = "a run has written nothing for a while and has not finished"

DRY = False
stop_requested = False
DEFAULT_STATE = {
    "systems_runs": 0,
    "failure_runs": 0,
    "work_rows_at_systems": 0,
    "failures_at_systems": 0,
    "failures_at_failure": 0,
    "stalls_reported": [],
    "last_activity": None,
    "last_activity_ts": 0.0,
    "quiet_checks": 0,
}


def _request_stop(signum, frame):
    global stop_requested
    stop_requested = True


def stamp(ts=None):
    eastern = __import__("zoneinfo").ZoneInfo("America/New_York")  # every time is Eastern (the lead, December 28, 2026)
    return datetime.datetime.fromtimestamp(ts or time.time(), eastern).strftime("%Y-%m-%d %I:%M:%S %p Eastern")


def agent_activity(task):
    """Total size in bytes of the task's live streams. It grows while any agent works, thinking included."""
    folder = ROOT / "work" / task / "live"
    total = 0
    if folder.is_dir():
        for path in folder.glob("*.jsonl"):
            try:
                total += path.stat().st_size
            except OSError:
                pass
    return total


def build_logs():
    """The Unreal build and test logs the crew's wrappers write. The folder is shared by every task."""
    folder = ROOT / "work" / "unreal_logs"
    if not folder.is_dir():
        return []
    return [p for p in folder.glob("*.log") if p.is_file()]


def build_log_bytes():
    """Total size of the build and test logs. It grows while a build or test writes to them."""
    total = 0
    for path in build_logs():
        try:
            total += path.stat().st_size
        except OSError:
            pass
    return total


def build_log_writing(stall_minutes, now):
    """The name of a build or test log written to within the stall window, or None. While one is, a quiet run is not stalled."""
    for path in build_logs():
        try:
            if now - path.stat().st_mtime < stall_minutes * 60:
                return path.relative_to(ROOT).as_posix()
        except OSError:
            pass
    return None


def ledger(task):
    """The task's ledger rows, as (work rows, analyst rows)."""
    if not LEDGER.is_file():
        return [], []
    work, analysts = [], []
    with open(LEDGER, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            label = row.get("label") or ""
            if not label.startswith(task + "-"):
                continue
            (analysts if ANALYST_MARK in label else work).append(row)
    return work, analysts


def failures(task):
    """The task's failure-log entries, as (work entries, analyst entries)."""
    work, analysts = [], []
    for entry in failure_log.entries(task):
        (analysts if ANALYST_MARK in (entry.get("label") or "") else work).append(entry)
    return work, analysts


def dollars(rows):
    total = 0.0
    for row in rows:
        try:
            total += float(row.get("cost_usd") or 0)
        except ValueError:
            pass
    return total


def failed_run(row):
    return (row.get("is_error") or "").lower() == "true" or (row.get("exit") or "0") != "0"


def latest(folder, pattern):
    files = sorted(folder.glob(pattern))
    return files[-1].relative_to(ROOT).as_posix() if files else "none yet"


def digest_text(task, budget, work, analysts, fails, analyst_fails, state, analysis, live, now, building=None):
    spent = dollars(work) + dollars(analysts)
    failed = [row for row in work + analysts if failed_run(row)]
    kinds = {}
    for entry in fails:
        kind = entry.get("kind", "?")
        kinds[kind] = kinds.get(kind, 0) + 1
    kind_text = ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())) or "none"
    last_change = stamp(state["last_activity_ts"]) if state["last_activity_ts"] else "none yet"
    running = sum(1 for r in live if r["state"] == "running")
    quiet = [r["label"] for r in live if r["state"] == "quiet"]
    quiet_text = f" ({', '.join(quiet)})" if quiet else ""
    lines = [
        f"# Digest for task {task}",
        "",
        f"Updated {stamp(now)} by orchestration/dev_theatre.py. It summarises the records and judges nothing.",
        "",
        f"- Agent activity (the live streams of this task's runs, and the Unreal build and test logs): last grew at {last_change}.",
        (f"- An Unreal build or test is writing its log ({building}), so a quiet run is not counted as stalled while it does."
         if building else "- No Unreal build or test log has been written to within the stall window."),
        f"- Checks in a row with no agent activity: {state['quiet_checks']}",
        f"- Runs in progress: {running}. Runs quiet for a while and not finished: {len(quiet)}{quiet_text}",
        f"- Work runs recorded: {len(work)}",
        f"- Work runs that failed or were refused: {len(failed)}",
        f"- Cost recorded in the ledger: ${spent:.2f}" + (f" of a ${budget:.2f} budget" if budget else " (no dollar budget; the crew is paced by tokens)"),
        f"- Token pace: {token_pace.say(token_pace.refresh())}",
        f"- Failures logged for the work: {len(fails)} ({kind_text})",
        f"- Analyst starts refused or failed: {len(analyst_fails)}",
        f"- Systems Analyst starts attempted by the Dev Theatre: {state['systems_runs']}",
        f"- Failure Analyst starts attempted by the Dev Theatre: {state['failure_runs']}",
        "",
        "## Agents right now (read at this check, so it can be up to 3 minutes old)",
        "",
    ]
    lines += live_status.format_rows(live)
    lines += ["", "## Unreal editor log (warnings and errors)"]
    try:
        lines += editor_log.summary()
    except OSError as error:
        lines.append(f"- the editor log could not be read: {error}")
    lines += ["", "## What the crew has asked for (the request desk)"]
    try:      # its own look at the records, so it is right even when the desk is not running
        import request_desk
        lines.append("- " + request_desk.waiting(task))
        seen = ROOT / "work" / task / "analysis" / "request_desk_seen.txt"
        lines.append(f"- The desk last looked {int((now - seen.stat().st_mtime) // 60)} minutes ago." if seen.is_file() else "- The desk is not running for this task.")
    except Exception as error:
        lines.append(f"- could not be read: {error}")
    lines += ["", "## Latest failures (newest last, up to 5)"]
    recent = [
        f"- #{e.get('n')} {e.get('kind')} ({e.get('label') or 'no label'}): {str(e.get('summary', ''))[:300]}"
        for e in fails[-5:]
    ]
    lines += recent or ["- none"]
    lines += [
        "",
        "## Reports so far",
        f"- Systems: {latest(analysis, 'systems_*.md')}",
        f"- Failures: {latest(analysis, 'failure_report_*.md')}",
        "",
    ]
    return "\n".join(lines)


def load_state(path):
    state = copy.deepcopy(DEFAULT_STATE)
    if path.is_file():
        state.update(json.loads(path.read_text(encoding="utf-8")))
    return state


def write_file(path, text):
    """Write atomically: a reader sees the old file or the new one, never a part of either."""
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def log(analysis, text):
    if DRY:
        print(f"[log] {text}")
        return
    with open(analysis / "dev_theatre.log", "a", encoding="utf-8") as f:
        f.write(f"{stamp()}  {text}\n")


def stall_text(stalls):
    """The part of a brief that names the runs gone quiet, or nothing when there are none."""
    if not stalls:
        return ""
    names = "\n".join(
        f"- {r['label']} ({r['agent']}): live stream {r['file']}; no output for {int(r['age'] // 60)} minutes, not finished."
        for r in stalls
    )
    return ("\nThese runs have written nothing for a while and have not finished. Find out from each live stream "
            "whether it is stalled or only in a long command. The files are long: use Grep to find the last entries, "
            "then Read around them.\n" + names + "\n")


def systems_brief(task, n, report_rel, reasons, stalls):
    return f"""# Brief: Systems Analyst, run {n:02d} on task {task}

The Dev Theatre started you because {' and '.join(reasons)}. You are watching how the crew works while the work runs. Follow your role file.

Read, in this order:
1. work/{task}/analysis/digest.md (a summary the Dev Theatre wrote a moment ago, with each agent's state at its last check).
2. Run `python3 -I orchestration/live_status.py {task}` from the crew folder. It gives the state of each agent run right now, with what each is thinking and saying. This is the live view.
3. work/{task}/live/ (one JSON-lines file per run, written as the run goes, with its thinking, messages and tool use). Open a file for detail when the live view raises a question. Read its last part first, since the files are long.
4. agent_design/tests/run_ledger.csv (the rows whose label starts with {task}-).
5. work/{task}/failures.md (readable) and work/{task}/failures.jsonl (the same entries, with evidence paths).
6. The run logs in agent_design/tests/logs/ whose names start with {task}-.
7. The briefs and packets that exist under work/{task}/ (briefs/ and packets/).
8. work/{task}/producer_live.md, from its end: what the lead and the Producer say to each other, and what the Producer does. The Producer is crew, and you watch it as you watch the others.
{stall_text(stalls)}
You may write to:
- work/{task}/analysis/thoughts.md: a thought for the Producer, one a line, starting with "- ". Add it at the end with Edit (make the file if it isn't there). It reaches the Producer by itself, and the answer appears under it.
- work/{task}/analysis/open_questions.md: your one short list of the questions still open, one a line: "- [ ] <piece>: <question> | <owner> | <answer, in one line, when there is one>". Tick a line ("- [x]") when it has its answer.
- {report_rel}: what you noticed, a line or two each, only when it is worth keeping.
- work/{task}/analyst/inquiries/: the briefs for your own helpers. Send them with orchestration/inquire_batch.sh.
End with STATUS, OUTPUTS and ISSUES, as your role file says.
"""


def failure_brief(task, n, report_rel, reasons, stalls):
    return f"""# Brief: Failure Analyst, report {n:02d} on task {task}

The Dev Theatre started you because {' and '.join(reasons)}. Follow your role file.

Read work/{task}/failures.md (readable) and work/{task}/failures.jsonl (the same entries, with evidence paths). Open the evidence paths for the entries that matter. work/{task}/analysis/digest.md has the counts and each agent's state at the Dev Theatre's last check. The live streams of this task's runs are in work/{task}/live/, one file per run, written as the run goes.
{stall_text(stalls)}
Write your report to {report_rel} and nothing else. Write only inside work/{task}/analysis/.
End with STATUS, OUTPUTS and ISSUES, as your role file says.
"""


def start_analyst(task, agent, kind, n, budget, timeout, brief_text, report_rel):
    label = f"{task}-analyst-{kind}-{n:02d}"
    brief_rel = f"work/{task}/briefs/analyst-{kind}-{n:02d}.md"
    if DRY:
        print(f"would start {agent} as {label}: brief {brief_rel}, report {report_rel}")
        return None
    brief = ROOT / brief_rel
    brief.parent.mkdir(parents=True, exist_ok=True)
    brief.write_text(brief_text, encoding="utf-8")
    env = dict(os.environ, DD_TASK_PREFIX=f"{task}-")
    if budget:
        env["DD_TASK_BUDGET_USD"] = f"{budget:.2f}"
    cmd = ["bash", "orchestration/invoke_agent.sh", agent, brief_rel, label, "--timeout", str(timeout)]
    try:
        return subprocess.run(cmd, cwd=ROOT, env=env, timeout=timeout + 6 * 3600).returncode  # the launcher keeps the real limit; crawl time is added to it
    except subprocess.TimeoutExpired:
        return "Dev Theatre gave up waiting"


def build_digest(task, a, analysis, state):
    now = time.time()
    work, analysts = ledger(task)
    fails, analyst_fails = failures(task)
    live = live_status.runs(task, a.stall_minutes, now)
    building = build_log_writing(a.stall_minutes, now)
    stalls = [
        r for r in live
        if r["state"] == "quiet" and ANALYST_MARK not in r["label"] and r["name"] not in state["stalls_reported"]
    ] if building is None else []
    text = digest_text(task, a.budget, work, analysts, fails, analyst_fails, state, analysis, live, now, building)
    return text, work, fails, stalls


RESIDENT = None   # the Systems Analyst run now on watch, if any


def resident_alive():
    return RESIDENT is not None and RESIDENT.poll() is None


def is_helper(row):
    """A ledger row or failure entry that belongs to an analyst's own helper."""
    return row.get("agent") == "development-inquiry-helper" or "-inquiry-t" in (row.get("label") or "")


def start_resident(task, n, budget, spent, brief_text, work, fails):
    """Start the Systems Analyst without waiting: it stays on watch until analyst_wait.py tells it to leave."""
    global RESIDENT
    label = f"{task}-analyst-systems-{n:02d}"
    brief_rel = f"work/{task}/briefs/analyst-systems-{n:02d}.md"
    if DRY:
        print(f"would start {SYSTEMS} as {label}, to stay on watch")
        return "dry run"
    brief = ROOT / brief_rel
    brief.parent.mkdir(parents=True, exist_ok=True)
    brief.write_text(brief_text + f"""
## Stay on watch (the user's direction)
Do not end after one look. When you have asked what there is to ask now, run `python3 -I orchestration/analyst_wait.py {task}` as its own Bash command with the timeout set to 600000. It waits until there is something new. On NEW, look at what changed, ask what needs asking, and run it again. On NOTHING NEW, run it again. Only on LEAVE, finish your report and end.
""", encoding="utf-8")
    seen = ROOT / "work" / task / "analysis" / "analyst_seen.json"
    old = json.loads(seen.read_text(encoding="utf-8")) if seen.is_file() else {}
    write_file(seen, json.dumps({"work": sum(not is_helper(r) for r in work), "fails": sum(not is_helper(f) for f in fails),
                                 "stalls": old.get("stalls", []), "said": producer_talk_live.sync(task)[0], "orders": producer_talk_live.orders(task), "started": time.time()}) + "\n")
    env = dict(os.environ, DD_TASK_PREFIX=f"{task}-")
    if budget:
        env.update(DD_TASK_BUDGET_USD=f"{budget:.2f}", DD_MAX_BUDGET_USD=f"{max(budget - spent, 0.25):.2f}")
    cmd = ["bash", "orchestration/invoke_agent.sh", SYSTEMS, brief_rel, label, "--timeout", "14400"]
    RESIDENT = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return "started, staying on watch"


def one_check(task, a, analysis, state, start_analysts=True):
    text, work, fails, stalls = build_digest(task, a, analysis, state)
    if DRY:
        print(text)
    else:
        write_file(analysis / "digest.md", text)

    if start_analysts:
        # Systems Analyst: the work has new rows or new failures since its last run, or a run has newly gone quiet.
        reasons = []
        seen_file = analysis / "analyst_seen.json"
        if not resident_alive() and seen_file.is_file():
            # what the last analyst already saw while on watch is not new work
            seen = json.loads(seen_file.read_text(encoding="utf-8"))
            for key, rows, mark in (("work", work, "work_rows_at_systems"), ("fails", fails, "failures_at_systems")):
                total = seen[key] + sum(is_helper(r) for r in rows)
                state[mark] = max(state[mark], min(len(rows), total))
        if not resident_alive() and (len(work) > state["work_rows_at_systems"] or len(fails) > state["failures_at_systems"]):
            reasons.append("the task's records have changed since your last run")
        if stalls and not resident_alive():
            reasons.append(STALL_REASON)
        said = producer_talk_live.sync(task)[0]
        heard = json.loads(seen_file.read_text(encoding="utf-8")).get("said", 0) if seen_file.is_file() else 0
        if said > heard and not resident_alive():
            reasons.append("the lead and the Producer have been talking")
        if reasons:
            n = state["systems_runs"] + 1
            report_rel = f"work/{task}/analysis/systems_{n:02d}.md"
            rc = start_resident(task, n, a.budget, dollars(work) + dollars(ledger(task)[1]),
                                systems_brief(task, n, report_rel, reasons, stalls), work, fails)
            if not DRY:
                state.update(systems_runs=n, work_rows_at_systems=len(work), failures_at_systems=len(fails))
                log(analysis, f"Systems Analyst start {n:02d} ({' and '.join(reasons)}): launcher exit {rc}")

        # Failure Analyst: enough new failures since its last run, or a run has newly gone quiet.
        reasons = []
        if len(fails) - state["failures_at_failure"] >= a.failure_threshold:
            reasons.append("new failures have built up since your last report")
        if stalls:
            reasons.append(STALL_REASON)
        if reasons:
            n = state["failure_runs"] + 1
            report_rel = f"work/{task}/analysis/failure_report_{n:02d}.md"
            rc = start_analyst(task, FAILURE, "failure", n, a.budget, a.analyst_timeout,
                               failure_brief(task, n, report_rel, reasons, stalls), report_rel)
            if not DRY:
                state.update(failure_runs=n, failures_at_failure=len(fails))
                log(analysis, f"Failure Analyst start {n:02d} ({' and '.join(reasons)}): launcher exit {rc}")

        # Each stalled run is reported once, to whichever analyst was started for it.
        if stalls and not DRY:
            state["stalls_reported"] = state["stalls_reported"] + [r["name"] for r in stalls]

    if not DRY:
        write_file(analysis / "dev_theatre_state.json", json.dumps(state, indent=2) + "\n")
        final_text, _, _, _ = build_digest(task, a, analysis, state)
        write_file(analysis / "digest.md", final_text)


def main(argv):
    global DRY
    ap = argparse.ArgumentParser(description="Watch the agents of one task and keep the two analysts informed and started.")
    ap.add_argument("task", help="the task id, for example T001")
    ap.add_argument("--budget", type=float, help="a dollar cap, only if the user sets one; the crew is paced by tokens (token_pace.py)")
    ap.add_argument("--interval", type=int, default=180, help="seconds between checks (default 180, i.e. 3 minutes)")
    ap.add_argument("--quiet-checks", type=int, default=5, help="stop after this many checks in a row with no agent activity (default 5)")
    ap.add_argument("--failure-threshold", type=int, default=3, help="new failures before the Failure Analyst runs (default 3)")
    ap.add_argument("--analyst-timeout", type=int, default=1200, help="seconds for each analyst run (default 1200)")
    ap.add_argument("--stall-minutes", type=int, default=10,
                    help="minutes with no output before an unfinished run counts as stalled (default 10)")
    ap.add_argument("--once", action="store_true", help="one check, then exit")
    ap.add_argument("--dry-run", action="store_true", help="print what it would do; write nothing and start nothing")
    a = ap.parse_args(argv)
    DRY = a.dry_run
    if not re.fullmatch(r"[A-Za-z0-9._-]+", a.task):
        sys.exit(f"bad task id: {a.task}")

    analysis = ROOT / "work" / a.task / "analysis"
    pid_file = analysis / "dev_theatre.pid"
    state_file = analysis / "dev_theatre_state.json"
    if not DRY:
        analysis.mkdir(parents=True, exist_ok=True)
        pid_file.write_text(f"{os.getpid()}\n", encoding="utf-8")
    signal.signal(signal.SIGTERM, _request_stop)
    signal.signal(signal.SIGINT, _request_stop)

    started = time.time()
    report = ROOT / "work" / a.task / "packets" / "report.md"
    state = load_state(state_file)
    log(analysis, f"Dev Theatre started for {a.task}: paced by tokens, a check every {a.interval} s, "
                  f"stops after {a.quiet_checks} checks in a row with no agent activity")
    try:
        while True:
            activity = agent_activity(a.task) + build_log_bytes() + producer_talk_live.sync(a.task)[0]
            if activity != state["last_activity"]:
                state["quiet_checks"] = 0
                state["last_activity_ts"] = time.time()
            else:
                state["quiet_checks"] += 1
            state["last_activity"] = activity

            if state["quiet_checks"] >= a.quiet_checks:
                one_check(a.task, a, analysis, state, start_analysts=False)
                log(analysis, f"no agent activity for {a.quiet_checks} checks in a row; Dev Theatre stopping")
                break

            one_check(a.task, a, analysis, state)
            if a.once:
                break
            if report.is_file() and report.stat().st_mtime >= started:
                log(analysis, "the Producer's report is in place; Dev Theatre stopping")
                break
            for _ in range(a.interval):
                if stop_requested:
                    break
                time.sleep(1)
            if stop_requested:
                log(analysis, "stop requested; Dev Theatre stopping after any analyst run in progress")
                break
    finally:
        if resident_alive():
            log(analysis, "waiting for the Systems Analyst on watch to leave")
            RESIDENT.wait()
        if not DRY and pid_file.is_file():
            pid_file.unlink()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
