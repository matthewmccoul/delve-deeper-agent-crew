#!/usr/bin/env python3
# status_checker.py: the Status Checker, the secondary watcher. Every few minutes it checks on the crew, and it reminds the Producer to keep status_report.md up to date.
# Every --interval seconds it gathers a digest of the crew's live activity, starts the small checker
# agent (development-status-checker, Haiku, medium effort, read-only) through the launcher, saves the
# reply as a timestamped report under work/<task>/checker/reports/, and prints a short summary.
# Standard library only. Started by the chat session. To stop it, create work/<task>/checker/STOP.
# Its runs are labelled CHK-inquiry-..., so they count against the checker's own cap (--cap), not the task budget.
import argparse, datetime as dt, json, os, pathlib, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "orchestration"))
import ledger_total  # the launcher's own spend reader
import token_pace  # the hourly token pace

try:
    from zoneinfo import ZoneInfo
    EASTERN = ZoneInfo("America/New_York")
except Exception:  # no time-zone data: fixed US Eastern standard time
    EASTERN = dt.timezone(dt.timedelta(hours=-5))

PREFIX = "CHK-"
STAMP = "%Y%m%dT%H%M%SZ"
MAX_CHARS = 300        # per thought, text or tool line in the digest
ITEMS_PER_RUN = 12     # most recent items kept per live stream
RUNS_SHOWN = 14        # most recently written live streams
MAX_FAILURES = 3       # stop after this many failed checks in a row


def play(wav):
    """Play a Windows sound (from C:\\Windows\\Media) without waiting for it. A failed sound never stops the checker."""
    try:
        subprocess.Popen(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                          f"(New-Object System.Media.SoundPlayer 'C:\\Windows\\Media\\{wav}').PlaySync()"],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError:
        pass


def utc_now():
    return dt.datetime.now(dt.timezone.utc)


def stamp(t):
    return t.strftime(STAMP)


def eastern(t):
    return t.astimezone(EASTERN).strftime("%I:%M %p Eastern")


def clip(s, n=MAX_CHARS):
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[: n - 1] + "…"


def prev_time(path):
    if path is None:
        return None
    return dt.datetime.strptime(path.stem, STAMP).replace(tzinfo=dt.timezone.utc)


def latest_report(reports):
    files = sorted(reports.glob("*.md"))
    return files[-1] if files else None


def excerpt(path):
    """The most recent thoughts, text and tool calls from a live stream (read from its tail only)."""
    size = path.stat().st_size
    with open(path, "rb") as f:
        f.seek(max(0, size - 262144))
        text = f.read().decode("utf-8", errors="replace")
    items = []
    for line in text.splitlines()[-400:]:
        try:
            o = json.loads(line)
        except ValueError:
            continue
        if o.get("type") != "assistant":
            continue
        for b in (o.get("message") or {}).get("content") or []:
            kind = b.get("type")
            if kind == "text" and b.get("text", "").strip():
                items.append(("said", clip(b["text"])))
            elif kind == "thinking" and b.get("thinking", "").strip():
                items.append(("thinking", clip(b["thinking"])))
            elif kind == "tool_use":
                items.append(("tool", clip(b.get("name", "?") + " " + json.dumps(b.get("input", {}), ensure_ascii=False))))
    return items[-ITEMS_PER_RUN:]


def producer_running():
    return subprocess.run(["pgrep", "-f", "producer_loop.sh"], capture_output=True).returncode == 0


def running_runs():
    """Labels of runs whose launcher process is alive now. Only these are active; any other stream has finished or stopped."""
    out = subprocess.run(["ps", "-eo", "args"], capture_output=True, text=True).stdout
    labels = []
    for line in out.splitlines():
        t = line.split()
        idx = [i for i, x in enumerate(t) if x.endswith("invoke_agent.sh")]
        if not idx or idx[0] < 1 or not t[idx[0] - 1].endswith("bash"):
            continue
        i = idx[0]
        if i + 3 < len(t) and "-" in t[i + 3] and t[i + 3] not in labels:
            labels.append(t[i + 3])
    return labels


def agent_processes():
    """How many agent processes are running now (a wrapper and its claude process count as two). Zero means no run is active."""
    out = subprocess.run(["pgrep", "-fc", "claude -p"], capture_output=True, text=True)
    return int(out.stdout.strip() or 0)


def loop_producer_lines(task, base):
    """What to read when the Producer is a launched process driven by producer_loop.sh."""
    lines = ["## Files to read if needed (read only)",
             f"- Producer's brief for each run: work/{task}/briefs/producer-continue.md and work/{task}/briefs/producer-approved.md",
             f"- Starting brief: work/{task}/packets/brief.md",
             f"- Producer's decisions for the crew: work/{task}/packets/crew-decisions.md",
             f"- Producer's report: work/{task}/packets/report.md (present: {'yes' if (base / 'packets' / 'report.md').exists() else 'no'})",
             f"- Loop output: work/{task}/loop.out", ""]
    if (base / "loop.out").exists():
        lines += ["## Loop output (last lines)"] + [clip(x, 200) for x in (base / "loop.out").read_text(encoding="utf-8", errors="replace").splitlines()[-4:]] + [""]
    return lines


def verdict_of(path):
    """The last verdict line of a review file, or a note that it has none."""
    found = [x.strip() for x in path.read_text(encoding="utf-8", errors="replace").splitlines()
             if x.strip().lstrip("#*- ").lower().startswith("verdict")]
    return clip(found[-1], 120) if found else "no verdict line"


def chat_producer_lines(task, base):
    """What to check when the chat session is the Producer: its newest entry, a waiting question, the verdicts."""
    packets = base / "packets"
    status, report, waiting = packets / "status_report.md", packets / "report.md", packets / "waiting_for_user.md"
    headings = [x for x in status.read_text(encoding="utf-8", errors="replace").splitlines() if x.startswith("## ")] if status.exists() else []
    if not report.exists():
        ended = "not written; the work is not finished"
    elif status.exists() and report.stat().st_mtime < status.stat().st_mtime:
        ended = "older than the newest status entry, so it is from an earlier run; the work now is not finished"
    else:
        ended = "newer than the newest status entry: a new end report has been written"
    now = utc_now()
    written = status.stat().st_mtime if status.exists() else 0

    def age(t):
        return f"{eastern(dt.datetime.fromtimestamp(t, dt.timezone.utc))}, {int((now.timestamp() - t) // 60)} minutes ago"

    lines = ["## NOW (true at this check; this outranks everything logged below)",
             f"- Question waiting for the user (work/{task}/packets/waiting_for_user.md): {'PRESENT' if waiting.exists() else 'none'}",
             f"- Alarm sounding now: {'yes' if (base / 'checker' / 'ALARM_ON').exists() else 'no'}",
             f"- End report (work/{task}/packets/report.md): {ended}", "",
             "## What happened AFTER the Producer's newest status entry (newer than that entry, so it replaces it)"]
    running = set(running_runs())
    events = []
    for p in (base / "live").glob("*.jsonl"):
        label, _, stamp_text = p.stem.split("__")[0], None, p.stem.split("__")[-1]
        try:
            began = dt.datetime.strptime(stamp_text, "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.timezone.utc).timestamp()
        except ValueError:
            began = 0
        last = p.stat().st_mtime
        if began > written:
            events.append((began, f"run {label} started"))
        if label not in running and last > written:
            events.append((last, f"run {label} finished or stopped"))
    for folder, what in (("reviews", "review"), ("tests", "build or test report")):
        for p in (base / folder).glob("*.md"):
            if p.stat().st_mtime > written:
                events.append((p.stat().st_mtime, f"{what} written: work/{task}/{folder}/{p.name}" + (f" ({verdict_of(p)})" if folder == "reviews" else "")))
    lines += [f"- {age(t)}: {e}" for t, e in sorted(events)[-15:]] or ["- nothing; the entry is still current"]
    lines += ["", "## Review team verdicts, newest first (each is as of its own time; a newer one on the same piece replaces an older one)"]
    reviews = sorted((base / "reviews").glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)[:8]
    lines += [f"- {age(p.stat().st_mtime)}: work/{task}/reviews/{p.name}: {verdict_of(p)}" for p in reviews] or ["- none yet"]
    lines += ["", "## LOG, not current state: what the Producer wrote in its newest status entry",
              f"- Written {age(written)}: {headings[0][3:]} (full text in work/{task}/packets/status_report.md)" if headings else "- none yet"]
    lines += ["", "## Files to read if needed (read only)",
              f"- The user's words and the run's rules: work/{task}/briefs/producer-continue.md",
              f"- Producer's decisions for the crew: work/{task}/packets/crew-decisions.md",
              f"- Build reports: work/{task}/tests/", f"- Run briefs: work/{task}/briefs/", ""]
    return lines


def gather(task, now, prev):
    base = ROOT / "work" / task
    lines = [f"# Checker brief, {eastern(now)}", "",
             "Every time you write is US Eastern, and never UTC (the lead's order). File names and stream lines ending in Z are UTC: take five hours off.", "",
             (f"Task: {task}. The Producer is the chat session, not a loop process (work/{task}/chat_producer exists), so there is no Producer loop process to find. That is expected. Judge the Producer by the agent runs below and by work/{task}/packets/status_report.md. There is no loop.out and no LOOP line."
              if (base / "chat_producer").exists() else
              f"Task: {task}. The Producer loop process is running: {'yes' if producer_running() else 'NO'}."),
             f"Agent processes running right now: {agent_processes()}. If this is 0, no run is active, whatever its stream's age.",
             f"Runs with a live launcher process right now: {', '.join(running_runs()) or 'none'}. Only these are active. Any other run has finished or stopped, whatever its stream's age.",
             f"Spend on task {task}-: ${ledger_total.total(task + '-'):.4f}.", ""]
    lines += chat_producer_lines(task, base) if (base / "chat_producer").exists() else loop_producer_lines(task, base)
    if prev is None:
        lines += ["## Previous report", "None. This is the first check.", ""]
    else:
        lines += ["## Previous report",
                  f"File: work/{task}/checker/reports/{prev.name}. Written {int((now - prev_time(prev)).total_seconds() // 60)} minutes before this check. Compare with it.", ""]
    live = sorted((base / "live").glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)[:RUNS_SHOWN]
    try:
        import request_desk
        lines += ["## What the crew has asked the fact-finders for", request_desk.summary(task), ""]
    except Exception as error:
        lines += [f"(the crew's requests could not be read: {error})", ""]
    lines += ["## Live streams, most recently written first"]
    for p in live:
        mins = (now - dt.datetime.fromtimestamp(p.stat().st_mtime, dt.timezone.utc)).total_seconds() / 60
        lines += [f"### {p.name.split('__')[0]}",
                  f"File: work/{task}/live/{p.name}. Last written {mins:.0f} minutes ago. Size {p.stat().st_size} bytes."]
        lines += [f"- {kind}: {s}" for kind, s in excerpt(p)]
        lines.append("")
    return "\n".join(lines) + "\n"


def notes_for_checker(task):
    """The task's temporary notes. The checker's runs are labelled CHK-, not with the task, so the hook that gives
    agents their notes shows it none; they go in its brief instead (Producer, December 27, 2026)."""
    env = dict(os.environ, DD_TASK_PREFIX=f"{task}-", AGENT_NAME="development-status-checker")
    p = subprocess.run([sys.executable, "-I", str(ROOT / "orchestration" / "task_notes.py"), "show"],
                       capture_output=True, text=True, env=env, cwd=ROOT)
    return "\n\n" + p.stdout if p.returncode == 0 and p.stdout.strip() else ""


def run_check(now, brief_rel, label):
    env = {k: v for k, v in os.environ.items() if not k.startswith("DD_TASK")}
    p = subprocess.run([str(ROOT / "orchestration" / "invoke_agent.sh"), "development-status-checker", brief_rel, label,
                        "--timeout", "300"], cwd=ROOT, env=env, capture_output=True, text=True)
    logs = sorted((ROOT / "agent_design" / "tests" / "logs").glob(f"{label}__*.json"))
    result, cost = "", None
    if logs:
        try:
            d = json.loads(logs[-1].read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            # An empty or damaged log is a failed check, not a reason to stop the monitor.
            return (p.returncode or 1), "", None, f"log {logs[-1].name} unreadable ({e}); " + p.stderr.strip()[-300:]
        result = d.get("result", "") or ""
        cost = d.get("total_cost_usd", d.get("cost_usd"))
    else:
        return (p.returncode or 1), "", None, "no log written; " + p.stderr.strip()[-300:]
    return p.returncode, result, cost, p.stderr.strip()[-300:]


STATUS_LIMIT = 15 * 60  # seconds the status report may stay unchanged before the Producer is asked


def status_report_path(task):
    return ROOT / "work" / task / "packets" / "status_report.md"


def status_request_path(task):
    return ROOT / "work" / task / "packets" / "status_request.md"


def print_newest_entry(task, path, now):
    """Print the newest entry of status_report.md in the monitor, so that it shows in the chat."""
    text = path.read_text(encoding="utf-8", errors="replace")
    parts = text.split("\n## ")
    entry = "## " + parts[1] if len(parts) > 1 else text
    print(f"[{eastern(now)}] STATUS REPORT, newest entry (from work/{task}/packets/status_report.md):", flush=True)
    for line in entry.splitlines():
        if line.strip():
            print(line, flush=True)


def check_status_report(task, now, state):
    """If status_report.md has not changed for 15 minutes, ask the Producer for an entry (at most once per 15 minutes)."""
    path, req = status_report_path(task), status_request_path(task)
    last_change = (dt.datetime.fromtimestamp(path.stat().st_mtime, dt.timezone.utc)
                   if path.exists() else state["started"])
    if req.exists() and state["last_request"] is not None and last_change > state["last_request"]:
        req.unlink()
        print(f"[{eastern(now)}] status report updated; the status request is cleared", flush=True)
    if path.exists():
        mtime = dt.datetime.fromtimestamp(path.stat().st_mtime, dt.timezone.utc)
        if state.get("report_seen") is None or mtime > state["report_seen"]:
            state["report_seen"] = mtime
            print_newest_entry(task, path, now)
            play("tada.wav")
    quiet = (now - last_change).total_seconds()
    due = state["last_request"] is None or (now - state["last_request"]).total_seconds() >= STATUS_LIMIT
    if quiet >= STATUS_LIMIT and due:
        req.parent.mkdir(parents=True, exist_ok=True)
        req.write_text(f"Status request from the Status Checker, {stamp(now)} ({eastern(now)}).\n\n"
                       f"The status report, work/{task}/packets/status_report.md, has not changed for {int(quiet // 60)} minutes.\n"
                       "Please write a new entry at the top of it now, as your standing rule says, and then carry on with your work.\n"
                       "When writing a status report, you MUST first read everything the Dev Theatre team (the Systems Analyst "
                       "and the Failure Analyst) has written since the last status report: their live streams "
                       "(work/<task>/live/*analyst*.jsonl) and their reports (work/<task>/analysis/). If there are none, say so in the entry.\n"
                       "This request is cleared when status_report.md changes.\n", encoding="utf-8")
        state["last_request"] = now
        print(f"[{eastern(now)}] status report unchanged for {int(quiet // 60)} minutes: asked the Producer for an entry", flush=True)


ALARM_WAV = "Alarm04.wav"
ALARM_POLL = 5  # seconds between looks for a reason to sound the alarm


def alarm_triggers(task):
    """The files that mean the work is finished, or the crew is waiting on the user's answer."""
    packets = ROOT / "work" / task / "packets"
    return {"report": packets / "report.md", "waiting": packets / "waiting_for_user.md"}


def check_alarm(task, base, player):
    """Sound the alarm on repeat while work/<task>/checker/ALARM_ON exists. A new or rewritten trigger file creates it, once.

    The sound stops only when ALARM_ON is removed (the user's [alarm off]). The player is its own PowerShell
    process, so the alarm keeps going if the checker stops; a restarted checker starts one that waits its turn
    on a named mutex, so there is never more than one alarm at once. Returns the player process, or None."""
    flag, seen_path = base / "ALARM_ON", base / "alarm_seen.json"
    now = {k: (p.stat().st_mtime if p.exists() else 0) for k, p in alarm_triggers(task).items()}
    try:
        seen = json.loads(seen_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        # First load: a report left from an earlier run is not news. A waiting question is.
        seen = {"report": now["report"], "waiting": 0}
    if any(now[k] > seen.get(k, 0) for k in now):
        flag.write_text("alarm on\n", encoding="utf-8")
        print(f"[{eastern(utc_now())}] ALARM: the work is finished or the crew is waiting on you. The lead's stop words turn it off.", flush=True)
    seen_path.write_text(json.dumps({k: max(now[k], seen.get(k, 0)) for k in now}), encoding="utf-8")
    if not flag.exists() or (player is not None and player.poll() is None):
        return player
    try:
        win_flag = subprocess.check_output(["wslpath", "-w", str(flag)], text=True).strip().replace("'", "''")
        script = (
            "$m = New-Object System.Threading.Mutex($false, 'Local\\CrewStatusAlarm'); "
            "try { [void]$m.WaitOne() } catch [System.Threading.AbandonedMutexException] {}; "
            f"if (Test-Path -LiteralPath '{win_flag}') {{ "
            f"$p = New-Object System.Media.SoundPlayer 'C:\\Windows\\Media\\{ALARM_WAV}'; $p.PlayLooping(); "
            f"while (Test-Path -LiteralPath '{win_flag}') {{ Start-Sleep -Seconds 1 }}; $p.Stop() }}; "
            "$m.ReleaseMutex()")
        return subprocess.Popen(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
                                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                start_new_session=True)
    except (OSError, subprocess.CalledProcessError) as e:
        print(f"the alarm could not be started: {e}", flush=True)
        return player


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True)
    ap.add_argument("--interval", type=int, default=180, help="seconds between checks (default 180)")
    ap.add_argument("--cap", type=float, help="a dollar cap for the checker, only if the user sets one")
    ap.add_argument("--cycles", type=int, default=0, help="stop after this many checks; 0 means no limit")
    ap.add_argument("--once", action="store_true", help="run one check and stop")
    a = ap.parse_args()
    base = ROOT / "work" / a.task / "checker"
    reports, briefs = base / "reports", base / "briefs"
    reports.mkdir(parents=True, exist_ok=True)
    briefs.mkdir(parents=True, exist_ok=True)
    limit = 1 if a.once else a.cycles
    done, failures = 0, 0
    print(f"Status Checker started for {a.task}: every {a.interval} s, or every {token_pace.EASY_CHECK} to {token_pace.SLOW_CHECK} s while the crew is crawling", flush=True)
    state = {"started": utc_now(), "last_request": None}
    if status_request_path(a.task).exists():
        state["last_request"] = dt.datetime.fromtimestamp(status_request_path(a.task).stat().st_mtime, dt.timezone.utc)
    status_path = status_report_path(a.task)
    state["report_seen"] = (dt.datetime.fromtimestamp(status_path.stat().st_mtime, dt.timezone.utc)
                            if status_path.exists() else None)
    player = check_alarm(a.task, base, None)  # an alarm still on from before starts again at once
    while True:
        if (base / "STOP").exists():
            print("stopped: the STOP file is present", flush=True)
            return 0
        spent = ledger_total.total(PREFIX)
        if a.cap and spent >= a.cap:
            print(f"stopped: the checker has spent ${spent:.2f} of its ${a.cap:.2f} cap", flush=True)
            return 0
        now = utc_now()
        ts = stamp(now)
        check_status_report(a.task, now, state)
        play("ding.wav")
        prev = latest_report(reports)
        brief = briefs / f"{ts}.md"
        brief.write_text(gather(a.task, now, prev) + notes_for_checker(a.task), encoding="utf-8")
        label = f"CHK-inquiry-{ts}"
        rc, result, cost, err = run_check(now, brief.relative_to(ROOT).as_posix(), label)
        if rc != 0 or not result.strip():
            failures += 1
            print(f"[{eastern(now)}] check failed (exit {rc}, failure {failures} in a row). {err}", flush=True)
            if failures >= MAX_FAILURES:
                print("stopped: three checks failed in a row", flush=True)
                return 1
        else:
            failures = 0
            since = ""
            if prev is not None:
                since = f"{int((now - prev_time(prev)).total_seconds() // 60)} minutes after the previous check"
            report = reports / f"{ts}.md"
            report.write_text(f"# Crew check, {eastern(now)} ({ts})\n"
                              f"Checker run: {label}. Cost ${cost:.4f}. {since}\n\n{result.strip()}\n", encoding="utf-8")
            print(f"[{eastern(now)}] Status Checker check saved: work/{a.task}/checker/reports/{report.name}", flush=True)
            for line in result.strip().splitlines():
                if line.strip():
                    print(line, flush=True)
            print(f"(checker spend so far ${ledger_total.total(PREFIX):.2f})", flush=True)
        done += 1
        if limit and done >= limit:
            return 0
        pace = token_pace.refresh()
        wake = time.monotonic() + (max(a.interval, pace["check"]) if pace["crawl"] else a.interval)
        while time.monotonic() < wake:
            player = check_alarm(a.task, base, player)
            time.sleep(ALARM_POLL)


if __name__ == "__main__":
    sys.exit(main())
