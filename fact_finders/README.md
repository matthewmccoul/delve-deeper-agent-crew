# The fact-finders

Three teams of cheap Haiku agents that find things out, so nobody has to guess. Each has its own folder here.

| Team | Use it when | Folder | How to run it |
|---|---|---|---|
| **The research team** | something can be looked up, on the web or in our own files | `research_team/` | `research_team/research_team.md` |
| **The reader squad** | the job is something like this: text needs close scrutiny; there is a set of many files, or several large files at once; the files would push an agent's context to compaction too fast, and risk losing important data from before the compaction, over a simple question; or something is too long for one agent to read, such as a log, a book or a big document (a context of a million tokens or more may be possible, but trying to fill it is not a good idea). It also saves money: the squad gets the answers once and passes on only the answers, so the full text isn't carried around and charged for on every turn | `reader_squad/` | below |
| **The Critical Thinking Pipeline (CTP)** | a problem or a decision needs to be questioned from every side, above all when nobody is sure what the right question is | `critical_thinking_pipeline/` | below |

The Dev Theatre is not in this folder. It watches the crew's work as it happens, and it is the bridge between the work and these teams. The Development Systems Analyst is the one to consult over what they bring back.

**A claim that something doesn't matter needs defending, otherwise, mistakes become catastrophes. We are smarter together.**

## Asking for a team

Crew agents can't start these teams. They ask the Producer, with a line in ISSUES: `FACT-FINDERS: <team> - <what we need to know, and why>`. The crew's Producer puts the requests in `work/<task>/packets/fact_finding_request.md`, and the chat session launches them. The reports go in `work/<task>/fact_finding/`.

Whatever you hand to a team gives its times in US Eastern only. Where it points the team to a record that uses UTC, say so in one line: "These use UTC, which is five hours ahead of Eastern."

## Launching them (the chat session)

One background command for each batch, with Bash's `run_in_background`. One notice comes back, with every report in it. Never use the Agent tool for these.

The research team: see `research_team/research_team.md`.

The reader squad. The job file says what the text is and what to make from it. The launcher cuts the text into parts of about 15,000 tokens and gives each reader up to three:

    MSYS_NO_PATHCONV=1 wsl -d Ubuntu -u matth -- python3 -I /mnt/c/src/Rep-One/fact_finders/reader_squad/run_squad.py /mnt/c/<job file> /mnt/c/<text file> [more text files]

The CTP. The file says what to think about, what we know, and which files to read:

    MSYS_NO_PATHCONV=1 wsl -d Ubuntu -u matth -- python3 -I /mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/run_ctp.py /mnt/c/<file>

To run several at once, put the commands in one script, each ending in `&`, with `wait` on the last line, and run that script as the one background command.

The reader squad and the CTP save each run in their own `runs/` folder, named by its start time in Eastern.
