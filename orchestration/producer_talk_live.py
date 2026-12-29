#!/usr/bin/env python3
"""producer_talk_live.py: lets the Dev Theatre hear the Producer (standard library only).

The Producer is crew. The lead (December 28, 2026): "you are crew. he monitors crew activity". The Producer is the chat
session, so nothing in work/<task>/live/ shows what it does. This copies what the lead and the Producer say to each
other, and what the Producer does, from the chat's own record into work/<task>/producer_live.md, newest last.

Usage: python3 -I orchestration/producer_talk_live.py <task>                     (copy what is new, say how much)
       python3 -I orchestration/producer_talk_live.py <task> --chat <file> <byte>  (follow this chat, from this byte on)
"""
import datetime
import fcntl
import json
import pathlib
import re
import sys
import zoneinfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
EASTERN = zoneinfo.ZoneInfo("America/New_York")


def paths(task):
    base = ROOT / "work" / task
    return base / "producer_live.md", base / "producer_live_state.json"


def said(entry):
    """(who, text) for each thing in one line of the chat's record. Only the lead's own words count as the lead's."""
    kind, human = entry.get("type"), (entry.get("origin") or {}).get("kind") == "human"
    if entry.get("isSidechain"):
        return
    if kind == "attachment":
        a = entry.get("attachment") or {}
        if a.get("type") == "queued_command" and (a.get("origin") or {}).get("kind") == "human":
            prompt = a.get("prompt")
            yield "The lead", prompt if isinstance(prompt, str) else " ".join(b.get("text", "") for b in prompt or [])
        return
    content = (entry.get("message") or {}).get("content")
    blocks = [{"type": "text", "text": content}] if isinstance(content, str) else content or []
    for block in blocks:
        if kind == "user" and human and block.get("type") == "text":
            yield "The lead", re.sub(r"<system-reminder>.*?</system-reminder>", "", block["text"], flags=re.S)
        elif kind == "assistant" and block.get("type") == "text":
            yield "The Producer", block["text"]
        elif kind == "assistant" and block.get("type") == "tool_use":
            does = (block.get("input") or {}).get("description")
            if does:
                yield "The Producer did", does


def orders(task):
    """The orders written for this task's jobs, by name. The analysts' and helpers' own briefs are left out."""
    return sorted(p.stem for p in (ROOT / "work" / task / "briefs").glob("*.md")
                  if not re.search(r"analyst-|-inquiry-|-consult-|^piece-|^qa-(write|run)-", p.stem))


def sync(task):
    """Copy what is new. Returns (things said so far, time of the last thing said or done)."""
    out, state_file = paths(task)
    if not state_file.is_file():
        return 0, 0.0
    with open(state_file, "r+", encoding="utf-8") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        state = json.loads(lock.read())
        lines = []
        try:
            with open(state["chat"], "rb") as f:
                f.seek(state["byte"])
                new = f.read()
        except OSError:
            new = b""
        new = new[:new.rfind(b"\n") + 1]
        for raw in new.splitlines():
            try:
                entry = json.loads(raw)
            except ValueError:
                continue
            for who, text in said(entry) if isinstance(entry, dict) else ():
                text = text.strip()
                if not text or not entry.get("timestamp"):
                    continue
                when = datetime.datetime.fromisoformat(entry["timestamp"].replace("Z", "+00:00"))
                lines.append(f"**{when.astimezone(EASTERN):%I:%M:%S %p} {who}:** {text}\n")
                state["last"] = max(state.get("last", 0.0), when.timestamp())
                state["said"] = state.get("said", 0) + (who != "The Producer did")
        if lines:
            with open(out, "a", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
        state["byte"] += len(new)
        lock.seek(0)
        lock.write(json.dumps(state))
        lock.truncate()
    return state.get("said", 0), state.get("last", 0.0)


if __name__ == "__main__":
    if "--chat" in sys.argv:
        at = sys.argv.index("--chat")
        paths(sys.argv[1])[1].write_text(json.dumps({"chat": sys.argv[at + 1], "byte": int(sys.argv[at + 2])}), encoding="utf-8")
    print("said so far: %d, last at %s" % (lambda n, t: (n, datetime.datetime.fromtimestamp(t, EASTERN).strftime("%I:%M:%S %p Eastern")))(*sync(sys.argv[1])))
