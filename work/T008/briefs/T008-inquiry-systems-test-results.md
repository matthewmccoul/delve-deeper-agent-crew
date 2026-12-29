piece: test-tools
The Status Checker asked this at 4:28 PM Eastern on December 25, in its own words: "two editor tests ran on one project and overwrote each other's results and logs (sw-seer-more), so we need to know whether editor runs must strictly take turns and how a second run can be kept from clobbering the first."

From the Producer: read `orchestration/unreal_test.sh` and `orchestration/unreal_hold.py`, and the lines of sw-seer-more's live file about its two seer tests (`work/T008/live/T008-sw-seer-more__development-software-engineer__20261225T175003Z.jsonl`, near its end). Editor runs already take turns through tickets. Say whether these two really ran at once, or one after the other with the second writing over the first one's results file. Then say the smallest change to `unreal_test.sh` that keeps each run's own results, for example copying the results file into that run's folder in `work/unreal_logs/shots/` when the run ends. Give the lines. The Producer makes the change.

The names of run files use UTC, which is five hours ahead of Eastern.
