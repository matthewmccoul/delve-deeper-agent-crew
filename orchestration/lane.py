#!/usr/bin/env python3
"""lane.py: one lane of work (standard library only). Run several at once: each is its own program with its own list, and
none of them knows or needs the others. If one breaks, the rest carry on, and its ending tells the Producer. Lanes are a
convenience for work that should keep going: the Producer can start any agent or team by hand at any time, with no list.

    python3 -I orchestration/lane.py <task> <lane>            work down work/<task>/lanes/<lane>.md until nothing is left
    python3 -I orchestration/lane.py <task> <lane> --look     say what it would start next, and start nothing

The list is a file anyone can read, and the Producer may change it at any time: the lane reads it fresh before every
start. One job a line, top to bottom:

    - [ ] software-engineer sw-chest-fall | editor | after: curator-chest-2 | timeout: 5400

The first word is the agent, the second the job; its brief is work/<task>/briefs/<task>-<job>.md. The rest is optional:
  editor    the job builds or opens the game project, so it takes its turn. Only one job has the turn at a time, across
            all lanes. The turn is given back when the job ends, however it ends, and by the system itself if the lane dies.
  after:    jobs that must have ended first. While they run, the lane starts the next line that can go. If one of them
            failed, this line is put off with the reason, the Producer is told, and the lane goes on.
  timeout:  seconds (3600 if it does not say)
The lane marks a line [>] while it runs, [x] when it ended, with how, and [-] when it was put off. To bring one back,
make it [ ] again.
"""
import argparse
import fcntl
import os
import pathlib
import re
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import crew_records as cr  # noqa: E402

LINE = re.compile(r"^- \[ \] +([a-z][a-z-]*) +([A-Za-z0-9._-]+) *(?:\|(.*))?$")
PUZZLED = set()      # lines already told to the Producer
TURN = cr.ROOT / "work" / "unreal_logs" / "editor_turn.lock"


def read(path):
    """The jobs still to do, in order."""
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        found = LINE.match(line)
        if not found:
            if line.startswith("- [ ]") and line not in PUZZLED:
                PUZZLED.add(line)
                note(path.parents[1].name, f"the lane {path.stem} cannot read this line, and is going on without it: {line}")
            continue
        job = {"line": line, "agent": found[1], "short": found[2], "editor": False, "after": [], "timeout": 3600}
        for part in (found[3] or "").split("|"):
            key, _, value = part.strip().partition(":")
            if key.strip() == "editor":
                job["editor"] = True
            elif key.strip() == "after":
                job["after"] = value.replace(",", " ").split()
            elif key.strip() == "timeout" and value.strip().isdigit():
                job["timeout"] = int(value)
        out.append(job)
    return out


def mark(path, job, sign, words=""):
    """Change only this job's own line, and leave whatever else has been edited meanwhile."""
    with open(path.with_suffix(".lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        lines = path.read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines):
            if re.match(rf"^- \[[ >]\] +{re.escape(job['agent'])} +{re.escape(job['short'])}(\s|$)", line):
                lines[i] = f"- [{sign}]" + line[5:].split(" -> ")[0] + (f" -> {words}" if words else "")
                break
        tmp = path.with_suffix(".tmp")
        tmp.write_text("\n".join(lines) + "\n", encoding="utf-8")
        os.replace(tmp, path)


def catch_up(task, path):
    """Lines an earlier run of this lane left marked [>]: say how those jobs ended. True while one is still working."""
    going = False
    for line in path.read_text(encoding="utf-8").splitlines():
        found = re.match(r"^- \[>\] +([a-z][a-z-]*) +([A-Za-z0-9._-]+)", line)
        if not found:
            continue
        job = {"agent": found[1], "short": found[2]}
        mine = [j for j in cr.jobs(task, helpers=True) if j["short"] == found[2]]
        if mine and mine[-1]["state"] == "running" or f"{task}-{found[2]}" in cr.alive():
            going = True
        elif mine:
            mark(path, job, "x", f"{cr.clock(time.time())}, {cr.how(mine[-1])}")
        else:
            mark(path, job, "-", f"put off at {cr.clock(time.time())}: it left no record of having run")
            note(task, f"{found[2]} left no record of having run. Make its line [ ] again when it can go.")
    return going


def note(task, text):
    """A line for the Producer. The desk brings it; it is on disk either way."""
    path = cr.ROOT / "work" / task / "packets" / "producer_notes.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(f"- {cr.clock(time.time(), True)} Eastern: {text}\n")
    print(f"{cr.clock(time.time())} Eastern: {text}", flush=True)      # a second way to be seen


def take_turn():
    """The editor's turn, or None if another job has it. The system frees it if this program dies."""
    TURN.parent.mkdir(parents=True, exist_ok=True)
    f = open(TURN, "a+")
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close()
        return None
    f.seek(0)
    last = f.read().strip()
    if last and last in cr.alive():       # its lane died and the job itself is still working: let it finish
        f.close()
        return None
    return f


def choose(task, path):
    """The first line that can start now, as (job, turn). Lines that cannot are left for later, or put off."""
    jobs = {}
    for j in cr.jobs(task, helpers=True):
        jobs[j["short"]] = j              # the newest run of each job
    blocked = False
    for job in read(path):
        bad = [a for a in job["after"] if a in jobs and jobs[a]["state"] != "running" and cr.failed(jobs[a])]
        if bad:
            why = f"put off at {cr.clock(time.time())}: it needs {bad[0]}, which ended {cr.how(jobs[bad[0]])}"
            mark(path, job, "-", why)
            note(task, f"{job['short']} was {why}. Make its line [ ] again when it can go.")
            continue
        if any(a not in jobs or jobs[a]["state"] == "running" for a in job["after"]):
            blocked = True
            continue
        if job["editor"]:
            turn = take_turn()
            if turn is None:
                blocked = True
                continue
            return job, turn, blocked
        return job, None, blocked
    return None, None, blocked


def desk_line(task):
    """A second way for a waiting request to reach the Producer. If the desk is broken, the lane does not care."""
    try:
        return subprocess.run([sys.executable, "-I", str(cr.ROOT / "orchestration/request_desk.py"), task, "waiting"],
                              capture_output=True, text=True, timeout=60).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def run(task, path, job, turn):
    label = f"{task}-{job['short']}"
    brief = f"work/{task}/briefs/{label}.md"
    if not (cr.ROOT / brief).is_file():
        mark(path, job, "-", f"put off at {cr.clock(time.time())}: there is no brief {brief}")
        note(task, f"{job['short']} was put off: there is no brief {brief}.")
        return
    mark(path, job, ">", f"started {cr.clock(time.time())}")
    print(f"{cr.clock(time.time())} Eastern: starting {job['short']}", flush=True)
    if turn:
        turn.truncate(0)
        turn.write(label)
        turn.flush()
    agent = job["agent"] if job["agent"].startswith("development-") else "development-" + job["agent"]
    said = path.with_suffix(f".{job['short']}.out")       # a file, so the job can still write if this lane dies
    with open(said, "w", encoding="utf-8") as out:
        subprocess.run(["bash", "orchestration/invoke_agent.sh", agent, brief, label, "--timeout", str(job["timeout"])],
                       cwd=cr.ROOT, env=dict(os.environ, DD_TASK_PREFIX=f"{task}-"), stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT)
    mine = [j for j in cr.jobs(task, helpers=True) if j["short"] == job["short"]]
    words = cr.how(mine[-1]) if mine else "did not start: " + (said.read_text(encoding="utf-8", errors="replace").strip().splitlines() or ["no reason given"])[-1][:200]
    mark(path, job, "x" if mine else "-", f"{cr.clock(time.time())}, {words}")
    if not mine:
        note(task, f"{job['short']} {words}")
    print(f"{cr.clock(time.time())} Eastern: {job['short']} ended: {words}", flush=True)
    print(desk_line(task), flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("task")
    ap.add_argument("lane")
    ap.add_argument("--look", action="store_true")
    a = ap.parse_args()
    path = cr.ROOT / "work" / a.task / "lanes" / f"{a.lane}.md"
    if not path.is_file():
        sys.exit(f"there is no list {path}")
    if a.look:
        for job in read(path):
            print(f"{job['agent']} {job['short']}" + (" (editor)" if job["editor"] else "") + (f" after {', '.join(job['after'])}" if job["after"] else ""))
        return
    with open(path.with_suffix(".running"), "w") as mine:
        try:
            fcntl.flock(mine, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            sys.exit(f"the lane {a.lane} is already running")
        since, told = time.time(), False
        while True:
            earlier = catch_up(a.task, path)
            job, turn, waiting = choose(a.task, path)
            waiting = waiting or earlier
            if job:
                since, told = time.time(), False
            elif waiting and not told and time.time() - since > 1800:
                left = ", ".join(j["short"] + (f" (after {', '.join(j['after'])})" if j["after"] else "") for j in read(path))
                note(a.task, f"the lane {a.lane} has had nothing it could start for 30 minutes. Still on its list: {left or 'a job from before'}.")
                told = True
            if job:
                try:
                    run(a.task, path, job, turn)
                finally:
                    if turn:
                        turn.close()
            elif waiting:
                time.sleep(10)
            else:
                break
    print(f"The lane {a.lane} has nothing left to start.", flush=True)


if __name__ == "__main__":
    main()
