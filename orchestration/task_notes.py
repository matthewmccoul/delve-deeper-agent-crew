#!/usr/bin/env python3
"""Temporary task notes: short directions that last only as long as one task.

A note is a file temp_notes/<name>.md:

    task: T004             (or "all", for a note that every task needs)
    agents: all            (or a comma-separated list of agent names)
    ---
    The note itself.

invoke_agent.sh gives every run a SessionStart hook that runs "show", so a matching note is in front of
the agent when it starts and again after its context is compacted. A note shows only in runs of its task.

    task_notes.py list            every note that is still in force
    task_notes.py clear <task>    retire that task's notes (moved to temp_notes/cleared/)
"""
import json, os, shlex, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTES = ROOT / "temp_notes"


def notes():
    for path in sorted(NOTES.glob("*.md")):
        head, sep, body = path.read_text(encoding="utf-8", errors="replace").partition("\n---\n")
        fields = dict((k.strip(), v.strip()) for k, _, v in (line.partition(":") for line in head.splitlines()))
        if sep and fields.get("task") and fields.get("agents") and body.strip():
            yield path, fields["task"], [a.strip() for a in fields["agents"].split(",")], body.strip()
        else:
            print(f"temporary note ignored, bad header: {path.name}", file=sys.stderr)


def show():
    task = os.environ.get("DD_TASK_PREFIX", "").rstrip("-")
    agent = os.environ.get("AGENT_NAME", "")
    mine = [(p, b) for p, t, a, b in notes() if (t == "all" or task in [x.strip() for x in t.split(",")]) and ("all" in a or agent in a)]
    if mine:
        print(f"TEMPORARY NOTES FOR TASK {task}. These are current directions. "
              "Where one differs from your role file or an older brief, the note wins.")
        for path, body in mine:
            print(f"\n[{path.name}]\n{body}")


def settings(run_settings):
    with open(run_settings, encoding="utf-8") as f:
        data = json.load(f)
    command = f"python3 -I {shlex.quote(str(Path(__file__).resolve()))} show"
    data.setdefault("hooks", {}).setdefault("SessionStart", []).append(
        {"hooks": [{"type": "command", "command": command}]})
    with open(run_settings, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def main(argv):
    if argv == ["show"]:
        show()
    elif len(argv) == 2 and argv[0] == "settings":
        settings(argv[1])
    elif argv == ["list"]:
        for path, task, agents, _ in notes():
            print(f"{path.name}  task={task}  agents={', '.join(agents)}")
    elif len(argv) == 2 and argv[0] == "clear":
        done = NOTES / "cleared"
        done.mkdir(parents=True, exist_ok=True)
        for path, task, _, _ in list(notes()):
            if task == argv[1]:
                if (done / path.name).exists():
                    raise SystemExit(f"already in cleared/, not overwriting: {path.name}")
                path.rename(done / path.name)
                print(f"cleared {path.name}")
    else:
        raise SystemExit("usage: task_notes.py show | list | clear <task> | settings <file>")


if __name__ == "__main__":
    main(sys.argv[1:])
