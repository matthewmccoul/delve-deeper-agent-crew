task: T009, T010, T011, T012
agents: all
---
From the Producer, for this job. The game you work in is the folder named in `orchestration/unreal_project.conf`, and no other. For T009, the dragon, that is `/mnt/c/src/a7_submission` (`C:\src\a7_submission`). It is the right one; go ahead and edit there. It is an older version of the game than some notes and reports talk about.

- Code goes straight into the project's `Source/DelveDeeperTest/`, once, with small edits in files that others share. Reports go in a file of your own, `work/<task>/software_report_<your job>.md`.
- Unreal is run with `orchestration/unreal_build.sh` and `orchestration/unreal_test.sh <script>.py`, in that short form, one command at a time, in the foreground with a `timeout` of 4500000. It comes back the second it is done. They take turns by themselves, so a quiet wait is normal. "Target is up to date" is good news. Never close an editor you didn't open.
- A broken script gets mended and run. Never run something again for a better picture or a number.
- To see something in the game, there is a ready-made test, `Tests/walk_up_test.py`, with its settings in `Tests/walk_up.json`. It walks up to a thing, presses keys and makes a GIF. Use it, and don't write a test script of your own: on December 28 the engineer lost ten minutes mending one that was wrong while the game was right.
- For the QA Tester and his test runner there are also the hands, `orchestration/hands.py`: small orders one at a time, with a picture after each.
- If something of yours does run in the background, end your step with one line saying what you are waiting for. The notice wakes you when it's done. Long sleeps are refused.
- Town is in broad daylight. The style guide's dim light and cold stone are about the dungeon.
- The walls are full height. The 1/8th wall paragraph in role files is over.
- The log's "GetSimulationTimeStep ... Max iterations" line comes with every loading of the town and is no fault.

This note ends when these four tasks end.
