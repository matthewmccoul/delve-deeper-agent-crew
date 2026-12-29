version: 1
task: T008
piece: sw-chest-lock (brief T008-sw-chest-lock-4)
author: development-software-engineer
status: built (not QA-tested; the Producer marks seen-working)
inputs read: work/T008/briefs/T008-sw-chest-lock-4.md; work/T008/software_report_sw-chest-lock-3.md; work/T008/fact_finding/sw-chest-lock-2.1-analyst.md; Tests/t008_locks_test.py; Tests/dd_moves.py (lines 215-253); Source/DelveDeeperTest/DDDemoCharacter.cpp (624-689); DDChest.cpp (focus/sight/lock paths); DDDemoDirector.cpp (door and fall reset); Plugins/.../ddfloor_floors.cpp and DDFloorMapActor.cpp (floor slabs); editor log Saved/Logs/DelveDeeperTest.log; Saved/Screenshots/T008/t008_locks_test_results.txt; work/T008/... temp notes (gdd-first, t008-giant-chests, t008-test-scripts, t008-one-editor, t008-own-report).
evidence label: EXECUTED (one fresh-start run after the fix; log and results below). STATIC for the cause analysis.

## What was wrong (cause, STATIC + EXECUTED)

The test placed the hero at the chest's Z (0), not at a standing height. `stand_inside_room` set `ol.z` (t008_locks_test.py line 85). The hero's capsule sank into the room slab: the earlier run's results and log show Z -49, then falling further (to about -843) across that run. DDDemoCharacter.cpp:642 skips any focus candidate where |Me.Z - Cand.Z| >= 250, so the chest (Z 0) and the doors were never focused. That explains blows=0 at the chest and blows=12 with no break at e13 in the earlier run.

The game rule was NOT changed. The Z gate at DDDemoCharacter.cpp:642 stays.

Correction to my earlier guess: the room slab does carry collision. In the fixed run the hero stood at Z 100 from start to end, so the room_1_7 slab holds him (EXECUTED, editor log lines 6450-6584, hero Z=100.000).

## Fix (test side only; one edit, no C++ change, no build needed)

- Tests/t008_locks_test.py: added `HERO_STAND_Z = 100.0` (line 69, the Z the hero spawns at) and `stand_inside_room` now places the hero at `HERO_STAND_Z` instead of `ol.z` (line ~86-88). Comment states why.
- dd_moves.py `stand_at` was not changed. It keeps the hero's current Z, which is now 100 after the first stand, so the door stands (rows 3a, 4) keep the same standing height.
- Build: not needed (no C++ edited). The DLL from the 05:58 build is still the one in use.

## Run (one fresh-start run in town after the fix)

Launch: `orchestration/unreal_test.sh t008_locks_test.py` (background, started about 06:10:20Z; editor log finished about 06:11:24). Screenshot: `orchestration/unreal_shot.sh t008_locks_chest_stuck_4_fix` saved to `work/unreal_logs/shots/test_t008_locks_test_20261227T061023Z/manual_t008_locks_chest_stuck_4_fix_01-11-24.png` (EXIT=0). Results file: `Saved/Screenshots/T008/t008_locks_test_results.txt`.

Results (EXECUTED):
1. start_hero | PASS | hero Pip (warrior), new game 20261227-011048-7BFEFF
2. go_down | PASS | start TOWN; place now DUNGEON
3. wait for floor | PASS | chest=True e45=True e13=True
4. stand_inside_room | PASS | chest at 950,5295; hero at 883.8,5429.6
5. PIC-row1_chest_warrior | PASS
6. 1 warrior, locked chest | PASS | refused=True still_locked=True (log: "You have not been trained to pick locks.")
7. stand_inside_room | PASS
8. 1b warrior breaks locked chest | PASS | chose_break=True blows=1 held=0 broke_on_blow=1 drawn_logged=True
9. stand_in_front | PASS | DDFloorDoor_35 at 200 cm
10. 3a warrior, locked door e45 | PASS | refused=True still_shut=True
11. stand_in_front | PASS | DDFloorDoor_10 at 200 cm
12. PIC-row4_stuck_before | PASS
13. 4 warrior, stuck door e13 | PASS | blows=2 broken=True break_logged=True
14. PIC-row4_stuck_after | PASS
15. END | PASS | 14 rows

Game-side log evidence (Saved/Logs/DelveDeeperTest.log, this run):
- hero Z held at 100.000 for the whole run (hero=X=883.802 Y=5429.602 Z=100.000 in the run's lines, about 06:10-06:11 UTC).
- `DDEVENT chest_known chest_03` (06.10.57.485), `DDEVENT chest_message Info You have not been trained to pick locks.` (06.11.00.298): the warrior's pick is refused.
- Break success: `DDEVENT chest_drawn chest_03 gold 10 items 2` (06.11.04.116), "The lid creaks up.", then hoard messages: 10 gold, Magic key, Mana crystal.
- Stuck door e13: `DDEVENT door character=c1 door=e13 method=break result=failed` (06.11.09.564), then `result=opened` (06.11.15.913), "The stuck door breaks open." (06.11.15.920). The strength roll rolled on each blow; no reach test on break.
- Locked door e45 refused (row 3a PASS, still_shut=True).
- No `ObjectInstance is null`, no `DDEVENT focus` or `interact` failure, no DDFloorDoor error in this run's lines.

## Pictures (valid: taken after 10:10 Dec 25)

- row1_chest_warrior.png: the focus prompt reads "Side-room chest, locked (locked) ... E Pick the lock, R Other ways (1 of 2)". The chest itself is only a rough orange shape at the lower left; I cannot confirm its size from this picture alone (see ISSUES).
- row4_stuck_before.png / row4_stuck_after.png: saved in Saved/Screenshots/T008/. NOT VIEWED in this job; their size and content are not judged here.

## Checks not run (NOT RUN)

- Thief Part B (lock pick success, `pick_job`): not run. Part B was dropped from `main_steps` after the lost DDGameStore in the sw-chest-lock-3 run; it needs its own fresh-from-town run. NOT RUN.
- Break of a chest with a multi-blow lock (lock 2+): not run; this run only covered lock 2 with one blow. NOT RUN.
- Save and reload of the chest or door state: NOT RUN (outside this brief).
- `git log -S` for floor-slab history: refused earlier ("requires approval"); not retried. NOT RUN.
- Editor build: not run this job (no C++ changes). The last build (`work/unreal_logs/build_20261227T055855Z.log`) said "Target is up to date, Result: Succeeded, EXIT=0".

## Editor log (new warnings this run, not caused by my changes)

- LogD3D12RHI: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00 (driver note).
- LogTemp: DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site).
- LogTemp: DDEVENT minimap footprints overlap at 6,4 (smelter_hall, puzzle_controls_site).

## Gaps and findings (not fixed here)

1. `DDFloorMapActor.cpp:673`: `Floors` is never filled, so `DDSpawnFloorSlabs` makes no floor boxes; the build log says "shell: 0 floors, 325 ceilings". The SHELL_COUNT check compares 0 with 0 and reports nothing. Play is not affected here because the room slabs (DDSurface:floor) carry the floor. Owner: World Designer / Software Engineer (shared floor code); not changed, needs a decision.
2. `chests.json` (World Designer data, not edited): chest_03 still has a stale `back_wall` entry; nothing reads it. Owner: World Designer.
3. NodeRects corridor 700 vs 300 built squares (DDDemoDirector.cpp:354-378): unchecked. Owner: Software Engineer.
4. Floor actor world location assumed (0,0,0), not confirmed. Owner: Software Engineer.
5. The hero's Z in dd_moves `stand_at` keeps the current Z: correct only while the hero is at standing height. A future test that sinks the hero will repeat the failure. Owner: QA Tester (test helpers).

## Open ISSUES

- Chest size in the row 1 picture: the chest is a rough orange shape only. The Producer or QA should look at a picture of the chest at its right size in the dungeon (the giant-chest note asks for this). I did not claim it is the right size.
- Thief Part B needs a fresh-from-town run; this needs the Producer's OK for another launch.
- The minimap footprint overlaps (foreman_office / puzzle_clue_site, smelter_hall / puzzle_controls_site) and the TSR driver note are new warnings for the World Designer and the Producer.

FACT-FINDERS: Development Systems Analyst - the chest focus and e13 break failures were caused by the test placing the hero at the chest's Z (0), which dropped him into the room slab; the game's focus Z gate (DDDemoCharacter.cpp:642, |dZ| >= 250) is correct and unchanged. Need: a review that the test-side fix is the right place (not the floor), and whether `Floors` never being filled (DDFloorMapActor.cpp:673, 0 floor shells) should be reported to the World Designer.

STATUS: built
OUTPUTS: work/T008/software_report_sw-chest-lock-4.md; Tests/t008_locks_test.py (edited, in the DelveDeeperTest project); Saved/Screenshots/T008/t008_locks_test_results.txt; work/unreal_logs/shots/test_t008_locks_test_20261227T061023Z/manual_t008_locks_chest_stuck_4_fix_01-11-24.png; Saved/Logs/DelveDeeperTest.log
ISSUES: see Open ISSUES above (owners: Producer for launch approval and chest-size picture; World Designer for stale back_wall and minimap overlaps; Software Engineer for Floors never filled, NodeRects, floor origin; QA Tester for stand_at Z helper).
