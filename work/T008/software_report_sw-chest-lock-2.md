version: 1
task: T008
piece: sw-chest-lock
author role: development-software-engineer
status: blocked (partial investigation; no fix, no test run in this job)
inputs read: work/T008/briefs/T008-sw-chest-lock-2.md; work/T008/fact_finding/sw-chest-lock.1-analyst.md; work/T008/analysis/systems_06.md (lines 430-490); work/T008/software_report_sw-locks-2.md; temp_notes (T008 set); Tests/t008_locks_test.py (comment lines 62-67); Plugins/DelveDeeperContent/Content/Data/chests.json; floor1_map_16.json (c_1_6, room_1_7); floor1_map.json (pitch 800); DDChest.cpp (InitChest, OnWorldBeginPlay, LoadData); DDDemoDirector.cpp (lines 368-378, 405-480, 680-693); DDDemoDirector.h (137-140); DDSceneLayout.cpp (30-150)
evidence label: STATIC (inspection) for everything below; the build result is from the log, not a rebuild by me in this job. No test was run. Nothing is EXECUTED or SIMULATED in this report.

## 1. Build
- Brief step 1: build first. The most recent build log, `work/unreal_logs/build_20261227T052956Z.log`, reads "Result: Succeeded", EXIT=0, and only DDTalker.cpp recompiled. That was the state at the start of this job. The earlier C4458 failure (DDTalker.cpp lines 171 and 460) is gone; another piece appears to have fixed it. I did not change any code, so I did not run a new build in this job.
- The build could not be treated as a fresh confirmation for this job: no rebuild was done after the start of the job, so the DLL freshness check (`Binaries/Win64/UnrealEditor-DelveDeeperTest.dll`) is NOT RUN here.

## 2. Is chest_03 in rock? (open; not settled)
Data (STATIC):
- chests.json chest_03: node room_1_7, pos [950, 5165, 0], yaw 270, lock 2, table common. Its `back_wall` note says y 5200, south side. Note: the back_wall field is not read by LoadData; it is a data note only.
- Test comment (Tests/t008_locks_test.py 62-67): passage c_1_6 to room_1_7 spans x 700-900, y 4950-5250; ROOM_CENTRE (800, 5100). So x 950 is 50 cm past the passage's east edge, and y 5165 lies inside the y range but the chest's back wall (5200) and the test's south wall (5250) disagree.
- The analyst's SIMULATED finding stands: the chest likely fails the sight trace (a wall or rock in the way), and a door (plain door e89, c_1_6 to room_1_7, about 150 cm from the hero) wins the focus.

Code (STATIC):
- DDDemoDirector.cpp 375-377: each node's footprint is `ddsq::RoomRect(Host->X, Host->Y, span)` stored in NodeRects (DDDemoDirector.h 137-140). The function `ddsq::RoomRect` is NOT found by Grep in the Source folder, so the cell-to-world mapping (pitch 800, origin from the Floor actor) is still unconfirmed. This is the key open question from the analyst's report and remains open.
- DDChest.cpp uses the absolute pos directly (InitChest sets Position), so chest_03 is at world (950, 5165) with no extra offset.
- Wall geometry for room_1_7 and c_1_6 was not located in the built layout. Blocker walls use DDSceneLayout kind "blocker" (BlockerHeight 600, thickness 100); the only blocker entries found so far are in town_layout.json. The dungeon walls for these cells were not found in the data I read.

So I cannot yet say whether chest_03 is inside rock or just on the wrong side of a wall. Not decided: move or not move.

## 3. Warrior break / key and thief pick rolls
- Not changed in this job. The existing chest actions (DDChest.cpp GetActions: Use, Pick, Break, Magic) and their messages are as the previous run left them. The previous run showed warrior and thief refusals on chest_03, but with the chest's sight failing it is not known whether the roll itself works. Still open.

## 4. Stuck door e13
- Not changed in this job. The previous run's LinkedDoor fix (DDDemoDirector.cpp ~501) did not make e13 break (blows 12, broken False). The earlier log had `DDFloorDoor: Internal Error - ObjectInstance is null!`. The "focus none on all 12 presses" finding means e13 never became a candidate, a different cause from the chest's. Open.

## 5. Test run
- NOT RUN. The brief allows one test run. I did not start it: the mapping question in section 2 has to be settled first, or the run would only repeat the last result. No screenshot taken (NOT RUN).

## 6. What I suggest next (PROPOSAL)
1. Find `ddsq::RoomRect` and the Floor origin (grep the whole project and the plugin, not only Source/DelveDeeperTest) to get the real world rectangle of room_1_7 and c_1_6. Then decide whether chest_03 at (950,5165) is in the room.
2. If it is in the wall, move chest_03 to about (800, 5100), the room centre the test already names, facing the room's open side. Check chest_05, chest_06 and chest_07 with the same rule. (The Producer agreed to this move in the brief.)
3. Add a readout in DDChest or DDDemoCharacter that prints, per E press, each candidate with distance, angle, in-cone flag, sight result and blocking actor. This is what the analyst and Systems Analyst asked for; keep it to one run.
4. Re-run the build (check the DLL is newer than the last edit), then one test run with `orchestration/unreal_test.sh t008_locks_test.py` (timeout 4500000), and read `Saved/Screenshots/T008/` results and `python3 -I orchestration/editor_log.py`.

## 7. Work and files
- Code changed in this job: none.
- Test script changed in this job: none.
- Data changed in this job: none.

## 8. ISSUES
- Owner: Software Engineer (next piece on sw-chest-lock). Open: chest_03 wall or rock status; ddsq::RoomRect mapping; warrior and thief rolls unverified; e13 stuck door cause; DDFloorDoor null ObjectInstance error.
- Owner: Producer. Decide whether the chest move in section 6.2 is agreed (the brief says yes, pending the mapping result).

FACT-FINDERS: Development Systems Analyst - Please confirm where `ddsq::RoomRect` is defined and how the Floor origin maps floor cells (pitch 800) to world cm for room_1_7 and c_1_6. Chest_03 at (950,5165) is 50 cm past the passage's east edge in the test comment, and its data back wall (y 5200) disagrees with the test's south wall (y 5250). Without this we cannot say if the chest is in rock; this decides the move.

STATUS: blocked
OUTPUTS: work/T008/software_report_sw-chest-lock-2.md
ISSUES: see section 8 (owner: next Software Engineer on sw-chest-lock; Producer for the chest move; Systems Analyst for the mapping question).
