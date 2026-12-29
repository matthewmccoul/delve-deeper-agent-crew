#!/usr/bin/env python3
"""live_run.py: two small jobs the launcher needs for live streams (standard library only).

  python3 -I orchestration/live_run.py settings <hooks-settings.json> <run-settings.json>
      Writes the settings file one run is started with: the compaction hooks as they are, plus
      "showThinkingSummaries": true, which makes Claude Code put the text of its thinking into the
      live stream. The hooks file itself is not changed. Billing is the same either way.

  python3 -I orchestration/live_run.py result <live.jsonl> <log.json>
      Copies the run's final result (the last line of its live stream whose type is "result") into the
      run log as one JSON object, the form the ledger reader has always read. Writes an empty log when the
      run never reached a result (for example, a run stopped at its time limit).
"""
import json
import os
import sys


def settings(hooks, out):
    with open(hooks, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise SystemExit("the hooks settings must be a JSON object")
    data["showThinkingSummaries"] = True
    tmp = out + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    os.replace(tmp, out)


def result(live, log):
    found = None
    try:
        with open(live, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    obj = json.loads(line)
                except ValueError:
                    continue
                if isinstance(obj, dict) and obj.get("type") == "result":
                    found = obj
    except OSError:
        found = None
    with open(log, "x", encoding="utf-8") as f:
        if found is not None:
            f.write(json.dumps(found) + "\n")


def main(argv):
    if len(argv) == 3 and argv[0] == "settings":
        settings(argv[1], argv[2])
        return 0
    if len(argv) == 3 and argv[0] == "result":
        result(argv[1], argv[2])
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
