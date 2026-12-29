#!/usr/bin/env python3
"""request_desk.py: a friend who carries the crew's questions to the Producer (standard library only).

When a crew agent asks for help (a "FACT-FINDERS:" line in its reply), the desk brings that request to the Producer as
its own message, asked directly, one at a time, with the command to send it ready. The lead's rule is
that every request launches at least one team. The desk authorizes it, and the Producer authors what the team is told: "send"
waits for the part of the sheet headed "From the Producer". The first rejection of a piece asks for the CTP by itself.
Every team's report goes to the Systems Analyst first, and then to the Producer. The Producer may start any
team or agent by hand at any time. The desk never holds, refuses or delays a job, and no job waits for it.

The list is worked out again from the saved replies each time, so nothing is lost while the desk is stopped, and every
command below works whether or not "watch" is running.

    python3 -I orchestration/request_desk.py <task> watch                 beside the work: prints each message as it comes
    python3 -I orchestration/request_desk.py <task> wait [--for S]        waits for one message, prints it, and ends
    python3 -I orchestration/request_desk.py <task> waiting               one line: what is waiting now (the lanes print it)
    python3 -I orchestration/request_desk.py <task> list                  every request and where it stands
    python3 -I orchestration/request_desk.py <task> show <id>             the sheet for the team; the Producer may edit it
    python3 -I orchestration/request_desk.py <task> send <id> [team]      starts the team; run it in the background
    python3 -I orchestration/request_desk.py <task> answered <id> "why"   closes one, once a team has gone out on it
    python3 -I orchestration/request_desk.py <task> rejected <id>         the Systems Analyst's three short answers about a rejection
    python3 -I orchestration/request_desk.py <task> reply <n> "a line"    the Producer's answer to one of the Systems Analyst's thoughts
    python3 -I orchestration/request_desk.py <task> summary               the block that ends every status entry

Teams: ctp, research, squad, analyst. "send" uses the team the crew named unless the Producer names another.
Written by the desk: work/<task>/packets/fact_finding_request.md and requests_now.md (for people to read),
work/<task>/packets/requests_log.jsonl (what was done, one line each, only ever added to), work/<task>/packets/sheets/.
"""
import argparse
import json
import os
import pathlib
import re
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import crew_records as cr  # noqa: E402

FF = pathlib.Path("/mnt/c/src/Rep-One/fact_finders")
TEAMS = {"ctp": "the Critical Thinking Pipeline", "research": "the research team", "squad": "the reader squad",
         "analyst": "the Systems Analyst"}
LEAD = "From the lead: any requests for a fact-finding team MUST result in the launch of at least one fact-finding team."
ASK = re.compile(r"FACT-FINDERS:[\s*`]*(.+)")
NOTHING = re.compile(r"^(none\b(?! of\b)|no\b(?! (?:report|answer|one|source)s?\b)|not (requested|needed|raised)|nothing\b|n/?a\b)", re.I)
MINE = "## From the Producer"
EMPTY = "(Write here: the situation, the lead's words, and where to look.)"
QUESTIONS = "sys_analyst_failure_Qs.md"
AGAIN = (30, 120)   # minutes after asking at which a request is brought up again, if nothing new has happened to bring it up sooner


def packets(task):
    return cr.ROOT / "work" / task / "packets"


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def events(task):
    out = []
    try:
        for line in (packets(task) / "requests_log.jsonl").read_text(encoding="utf-8").splitlines():
            try:
                out.append(json.loads(line))
            except ValueError:
                continue          # one damaged line never hides the rest
    except OSError:
        pass
    return out


def record(task, rid, event, **more):
    packets(task).mkdir(parents=True, exist_ok=True)
    with open(packets(task) / "requests_log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"t": time.time(), "id": rid, "event": event, **more}, ensure_ascii=False) + "\n")


def team_of(text):
    """The first team a request names, or None."""
    head = text[:160].lower()
    marks = {"ctp": r"\bctp\b|critical thinking", "research": r"\bresearch\b", "squad": r"reader squad|\bsquad\b",
             "analyst": r"systems analyst"}
    found = {t: m.start() for t, p in marks.items() if (m := re.search(p, head))}
    return min(found, key=found.get) if found else None


def asked_in(job):
    """The requests in one reply, as (team, words). A line that says none is not one."""
    first, inside = [], []
    helper = any(w in job["label"] for w in ("-inquiry-", "-analyst-", "-consult-"))
    for line in job["reply"].splitlines():
        found = ASK.search(line)
        if not found:
            continue
        words = found[1].strip().strip("*`").strip()
        if not words or NOTHING.match(words):
            continue
        at_start = not re.search(r"\w", line[:found.start()])
        if at_start:
            first.append((team_of(words), words))
        elif not helper:          # an analyst writing about requests is not asking for one
            inside.append((team_of(words), words))
    named = {team for team, _ in first}
    return first + [(t, w) for t, w in inside if t not in named]


def rows(task, jobs=None):
    """Every request, oldest first, with what has happened to it. The analysts' own requests are here too."""
    jobs = cr.jobs(task, helpers=True) if jobs is None else jobs
    done, out = {}, []
    for e in events(task):
        done.setdefault(e.get("id"), []).append(e)
    briefs = [(p.stat().st_mtime, p) for p in (cr.ROOT / "work" / task / "briefs").glob("*.md")]
    for job, rid, team, words in asking(jobs):
        mine = done.get(rid, [])
        last = {e["event"]: e for e in mine}
        row = {"id": rid, "job": job, "team": team, "words": words, "piece": job["piece"], "asked": job["ended"],
               "pushes": [e for e in mine if e["event"] == "pushed"], "state": "ASKED", "note": "", "at": job["ended"]}
        if "sent" in last:
            row.update(state="SENT", at=last["sent"]["t"], team=last["sent"].get("team", team))
        if "report" in last and last["report"]["t"] >= row["at"]:
            row.update(state="ANSWER IN", at=last["report"]["t"], note=last["report"].get("file", ""))
            name = pathlib.Path(row["note"]).name
            used = [p for t, p in briefs if name and t > row["at"] and name in p.read_text(encoding="utf-8", errors="replace")]
            if used:
                row.update(state="USED", at=used[0].stat().st_mtime, note=f"{row['note']}, in the brief {used[0].stem}")
        if "failed" in last and last["failed"]["t"] >= row["at"] and row["state"] == "SENT":
            row.update(state="ASKED", note="the team was started and brought nothing back: " + last["failed"].get("why", ""))
        if "answered" in last and last["answered"]["t"] >= row["at"]:
            row.update(state="ANSWERED BY THE PRODUCER", at=last["answered"]["t"], note=last["answered"].get("why", ""))
        row["since"] = [j for j in jobs if row["piece"] and j["piece"] == row["piece"] and j["began"] > (row["asked"] or 0)]
        out.append(row)
    return out


def asking(jobs):
    """What each job asked for: its own FACT-FINDERS lines, and the CTP when it sent a piece back for the first time, or for the third."""
    noes = {}
    for job in jobs:
        if job["agent"] in cr.HELPERS:   # a helper asks the agent it works for, who asks the desk
            continue
        for n, (team, words) in enumerate(asked_in(job), 1):
            yield job, f"{job['short']}.{n}", team, words
        if job["review"] and job["review"][0].lower() == "reject":
            piece = job["piece"] or job["short"]
            noes[piece] = noes.get(piece, 0) + 1
            if noes[piece] in (1, 3):
                yield job, f"{job['short']}.no", "ctp", (f"{job['short']} sent {piece} back: \"{job['review'][1].strip()[:300]}\" Is this what matters "
                                                         "about it, for what the lead wanted and for the person who will play it?")


def command(task, rid, what="send"):
    return (f"wsl -d Ubuntu -u matth -- python3 -I {cr.ROOT}/orchestration/request_desk.py {task} {what} {rid}")


def since_text(row):
    """What has happened on the piece since the question was asked: the reason to look at it again."""
    ended = [j for j in row["since"] if j["state"] != "running"]
    going = [j for j in row["since"] if j["state"] == "running"]
    parts = []
    if ended:
        parts.append(f"Since then, {len(ended)} more job{'s' if len(ended) > 1 else ''} on {row['piece']} ended: "
                     + "; ".join(f"{j['short']} ({cr.how(j)})" for j in ended[-4:]) + ".")
    if going:
        parts.append("Working on it now without the answer: " + ", ".join(j["short"] for j in going) + ".")
    return " ".join(parts)


def message(task, row, now):
    """One request, asked the way a colleague would ask: one task, plainly, with everything needed to do it."""
    who = row["job"]["agent"].removeprefix("development-").replace("-", " ")
    team = TEAMS.get(row["team"], "one of the teams")
    no = row["id"].endswith(".no")
    lines = [LEAD, f"Will you ask {team} about this? ({row['id']}" + (f", on {row['piece']}" if row["piece"] else "") + ")",
             f"The {who} needs to know: {row['words']}"]
    if row["pushes"]:
        lines.append(f"They asked at {cr.clock(row['asked'])} Eastern, {cr.ago(now - row['asked'])} ago.")
    lines += [t for t in (since_text(row), row["note"]) if t]
    if no:
        lines.append("Those three answers are all that the fix waits for. The CTP works beside it, and nothing waits for the CTP. "
                     "Nothing goes back to the maker until the Systems Analyst has answered its three questions about this rejection: "
                     f"{command(task, row['id'], 'rejected')}")
    lines += [f"Write your part of its sheet first, under \"{MINE.strip('# ')}\": {sheet(task, row)}",
              f"Then send it: {command(task, row['id'])}" + ("" if row["team"] else " <ctp|research|squad|analyst>")]
    return "\n".join(lines)


def due(row, now, via):
    """`via` is the way it reaches the Producer: what was shown in one place never counts as told in another. Is it time to bring this one up? Once at first, then when something new has happened, or as time goes by."""
    if row["state"] != "ASKED":
        return False
    pushes = [e for e in row["pushes"] if e.get("via") == via]
    if not pushes:
        return True
    last = pushes[-1]
    if len([j for j in row["since"] if j["state"] != "running"]) + len(row["since"]) > last.get("since", 0):
        return True
    waited = (now - row["asked"]) / 60
    return sum(m <= waited for m in AGAIN) > sum(m <= (last["t"] - row["asked"]) / 60 for m in AGAIN)


def next_message(task, since=0, via="watch"):
    """The one message that matters most now, as (text, event to record), or None."""
    now, jobs = time.time(), cr.jobs(task, helpers=True)
    todo = rows(task, jobs)
    for row in todo:
        if row["asked"] and row["asked"] >= since and due(row, now, via):
            seen = len([j for j in row["since"] if j["state"] != "running"]) + len(row["since"])
            return message(task, row, now), (row["id"], "pushed", {"since": seen})
    told = {(e.get("id"), e["event"]) for e in events(task) if e.get("via") == via}
    for row in todo:
        if (row["asked"] or 0) < since:
            continue
        if row["state"] == "SENT" and now - row["at"] > 45 * 60 and (row["id"], "late") not in told:
            return (f"Will you look in on this one? ({row['id']})\n{TEAMS.get(row['team'], 'The team')} was sent at {cr.clock(row['at'])} Eastern "
                    f"and nothing has come back. It may still be running."), (row["id"], "late", {})
        if row["state"] == "ANSWER IN" and now - row["at"] > 45 * 60 and (row["id"], "unused") not in told:
            return (f"There is an answer ready to use ({row['id']}).\nIt came in at {cr.clock(row['at'])} Eastern: {row['note']}. "
                    f"A line for the next brief on {row['piece'] or 'that piece'}:\n{receipt(row)}"), (row["id"], "unused", {})
    return second_opinion(task, jobs, todo, told)


def second_opinion(task, jobs, todo, told):
    """Every rejection is told, with the command for the Systems Analyst's answers. The first and the third also ask for the CTP (asking)."""
    for piece in {j["piece"] for j in jobs if j["piece"]}:
        noes = [j for j in jobs if j["piece"] == piece and j["review"] and j["review"][0].lower() == "reject"]
        # Only a team that was really sent counts as asking the fact-finders; the Producer's own answer does not.
        asks = [r["at"] for r in todo if r["piece"] == piece and r["team"] in ("ctp", "research", "squad")
                and r["state"] in ("SENT", "ANSWER IN", "USED")]
        after = [j for j in noes if not asks or j["ended"] > max(asks)]
        if len(noes) in (1, 3):
            continue                      # these come as requests for the CTP
        put_off = len(noes) >= 5 or (len(asks) >= 2 and after)      # the lead's rule: after two consults, or five in all
        if noes and (piece, f"noes-{len(noes)}") not in told:
            text = (f"{LEAD}\n{piece} has come back from review {len(noes)} times, {len(after)} of them since the teams last looked. "
                    "Nothing goes back to the maker until the Systems Analyst has answered its three questions about this rejection: "
                    f"{command(task, noes[-1]['short'] + '.no', 'rejected')}\n" + "\n".join(f"- {j['short']}: {j['review'][1].strip()[:250]}" for j in after[-3:]))
            if put_off:
                text += "\nBy the lead's rule it can be put off now, with a line in the work order saying why."
            return text, (piece, f"noes-{len(noes)}", {})
    return None


def receipt(row):
    """A ready line for the next brief on the piece, so the crew hears what became of its question."""
    start = f"You asked ({row['id']}): {row['words'][:220]}"
    end = {"ASKED": "It has been read and not sent yet.", "SENT": f"It went to {TEAMS.get(row['team'], 'a team')} at {cr.clock(row['at'])} and is being worked on.",
           "ANSWER IN": f"The answer is in `{row['note']}`. Read it before you start.",
           "USED": f"The answer is in `{row['note'].split(',')[0]}`.", "ANSWERED BY THE PRODUCER": f"The Producer's answer: {row['note']}"}
    return f"- {start} **{end[row['state']]}**"


def render(task):
    """The readable list. It is written fresh from the records, so it is never out of step with them."""
    todo = rows(task)
    lines = [f"# What the crew asked the fact-finders, {task}", "",
             f"Written by the request desk at {cr.clock(time.time(), True)} Eastern from the crew's own replies. Do not edit it: "
             "use the desk's commands. Times are US Eastern.", "",
             "| Asked | Id | Piece | Team | In the crew's words | Where it stands |", "|---|---|---|---|---|---|"]
    clean = lambda t: " ".join(str(t).replace("|", "/").split())
    for r in todo:
        lines.append(f"| {cr.clock(r['asked'], True)} | {r['id']} | {r['piece'] or ''} | {r['team'] or 'not named'} | {clean(r['words'])[:500]} | "
                     f"{r['state']}, {cr.clock(r['at'], True)}{'. ' + clean(r['note'])[:300] if r['note'] else ''} |")
    write(packets(task) / "fact_finding_request.md", "\n".join(lines + ([] if todo else ["", "Nobody has asked yet."])) + "\n")
    write(packets(task) / "requests_now.md", summary(task, todo) + "\n")


def summary(task, todo=None):
    todo = rows(task) if todo is None else todo
    now = time.time()
    lines = ["**What the crew asked for:**"]
    open_ones = [r for r in todo if r["state"] in ("ASKED", "SENT", "ANSWER IN")]
    rest = [r for r in todo if r not in open_ones][-6:]
    for r in open_ones + rest:
        about = next((e["about"] for e in reversed(events(task)) if e.get("id") == r["id"] and e.get("about")), r["words"][:260])
        lines.append(f"- {r['piece'] or r['job']['short']}, {cr.clock(r['asked'])}: {about} "
                     + {"ASKED": f"Not sent yet, {cr.ago(now - r['asked'])}.", "SENT": f"Sent at {cr.clock(r['at'])}, no answer yet.",
                        "ANSWER IN": f"Answered at {cr.clock(r['at'])}, not used yet.", "USED": "Answered, and used in the next job.",
                        "ANSWERED BY THE PRODUCER": f"The Producer answered it: {r['note']}"}[r["state"]])
    if not todo:
        lines.append("- Nothing so far.")
    return "\n".join(lines)


def waiting(task):
    asked = [r for r in rows(task) if r["state"] == "ASKED"]
    if not asked:
        return "Desk: no request is waiting."
    return (f"Desk: {len(asked)} request{'s' if len(asked) > 1 else ''} waiting for the Producer: "
            + "; ".join(f"{r['id']} ({r['piece'] or 'no piece'}, {cr.ago(time.time() - r['asked'])})" for r in asked))


def find(task, rid):
    for r in rows(task):
        if r["id"] == rid:
            return r
    sys.exit(f"there is no request {rid}; see: request_desk.py {task} list")


def game():
    """The project folder the crew is set to work in now (unreal_project.conf)."""
    conf = dict(line.split("=", 1) for line in (cr.ROOT / "orchestration/unreal_project.conf").read_text(encoding="utf-8").splitlines()
                if "=" in line and not line.startswith("#"))
    return "/mnt/" + conf["REPO_WIN"][0].lower() + conf["REPO_WIN"][2:].replace("\\", "/") + "/" + conf["PROJECT_REL"]


def ask_analyst(label, piece, text, limit):
    """One short question to the Systems Analyst, and its answer ("" if it gave none)."""
    task = label.split("-", 1)[0]
    brief = cr.ROOT / "work" / task / "briefs" / f"{label}.md"
    write(brief, (f"piece: {piece}\n\n" if piece else "") + text)
    subprocess.run(["bash", "orchestration/invoke_agent.sh", "development-development-systems-analyst",
                    str(brief.relative_to(cr.ROOT)), label, "--timeout", str(limit)], cwd=cr.ROOT,
                   env=dict(os.environ, DD_TASK_PREFIX=f"{task}-"), capture_output=True, text=True)
    logs = sorted(cr.LOGS.glob(f"{label}__*.json"), key=lambda p: p.stat().st_mtime)
    return cr.reply_of(logs[-1]).strip() if logs else ""


def rejected(task, rid):
    """The three short questions the Systems Analyst answers about every rejection, before anything goes back to the maker."""
    short = rid.removesuffix(".no")
    job = next((j for j in cr.jobs(task) if j["short"] == short and j["review"]), None) or sys.exit(f"{short} is not a finished review")
    text = ask_analyst(f"{task}-inquiry-systems-sendback-{short.replace('.', '-')}", job["piece"],
                       f"{short} rejected {job['piece'] or 'a piece'}: {job['review'][1].strip()}\n\nIts whole reply: {job['log']}\n"
                       f"The order the maker had is among {cr.ROOT}/work/{task}/briefs/. The lead's own words: {cr.ROOT}/producer_talk.md\n\n"
                       f"Answer the questions in {cr.ROOT}/{QUESTIONS}, a line or two each. The Producer is waiting for them.\n", 420)
    if not text:
        sys.exit("The Systems Analyst brought no answer back. Run this once more.")
    out = cr.ROOT / "work" / task / "analysis" / f"sendback-{short}.md"
    write(out, text + "\n")
    print(f"{text}\n\nSaved as {out.relative_to(cr.ROOT)}", flush=True)


def sheet_path(task, rid):
    return packets(task) / "sheets" / f"{rid}.md"


def sheet(task, row):
    """What the team gets. The Producer may edit it before sending; an edited sheet is kept."""
    path = sheet_path(task, row["id"])
    if path.is_file():
        return path
    job, base = row["job"], cr.ROOT
    same = [j for j in cr.jobs(task) if j["piece"] and j["piece"] == row["piece"]]
    lines = [f"# {row['words'][:120]}", "", "Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.", "",
             MINE, "", EMPTY, "",
             "## What the crew needs to know, in its own words", "", row["words"], "",
             "This question may itself be the wrong one. Question it as you would anything else here.", "",
             (f"The request desk asks this, by the lead's rule, because the {job['agent'].removeprefix('development-').replace('-', ' ')} sent the piece back. "
              if row["id"].endswith(".no") else "") + f"It comes from the {job['agent'].removeprefix('development-').replace('-', ' ')} of a small team building Delve Deeper, "
             f"a first-person dungeon game in Unreal Engine 5.8, when the job {job['short']} ended at {cr.clock(row['asked'], True)}.", "",
             "## What it is for", "", "The answer goes into the next brief for this piece of the game. Say what is known and from where, "
             "what is only likely, and what nobody could find out.", "", "## Files to read", "",
             f"- The brief of the job that asked: {base}/work/{task}/briefs/{job['label']}.md", f"- Its whole reply: {job['log']}",
             f"- The game design document: {base}/08_Final_GDD_Extracted.txt",
             f"- The lead's own words, newest last: {base}/producer_talk.md",
             f"- The game's code: {game()}/Source/DelveDeeperTest/"]
    if same:
        lines += ["", f"## What has been tried on this piece ({row['piece']})", ""]
        lines += [f"- {cr.clock(j['ended'] or j['began'], True)}, {j['short']}: {cr.how(j)}. Its reply: {j['log']}" for j in same[-12:]]
    write(path, "\n".join(lines) + "\n")
    return path


def send(task, rid, team, about):
    row = find(task, rid)
    team = team or row["team"]
    if team not in TEAMS:
        sys.exit("name the team: ctp, research, squad or analyst")
    paper = sheet(task, row)
    if EMPTY in paper.read_text(encoding="utf-8") or not paper.read_text(encoding="utf-8").split(MINE, 1)[-1].split("\n## ", 1)[0].strip():
        sys.exit(f"Write your part first: the situation, the lead's words, and where to look, under \"{MINE.strip('# ')}\" in {paper}. Then send it again.")
    out = cr.ROOT / "work" / task / "fact_finding" / f"{rid}-{team}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    record(task, rid, "sent", team=team, about=about or "")
    print(f"{TEAMS[team]} started on {rid} at {cr.clock(time.time())} Eastern", flush=True)
    text = ""
    try:
        if team == "ctp":
            text = subprocess.run(["python3", "-I", str(FF / "critical_thinking_pipeline/run_ctp.py"), str(paper)],
                                  capture_output=True, text=True).stdout
            text = "" if "THE MANAGER DID NOT WRITE A REPORT" in text or not text.startswith("Run folder:") else text
        elif team == "analyst":
            text = ask_analyst(f"{task}-inquiry-systems-{rid.replace('.', '-')}", row["piece"], paper.read_text(encoding="utf-8"), 1500)
        elif team == "research":
            text = research(task, rid, paper)
        else:
            files = [f for f in re.findall(r"^- text: (\S+)$", paper.read_text(encoding="utf-8"), re.M) if pathlib.Path(f).is_file()]
            if not files:
                raise RuntimeError("add the files to read to the sheet, one a line, as '- text: <path>'")
            text = subprocess.run(["python3", "-I", str(FF / "reader_squad/run_squad.py"), str(paper), *files],
                                  capture_output=True, text=True).stdout
    except Exception as error:                      # whatever goes wrong, the request goes back to waiting and is said out loud
        record(task, rid, "failed", why=str(error)[:300])
        sys.exit(f"{rid} was not answered: {error}")
    if not text.strip():
        record(task, rid, "failed", why="no report was written")
        sys.exit(f"{rid} was not answered: the team wrote no report")
    text = text.strip()
    write(out, text + "\n")
    if team != "analyst":              # the lead's order of thinking: the team, then the Systems Analyst, then the Producer
        means = ask_analyst(f"{task}-inquiry-systems-read-{rid.replace('.', '-')}", row["piece"],
                            f"{TEAMS[team]} has reported on {rid}. Read the report: {out}\nWhat the team was given: {paper}\n\nTell the Producer in one "
                            "to three lines what it means for the work. If the request or the report asks whether we need something at all, add one line: "
                            "NEED: <the thing> | <who should own the answer> | <your answer>\n", 600)
        needs = re.findall(r"^\W*NEED:\s*(.+)$", means, re.M)
        if needs:
            kept = cr.ROOT / "work" / task / "analysis" / "open_questions.md"
            kept.parent.mkdir(parents=True, exist_ok=True)
            with open(kept, "a", encoding="utf-8") as f:
                f.writelines(f"- [{'x' if n.count('|') >= 2 and n.rsplit('|', 1)[1].strip() else ' '}] {row['piece'] or 'no piece'}: do we need this at all? {n}\n" for n in needs)
        text = f"What it means, from the Systems Analyst:\n{means or '(it gave no answer; read the report yourself)'}\n\n{text}"
        write(out, text + "\n")
    record(task, rid, "report", file=out.relative_to(cr.ROOT).as_posix())
    render(task)
    print(f"{text}\n\nSaved as {out.relative_to(cr.ROOT)}. A line for the next brief:\n{receipt(find(task, rid))}", flush=True)


def research(task, rid, paper):
    """A small research team: four researchers and their reviewer. For a full nine, the Producer writes the folder himself."""
    stamp = time.strftime("%H%M%S")
    folder = cr.ROOT / "work" / task / "fact_finding" / "research" / f"{rid}-{stamp}"
    given = paper.read_text(encoding="utf-8")
    question = given.split("## What the crew needs to know, in its own words", 1)[-1].split("\n## ", 1)[0].split("This question may itself", 1)[0].strip()
    web = "\n\nYou are helping a small team that builds a game in Unreal Engine 5.8. They need to know:\n\n" + public(question) + "\n\nYour one question: "
    write(folder / "q1.web.md", "Find this out on the web." + web + "what do the official documentation and the engine's own notes say?\n")
    write(folder / "q2.web.md", "Find this out on the web." + web + "how have other people solved this, and what did they find does not work?\n")
    write(folder / "q3.web.md", "Find this out on the web." + web + "what other way is there to reach the same goal, and what are its limits?\n")
    write(folder / "q4.data.md", given + "\n\nYour one question: what do our own files, code and earlier replies already say about this?\n")
    write(folder / "review.md", f"{given}\n\nRead every note in {folder}/ (n1.md to n4.md), and name any that is missing. Open the source yourself where two notes "
          "disagree or where a finding decides the answer. Throw out what no source carries. Write the report, at most 700 words: the answer first, then the "
          "findings with their sources, where the notes disagreed, and what nobody could find. This replaces the 350-word limit in your own note.\n")
    subprocess.run(["bash", str(FF / "research_team/run.sh"), str(folder)], capture_output=True, text=True)
    report = folder / "report.md"
    return report.read_text(encoding="utf-8", errors="replace") if report.is_file() else ""


def public(text):
    """What may go into an outside search: no file paths, no project or character names, no code of ours."""
    text = re.sub(r"`[^`]*`|(?:/|[A-Za-z]:\\)\S+|\S+\.(?:cpp|h|py|json|md|png|glb)\b", "(our file)", text)
    text = re.sub(r"\bDD[A-Z]\w+(?:::\w+)?|\bT\d{3}\S*|Delve Deeper|DelveDeeper\w*", "(ours)", text)
    return text


def notes_since(task, seen):
    """Lines the launcher or a lane left for the Producer since the last look."""
    path = packets(task) / "producer_notes.md"
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return [], seen
    return lines[seen:], len(lines)


def thoughts(task):
    """The Systems Analyst's thoughts for the Producer, one a line: "- the thought". It adds them; answers go under them."""
    path = cr.ROOT / "work" / task / "analysis" / "thoughts.md"
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines() if path.is_file() else []
    return path, lines, [i for i, line in enumerate(lines) if line.startswith("- ")]


def reply(task, n, line):
    path, lines, at = thoughts(task)
    if not 1 <= n <= len(at):
        sys.exit(f"there is no thought {n}; there are {len(at)}")
    lines.insert(at[n - 1] + 1, f"  The Producer, {cr.clock(time.time())}: {line}")
    write(path, "\n".join(lines) + "\n")
    with open(packets(task) / "thought_replies.jsonl", "a", encoding="utf-8") as f:      # for the crew chat
        f.write(json.dumps({"t": time.time(), "line": line}, ensure_ascii=False) + "\n")
    print(f"Written under thought {n} in {path}")


def still_open(task, piece):
    path = cr.ROOT / "work" / task / "analysis" / "open_questions.md"
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines() if path.is_file() else []
    return [line[6:] for line in lines if line.startswith("- [ ]") and piece and piece in line]


def watch(task, every):
    """Beside the work. Each message is printed on its own; nothing waits for this."""
    begun = time.time()
    kept = cr.ROOT / "work" / task / "analysis" / "request_desk_state.json"
    try:      # what ended or was noted while the desk was off is told when it is back
        old = json.loads(kept.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        old = {"notes": len(notes_since(task, 0)[0]), "t": begun}
    seen, heard = old["notes"], old.get("thoughts", 0)
    ended = {j["live"].name for j in cr.jobs(task) if j["state"] != "running" and j["ended"] <= old["t"]}
    print(f"The request desk is watching {task} since {cr.clock(begun)} Eastern. {waiting(task)}", flush=True)
    while True:
        try:
            looked = time.time()
            found = next_message(task)
            if found:
                text, (rid, event, more) = found
                record(task, rid, event, via="watch", **more)
                print(text, flush=True)
            fresh, seen = notes_since(task, seen)
            for line in fresh:
                if line.strip():
                    print("NOTE: " + line.strip(), flush=True)
            for job in cr.jobs(task):
                if job["state"] != "running" and job["live"].name not in ended:
                    ended.add(job["live"].name)
                    print(f"JOB ENDED: {job['short']} on {job['piece'] or 'no named piece'}: {cr.how(job)}. Its reply: {job['log']}", flush=True)
                    if job["review"] and job["review"][0].lower() == "approve":
                        for q in still_open(task, job["piece"]):
                            print(f"STILL OPEN on {job['piece']}, to answer in a line before it closes: {q}", flush=True)
            _, lines, at = thoughts(task)
            for n in range(heard + 1, len(at) + 1):
                print(f"THOUGHT from the Systems Analyst: {lines[at[n - 1]][2:]}\nAnswer in a line; no work waits on it: "
                      f"{command(task, n, 'reply')} \"your line\"", flush=True)
            heard = max(heard, len(at))
            render(task)
            write(kept, json.dumps({"notes": seen, "t": looked, "thoughts": heard}))
            write(cr.ROOT / "work" / task / "analysis" / "request_desk_seen.txt", f"{time.time()}\n")
            time.sleep(3 if found else every)
        except KeyboardInterrupt:
            return
        except Exception as error:                  # a friend does not walk off over one bad file
            print(f"NOTE: the desk tripped over something and is carrying on: {type(error).__name__}: {error}", flush=True)
            time.sleep(every)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("task")
    ap.add_argument("what", choices=["watch", "wait", "waiting", "list", "show", "send", "answered", "rejected", "reply", "summary"])
    ap.add_argument("id", nargs="?")
    ap.add_argument("more", nargs="?", help="the team for send, the reason for answered")
    ap.add_argument("--about", help="one plain line for the lead on what the request is about")
    ap.add_argument("--for", dest="limit", type=int, default=3300)
    ap.add_argument("--every", type=int, default=15)
    a = ap.parse_args()
    if a.what in ("show", "send", "answered", "rejected", "reply") and not a.id:
        ap.error("name the request")
    if a.what == "watch":
        watch(a.task, a.every)
    elif a.what == "wait":
        end = time.time() + a.limit
        seen = len(notes_since(a.task, 0)[0])
        while time.time() < end:
            fresh, seen = notes_since(a.task, seen)
            if any(line.strip() for line in fresh):
                print("\n".join("NOTE: " + line.strip() for line in fresh if line.strip()))
                return
            found = next_message(a.task, via="wait")
            if found:
                text, (rid, event, more) = found
                record(a.task, rid, event, via="wait", **more)
                print(text)
                return
            time.sleep(a.every)
        print("Nothing new. " + waiting(a.task))
    elif a.what == "waiting":
        print(waiting(a.task))
    elif a.what == "list":
        render(a.task)
        print((packets(a.task) / "fact_finding_request.md").read_text(encoding="utf-8"))
    elif a.what == "show":
        path = sheet(a.task, find(a.task, a.id))
        print(f"{path}\n\n{path.read_text(encoding='utf-8')}")
    elif a.what == "send":
        send(a.task, a.id, a.more, a.about)
    elif a.what == "rejected":
        rejected(a.task, a.id)
    elif a.what == "reply":
        reply(a.task, int(a.id), a.more or ap.error("write the line"))
    elif a.what == "answered":
        if not a.more:
            ap.error("say why, in one line")
        if find(a.task, a.id)["state"] == "ASKED":
            sys.exit(f"{LEAD} No team has gone out on {a.id} yet. Send one: {command(a.task, a.id)}")
        record(a.task, a.id, "answered", why=a.more, about=a.about or "")
        render(a.task)
        print(receipt(find(a.task, a.id)))
    else:
        print(summary(a.task))


if __name__ == "__main__":
    main()
