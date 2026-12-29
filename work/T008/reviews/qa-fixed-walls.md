version: 1
task: T008 (piece: fixed-walls)
author role: development-qa-tester (Process B)
status: built (review done; game checks pass; one log finding to route)
inputs read: work/T008/briefs/T008-qa-fixed-walls.md; work/T008/software_report_sw-fixed-walls.md; GDD (03 AI Architecture role table, 02 Game Mechanics: Encounter Choices and Outcomes / doors, Player Feedback: dungeon view); temp_notes for T008; Tests/dd_moves.py; ddfloor_walls.cpp (read only)
evidence label: EXECUTED (editor run with logs), plus STATIC for the code-line pointer in F1

# QA review: fixed walls, floors and ceilings

## Build and runs
- Build of record: round 6, `work/unreal_logs/build_20261228T014724Z.log`, EXIT=0 (the Software Engineer's build; I did not rebuild).
- Script: `Tests/t008_qa_fixed_walls_test.py` (Unreal project). Uses `Tests/dd_moves.py`. One logged teleport to each starting place; all walking is real key presses (`dd.key W <secs>`, `dd.key E`).
- Run 1 (script at fault, see below): `work/unreal_logs/shots/test_t008_qa_fixed_walls_test_20261228T015611Z/`, wrapper log `work/unreal_logs/test_t008_qa_fixed_walls_test_20261228T015611Z.log`.
- **Run 2 (the run of record, the one rerun the brief allows):** `work/unreal_logs/shots/test_t008_qa_fixed_walls_test_20261228T020257Z/` (results `t008_qa_fixed_walls_test_results.txt`, `editor.log`), wrapper log `work/unreal_logs/test_t008_qa_fixed_walls_test_20261228T020257Z.log`. EXIT=0, 37 rows, END PASS line.
- Switch confirmed on in the log: `DDEVENT walls_fixed 1`, `DDEVENT walls_shared 3689 126`.
- Editor window visible; timed pictures in the run folder; named pictures in `Saved/Screenshots/T008/` (Unreal project).

## Results (run 2)

| case_id | spec_ref | build | result | label | log path | defect_id |
|---|---|---|---|---|---|---|
| FW-1 plain door e02 opens with E, hero walks through | brief check 1; GDD Doors (plain doors are ordinary doors) | round 6 | pass | EXECUTED | run 2 results.txt | - |
| FW-2A wall beside doorway (entry hall, next to open e02) stops hero | brief check 2 | round 6 | pass | EXECUTED | run 2 results.txt | - |
| FW-2B wall, foreman office west wall | brief check 2 | round 6 | pass | EXECUTED | run 2 results.txt | - |
| FW-2C wall, room behind e09 ("Bandit camp" on HUD), far wall | brief check 2 | round 6 | pass | EXECUTED | run 2 results.txt | - |
| FW-3a e09 before found: looks like wall, cannot pass | brief check 3; GDD Doors (secret doors found by searching or magic) | round 6 | pass | EXECUTED | run 2 results.txt | - |
| FW-3b e09 after found: opens, hero walks through | brief check 3 | round 6 | pass | EXECUTED | run 2 results.txt | - |
| FW-4a hero never falls through the floor | brief check 4 | round 6 | pass | EXECUTED | run 2 results.txt + editor.log | - |
| FW-4b one continuous 10 s walk through two rooms | brief check 4 | round 6 | not-run | EXECUTED (script row says FAIL; script fault) | run 2 results.txt | - |
| FW-P pictures show stone, not checker | brief | round 6 | pass | EXECUTED (pictures read) | Saved/Screenshots/T008/ | - |
| FW-L editor log: new warnings/errors | brief | round 6 | finding | EXECUTED | run 2 editor.log | F1 |

### What was measured (world cm; door/wall lines from the map, origin taken from the e02 door actor = 4000,0)
- **FW-1:** e02 open False -> True after 1 E press. W held 3 s: 5600,200 -> 5600,1348, crossing the door line y=400. z steady at 100.
- **FW-2A:** 5820,600 -> 5820,486 with W 3 s; wall line y=450; stopped 36 cm short (capsule radius). z 100.
- **FW-2B:** 3800,1600 -> 3686,1600; wall x=3650; stopped 36 cm short. z 100.
- **FW-2C:** 4800,4200 -> 4800,4314; wall y=4350; stopped 36 cm short. z 100.
- **FW-3a:** at start e09 not revealed. W 3 s from 4800,3450 reached only y=3562 (door line 3600): blocked. Picture `003_e09_before_find`: stone fills the opening.
- **FW-3b:** found with 2 Unlock casts (Thief "Pip"; one mana top-up, logged as a test setting). "You find a hidden door." shown. 1 E press opened it. W 3 s: 4800,3400 -> 4800,3926, through the door into the next room. z 100.
- **FW-4a:** in every W walk of run 2 (about 31 s of held W across the mine mouth, entry hall, foreman office, the room behind e09 and the smelter hall) z never went below 100. The e02 walk and the e09 walk each crossed from one room into the next. No fall, no reset to a safe spot.
- **FW-4b, not run as written:** the floor-walk step used 20 stop-start 0.5 s presses steering between two waypoints; it travelled only 648 cm and stayed in the entry hall, so the script row reads FAIL (distance), with z min = start = 100. That is a fault in my script, not the game, and the brief's single rerun was already used. The no-fall question it was there to answer is covered by FW-4a; a single unbroken 10 s, two-room walk is still owed.

### Pictures (read with the Read tool)
- `t008_qa_fixed_walls_test_001_open_door_e02.png`: stone walls, wooden door swung open, "E Close door" prompt. Stone, not checker.
- `t008_qa_fixed_walls_test_002_plain_wall_A_entry_hall_beside_e02.png` (run 2): dark stone brick wall face-on, open door at the left edge. Stone, not checker.
- `t008_qa_fixed_walls_test_003_e09_before_find.png`: stone in the opening.
- `t008_qa_fixed_walls_test_004_e09_found_open.png` / `005_e09_after_walk.png` (run 2): "You find a hidden door." in the log, hero through into the room behind e09 (HUD "Bandit camp"), stone brick walls and floor, wall torch. Stone, not checker.
- 001, 003 and 004 were looked at from run 1; run 2 overwrote them with the same views. 002 and 005 were looked at from run 2.

## Run 1: why its rows are void
The script's map-to-world origin was wrong (it used the floor actor at 0,0; the real offset is 4000,0), so the wall and floor teleports put the hero off the map. Wall A "FAIL" was the hero walking back through the open e02; wall B fell to z -757 and the game put him back at a safe spot; wall C NOT RUN; floor walk FAIL at 214 cm. Script fault. Mended: the origin is now taken from the e02 door actor and logged, and a wall or floor check returns NOT RUN if the teleport lands more than 60 cm from its target. Run 1's e02 and e09 rows passed, matching run 2.

## Findings

### F1: log flood, "has to be 'Movable'" (class: bug, low severity; routed: Software Engineer)
- Repro: run `orchestration/unreal_test.sh t008_qa_fixed_walls_test.py`, or enter the dungeon with `dd.Walls.Fixed 1`.
- Expected: no new warnings from the change (brief: read the editor log for new warnings and errors).
- Actual: `PIE: Warning: Mobility of /Game/Maps/UEDPIE_0_DemoLevel.DemoLevel:PersistentLevel.StaticMeshActor_N : StaticMeshComponent_0 has to be 'Movable' if you'd like to move.` **14,756 lines in run 2** (and the same in run 1) = 3,689 Static pieces x 2 per floor build x 2 floor builds (warrior entry, then thief entry). The earlier run `test_t008_qa_secret_magic_test_20261227T165256Z` has none, so this is new with this change.
- Effect on play: none seen. Walls, doors and floors were all in place and solid. It costs log size and time on every floor build.
- Likely cause (STATIC, not proven): in `ddfloor_walls.cpp` `SpawnBox`, `SetMobility(Static)` (line 96) comes before `SetActorScale3D` (line 108) and `AttachToActor` (line 112). Set the transform and attach first, then set Static. `ddfloor_floors.cpp:49` and `DDFloorMapActor.cpp:60` use the same order. The software report does not mention these warnings.
- Log: run 2 `editor.log`.
- Other new warnings: none. The only other one is the known "TSR 16-bit VALU NVIDIA" line, which was there before.

### F2: e09 before it is found is framed like a doorway (class: design finding; routed: World Designer, with the Software Engineer)
- Seen in `003_e09_before_find`: before discovery the stone face sits inside wooden jambs and a lintel, like the other doorways, so a sharp eye can spot a door that should be hidden. GDD Player Feedback: "Hidden features stay concealed until found." It is not a fail of this piece: the brief asks that it "looks like wall", and the face itself is stone and cannot be passed. Whether the frame should show before the door is found is for the World Designer. PROPOSAL: hide the frame until the door is revealed.

## Test settings used (not game defects)
- One logged teleport to each starting place; Warrior "Brann" for e02, the walls and the floor; Thief "Pip" for e09.
- One mana top-up (`restore_mana`) before the second Unlock cast, logged.
- Walls at 1/8 height (test setting only; judged as full height). The on-screen Storeroom puzzle / Quest lines are debug notes and were not judged.
- No game code was changed.

## Verdict
The game does what the piece promises. Plain doors open with E and can be walked through. Plain walls stop the hero, including the one right beside an open doorway. The hidden door blocks until found, then opens and can be walked through. The hero never fell through a floor. Everything is stone, not checker, and the 126 shared shapes are confirmed in the log. Still to do: a cleanup for the warning flood (F1), and a proper continuous 10 s walk for FW-4b in a later QA run.

STATUS: built
OUTPUTS: Tests/t008_qa_fixed_walls_test.py (Unreal project); work/T008/reviews/qa-fixed-walls.md
ISSUES: F1 Mobility warning flood -> Software Engineer; F2 e09 frame visible before discovery -> World Designer; FW-4b continuous 10 s two-room walk not run (script fault, rerun used) -> QA, next run

REVIEW: approve
