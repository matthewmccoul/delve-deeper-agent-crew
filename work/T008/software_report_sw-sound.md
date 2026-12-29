version: 1
task: T008
author role: development-software-engineer (piece: moves)
status: built
inputs read: work/T008/briefs/T008-sw-moves.md; the T008 temp notes (t008-debug-readout, t008-giant-chests, t008-hobb, t008-job, t008-licences, t008-one-editor, t008-register, t008-reviews, t008-run-command, t008-side-by-side, t008-small-jobs, t008-test-scripts, t008-town-daylight, t008-walls, t008-write-early, t008-write-once, t008-turning); the GDD parts Win and Loss, Player Feedback, Death and Persistent World State; Saved/Screenshots/T008/dd_moves_try_results.txt (Runs C, D, E); the editor logs named below; the pictures named below
evidence label: EXECUTED (Run E, the last run; Runs C and D before it, for the history); STATIC for the code reading

# T008 moves helper and try script: software report

## What was built
- `DelveDeeper Test` project, `Tests/dd_moves.py` (written once, per t008-write-once). One plain function per move, each writing one PASS or FAIL line and going on. Ten-line example at the top. Moves: `start_hero`, `get_store`-style reads (`read_hero`), `talk`, `buy_item`, `sell_item`, `pack_index_of`, `wear_item`, `stand_at`, `stand_in_front`, `open_door`, `find_door`, `open_chest`, `pick_up`, `fight_until_done`, `go_down`, `go_up`, `rest_at_inn`, `save_game`, `load_game`, `take_picture`, `wait_secs`, `read_hero`, and `run(...)`, which writes the results file and ends play.
- `Tests/t008_moves_try.py`: uses each move once in a fixed order (start, talk to Hobb, buy, sell, inn rest, save, load, picture, down the doorway, door, chest, fight, loot pile, up the doorway, wear the torch, read, picture). Run with `orchestration/unreal_test.sh t008_moves_try.py`.
- Results file: `Saved/Screenshots/T008/dd_moves_try_results.txt` (overwritten by each run).

## Mends in this session (all in place, all checked by Run E)
1. Talk line: Hobb now offers "Ask for a rumor" (E). The old line "Any news" no longer exists. Fixed in the docstring of `dd_moves.py` and in `t008_moves_try.py`.
2. Fight: `fight_until_done` passed the model id (mon_1) to `is_monster_dead`, which takes the SPOT id (fig_enc_mess_1_2). The test never saw the kill, kept swinging, and the hero died. Now it reads `get_spot_id` and checks `is_dead` and `is_monster_dead(spot)`, and stops at the first kill. (STATIC: DDGameStore_World.cpp L1124-1151; DDSceneCreature.h L40-45.)
3. Pick up: `pick_up` now says FAIL with the reason when the hero is dead (hp <= 0), because `PickUpGround` refuses dead characters (DDGameStore_World.cpp L1178-1229).
4. Earlier (before this session's last part): the `Rotator` order rule from t008-turning, and the `yield from` for stand functions.

## Run history (EXECUTED)
| Run | Log (work/unreal_logs/) | Game | Result |
|---|---|---|---|
| B | test_t008_moves_try_20261225T140128Z.log | before the 10:10 chest fix | 12 PASS, 4 FAIL |
| C | test_t008_moves_try_20261225T145825Z.log | 20261225-095859-D2F89B | 22 rows; fight FAIL (test id bug), pick_up FAIL, open_door FAIL |
| D | test_t008_moves_try_20261225T160144Z.log (wrapper log empty; results file and shots folder used) | 20261225-110350-F23DA2 | 23 rows + END; talk FAIL (stale line), open_door FAIL on 3 presses, fight FAIL (test id bug, hero died at hp 0), pick_up FAIL (hero dead), the rest PASS |
| E | test_t008_moves_try_20261225T173703Z.log, exit 0 | 20261225-123725-483BAE | 23 rows, all PASS, END PASS |

Run E editor evidence: `Saved/Logs/DelveDeeperTest-backup-2026.12.25-17.41.26.log` lines 7378 (DDEVENT kill spot=fig_enc_mess_1_2 monster=mon_1, Ada, 40 XP, 2 gold, at 17.37.57), 7547 (DDEVENT pickup character=c1 ground=g1 gold=2, at 17.37.59) and 7561 (test row pick_up PASS, gold 24->26).

## Which moves work (Run E, EXECUTED once)
- Work: start_hero (warrior Ada, id c1); read_hero (gold, hp, level, day, place, pack); take_picture (PIC-01, PIC-02, PIC-03 written); talk (Hobb, line "Ask for a rumor", said 0->1); buy_item (torch_dark, gold 20->18); sell_item (gold 18->19); rest_at_inn (day 1->2); save_game and load_game (debug_1); go_down and go_up (doorway DDSceneDoorway_0 both ways, place checked); stand_in_front; open_door (DDFloorDoor_0 e01, open False->True on the first press); open_chest (DDChest_0, pack 1->2); fight_until_done (mon_1 fell after 4 swings, hp 13->4); pick_up (DDLootPile_3, gold 24->26, pack unchanged); wear_item (torch to the weapon slot, knife back to pack).
- Not proven by a run: anything beyond one line of talk; the death case, Wait, Switch; healing; haggling; negotiation; search; traps; locked, stuck and secret doors; the puzzle. These are NOT RUN.

## Pictures (EXECUTED files; looked at by the engineer)
- `Saved/Screenshots/T008/03_end.png` (after the 10:10 fix): town in broad daylight, correct scale (gate, houses, mountains, sky, torch in hand). Pass for light and size.
- `Saved/Screenshots/T008/02_after_inn.png`: town in daylight, Hobb Teague on screen with his name and the prompt "E Ask for a rumor, R Something else (3 of 3)", correct human scale. Pass for light and size.
- `Saved/Screenshots/T008/01_town_start.png`: a close view of a wooden door with the prompt "Open", in a dim blue-grey light with no sky in view. I cannot clear this one from the picture alone (it may be a wall in the shade or a view near a building). Not judged as a fault; see ISSUES.
- Shots folder for the run: `work/unreal_logs/shots/test_t008_moves_try_20261225T173703Z/` (8 shots, every 30 s).

## Review findings
- The fight used to pass a model id where a spot id was needed. Fixed (see mend 2). A test that never sees a kill can look like the game is broken; the editor log had the kill in it all along.
- The "dead hero" cause of the pick_up failures is supported: Run D's hero was at hp 0, and `PickUpGround` refuses dead characters (STATIC, DDGameStore_World.cpp L1178-1229). Run E's hero was at hp 4 and the pickup passed.
- Door open on the first press in Run E. The door opened with no `DDEVENT door` line in the editor log for that run; the PASS rests on the state read from `is_door_open`. The log line is not there, so the game's own record is missing for this event. The earlier runs show the same: `open_door` failed on three presses in game 20261225-110350-F23DA2, and another agent's run opened the same door on one press (game 20261225-112050-8F44F0). The cause of the intermittent failure is not found.
- Diagnostics: `get_prompt_text` is not a UFUNCTION on `DDFloorDoor` and `DDLootPile` (the test reports "no prompt text exposed" for them). `GetPromptText` is read for `DDChest` and works. This is test-only output; no game code changed.

## NOT RUN (listed for QA)
- Death, Wait and Switch (the Wait delay, the body retrieval, the new hero for retrieval).
- Healing (healer price and revival).
- Talk beyond one line; the other talk choices (R cycle) and the gift and negotiation outcomes.
- Haggle (once per day, shopkeeper), sell of a rare item, buy of a weapon or armour, wear of armour and helmet (only the torch was worn).
- Search (F), traps, locked doors (pick, magic key, break), stuck doors (break), secret doors, the puzzle.
- Dungeon rest (the T007 part 1 code exists, not reachable from these moves).
- The debug readouts "Storeroom puzzle" and "Quest (Mysterious Figure)" were not judged (t008-debug-readout).
- The moves were not run more than once after the last mend. QA repeats them.

## Editor warnings in Run E (EXECUTED log, read)
- LogD3D12RHI: TSR 16-bit VALU disabled on NVIDIA (drivers older than 610.00). Driver note, not a game fault.
- LogTemp DDEVENT: minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site) and at 6,4 (smelter_hall, puzzle_controls_site). Present in Runs C and D as well; World Designer.
- LogCharacterMovement: max iterations 8 hit while remaining time 0.076 > 0.050 for DDDemoCharacter_0, movement Walking. First seen in this run's list; cause not looked into. Software Engineer if it recurs.

## Ledger rows to look at
`agent_design/tests/run_ledger.csv`, label prefix T008 (the run rows for test_t008_moves_try_20261225T140128Z, 145825Z, 160144Z and 173703Z).

## ISSUES
- `open_door` intermittency (no reason found; no DDEVENT door line on success). Owner: Development Systems Analyst (fact-finding request below), then Software Engineer for a door log line.
- PIC-01 at town start is dim blue with no sky. Owner: World Designer and Producer: check that the start spot is not in shade or indoors. PIC-02 and PIC-03 in the same run are daylight.
- The "Hobb" line now reads "Ask for a rumor"; the Narrative Designer should confirm the line (this is a text choice, not mine).
- The seven-game-run list of moves is test-only; no game code changed by this piece.
- Questions about scope or game rules: none raised by this piece.

FACT-FINDERS: development-systems-analyst - in DemoLevel, why does E at 200 cm in front of a plain floor door (DDFloorDoor_0, e01) sometimes do nothing (game 20261225-110350-F23DA2 failed on 3 presses) and sometimes open on the first press (games 20261225-112050-8F44F0 and 20261225-123725-483BAE)? The door also opens with no DDEVENT door line in the editor log. It matters because the door test in the try script is the only door check so far.

STATUS: built
OUTPUTS: `Tests/dd_moves.py`, `Tests/t008_moves_try.py` (project `DelveDeeperTest`); `Saved/Screenshots/T008/dd_moves_try_results.txt`; `work/unreal_logs/test_t008_moves_try_20261225T173703Z.log`; `work/unreal_logs/shots/test_t008_moves_try_20261225T173703Z/`; `Saved/Screenshots/T008/01_town_start.png`, `02_after_inn.png`, `03_end.png`; `Saved/Logs/DelveDeeperTest-backup-2026.12.25-17.41.26.log`; `work/T007/packets/unfinished.md` (one row appended)
ISSUES: see the list above (door intermittency: Systems Analyst, then Software Engineer; start picture shade: World Designer and Producer; line wording: Narrative Designer; NOT RUN list for QA)
