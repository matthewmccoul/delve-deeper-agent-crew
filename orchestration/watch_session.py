#!/usr/bin/env python3
"""Watch the background tasks and the agents of one Claude Code session. It only reads: it starts, signals and stops nothing.

    python3 watch_session.py --tasks-dir <folder of task *.output files> --agents-dir <folder of agent records>
        [--poll 15] [--quiet 600] [--heartbeat 600] [--max-minutes 25]

Every line printed is one event, with a time stamp:
  task started: <file>             a background task's output file appeared during the watch
  agent record started: <path>     a new file appeared under the agents folder during the watch
  quiet for <time>: <kind> <name>  a file started during the watch has not changed for --quiet seconds
                                   (it may have finished normally, or be stuck: the file cannot tell which)
  active again: <kind> <name>      a file that was quiet changed again (files that already existed at the start are
                                   tracked quietly and only reported this way)
  heartbeat: ...                   every --heartbeat seconds
  watcher stopped: <reason>        printed on every way the watcher ends that Python can see
"""
import argparse
import datetime
import os
import signal
import sys
import time


def stamp():
    return datetime.datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")


def say(text):
    print(f"{stamp()} {text}", flush=True)


def ago(seconds):
    s = int(seconds)
    if s < 120:
        return f"{s} s"
    if s < 7200:
        return f"{s / 60:.1f} min"
    return f"{s / 3600:.1f} h"


def scan(tasks_dir, agents_dir):
    found = {}
    if os.path.isdir(tasks_dir):
        for n in os.listdir(tasks_dir):
            if n.endswith(".output"):
                found[os.path.join(tasks_dir, n)] = ("task", n)
    if os.path.isdir(agents_dir):
        for root, _dirs, files in os.walk(agents_dir):
            for n in files:
                p = os.path.join(root, n)
                found[p] = ("agent", os.path.relpath(p, agents_dir))
    return found


def signature(path):
    st = os.stat(path)
    return (st.st_size, st.st_mtime)


def run(args):
    t0 = time.monotonic()
    last_beat = t0
    tracked = {}   # path -> kind, name, sig, changed (monotonic), quiet (already reported or pre-existing), baseline
    first = True
    say(f"watcher started: checking every {args.poll:g} s; a new task or agent file that stays unchanged for "
        f"{args.quiet:g} s is reported; heartbeat every {args.heartbeat:g} s; stops after {args.max_minutes:g} min")
    while True:
        loop = time.monotonic()
        if loop - t0 >= args.max_minutes * 60:
            say(f"watcher stopped: maximum lifetime of {args.max_minutes:g} min reached")
            return 0
        now = loop
        found = scan(args.tasks_dir, args.agents_dir)

        for path in list(tracked):
            if path not in found:
                del tracked[path]   # the file is gone: nothing to report, it is simply no longer watched

        for path, (kind, name) in found.items():
            try:
                sig = signature(path)
            except OSError:
                continue   # the file disappeared between the listing and the stat
            info = tracked.get(path)
            if info is None:
                tracked[path] = {"kind": kind, "name": name, "sig": sig, "changed": now,
                                 "quiet": first, "baseline": first}
                if not first:
                    say(f"{'task' if kind == 'task' else 'agent record'} started: {name}")
                continue
            if sig != info["sig"]:
                info["sig"] = sig
                info["changed"] = now
                if info["quiet"]:
                    info["quiet"] = False
                    say(f"active again: {info['kind']} {info['name']}")
        first = False

        for path, info in tracked.items():
            if not info["quiet"] and now - info["changed"] >= args.quiet:
                info["quiet"] = True
                say(f"quiet for {ago(args.quiet)}: {info['kind']} {info['name']}")

        if now - last_beat >= args.heartbeat:
            tasks = sum(1 for i in tracked.values() if i["kind"] == "task")
            agents = sum(1 for i in tracked.values() if i["kind"] == "agent")
            say(f"heartbeat: {tasks} task files and {agents} agent records watched; up for {ago(now - t0)}")
            last_beat = now
        time.sleep(max(0.0, args.poll - (time.monotonic() - loop)))


def _on_term(signum, frame):
    raise KeyboardInterrupt("SIGTERM")


def main():
    ap = argparse.ArgumentParser(description="Watch this session's background tasks and agents, read-only.")
    ap.add_argument("--tasks-dir", required=True, help="folder that holds the background tasks' *.output files")
    ap.add_argument("--agents-dir", required=True, help="folder that holds the agent records (searched recursively)")
    ap.add_argument("--poll", type=float, default=15, help="seconds between checks (default 15)")
    ap.add_argument("--quiet", type=float, default=600, help="seconds unchanged before a new file is reported as quiet (default 600)")
    ap.add_argument("--heartbeat", type=float, default=600, help="seconds between heartbeat lines (default 600)")
    ap.add_argument("--max-minutes", type=float, default=25, help="stop after this many minutes (default 25)")
    args = ap.parse_args()
    signal.signal(signal.SIGTERM, _on_term)
    try:
        return run(args)
    except KeyboardInterrupt as e:
        say(f"watcher stopped: interrupted ({e or 'Ctrl+C'})")
        return 0
    except Exception as e:
        say(f"watcher stopped: crashed: {type(e).__name__}: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
