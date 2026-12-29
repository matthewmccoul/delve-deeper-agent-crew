piece: fights

# T008 software report: fights (the four rough-demo changes)

Version: 1
Task: T008 ("A new hero dies too fast")
Author role: development-software-engineer (piece fights, stage S1)
Status: built. The brief's acceptance is met. No QA verdict: QA tests, and this report does not say the work is tested.
Inputs read: work/T008/briefs/T008-sw-fights.md; work/T008/design/fights.md (Systems Designer, PROPOSAL); DDAmbush.cpp; monsters.json; dungeon_layout.json; floor1_map_16.json; DDSceneLayout.cpp; DDRules.cpp; rules.json; DDGameStore_Play.cpp; DDDemoDirector.cpp; DDTalk.cpp; Tests/dd_moves.py; Tests/t008_fights_crawler_test.py; the GDD parts named in the role file (03 AI Architecture, Coordination and Human Review, 04 Technical Strategy, 02 Systems and Death); temp notes t008-*.
Evidence labels: EXECUTED (runs and build logs named below), STATIC (inspection and grep), SIMULATED (the design's numbers, not mine).

## 1. Result against the brief

| Check | Result | Evidence |
|---|---|---|
| "It builds, EXIT=0." | MET | `work/unreal_logs/build_20261225T233224Z.log`: Result: Succeeded, EXIT=0, "Target is up to date" (the final DDAmbush.cpp state is already in the built editor). Earlier: `build_20261225T215137Z.log` (Succeeded, EXIT=0, my build); `build_20261225T215002Z.log` shows `[1/18] DDAmbush.cpp` and stops at 11/18 with no result. EXECUTED. |
| Warrior, 16 HP, mess-hall crawler, three fresh fights, health left recorded | DONE (one run) | `Tests/t008_fights_crawler_test.py`, run `test_t008_fights_crawler_test_20261225T231155Z`, EXIT=0. Log: `work/unreal_logs/test_t008_fights_crawler_test_20261225T231155Z.log`. Rows: `work/unreal_logs/shots/test_t008_fights_crawler_test_20261225T231155Z/t008_fights_crawler_results.txt`. EXECUTED. |

Health left, each fight from a fresh start (new game, new Kel, level 1, 16 HP):

| Fight | Start HP | Health left | What happened (from the rows) |
|---|---|---|---|
| 1 | 16 | 0 | Hero fell after 10 swings; the crawler was not killed. Death recorded at spot adventurers_hall (DDEVENT death c1 day=1). |
| 2 | 16 | 11 | Crawler fell after 6.6 s, 6 swings. |
| 3 | 16 | 5 | Crawler fell after 8.8 s, 8 swings. |

The test row for fight 1 says FAIL. That label means the hero died, not that the test broke. The brief asked only for health left, so the three values are the acceptance data.

Earlier run `test_t008_fights_crawler_test_20261225T225338Z` (EXIT=0, log `work/unreal_logs/test_t008_fights_crawler_test_20261225T225338Z.log`): fights 1 and 2 left 4 and 7 HP, and both crawlers fell. Its rows are at `work/unreal_logs/shots/test_t008_fights_crawler_test_20261225T225338Z/`. Its script stopped after fight 2 with a DDSceneDoorway error (section 6). I cannot be sure this run used the data as it is now, so I count it only as earlier evidence.

Six fights in total (EXECUTED, two runs): the hero won five, lost one. This is consistent with the design's SIMULATED prediction (78% win at 16 HP for changes 1 to 3). Six samples do not prove it. Each fight is a fresh game, so the loss did not carry over.

## 2. The four changes

**Change 1: cave crawler numbers (`monsters.json`, mon_1).**
- Now: `dmg_min` 2, `dmg_max` 5, `attack_s` 1.2. hp 14 and reach_cm 150 unchanged.
- OLD VALUES, to put them back (the Producer asked for these to be kept): `"dmg_min": 3`, `"dmg_max": 6`, `"attack_s": 1.0`.
- mon_2 (ore golem, hp 30, dmg 4 to 8, attack_s 2.0) is unchanged.

**Change 2: mess hall (`dungeon_layout.json`, `floor1_map_16.json`).**
- Kept at the door: `fig_enc_mess_1_1` (mon_1) at (4950, 1750), yaw 135, node mess_hall, slot enc_mess_1. This is the fight target; mess_hall is 2 doors from town_entrance.
- Moved: the second crawler, was `fig_enc_mess_1_2` at (5000, 1600), node mess_hall. It is now `fig_enc_hidden_1` (mon_1) at (5750, 4250), yaw 90, size [60,60,180], solid, node `hidden_cache`, slot `enc_hidden_cache`. hidden_cache is 6 doors from town_entrance (BFS, below).
- Live map: a new `encounters` entry in hidden_cache (`enc_hidden_cache`, mon_type_1). mess_hall keeps `enc_mess_1`.
- Clearance (STATIC): hidden_cache centre (5600, 4000). `hidden_cache_shelf_1` is at (5400, 4000), so the first plan at (5400, 4000) was dropped. `loot_cache_1_purse` is at (5850, 3750). The crawler at (5750, 4250) clears both.

**Change 3: ore golems (`dungeon_layout.json`, `floor1_map_16.json`).**
- Left the collapsed gallery. `collapsed_gallery` in floor1_map_16.json: `enc_gallery_1` (mon_type_2) removed; `"encounters": []`. Its trap_pit and `collapsed_gallery_rubble_1` are kept.
- Golem A: was `fig_enc_gallery_1_1` at (6150, 1850), yaw 225. Now `fig_enc_room_4_3_1` (mon_2) at (3150, 2400), yaw 90, node room_4_3, slot enc_room_4_3. room_4_3 is 5 doors from town_entrance. Clearance (STATIC): ore pile (2950, 2150), bench (3450, 2650); the golem clears both.
- Golem B: was `fig_enc_gallery_1_2` at (6200, 1600), yaw 270. Now `fig_enc_room_3_2_1` (mon_2) at (2300, 1450), yaw 90, node room_3_2, slot enc_room_3_2. room_3_2 is 7 doors from town_entrance. Clearance (STATIC): ore pile (3050, 1750), bench (2400, 1800), loot_new_03 purse (3350, 1450); the golem clears all three. The live map gives room_3_2 `"span_x": 2`; the World Designer should confirm the extents.
- `room_3_2` and `room_4_3` each gained an `encounters` entry (mon_type_2) in floor1_map_16.json.
- Result: the nearest golem is 5 doors in and the other 7. The brief asked for four or more. Nobody meets two golems at once in these placements.
- Golems are not in new_room (the bandit camp). An earlier plan put one there; it was dropped.

**Change 4: ambush count (`DDAmbush.cpp`).**
- `DDAmbush::Begin` now uses `const int32 Count = FMath::Clamp(HeroLevel(World), 1, MaxCreatures);` with `MaxCreatures = 3` (value unchanged; the comment says it caps the level count).
- New anonymous-namespace helper `HeroLevel(UWorld*)`: `UDDGameStore::Get(World)`, then `GetCharacter(GetActiveCharacterId(), Hero)`, then the Level of the `Classes` entry whose `ClassId == Hero.SelectedClass`. Returns 1 if unreadable. Needed `#include "DDGameStore.h"`. (`SelectedLevel` is private in DDGameStore.h, hence this route.)
- Header comment updated to state the PROPOSAL values and the change 4 rule.
- Not run in the editor: no ambush test was run in this piece (STATIC plus the build above).

## 3. Ties to the moved creatures (what the brief asked me to watch)

- **Groups (talk and negotiation): keyed by monster TYPE, not place.** `DDTalk.cpp` `GroupOf` (about 188 to 190) and the group table (about 84): both crawlers are in `cave_crawler`, both golems in `ore_golem`. Moving the pieces does not split a group. `talk_rules.json` start_mood hostile (about 46 to 47) and `cave_crawler_fight_xp` 40 (about 163) are unchanged. `words.json` lines 32 to 33 (mon_1 "Cave crawler", mon_2 "Ore golem") are unchanged.
- **Kills: keyed by SPOT (piece id).** `UDDGameStore::MarkMonsterDead(SpotId, ...)` (`DDGameStore_World.cpp` about 1136 to 1160), `DDSceneCreature.cpp` about 191 (check on spawn), `DDGameStore_Play.cpp` about 981 (mark on kill). Renaming a piece id gives it a fresh kill record. Old kill records under the old ids are no longer matched. This is intended for the moved pieces (records only).
- **Loot:** loot comes from authored drop tables per monster type (GDD, Fight). Nothing in Source references the moved ids (grep: no hits for `enc_gallery`, `enc_mess`, `fig_enc_mess`, `fig_enc_gallery` in Source). STATIC.
- **Traps:** `collapsed_gallery`'s trap_pit is kept and not moved.
- **Quest route:** `figure_ore_lift_quest.json` line 8 routes by room (`collapsed_gallery` is still a room), so unchanged.
- **Tests that look for the old places:** see section 7 (records, not edited).
- **Bandits and boss:** not touched (`new_room` "Bandit camp", `fig_enc_bandit_patrol_1`, `fig_enc_bandit_toll_1`, `boss_room_bandit_boss`).

## 4. The live floor and the map frame

- The live floor is `floor1_map_16.json`, loaded by `DDFloorMapActor.cpp` line 226 (`MapFile = TEXT("floor1_map_16.json")`). `ADDFloorMapActor` is spawned at zero by `DDDemoDirector.cpp` line 135. Cell centre = (N.x × 800, N.y × 800). STATIC.
- `DDDemoDirector.cpp` line 118 comment still says "squares". Stale; not changed (shared file, small-edit rule).
- `floor1_map.json` and `floor1_map_squares.json` are the old squares-era files. Not loaded. They still list `enc_gallery_1` and `enc_mess_1`. Records; not edited.

## 5. Character HP: a finding for the Systems Designer

- The design's "standard buy" (STR 15, DEX 10, CON 15, INT/WIS/CHA 9) costs 31 points. `rules.json` `creation_points` is 27, and `FDDRules::PointBuyLegal` (DDRules.cpp 1195 to 1209) rejects it. `UDDGameStore::NewCharacter` (DDGameStore_Play.cpp 144 to 177) returns no character. EXECUTED: run `test_t008_fights_crawler_test_20261225T220439Z` gave `start fight 1 | FAIL | new_character: None`.
- So the design's "expected HP 16" came from a buy the game cannot make. Flagged to the Systems Designer (FACT-FINDERS below).
- Legal 27-point buy used in the test: STR 13, DEX 9, CON 14, INT/WIS/CHA 9 (cost = value − 6: 7 + 3 + 8 + 3 + 3 + 3 = 27, exactly the cap). Warrior HP = 14 + floor((CON − 10) / 2) = 14 + 2 = 16. EXECUTED (run 231155Z rows 1, 11, 21 read hp=16).
- `dd_moves._stats` gives CON 9, which is 13 HP, not 16. The test does not use it; it builds its own creation.
- Starting kit already wears `wpn_knife` (rules.json about 488 to 491), so no wear step is needed. The test checks `_gear_text()` first. EXECUTED (row 3 PASS "already worn from start kit").

## 6. Test wrapper and the DDSceneDoorway error

- Run 225338Z, after fight 2, printed `SCRIPT | FAIL | unexpected error: DDSceneDoorway: Internal Error - ObjectInstance is null!` during go_up.
- Likely cause (SIMULATED, not proven): `Tests/dd_moves.py` `_walk_through` (about lines 788 to 816) calls `dw.get_actor_location()` at about line 804 with no guard. `_doorway_list()` (about 779 to 785) is also unguarded.
- Mitigation in my test (not a Source change): `_run(fn, label, retry)` wraps each step, writes a FAIL row with the traceback tail, and retries go_up once after 2 s. It did not recur in run 231155Z (no FAIL row for go_up; fights 1 to 3 all ran).
- `dd_moves.py` is a shared helper, not in my brief, so I did not edit it. Open for its owner (ISSUES).

## 7. Old-place records (not edited)

These still name the old places. They are records or picture scripts, not checks of the new layout. Not edited (crew rule: write only to paths the brief names).
- `Tests/shell_checks_result.txt` line 224.
- `Tests/t006_fin_move_dungeon_shots.py` (CRAWLER_SPOT (5000, 1600) line 53, GOLEM_SPOT (6200, 1600) line 54, MESS_SPOTS line 52). Picture script; will walk to the old spots.
- `Tests/t006_creatures_shots.py` line 68. Picture script.
- `Tests/t006_fin_pics.py` line 83. Picture script.
- `Tests/grid_match_result.txt`, `Tests/t006_qa_dungeon_result.txt`, `Tests/t007_switch2_result.txt`, `Tests/t006_scan_town_grid.csv`, `Tests/t006_fin_pics_dungeon_b_result.txt`, `Tests/t006_creatures_shots_result.txt`, `Tests/t008_sound_run_results.txt`-type result files.
- `floor1_map.json`, `floor1_map_squares.json` (old squares-era data; not loaded).
- Save files under `Saved/SaveGames/DD/` and old editor logs also mention the old ids.
- `shell_checks_test.py` lists `collapsed_gallery` in BASE_NODES. The room still exists, so it is unaffected.

## 8. Doors and reachability (EXECUTED: `work/T008/code/fights_door_bfs.py`, read-only, on the live edited map: 182 edges, 161 nodes)

All-door counts from town_entrance: entry_hall 1; mess_hall 2; collapsed_gallery 2; foreman_office 3; slag_passage 3; ore_lift 3; smelter_hall 4; barracks 4; room_4_3 5; new_room 5; toll_hall 5; storeroom 5 (not reached by plain doors); room_3_2 7; hidden_cache 6 (not reached by plain doors); boss_room 6; descent 7.
- hidden_cache is reached only through secret, locked or stuck doors. It joins new_room (the bandit camp) by plain door e16. So the second crawler is in a room next to the bandit camp. Flagged.
- The earlier assumption that room_3_2 was 5 doors was wrong: it is 7.

## 9. Things I found and did not change

- The nine `fig_enc_new_*` creature pieces were not checked against the planned spots. Open.
- The minimap footprint overlaps in the editor log (below) are in existing data, not in my pieces.

## 10. Open decision for the user (not decided; not mine to make)

- Two crawlers still lose by the design's numbers (about 4 to 5% win). I moved the second crawler deeper, which is the design's recommended option (a): keep the numbers, place the second crawler deeper.
- Option (b), raising HP through creation or a CON minimum, is NOT decided and I did not do it. It changes rules and creation, which are the user's call.

## 11. Editor log (run 231155Z, `work/unreal_logs/shots/test_t008_fights_crawler_test_20261225T231155Z/editor.log`)

- LogD3D12RHI: TSR 16-bit VALU warning (driver). Not related to my work.
- LogTemp `DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)` (x3) and `6,4 (smelter_hall, puzzle_controls_site)` (x3). Existing data, not my pieces. For the World Designer.
- LogCharacterMovement "GetSimulationTimeStep() - Max iterations 8 hit ... 'DDDemoCharacter_0', movement 'Walking'" (x2).
- No new script exceptions. The DDSceneDoorway error did not recur in this run.

## 12. Evidence and NOT RUN

EXECUTED:
- Builds: `build_20261225T233224Z.log` (EXIT=0, up to date), `build_20261225T215137Z.log` (EXIT=0), `build_20261225T215002Z.log` (partial).
- Test runs: `test_t008_fights_crawler_test_20261225T231155Z.log` (EXIT=0, three fights), `..._225338Z.log` (EXIT=0, two fights), `..._220439Z`, `..._222110Z`, `..._224345Z` (earlier runs that found the fixes listed in section 5 and section 6).
- Door BFS tool on the live map.

STATIC: data edits, DDAmbush.cpp reading, clearance checks, grep ties (section 3).

SIMULATED: the design's win rates (`work/T008/design/fights.md`).

NOT RUN:
- No ambush test in the editor (change 4 is built but not played).
- The Wait/Switch death path after fight 1 was not exercised (the hero died in the mess hall, and that path was not part of the brief).
- The two golem rooms and the hidden_cache crawler were not played (the brief did not ask).
- Monster group, peace (talk/negotiation), loot and trap behaviour were not run in the game; only checked in code.
- Pictures: none viewed. The three auto shots in the run folder (`shot_18-12-20.png`, `shot_18-12-50.png`, `shot_18-13-21.png`) were not checked for scale, per the temp note on chest sizes.
- QA verdict: none. QA tests.
- Ledger: `agent_design/tests/run_ledger.csv` is filled by the launcher, label prefix T008. Not hand-written. Look at the rows for `test_t008_fights_crawler_test`.

## 13. Other pieces and missing report

- `work/T008/software_report_sw-rest-ambush.md`, cited in the brief, DOES NOT EXIST. I could not read the ambush piece's report. The DDAmbush change here follows the brief's wording only. Open (ISSUES).

## FACT-FINDERS requests

- FACT-FINDERS: Systems Designer - Please confirm the placements of the three moved creatures (mess crawler at the door; second crawler in hidden_cache, 6 doors; golems in room_4_3, 5 doors, and room_3_2, 7 doors), and whether hidden_cache being reachable only through secret, locked or stuck doors, plus the plain door e16 into the bandit camp new_room, is acceptable for a crawler. Also: the design's "standard buy" (STR 15, DEX 10, CON 15, INT/WIS/CHA 9) costs 31 points and is illegal under creation_points 27, so its "expected HP 16" does not hold. A legal 27-point buy (STR 13, DEX 9, CON 14, INT/WIS/CHA 9) gives 16 HP. Please correct fights.md.
- FACT-FINDERS: Systems Analyst - The three fresh-warrior fights left 0, 11 and 5 HP (run 231155Z), and earlier 4 and 7 (run 225338Z): five wins, one loss in six. Is the Systems Designer's 78% win prediction for changes 1 to 3 at 16 HP consistent with this, and does the two-crawler problem (4 to 5% win) need the user's decision on raising HP or keeping numbers with the second crawler deeper?
- FACT-FINDERS: QA Tester - Please review `Tests/t008_fights_crawler_test.py` once, and the run rows in `work/unreal_logs/shots/test_t008_fights_crawler_test_20261225T231155Z/t008_fights_crawler_results.txt`. Check whether the mess-hall crawler numbers (health left 0, 11, 5) match the rows. No QA verdict is given here.

STATUS: built
OUTPUTS: work/T008/software_report_sw-fights.md; Plugins/DelveDeeperContent/Content/Data/monsters.json; Plugins/DelveDeeperContent/Content/Data/dungeon_layout.json; Plugins/DelveDeeperContent/Content/Data/floor1_map_16.json; Source/DelveDeeperTest/DDAmbush.cpp; Tests/t008_fights_crawler_test.py (project folder /mnt/c/src/a8_freeform_unreal/DelveDeeperTest); logs work/unreal_logs/build_20261225T233224Z.log, work/unreal_logs/test_t008_fights_crawler_test_20261225T231155Z.log
ISSUES:
- Two-crawler balance: still about 4 to 5% win under the design's numbers. Decision for the user: keep the numbers with the second crawler deeper (placed), or raise HP through creation or a CON minimum (not decided). Owner: Producer, to the user.
- Design error: `work/T008/design/fights.md` standard buy is 31 points, illegal (cap 27). Owner: Systems Designer.
- Missing report: `work/T008/software_report_sw-rest-ambush.md` (cited by the brief) does not exist. Owner: Producer.
- Ambush change 4 not played in the editor. Owner: QA Tester.
- Placements to confirm: room_3_2 `span_x` 2 (World Designer); hidden_cache reachable only through secret, locked or stuck doors, with plain door e16 into new_room (the bandit camp). Owner: World Designer and Systems Designer.
- `fig_enc_new_*` (nine creature pieces) not checked against the planned spots. Owner: World Designer.
- DDSceneDoorway error (run 225338Z): likely `Tests/dd_moves.py` `_walk_through` line ~804 (unguarded `get_actor_location`). Mitigated in my test; cause not proven. Owner: whoever owns dd_moves.py (QA Tester or Software Engineer).
- Stale: `DDDemoDirector.cpp` line 118 comment says "squares". Owner: Software Engineer.
- Old-place records and picture scripts (section 7) still name the old places. Owner: QA Tester (update when re-running).
- Minimap footprint overlaps in existing data: foreman_office/puzzle_clue_site (5,2) and smelter_hall/puzzle_controls_site (6,4). Owner: World Designer.
- Test wrapper did not show the go_up error in the last run; it was not proven fixed. Owner: QA Tester.
- Old values for the Producer to restore if needed: monsters.json mon_1 dmg_min 3, dmg_max 6, attack_s 1.0. Old places: the second mess-hall crawler (`fig_enc_mess_1_2`) at (5000, 1600), mess_hall; golems `fig_enc_gallery_1_1` at (6150, 1850) yaw 225 and `fig_enc_gallery_1_2` at (6200, 1600) yaw 270, both collapsed_gallery. Owner: Producer.
- FACT-FINDERS lines above (Systems Designer, Systems Analyst, QA Tester).
