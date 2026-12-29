# Delve Deeper: freeform agent crew (a7)

A fork of `crew/a6_review_loop` with the program (`run_pipeline.py`) removed.

Read `CLAUDE.md` first (the rules for the chat session and for the agents), then `FORK_NOTE.md` (what changed and what is still open).

To start work, the chat session writes the user's words to `producer_talk.md` and, when told, starts the Producer with `orchestration/invoke_agent.sh`. Everything else follows from the Producer's role file in `agent_design/development_candidates/development-producer.md`.
