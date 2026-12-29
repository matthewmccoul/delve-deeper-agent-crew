piece: whole-game

The Status Checker asks (11:40 AM Eastern check): "whether the editor tests of T008-sw-secret-magic and T008-sw-drop-feet can run at the same time without breaking each other, and what in the logs would show a clash, because both are running now."

Note from the Producer: `orchestration/unreal_test.sh` lines 1-20 say each test waits its own turn for the one editor, with a lock in `take_turn` (`unreal_common.sh`). Please check from those two files and today's test logs in `work/unreal_logs/` (names carry UTC, which is five hours ahead of Eastern) whether that held: did any two tests overlap today, and can a build overlap a test? Answer in ten lines at most, with one sentence the Status Checker can use from now on. Edit nothing.
