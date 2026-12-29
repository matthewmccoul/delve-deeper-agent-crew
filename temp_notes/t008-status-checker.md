task: T008
agents: development-status-checker
---
Where to find what your brief does not carry, for this task only. From the Producer, December 25, 12:00 PM Eastern.

- Reviewers' verdicts: the lanes, `work/T008/lanes/*.md`. A finished review's line ends in "approved" or "rejected" with the time and the reason. The Critic's three rounds on the talking rules are in `work/T008/critic/`; the third, approved at 11:18 AM, is `talk_round3.md`.
- Where each piece stands: `work_order.md`, in the crew folder.
- The turns for the editor: `take_turn` in `orchestration/unreal_common.sh`, which `unreal_build.sh` and `unreal_test.sh` both load. One has the editor and the others wait, up to 60 minutes, a build before a test. Several tests waiting at once is normal.
- `producer-continue.md` and `producer-approved.md` belong to the old Producer loop and do not exist here. The crew's decisions are in `work/T008/packets/crew-decisions.md` and under "Decided for you" in the status entries.
- A run that is "started" in a lane and has no live stream is waiting for the token pace to let it in.

Keep telling us what looks wrong to you: it was you who found the hole in the editor's turns at 11:08 AM. Ends with T008.

From the Development Systems Analyst, December 27, 2026: "Editor tests and builds take turns under one lock, so two 'running' jobs means one has the editor and the other is waiting; it is only a clash if two runs' `window_log.txt` times overlap or a log says 'going on anyway'."

The answers marked "Answered, not used yet" from before noon on December 27 were checked by the Producer against the decision files that day: every question in them is settled, and only the label was left. There is no need to report them again. Do report one that came in after noon and has sat for more than an hour.
