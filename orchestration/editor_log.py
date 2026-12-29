#!/usr/bin/env python3
"""Print the warnings and errors in the Unreal editor's own log, repeats folded together.

Usage: python3 -I orchestration/editor_log.py [log file]     (no file: the newest log of the default project)
Editor popups are drawn on screen and may not be in the log: the screenshots in work/unreal_logs/shots show those.
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
PREFIX = re.compile(r"^(\[[^\]]*\])+")


def default_log():
    conf = {}
    for line in (HERE / "unreal_project.conf").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.startswith("#"):
            key, value = line.split("=", 1)
            conf[key.strip()] = value.strip()
    repo = conf.get("REPO_WIN", "")
    if len(repo) > 2 and repo[1] == ":":
        repo = "/mnt/" + repo[0].lower() + repo[2:].replace("\\", "/")
    stem = conf.get("UPROJECT", "").removesuffix(".uproject")
    folder = pathlib.Path(repo) / conf.get("PROJECT_REL", "") / "Saved" / "Logs"
    logs = [p for p in folder.glob(stem + "*.log") if "-backup-" not in p.name]
    return max(logs, key=lambda p: p.stat().st_mtime) if logs else None


def summary(path=None, limit=20):
    path = pathlib.Path(path) if path else default_log()
    if path is None or not path.is_file():
        return ["- no editor log found"]
    seen = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        text = PREFIX.sub("", line)
        if re.search(r": (Fatal|Error|Warning):", text):
            seen[text[:300]] = seen.get(text[:300], 0) + 1
    ranked = sorted(seen, key=lambda t: 0 if ": Warning:" not in t else 1)
    out = [f"Log: {path} ({len(seen)} different warnings and errors)"]
    out += [f"- {t}" + (f"  (x{seen[t]})" if seen[t] > 1 else "") for t in ranked[:limit]]
    if len(ranked) > limit:
        out.append(f"- ... {len(ranked) - limit} more in the log")
    return out


if __name__ == "__main__":
    print("\n".join(summary(sys.argv[1] if len(sys.argv) > 1 else None)))
