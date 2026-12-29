# Why OpenLevel to /Game/Maps/DemoLevel did not bring up the dungeon (run 20261227T052243Z)

## Answer

The doorway fired and the town PIE world was torn down about 0.28 s later, before the 0.6 s timer could call OpenLevel. No DemoLevel load line appears anywhere after the doorway. The shutdown lines that follow the teardown are the ones PIE writes when a session ends, so the most likely reading is that the PIE session was stopped (or the town world was closed) within 0.6 s of the doorway, and OpenLevel never ran. No source says what stopped it. The failed travel itself is not the cause shown by the log.

Known: the doorway fired, the town world was torn down, and no dungeon world appeared.
Likely (my inference): the session ended before the timer fired.
Not known: what ended the session, or whether DemoLevel loads at all.

## Findings, with sources

- The doorway fires and asks for the dungeon. Editor log line 2307: "ADDSceneDoorway: leaving to 'dungeon'." (`work/unreal_logs/shots/test_storeroom_puzzle_test_20261227T052243Z/editor.log`, line 2307, stamp 05.23.09.178).
- The code sets the target map and the timers. `DDSceneDoorway.cpp` line 16 sets DungeonLevel to /Game/Maps/DemoLevel. Line 17 sets the fade to 0.5 s, line 18 sets the hold to 0.6 s, line 89 starts the 0.6 s timer, and line 96 calls OpenLevel.
- The town world is torn down 0.28 s after the doorway fires. Log lines 2309–2312: "BeginTearingDown for /Game/Maps/UEDPIE_0_TownLevel", "CleanupWorld for TownLevel, bSessionEnded=true", "Shutting down PIE online subsystems". Lines 2320 ("Destroying online subsystem") and 2314–2317 (audio device stopped) follow.
- Nothing loads DemoLevel. Lines 2308–2344 contain no "Bringing World", "Failed to load package", "TravelFailure" or DemoLevel load line.
- The harness ran against the empty world. Line 2321: go_down FAIL, "place now None (wanted Dungeon)", about 12 s after the teardown. Every later check failed with "no object ... in this level" (lines 2322–2338). Line 2339 still prints "END | PASS | script finished, 19 rows". That PASS does not mean the dungeon was reached.
- The reply agrees. Its result text (`agent_design/tests/logs/T008-sw-puzzle-in-2__20261227T050344Z.json`, field "result") says the same: doorway fired, TownLevel torn down, no DemoLevel world, all later checks failed.

## Where the notes disagreed or were wrong

- Note 4 says the log stamps are Eastern. They are not. Line 2307 is stamped 05.23.09, which matches the UTC run name 052243Z. The doorway therefore fired at 00:23 Eastern. Note 4's times are right once you read the stamps as UTC, but its label is wrong.
- Note 4 says DDDemoGameMode.cpp:266 uses the same path. I did not check that. Line 268 holds a 0.6 s constant, and line 343 calls OpenLevel for store travel. That is a different path.
- Notes 1 and 2 describe forum reports of OpenLevel failing in PIE: the UEDPIE_ prefix, "Failed to load package" after a second OpenLevel, and delayed loads helping. These are user explanations from snippets, not official. None matches this log, which shows no load attempt at all. The forum cases fail differently.
- Note 3 covers alternatives to OpenLevel (seamless travel, streaming). It does not answer the question. Its pages are Epic 5.9, not 5.8.

## Not found

- What stopped the PIE session or closed the town world within 0.6 s of the doorway. Nothing I read shows the harness or the doorway code calling a stop at that moment.
- Whether /Game/Maps/DemoLevel.umap exists or loads. I did not check.
- The earlier "passed" run 20261226T121035Z. Its editor log is not in shots/; the only file is `work/unreal_logs/test_storeroom_puzzle_test_20261226T121035Z.log`. Note 4 says that file is 0 bytes. I did not open it, so the pass claim rests only on the brief and reply.
- The run log for 20261227T052243Z. Note 4 says it is empty; I did not check it.
- Epic documentation or bug reports for 5.8 on this symptom. None found in the notes.

## Unsure

- The sw-puzzle-in-2 reply file is named 050344Z (12:03 AM Eastern). Its written time is 05:35:59Z (12:35 AM Eastern), which matches the end time in the brief. The name is the start time, not the end.
- If the session was stopped by something in the test script, the 0.6 s hold in the doorway code and the teardown timing may be irrelevant. That is a guess.
- Next checks: find the stop call in the test script; check the Play settings and the 20261226 run's log; confirm DemoLevel.umap exists.
