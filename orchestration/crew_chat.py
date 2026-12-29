#!/usr/bin/env python3
"""crew_chat.py: a small window, always on top, that shows what every agent of one task says, thinks and does, as a group chat.

Runs on Windows:  python -I -X utf8 orchestration\\crew_chat.py <task> [--back MINUTES] [--save FILE]

Reads work/<task>/live/*.jsonl, the streams the launcher writes while each run goes. It only reads, and it costs no tokens.
The Producer's side is here too, as the lead asked (December 28, 2026): each run opens with the brief it was given
("Producer to QA"), closes with the reply it handed back ("QA to Producer"), and the request desk's log gives the
questions the Producer answered or sent to a fact-finding team. A helper's orders and answers are between it and the agent it works for.
What the Producer says and does in the chat with the lead is here too (the lead, later that day); the lead's own typing is not.
--back also shows what runs wrote in the last MINUTES minutes. A tool use shows the agent's own description or the file's
name, never the command itself, so nothing private in a command reaches the screen.
"""
import argparse
import bisect
import calendar
import ctypes
import datetime
import json
import os
import pathlib
import queue
import re
import threading
import time
import tkinter as tk
from tkinter import font as tkfont

ROOT = pathlib.Path(__file__).resolve().parent.parent
COLOURS = ["#7cc7ff", "#ffb86b", "#8be28b", "#ff8fa3", "#d3a4ff", "#ffe07a", "#6fe3d6", "#ff9de0", "#b8c4ff", "#c9e265"]
SHORT = {"development-systems-analyst": "Systems Analyst", "qa-tester": "QA", "ui-ux-designer": "UI/UX Designer",
         "ai-integration-engineer": "AI Engineer", "qa-test-runner": "QA's Test Runner", "qa-test-writer": "QA's Test Writer"}
TEAMS = {"research": "Research Team", "squad": "Reader Squad", "ctp": "Critical Thinking Pipeline"}
HELPERS = {"development-coder": "development-software-engineer", "development-qa-test-runner": "development-qa-tester",
           "development-qa-test-writer": "development-qa-tester", "development-inquiry-helper": "development-development-systems-analyst"}
FILE_VERBS = {"Read": "reading", "Write": "writing", "Edit": "editing", "NotebookEdit": "editing"}


def speaker(filename):
    """T008-qa-x__development-qa-tester__2026....jsonl -> QA"""
    parts = filename.split("__")
    return named(parts[1] if len(parts) > 1 else parts[0])


def named(agent):
    agent = agent[len("development-"):] if agent.startswith("development-") else agent
    return SHORT.get(agent, agent.replace("-", " ").title())


def entries(line):
    """The chat lines in one line of a stream: (kind, text)."""
    try:
        event = json.loads(line)
    except ValueError:
        return []
    if event.get("type") == "result":
        return [("reply", str(event.get("result") or "").strip())]
    if event.get("type") != "assistant":
        return [("next", "")] if event.get("type") == "user" else []
    out = []
    content = (event.get("message") or {}).get("content")
    for part in content if isinstance(content, list) else []:
        kind = part.get("type")
        if kind == "text" and part.get("text", "").strip():
            out.append(("say", part["text"].strip()))
        elif kind == "thinking" and part.get("thinking", "").strip():
            out.append(("think", part["thinking"].strip()))
        elif kind == "tool_use":
            tool, given = part.get("name", ""), part.get("input") or {}
            if tool in FILE_VERBS and (given.get("file_path") or given.get("notebook_path")):
                path = given.get("file_path") or given.get("notebook_path")
                text = f"{FILE_VERBS[tool]} {path.replace(chr(92), '/').rsplit('/', 1)[-1]}"
            elif tool in ("Grep", "Glob"):
                text = f"searching for {given.get('pattern', '')}"
            else:
                text = given.get("description") or given.get("query") or f"using {tool}"
            out.append(("do", str(text).strip()[:200]))
    return out


def when(line, fallback):
    """The moment a line of a stream was written, in seconds. A line without one takes the time of the line before it."""
    try:
        event = json.loads(line)  # what an agent says or does carries "timestamp"; the lines around it carry "written_at"
        return datetime.datetime.fromisoformat((event.get("timestamp") or event["written_at"]).replace("Z", "+00:00")).timestamp()
    except (ValueError, KeyError, TypeError, AttributeError):
        return fallback


def launched(name):
    """The start of a run, from its file's name: ...__20261228T104136Z.jsonl"""
    try:
        return calendar.timegm(time.strptime(name.rsplit("__", 1)[-1].split(".")[0], "%Y%m%dT%H%M%SZ"))
    except ValueError:
        return time.time()


def read_text(path):
    try:
        return pathlib.Path(path).read_text(encoding="utf-8", errors="replace").strip()
    except OSError:
        return ""


def parent(folder, name):
    """Who started a run, and so who gets its reply. The launcher notes it down; a helper always belongs to its own agent."""
    by = read_text(pathlib.Path(folder) / name.replace(".jsonl", ".by")).split("\t")[0].strip()
    agent = name.split("__")[1] if "__" in name else ""
    if by or agent in HELPERS:
        return named(by or HELPERS[agent])
    return "Dev Theatre" if "-analyst-" in name.split("__")[0] else "Producer"


def handed(base, name):
    """The brief a run was started with."""
    if name.startswith("CHK-"):
        return (speaker(name), "do", "looking at how everyone is doing")
    label = name.split("__")[0]
    noted = read_text(base / "live" / name.replace(".jsonl", ".by")).split("\t")
    if len(noted) > 1 and read_text(ROOT / noted[1]):
        return (f"{parent(base / 'live', name)} to {speaker(name)}", "say", read_text(ROOT / noted[1]))
    names = [f"briefs/{label}.md", f"review_briefs/{label}.md", f"briefs/{label[len(base.name) + 1:]}.md"]
    brief = next((text for text in (read_text(base / name) for name in names) if text), "")
    return (f"{parent(base / 'live', name)} to {speaker(name)}", "say", brief or "(no brief found)")


def asker(base, rid):
    """Who asked a request: sw-shop-line.1 was asked in the run T008-sw-shop-line."""
    for path in (base / "live").glob(f"{base.name}-{rid.rsplit('.', 1)[0]}__*.jsonl"):
        return speaker(path.name)
    return "the crew"


def question(base, rid):
    parts = read_text(base / "packets" / "sheets" / f"{rid}.md").split("in its own words\n", 1)
    return parts[1].split("\n##", 1)[0].strip() if len(parts) > 1 else f"request {rid}"


def desk(base, line):
    """The desk's log: what the Producer answered or sent to a team, and what the team brought back."""
    try:
        event = json.loads(line)
    except ValueError:
        return None
    rid, what = str(event.get("id", "")), event.get("event")
    if what == "answered":
        return (f"Producer to {asker(base, rid)}", "say", f"About your question ({rid}): {event.get('why', '')}")
    if what == "sent" and event.get("team") in TEAMS:
        return (f"Producer to {TEAMS[event['team']]}", "say", " ".join(x for x in (question(base, rid), event.get("about", "")) if x))
    if what == "report":
        file = str(event.get("file", ""))
        team = next((TEAMS[t] for t in TEAMS if file.endswith(f"-{t}.md")), None)
        if team:  # the Systems Analyst's own run already shows its reply
            return (f"{team} to Producer", "say", read_text(ROOT / file) or f"The report is in {file}")
    return None


def answer(base, line):
    """The Producer's line under one of the Systems Analyst's thoughts."""
    try:
        return ("Producer to Systems Analyst", "say", json.loads(line)["line"])
    except (ValueError, KeyError):
        return None


def follow_producer(base, back_minutes, inbox):
    """What the Producer says and does, from the chat's own record. The lead's typing is left out."""
    try:
        chat = json.loads(read_text(base / "producer_live_state.json"))["chat"]
    except (ValueError, KeyError):
        return
    chat = pathlib.Path(re.sub(r"^/mnt/(\w)/", lambda m: m[1].upper() + ":/", chat))
    since, offset, rest = time.time() - back_minutes * 60, None, b""
    while True:
        try:
            if offset is None:
                offset = 0 if back_minutes else chat.stat().st_size
            if chat.stat().st_size > offset:
                with open(chat, "rb") as record:
                    record.seek(offset)
                    data = rest + record.read()
                    offset = record.tell()
                rest = data[data.rfind(b"\n") + 1:]
                for raw in data[:len(data) - len(rest)].split(b"\n"):
                    if b'"assistant"' not in raw[:4000] and b'"assistant"' not in raw[-4000:]:
                        continue
                    line = raw.decode("utf-8", "replace")
                    at = when(line, 0)
                    if at < since or json.loads(line).get("isSidechain"):
                        continue
                    for kind, text in entries(line):
                        if kind in ("say", "do"):
                            inbox.put((at, "Producer", kind, text))
        except (OSError, ValueError):
            pass
        time.sleep(1)


def follow_desk(base, back_minutes, inbox, log="requests_log.jsonl", say=desk):
    path, since, offset, rest = base / "packets" / log, time.time() - back_minutes * 60, None, b""
    while True:
        try:
            if offset is None:
                offset = 0 if back_minutes else path.stat().st_size
            if path.stat().st_size > offset:
                with open(path, "rb") as file:
                    file.seek(offset)
                    data = file.read()
                offset += len(data)
                lines = (rest + data).split(b"\n")
                rest = lines.pop()
                for line in lines:
                    text = line.decode("utf-8", "replace")
                    at = float((json.loads(text) if text else {}).get("t", 0))
                    if back_minutes and at < since:
                        continue
                    said = say(base, text)
                    if said:
                        inbox.put((at, *said))
        except (OSError, ValueError):
            pass
        time.sleep(1)


def follow(folder, back_minutes, inbox, base=None, only=""):
    """Reads new lines of every stream and puts them in the inbox. Old streams are left alone unless they are recent."""
    since = time.time() - back_minutes * 60
    base = base or pathlib.Path(folder).parent
    offsets, rest, last, clock = {}, {}, {}, {}  # last: a run's newest words, kept a moment, for the final ones are its reply
    first = True
    while True:
        try:
            for item in os.scandir(folder):
                if not item.name.endswith(".jsonl") or not item.name.startswith(only) or item.name in offsets:
                    continue
                if not first:
                    offsets[item.name] = 0
                else:
                    info = item.stat()
                    offsets[item.name] = 0 if back_minutes and info.st_mtime >= since else info.st_size
            grown = []
            for item in os.scandir(folder):
                if item.name in offsets and item.stat().st_size > offsets[item.name]:
                    grown.append((item.stat().st_mtime, item.name))
            for _, name in sorted(grown):
                with open(os.path.join(folder, name), "rb") as stream:
                    if offsets[name] == 0:
                        clock[name] = launched(name)
                        inbox.put((clock[name], *handed(base, name)))
                    stream.seek(offsets[name])
                    data = stream.read()
                offsets[name] += len(data)
                lines = (rest.pop(name, b"") + data).split(b"\n")
                rest[name] = lines.pop()
                for line in lines:
                    line = line.decode("utf-8", "replace")
                    at = clock[name] = when(line, clock.get(name) or time.time())
                    for kind, text in entries(line):
                        held = last.pop(name, None)
                        if kind == "reply":
                            to = parent(folder, name)
                            if held and held[1] != text:
                                inbox.put((held[0], speaker(name), "say", held[1]))
                            inbox.put((at, f"{speaker(name)} to {to}", "say", text or "(ended without a reply)"))
                            continue
                        if held:
                            inbox.put((held[0], speaker(name), "say", held[1]))
                        if kind == "say":
                            last[name] = (at, text)
                        elif kind != "next":
                            inbox.put((at, speaker(name), kind, text))
            first = False
        except OSError:
            pass  # the folder may be missing for a moment or not made yet: look again
        time.sleep(1)


def tidy(text):
    """Keeps the line breaks, and drops empty lines and the ** and ` marks."""
    lines = (" ".join(line.split()) for line in text.replace("**", "").replace("`", "").splitlines())
    return "\n".join(line for line in lines if line)


class Chat:
    def __init__(self, root, task, inbox):
        self.root, self.inbox, self.colours, self.tags = root, inbox, {}, set()
        self.times = []  # when each line in the box was written: always in order, one for each line
        root.title(f"Crew chat: {task}")
        root.geometry("458x1101+-8+0")  # where the lead put it, December 28, 2026: the left edge, full height
        root.configure(bg="#15171c")
        root.attributes("-topmost", True)
        base = tkfont.Font(family="Segoe UI", size=11)
        bar = tk.Scrollbar(root)
        bar.pack(side="right", fill="y")
        self.box = tk.Text(root, wrap="word", bg="#15171c", fg="#eceef2", font=base, bd=0, padx=12, pady=8,
                           spacing1=3, spacing3=3, state="disabled", yscrollcommand=bar.set, cursor="arrow")
        self.box.pack(side="left", fill="both", expand=True)
        bar.config(command=self.box.yview)
        self.box.tag_configure("say", foreground="#ffffff")
        self.box.tag_configure("think", foreground="#c3c8d2", font=tkfont.Font(family="Segoe UI", size=11, slant="italic"))
        self.box.tag_configure("do", foreground="#8f97a6")
        self.bold = tkfont.Font(family="Segoe UI", size=11, weight="bold")
        self.tick()

    def tick(self):
        new = []
        while len(new) < 200:
            try:
                new.append(self.inbox.get_nowait())
            except queue.Empty:
                break
        if new:
            at_bottom = self.box.yview()[1] > 0.995
            self.box.config(state="normal")
            for at, who, kind, text in new:
                tag = ("who:" + who).replace(" ", "_")
                if tag not in self.tags:
                    first = who.split(" to ")[0]  # "QA to Producer" has QA's colour
                    self.colours.setdefault(first, COLOURS[len(self.colours) % len(COLOURS)])
                    self.box.tag_configure(tag, foreground=self.colours[first], font=self.bold)
                    self.tags.add(tag)
                # Chronological, always (the lead, December 28, 2026): each entry goes in at the time it was written, not when it was read.
                row = bisect.bisect_right(self.times, at)
                for part in tidy(text).split("\n"):  # every paragraph carries the name, so a long message still shows who is speaking
                    self.box.insert(f"{row + 1}.0", part + "\n", kind)
                    self.box.insert(f"{row + 1}.0", who + ": ", tag)
                    self.times.insert(row, at)
                    row += 1
            if len(self.times) > 5000:
                self.box.delete("1.0", "1001.0")
                del self.times[:1000]
            self.box.config(state="disabled")
            if at_bottom:
                self.box.see("end")
        self.root.after(300, self.tick)


def save(inbox, file, until):
    """Writes the whole chat to a text file, in the order it was said, with the Eastern time of each entry."""
    said = []
    while True:
        try:
            said.append(inbox.get(timeout=4))  # nothing new for four seconds: everything has been read
        except queue.Empty:
            break
    said = sorted((entry for entry in said if entry[0] <= until), key=lambda entry: entry[0])
    marks = {"think": " (thinking)", "do": " (doing)"}
    with open(file, "w", encoding="utf-8") as out:
        for at, who, kind, text in said:
            clock = datetime.datetime.fromtimestamp(at).strftime("%I:%M:%S %p").lstrip("0")  # this computer's clock is Eastern
            out.write(f"[{clock}] {who}{marks.get(kind, '')}: {tidy(text)}\n\n")
    print(f"saved {len(said)} entries in {file}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("task")
    parser.add_argument("--back", type=float, default=0)
    parser.add_argument("--save", metavar="FILE", help="write the whole chat of the task to a text file, and open no window")
    parser.add_argument("--until", metavar="'12:13 PM'", help="with --save: leave out what came after this time today")
    args = parser.parse_args()
    until = time.time()
    if args.save:  # from the first job of the task to the end, or to --until
        runs = [launched(p.name) for p in (ROOT / "work" / args.task / "live").glob("*.jsonl")]
        args.back = (time.time() - min(runs, default=time.time())) / 60 + 2
        if args.until:
            clock = datetime.datetime.strptime(args.until.upper(), "%I:%M %p").time()
            until = datetime.datetime.combine(datetime.date.today(), clock).timestamp()
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass
    inbox = queue.Queue()
    threading.Thread(target=follow, args=(str(ROOT / "work" / args.task / "live"), args.back, inbox), daemon=True).start()
    threading.Thread(target=follow_desk, args=(ROOT / "work" / args.task, args.back, inbox), daemon=True).start()
    work = ROOT / "work" / args.task
    threading.Thread(target=follow_desk, args=(work, args.back, inbox, "thought_replies.jsonl", answer), daemon=True).start()
    threading.Thread(target=follow_producer, args=(work, args.back, inbox), daemon=True).start()
    threading.Thread(target=follow, args=(str(ROOT / "agent_design/tests/logs/live"), args.back, inbox, work, "CHK-"), daemon=True).start()
    if args.save:
        return save(inbox, args.save, until)
    root = tk.Tk()
    Chat(root, args.task, inbox)
    root.mainloop()


if __name__ == "__main__":
    main()
