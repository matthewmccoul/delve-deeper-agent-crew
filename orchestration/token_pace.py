#!/usr/bin/env python3
"""token_pace.py: keeps the crew inside the user's 5-hour token limit. It replaces the dollar budget. No agent is used.

The user's rule: the 5-hour limit is one lump sum, estimated from past readings. It is split into 5 even parts, one for each
hour, and each part is that hour's budget. 100% always means the whole of what is named: 100% of an hour is its whole budget,
100% of the 5 hours is the whole limit. The crew stays below budget by slowing down at 80% of the hour's budget and slowing
down more at 95%, until the next hour starts. It must never get high enough to cut the user off.

Tokens are counted from every Claude Code transcript on this computer (this chat on Windows, the crew in WSL), each message
once: fresh input, cache writes, cache reads and output together. The five hours run from the start of the 5-hour window.

  token_pace.py status                              where the hour and the 5-hour window stand
  token_pace.py calibrate --percent P --resets ISO  set the window, and the limit estimate, from the app's usage meter
  token_pace.py watch                               print a line when a new hour starts, at 75%, 80% and 95% of its budget, and at 90% and 99% of the limit
  token_pace.py gate <label>                        (launcher) hold a new run while the crew is crawling
  token_pace.py run --limit S --label L -- cmd...   (launcher) run cmd with a time limit that does not count crawl time
  token_pace.py slowed-since <epoch>                (launcher) seconds spent crawling since then
  token_pace.py hook                                (every run) pause between an agent's steps while crawling
  token_pace.py settings <file>                     (launcher) add that hook to a run's settings

The crawl: one new run at a time, and a pause between an agent's steps. The Status Checker is not paused; it checks less often.
  80% to 95% of the hour's budget: 2 minutes between steps, a check every 8 minutes.
  past 95%, or from 80% on once two earlier hours of the same 5 hours went past 95%: 4 minutes, and every 15 minutes.
From 90% of the whole 5-hour limit (TAIL) to the reset, the hours no longer matter (the user, 2026-12-24): the work goes on at 4
minutes between steps and a check every 15 minutes, and both waits are worked out again at every count (about every 20 seconds while
anything runs, and at each calibrate), from the use since 90%. The chat session's use is measured apart, because the waits do not slow
it: what it will use by the reset, at its speed since 90% or in the last 10 minutes (the higher), is taken off first, and the crew gets what is left up to 99% (TOP). If nothing is
left for the crew, its waits run to the reset. They never go below 2 and 8 minutes. At 99% everything waits.
TEMPORARY TOGGLE (the user, 2026-12-26): `token_pace.py mode dollars` or `mode usage`; `mode` alone says which is set.
usage: as described above. dollars: each message is priced by its model at list prices, an hour is $15 and the 5 hours $75;
the crawl starts at $10 (in place of 80%) and slows more at $13.75 (in place of 95%). The 90% and 99% rules apply to the $75.
To remove the toggle, copy token_pace_original.py back over this file.

Standard library only.
"""
import argparse, ctypes, datetime as dt, fcntl, glob, itertools, json, os, shlex, signal, subprocess, sys, time
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("DD_PACE_DATA") or ROOT / "orchestration" / "token_pace_data")
CONFIG, STATE = DATA / "config.json", DATA / "state_v2.json"
SOURCES = ["/home/matth/.claude/projects", "/mnt/c/Users/matth/.claude/projects"]
CHAT = SOURCES[1]  # the chat session and its helpers; the crew's runs are in the other one
HOUR, WINDOW = 3600, 5 * 3600
CRAWL, SLOW = 0.80, 0.95  # of one hour's budget
TAIL, TOP = 0.90, 0.99    # of the whole 5-hour limit
HOUR_DOLLARS = 15.0                                   # dollars mode: one hour's budget; five of them make the 5-hour limit
CRAWL_DOLLARS, SLOW_DOLLARS, WARN_DOLLARS = 10.0, 13.75, 8.75
# dollars per million tokens: fresh input, 5-minute cache write, 1-hour cache write, cache read, output
PRICES = {"opus": (4, 5, 8, .2, 20), "sonnet": (2, 2.5, 4, .1, 10), "fable": (8, 10, 16, .2, 40),
          "haiku": (.1, .125, .2, .01, .5), "haiku-long": (.5, .625, 1, .05, 2.5)}  # long: a prompt over 100,000 tokens
MOST = 1000.0             # so long that the wait runs to the reset
LEAST = 0.5               # the smallest the 4 and 15 minutes may become: 2 minutes and about 8
EASY_PAUSE = 120
PAUSE = int(os.environ.get("DD_PACE_PAUSE") or 240)  # past SLOW; under 5 minutes, so an agent's saved context is not paid for twice
EASY_CHECK, SLOW_CHECK = 480, 900  # seconds between Status Checker reports in the two crawls
FRESH = 20       # seconds before the count is taken again
FIND_EVERY = (90, 900)  # seconds between looks for new transcript files, per source (the Windows folders are slow to list)
FIELDS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")


def load(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def save(path, data):
    tmp = path.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(data), encoding="utf-8")
    os.replace(tmp, path)


def mode():
    try:
        return "dollars" if (DATA / "mode").read_text(encoding="utf-8").strip() == "dollars" else "usage"
    except OSError:
        return "usage"


def price(model, usage):
    """One message's cost at list prices. A model not in the table is priced as Opus."""
    fresh, write, read, out = (int(usage.get(k) or 0) for k in FIELDS)
    hour_write = int((usage.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0)
    name = next((n for n in ("opus", "sonnet", "fable", "haiku") if n in model), "opus")
    if name == "haiku" and fresh + write + read > 100_000:
        name = "haiku-long"
    p = PRICES[name]
    return (fresh * p[0] + (write - hour_write) * p[1] + hour_write * p[2] + read * p[3] + out * p[4]) / 1e6


def clock(t):
    return dt.datetime.fromtimestamp(t, ZoneInfo("America/New_York")).strftime("%I:%M %p").lstrip("0")


def window_start(cfg, now):
    start = cfg["window_start"]
    return start + int((now - start) // WINDOW) * WINDOW if now >= start else start


def find_files(root, since):
    out = []
    for pat in ("*/*.jsonl", "*/*/subagents/*.jsonl", "*/*/subagents/*/*.jsonl"):
        for f in glob.glob(f"{root}/{pat}"):
            try:
                if os.path.getmtime(f) >= since:
                    out.append(f)
            except OSError:
                pass
    return out


def read_new(state, path, since):
    """Add the messages written to one transcript since the last look. A message is counted once, at its largest count."""
    at = state["offsets"].get(path, 0)
    size = os.path.getsize(path)
    if size <= at:
        return
    with open(path, "rb") as f:
        f.seek(at)
        chunk = f.read(size - at)
    end = chunk.rfind(b"\n") + 1
    state["offsets"][path] = at + end
    for line in chunk[:end].splitlines():
        if b'"usage"' not in line or b'"assistant"' not in line:
            continue
        try:
            row = json.loads(line)
            msg, when = row["message"], row["timestamp"]
            t = dt.datetime.fromisoformat(when.replace("Z", "+00:00")).timestamp()
            total = sum(int(msg["usage"].get(k) or 0) for k in FIELDS)
            cost = price(str(msg.get("model") or ""), msg["usage"])
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
        if row.get("type") != "assistant" or t < since or not msg.get("id"):
            continue
        old = state["seen"].get(msg["id"])
        state["seen"][msg["id"]] = [min(t, old[0]), max(total, old[1]), max(cost, old[2])] if old else [t, total, cost]


def refresh(force=False):
    """Bring the count up to date (at most every FRESH seconds; one process at a time) and return the figures."""
    cfg = load(CONFIG, None)
    if not cfg:
        raise RuntimeError(f"no {CONFIG}; run token_pace.py calibrate first")
    now = time.time()
    state = load(STATE, {})
    if force or now - state.get("counted_at", 0) >= FRESH or state.get("window") != window_start(cfg, now) or not state.get("priced"):
        with open(DATA / "count.lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            state = load(STATE, {})
            now = time.time()
            start = window_start(cfg, now)
            if force or now - state.get("counted_at", 0) >= FRESH or state.get("window") != start or not state.get("priced"):
                if state.get("window") != start or not state.get("priced"):  # a count without prices is taken again
                    state = {"priced": True, "window": start, "offsets": {}, "seen": {}, "files": {}, "found": {},
                             "crawls": [c for c in state.get("crawls", []) if c[1] > now - 86400]}
                for root, every in zip(SOURCES, FIND_EVERY):
                    if now - state["found"].get(root, 0) >= every:
                        state["files"][root], state["found"][root] = find_files(root, start), now
                for root, paths in state["files"].items():
                    for path in paths:
                        before = len(state["seen"])
                        try:
                            read_new(state, path, start)
                        except OSError:
                            pass
                        if root == CHAT:  # new messages are added at the end, so these are the ones just read
                            state.setdefault("chat", {}).update((k, 1) for k in itertools.islice(state["seen"], before, None))
                state["counted_at"] = now
                note_tail(cfg, state, now)
                note_crawl(state, figures(cfg, state, now), now)
                save(STATE, state)
    return figures(cfg, state, time.time())


def figures(cfg, state, now):
    start = window_start(cfg, now)
    hour = start + int((now - start) // HOUR) * HOUR
    dollars = mode() == "dollars"
    k = 2 if dollars else 1
    limit = 5 * HOUR_DOLLARS if dollars else cfg["limit_tokens"]
    seen = [(v[0], v[k]) for v in state.get("seen", {}).values() if v[0] >= start and len(v) > k]
    total = sum(v[1] for v in seen)
    used = sum(v[1] for v in seen if v[0] >= hour)
    budget = limit / 5  # one hour's budget: this is 100%
    slow_at = SLOW_DOLLARS if dollars else budget * SLOW
    crawl_at = CRAWL_DOLLARS if dollars else budget * CRAWL
    hours = {}
    for t, n in seen:
        h = int((t - start) // HOUR)
        hours[h] = hours.get(h, 0) + n
    hot = sum(1 for h, n in hours.items() if start + h * HOUR < hour and n > slow_at)
    slow = used > slow_at or hot >= 2
    tail, held = total >= limit * TAIL, total >= limit * TOP
    crawl, until, check = used >= crawl_at, hour + HOUR, SLOW_CHECK if slow else EASY_CHECK
    pause = wait = PAUSE if slow else min(EASY_PAUSE, PAUSE)
    if tail:
        crawl, until = True, start + WINDOW
        factor = (state.get("tail") or {}).get("factor", 1.0)
        rest = max(1, round(until - now))  # no wait runs past the reset
        wait = PAUSE * factor
        pause, check = min(rest, round(PAUSE * factor)), min(rest, round(SLOW_CHECK * factor))
        if held:
            pause = check = rest
            wait = WINDOW
    return {"now": now, "window": start, "hour": hour, "limit": limit, "budget": budget, "used": used, "total": total, "dollars": dollars,
            "tail": tail, "held": held, "crawl": crawl, "slow": slow, "pause": pause, "wait": wait, "check": check, "until": until,
            "chat90": (state.get("tail") or {}).get("chat", 0), "crew90": (state.get("tail") or {}).get("crew", 0)}


def since_tail(cfg, state, now, f):
    """When the use passed 90%, what the chat session and the crew have each used after that, and the chat's last 10 minutes."""
    start, edge, run, began, used, late = state["window"], f["limit"] * TAIL, 0, None, [0, 0], 0
    k = 2 if f["dollars"] else 1
    chat = state.get("chat", {})
    for t, n, who in sorted((v[0], v[k], m in chat) for m, v in state["seen"].items() if v[0] >= start and len(v) > k):
        if began is not None:
            used[who] += n
        run += n
        late += n if who and t > now - 600 else 0
        if began is None and run >= edge:
            began = t
    return began, used[1], used[0], late


def note_tail(cfg, state, now):
    """Past 90%: work the waits out again. Under 90%, also when the meter shows less than 90% after all, forget them."""
    f = figures(cfg, state, now)
    if not f["tail"]:
        state.pop("tail", None)
        return
    began, chat, crew, late = since_tail(cfg, state, now, f)
    tail = state.get("tail") or {"inv": max(0, now - began), "last": now, "factor": 1.0}
    tail["inv"] += (now - tail["last"]) / tail["factor"]  # keeps the waits that were really in force
    tail.update(last=now, began=began, chat=chat, crew=crew, late=late)
    tail["factor"] = new_factor(tail, f, now)
    state["tail"] = tail


def new_factor(tail, f, now):
    """The one ratio for both waits that brings the use to 99% at the reset. The chat is taken to go on at its speed
    since 90% or its speed in the last 10 minutes, whichever is higher; the crew's use goes with 1 / wait."""
    gone, left = now - tail["began"], f["window"] + WINDOW - now
    if gone < 120 or left <= 0:
        return 1.0  # too early to tell
    room = f["limit"] * TOP - f["total"] - max(tail["chat"] / gone, tail["late"] / 600) * left
    if room <= 0:
        return MOST
    return min(MOST, max(LEAST, tail["crew"] / max(1, tail["inv"]) * left / room))


def adjust():
    """A new run is about to start: count now, which works the waits out again."""
    refresh(force=True)


def note_crawl(state, f, now):
    """Keep the stretches of time spent crawling, so they do not count against a run's time limit."""
    crawls = state.setdefault("crawls", [])
    current = crawls and crawls[-1][1] > now
    if f["crawl"]:
        if current:
            crawls[-1][1] = f["until"]
        else:
            crawls.append([now, f["until"]])
    elif current:
        crawls[-1][1] = now


def slowed_since(t, now=None):
    now = now or time.time()
    return sum(max(0, min(end, now) - max(begin, t)) for begin, end in load(STATE, {}).get("crawls", []))


def say(f):
    if f["dollars"]:
        return say_dollars(f)
    m = 1_000_000
    line = (f"This hour ({clock(f['hour'])} to {clock(f['hour'] + HOUR)} Eastern): {f['used'] / m:.1f} of {f['budget'] / m:.1f} "
            f"million tokens ({100 * f['used'] / f['budget']:.0f}% of the hour's budget). 5-hour window: {f['total'] / m:.1f} of about "
            f"{f['limit'] / m:.0f} million ({100 * f['total'] / f['limit']:.0f}%), resets {clock(f['window'] + WINDOW)}.")
    if f["held"]:
        return line + f" WAITING: 99% is used, so everything waits until {clock(f['until'])}."
    if f["tail"]:
        return line + (f" PAST 90%: {f['pause'] / 60:.1f} minutes between steps and {f['check'] / 60:.0f} between checks, worked out again "
                       f"all the time to end at 99% at {clock(f['until'])}. Since 90%: the chat {f['chat90'] / m:.1f} million, the crew {f['crew90'] / m:.1f}.")
    return line + (f" CRAWLING until {clock(f['until'])}, {f['pause'] // 60} minutes between steps." if f["crawl"] else " Full speed.")


def say_dollars(f):
    line = (f"This hour ({clock(f['hour'])} to {clock(f['hour'] + HOUR)} Eastern): ${f['used']:.2f} of ${f['budget']:.2f}. "
            f"5-hour window: ${f['total']:.2f} of ${f['limit']:.2f} ({100 * f['total'] / f['limit']:.0f}%), resets {clock(f['window'] + WINDOW)}.")
    if f["held"]:
        return line + f" WAITING: 99% is used, so everything waits until {clock(f['until'])}."
    if f["tail"]:
        return line + (f" PAST 90%: {f['pause'] / 60:.1f} minutes between steps and {f['check'] / 60:.0f} between checks, worked out again "
                       f"all the time to end at 99% at {clock(f['until'])}. Since 90%: the chat ${f['chat90']:.2f}, the crew ${f['crew90']:.2f}.")
    return line + (f" CRAWLING until {clock(f['until'])}, {f['pause'] // 60} minutes between steps." if f["crawl"] else " Full speed.")


def working_runs():
    """Labels of this crew's runs that are doing work now (the watchers are left out)."""
    labels = []
    for p in glob.glob("/proc/[0-9]*"):
        try:
            args = Path(p, "cmdline").read_bytes().decode("utf-8", "replace").split("\0")
            if len(args) > 6 and args[2].endswith("token_pace.py") and args[3] == "run" and os.readlink(p + "/cwd") == str(ROOT):
                label = args[args.index("--label") + 1]
                if "-analyst-" not in label and not label.startswith("CHK-"):
                    labels.append(label)
        except (OSError, ValueError, IndexError):
            continue
    return labels


def gate(label):
    if label.startswith("CHK-") or int(os.environ.get("DD_RUNNER_DEPTH") or 0) > 0:
        return  # the Status Checker slows itself; a run started by an agent would only time that agent out
    adjust()
    told = False
    while True:
        f = refresh()
        if not f["crawl"]:
            return
        if not f["held"]:
            with open(DATA / "gate.lock", "w") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                last = DATA / "last_crawl_start"
                clear = not last.exists() or time.time() - last.stat().st_mtime > 90
                if clear and not working_runs():
                    last.write_text(label, encoding="utf-8")
                    return
        if not told:
            print(f"{label} is waiting its turn. {say(f)}", file=sys.stderr, flush=True)
            told = True
        time.sleep(FRESH)


def hook():
    sys.stdin.read()
    if os.environ.get("DD_PACE_LABEL", "").startswith("CHK-"):
        return
    begun = time.time()
    while True:
        f = refresh()
        left = min(begun + f["wait"], f["until"]) - time.time()  # from the start of the wait, so it does not shrink as the reset comes closer
        if not f["crawl"] or left <= 0:
            return
        time.sleep(min(FRESH, max(1, left)))


def add_hook(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    command = f"python3 -I {shlex.quote(str(Path(__file__).resolve()))} hook"
    data.setdefault("hooks", {}).setdefault("PostToolBatch", []).append(
        {"hooks": [{"type": "command", "command": command, "timeout": WINDOW}]})
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def run(limit, cmd):
    """Like `timeout --kill-after=30`, except that time spent crawling does not count. Returns 124 at the limit."""
    started = time.time()
    child = subprocess.Popen(cmd, preexec_fn=lambda: ctypes.CDLL(None).prctl(1, signal.SIGTERM))
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(s, lambda num, _: child.send_signal(num))
    while True:
        try:
            rc = child.wait(timeout=5)
            return 128 - rc if rc < 0 else rc
        except subprocess.TimeoutExpired:
            pass
        try:
            refresh()
        except Exception as e:  # a broken counter must not take the run down with it
            print(f"token count failed: {e}", file=sys.stderr, flush=True)
        if time.time() - started - slowed_since(started) >= limit:
            child.terminate()
            try:
                child.wait(timeout=30)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
            return 124


def watch():
    hour, stage = None, 0
    while True:
        f = refresh()
        now_stage = (5 if f["held"] else 4 if f["tail"] else 3 if f["slow"] else 2) if f["crawl"] else 1 if f["used"] >= (WARN_DOLLARS if f["dollars"] else 0.75 * f["budget"]) else 0
        if f["hour"] != hour or now_stage != stage:
            print(say(f), flush=True)
        hour, stage = f["hour"], now_stage
        time.sleep(30)


def calibrate(percent, resets):
    DATA.mkdir(parents=True, exist_ok=True)
    cfg = load(CONFIG, {"limit_tokens": 1})
    cfg["window_start"] = dt.datetime.fromisoformat(resets.replace("Z", "+00:00")).timestamp() - WINDOW
    save(CONFIG, cfg)
    f = refresh(force=True)
    if percent >= 10:  # a smaller percentage is too coarse to estimate from
        tokens = sum(v[1] for v in load(STATE, {}).get("seen", {}).values() if v[0] >= f["window"])  # tokens in either mode
        cfg.update(limit_tokens=round(tokens / percent * 100), meter_percent=percent, read_at=time.time())
        save(CONFIG, cfg)
    print(say(refresh(force=True)))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("status", "watch", "hook"):
        sub.add_parser(name)
    c = sub.add_parser("calibrate")
    c.add_argument("--percent", type=float, required=True)
    c.add_argument("--resets", required=True)
    sub.add_parser("gate").add_argument("label")
    sub.add_parser("settings").add_argument("file")
    sub.add_parser("mode").add_argument("set", nargs="?", choices=("usage", "dollars"))
    sub.add_parser("slowed-since").add_argument("epoch", type=float)
    r = sub.add_parser("run")
    r.add_argument("--limit", type=float, required=True)
    r.add_argument("--label", required=True)
    r.add_argument("command", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    if a.cmd == "run":
        return run(a.limit, a.command[1:] if a.command[:1] == ["--"] else a.command)
    if a.cmd == "mode":
        if a.set:
            DATA.mkdir(parents=True, exist_ok=True)
            (DATA / "mode").write_text(a.set, encoding="utf-8")
        print(mode())
    elif a.cmd == "calibrate":
        calibrate(a.percent, a.resets)
    elif a.cmd == "settings":
        add_hook(a.file)
    elif a.cmd == "slowed-since":
        print(int(slowed_since(a.epoch)))
    elif a.cmd == "status":
        print(say(refresh()))
    elif a.cmd == "watch":
        watch()
    else:
        try:
            gate(a.label) if a.cmd == "gate" else hook()
        except Exception as e:
            print(f"token pacing did not work for this step: {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
