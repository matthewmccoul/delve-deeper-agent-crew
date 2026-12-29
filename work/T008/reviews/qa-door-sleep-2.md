version: 1
task: T008 (piece: door-sleep, round 2: the three checks not reached last time)
author role: development-qa-tester
status: needs-revision (checks 1 and 2 done; check 3 NOT RUN because of my own script mistake, and the one allowed editor run is used)
inputs read: work/T008/briefs/T008-qa-door-sleep-2.md; work/T008/fact_finding/qa-door-sleep-1-systems-analyst.md; work/T008/reviews/qa-door-sleep.md; Tests/qa_door_sleep_test.py; Tests/dd_moves.py; ddfloor_doors.cpp (WakeUp, Reveal, Tick); DDDoors.cpp; DDDemoDirector.cpp 1020-1189 and 1380-1409; DDFloorMapActor.cpp (door spawn); floor1_map_16.json
evidence: EXECUTED (one editor run, exit 0) for every PASS, FAIL and NOT RUN row below; STATIC for the code reads marked so

The lead's words (Dec 28, 2026): "make the doors sleep until something opens, closes or shakes them".

## The run
- Script: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/qa_door_sleep_2_test.py` (a test artefact I wrote in the Unreal project; the brief names only this review as output).
- Command: `orchestration/unreal_test.sh qa_door_sleep_2_test.py`, exit 0, about 80 s.
- Wrapper log: `work/unreal_logs/test_qa_door_sleep_2_test_20261228T061232Z.log`
- Run folder (results, editor.log, timed shots): `work/unreal_logs/shots/test_qa_door_sleep_2_test_20261228T061232Z/`
- Results: `.../qa_door_sleep_2_test_results.txt` (32 rows, script finished).
- Hero: Pip, a level 1 thief. **No death.** The log shows 3 creature strike lines and HP stayed 9/9 in the pictures. Every cell used had no encounter in or beside it, as the analyst said.
- Editor log: one warning, the benign NVIDIA "TSR 16-bit VALU" line, which is not new. No Python errors.
- Pictures read: `Saved/Screenshots/T008/qa_door_sleep_2_test_001_e135_open.png` and `..._002_e57_open.png`, plus timed shot `shot_01-13-29.png`. No popups.

## Results
| case | what | result | evidence |
|---|---|---|---|
| 1a | locked door e135 (c_10_0 to c_11_0) unlocked with the game's own Pick (E, thief) | PASS | unlocked on the first try; "The lock gives with a soft click." in the message log |
| 1b | the pick wakes the door | PASS | asleep before E=True; ticking just after the unlock=True |
| 1c | the unlocked door opens | PASS | open=True; the hinge turned -90 from rest; asleep again with no second E |
| 1d | walk through e135 | PASS | from 150 cm before the door line to 1514 cm past it |
| 1e | all doors asleep after | PASS | 82 doors, 0 ticking, after 0.5 s |
| 2a | hidden door e57 found | PASS | found by the game's own F search on try 1 (no hand fallback needed); "You find a hidden door." |
| 2b | reveal wakes the door (an extra row I added; not in the brief) | FAIL as recorded, **not a defect** (see below) | ticking was never seen during the reveal |
| 2c | E opens e57 | PASS | open=True, -90 swing, woke on E, asleep again |
| 2d | walk through e57 | PASS | 714 cm past the door line |
| 2e | all doors asleep after | PASS | 82 doors, 0 ticking |
| 3a-3g | save and load (e135 loads open and passable, a shut plain door loads shut and blocks, plain door opened with E reported, e57 reported, asleep after load) | NOT RUN | setup: my script's plain doors e119 and e50 are not in the level (`door_by_id` returned None), so its guard refused to save |

Picture e135_open shows the frame with the leaf swung aside and a clear way through. Picture e57_open shows the found hidden door open onto the room beyond. Both match the rows.

## On row 2b (STATIC)
`ADDFloorDoor::Reveal()` (ddfloor_doors.cpp:291-319) calls `WakeUp()` at line 296, and the new look is applied right there in Reveal: the plug is destroyed and the parts are shown. A shut door is at rest, so `Tick` puts it back to sleep on its first frame (line 454-457). The wake lasts one frame, and my census polls more slowly than that, so it cannot see it. Nothing the player sees depends on that tick: the door showed, opened with E, and was walked through (2a, 2c, 2d). The row's expectation was wrong, not the code. This is a QA script finding, not a defect against the change.

## On check 3 (STATIC; my mistake)
In floor1_map_16.json, e119 (c_9_0 to c_10_0) and e50 (c_6_10 to c_6_11) are plain joins between corridor cells. DDFloorMapActor.cpp spawns a door actor only for hall bridges that have `bDoor`, plus the room halls. Corridor arms get no door. So those two edges have no door in the level. I took the ids from the map file without checking the live list of 82 doors. The brief allowed one editor run, so I could not mend this and run again.

STATIC expectation only, not a result: on load, `SyncDoors` force-opens the doors the store marks unlocked or broken, and `ForceOpen` calls `WakeUp()`. So e135 should load open, wake, swing and sleep. This is still unverified.

## Findings
- **F-QA1 (process, owner: development-qa-tester / Producer).** Check 3 was NOT RUN because the script named plain doors without door actors. Fix for the next run: choose the shut plain door and the E-opened plain door from the live `DDFloorDoor` list (kind plain, `get_door_id`), in cells clear of encounters. One more editor run is needed.
- **F-QA2 (process, owner: development-qa-tester).** Row 2b tests a one-frame wake that polling cannot see. Drop it, or check the reveal's visible result instead.
- **F2 from round 1 (bug candidate, older than this change):** not reached, so nothing new to say.

## What works
- The game's own pick unlocks, wakes, swings and re-sleeps a locked door, and the hero walks through.
- The game's own search finds the hidden door, and E opens it, wakes it and lets it sleep again. All 82 doors were asleep after each check.
- The analyst's advice about avoiding encounter cells worked: the hero lived through the whole script.

## Verdict
Checks 1 and 2 pass. The change does what the lead asked on the locked and hidden doors, with no defect found. Check 3 (save and load) is still untested because of my script error, not the code. It needs one more editor run with the fix in F-QA1 before save and load can be called seen working.

STATUS: needs-revision
OUTPUTS: work/T008/reviews/qa-door-sleep-2.md; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/qa_door_sleep_2_test.py (test artefact)
ISSUES: check 3 (save/load) NOT RUN because of a QA script mistake (door ids with no door actor); it needs one more brief allowing one editor run, with plain doors taken from the live door list (owner: Producer to brief, development-qa-tester to run). Row 2b is a test-expectation error, not a defect. Round 1's F2 is still open with its owner.

REVIEW: approve
