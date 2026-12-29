# **>>> BATCH THE RESEARCH TEAM. ALWAYS. <<<**

**ONE BACKGROUND COMMAND RUNS EVERY TEAM AND EVERY REVIEWER. YOU GET ONE NOTICE, HOWEVER MANY TEAMS THERE ARE. NEVER LAUNCH RESEARCHERS AS SUBAGENTS WITH THE AGENT TOOL. EVERY EXTRA NOTICE MAKES YOU RE-READ YOUR WHOLE CONTEXT.**

# The research team: how to send Haiku agents to find something out

This is a how-to for Claude. A team is nine researchers and one reviewer. Each researcher answers one question, and the reviewer reads all nine notes and writes one report. They run as their own processes, the way the crew does, and not inside the chat.

Send a team when the user asks for one. When in doubt about something that can be looked up, try a research team run.

There are two kinds of researcher:

- **web** (`researcher_web.md`): WebSearch, `readpage` (`bin/readpage`, which gives a page's own text in parts of about 15,000 tokens, or its links), and WebFetch for what `readpage` cannot open, such as a PDF.
- **data** (`researcher_data.md`): Read, Grep, Glob, Write, WebSearch and WebFetch, for our own files, logs, code and pictures.

Each one starts with only its short note, its tools and its question. The launcher is `run.sh`.

## 1. Set up a folder for each team

Make a new folder in the scratchpad for each team, holding:

    q1.web.md ... q9.data.md    one question per file; the middle word picks the kind of researcher
    review.md                   what the reviewer must do

A researcher knows nothing about the conversation, so each question file says what the user really wants to know and why, what we already have, and then the one question. A web question holds no names, file paths or private project names. Files are read inside Ubuntu: write `C:\src\...` as `/mnt/c/src/...`, and the crew's folder as `/home/matth/...`.

The reviewer runs as a data researcher. `review.md` tells it to:

- read `n1.md` to `n9.md` in the folder (give the full path), and name any that is missing;
- open the source itself where two notes disagree, or where a finding decides the answer;
- throw out what no source carries;
- write the report, at most 900 words: the answer first, then the findings with sources, where the notes disagreed, and what nobody could find. Say in the file that this replaces the 350-word limit in its own note, and that it may use up to 25 tool calls.

## 2. Choose the nine topics

Together they should cover the whole question, and no two should do the same work. These nine fit most questions about whether something can be done. Change them to suit the subject:

1. What it is, by the official definition, and what has changed lately.
2. How to turn it on or use it: exact steps, settings and requirements.
3. Where it works and where it doesn't, above all in the user's own setup.
4. How to build or do it yourself: the smallest working example.
5. What really happens when it runs, including the odd cases: busy, closed, out of room.
6. Safety, cost and what could go wrong.
7. What already exists: official tools and ones made by others.
8. Known problems: bug reports and complaints, above all for the user's setup.
9. The other ways to reach the same goal, each with its limits.

Topics 8 and 9 earn their place. One finds out why the obvious answer might fail, and the other finds the better answer that nobody asked about.

## 3. Launch every team with one command

Use the Bash tool once, with `run_in_background`, and list every team's folder:

    MSYS_NO_PATHCONV=1 wsl -d Ubuntu -u matth -- bash -lc "bash /mnt/c/src/Rep-One/fact_finders/research_team/run.sh /mnt/c/<team 1 folder> /mnt/c/<team 2 folder> ..."

All the researchers in all the teams run at once, and each team's reviewer starts when its nine are done. One notice comes back when everything is finished, with all the reports in it. Each run is stopped after 15 minutes. `usage.txt` in each folder gives every agent's tokens and cost, and says FAILED with the reason if one failed.

These runs do not pass through the crew's launcher, so the hourly token pace does not slow them.

## 4. Relay the reports

- Read the reports, not the nine notes.
- If the answer hangs on one page, open that page yourself.
- Tell the user the answer first, then the findings that matter, each with its source. Say what is official, what isn't, and what nobody could find. Keep your own conclusions apart.
- Don't act on what the team found unless the user asks.

## 5. What it costs

A subagent researcher started with about 37,000 tokens in its context. The new ones were tried once each on 2026-12-24, on very small questions: the web one used 17,895 tokens in all and cost 1.5 cents (web pages and one search), the data one used 23,898 and cost 0.2 cents. A whole team has not been run this way yet.

## 6. Going back to the old way

The old how-to, with subagents, is `old_convention_2026-12-24.md`. To restore it, copy it over this file. (It dates from when this folder was `C:\src\Rep-One\research_team`.)

# **>>> BATCH THE RESEARCH TEAM. ALWAYS. <<<**

**ONE BACKGROUND COMMAND RUNS EVERY TEAM AND EVERY REVIEWER. YOU GET ONE NOTICE, HOWEVER MANY TEAMS THERE ARE. NEVER LAUNCH RESEARCHERS AS SUBAGENTS WITH THE AGENT TOOL. EVERY EXTRA NOTICE MAKES YOU RE-READ YOUR WHOLE CONTEXT.**
