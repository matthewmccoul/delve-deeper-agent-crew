version: 1
task: T008
author: development-software-engineer (piece: sw-rest-ambush / dungeon-rest)
status: needs-revision (not seen-working; only the Producer marks that)
inputs read: work/T008/briefs/T008-sw-rest-ambush.md; work/T008/software_report_sw-rest-2.md (item 4 plan); work/T008/design/floor.json; floor1_map_16.json; DDAmbush.cpp; DDSceneLayout.cpp; DDSceneCreature.h; DDDemoDirector.cpp; DDMenuShop.cpp (rest flow); temp notes t008-*.
evidence label: EXECUTED for build and test runs (logs below); STATIC for code reading.

## 1. What was asked
Fill `DDAmbush::Begin(UWorld*)` so that a dungeon rest broken by an ambush starts a fight: one group of one kind, from the hero's area, at most three creatures, awake, placed 4 to 6 m from the hero, inside the room, ordinary creatures, gone on level reload. Extend `Tests/t008_rest_test.py` (the file did not exist; I created it, see ISSUES).

## 2. Changes (project Source, most recent fork; each file written once)
1. `DDDemoDirector.h/.cpp`: new `ADDDemoDirector::NodeIdAt(const FVector&)`. Returns the room rectangle that contains a world point (nearest centre if several). Corridors are in no rectangle and return empty.
2. `DDSceneCreature.h`: `StartAmbush()` (sets `bAlerted`); `IsHunting()` made a `UFUNCTION(BlueprintPure)` so Python can read it (shared header; small edit).
3. `DDSceneLayout.h/.cpp`: `SpawnAmbushCreature(Model, WorldFeet, WorldYaw, UniqueId)`. Not in FigureSpots, so a level reload removes it.
4. `DDAmbush.cpp` (was an empty stub, now about 281 lines): reads floor data (`floor1_map_16.json`) for rooms, areas and kinds; kind from the hero's room, else the nearest room of the same area with a kind, else the nearest room of any area; bandits and the boss are excluded; `FindSpot` tries 24 random points in the 400-600 cm ring, traces down to the floor, requires the floor point to be in the hero's room, a clear sight line, no blocking overlap, and 150 cm spacing from other ambushers. Logs every outcome with the prefix `[T008 ambush]`.
5. `Tests/t008_rest_test.py` (created): rests (Z, Yes, Continue), reads the ambush log line, measures distances at placement, checks count, kind, distance and death, polls hunting and attack, turns the camera to the nearest creature, takes ONE picture `ambush`.

## 3. Evidence
- Builds (EXECUTED): `work/unreal_logs/build_20261225T170647Z.log`, `..._170955Z.log` (EXIT=0), `..._171858Z.log`, `..._171914Z.log`: Succeeded. After the IsHunting UFUNCTION edit: `build_20261225T180113Z.log`: Succeeded, EXIT=0. Earlier failures in other agents' files (DDTalk.h C4430, DDDemoHUD.cpp NoPageOpen access) are not mine; later builds passed. No C++ build since my last edit; the 205325Z test ran on that build.
- Test runs (EXECUTED): 181449Z, 135721Z, 140727Z, 205325Z (current). Results: `Saved/Screenshots/T008/t008_rest_test_results.txt`; run log `work/unreal_logs/test_t008_rest_test_20261225T205325Z.log`; screenshots `work/unreal_logs/shots/test_t008_rest_test_20261225T205325Z/`.
- Run 205325Z rows: start_hero PASS; go_down PASS (DUNGEON); read_hero PASS; ambush after dungeon rest PASS ("3 x mon_1 from area_upper (source mess_hall) into hero room entry_hall"); creatures placed FAIL (2D distances 562, 395, 542 cm against 400-600); creatures hunting PASS; picture PASS (ambush.png saved); creatures attack PASS (hero HP 13 to 8); summary FAIL only because of the distance row.
- Editor log (run 205325Z): 3 warnings, none from my code: a D3D12 TSR 16-bit VALU driver warning; two minimap footprint overlap warnings (5,2 foreman_office / puzzle_clue_site; 6,4 smelter_hall / puzzle_controls_site). No "model missing" warning. `python3 -I orchestration/editor_log.py` was not run separately in this session; the figures above come from the run output.

## 4. Open problems (honest status)
- **Distance (not solved).** One creature read 395 cm, under the 400 cm minimum. The ring is applied to the probe point in FindSpot, not to the final floor point (`Feet`). The creatures start hunting at spawn and walk about 36 cm/s, so a reading taken after the rest's polls is already late. I have NOT proved which of these causes it. Planned fix (not yet made, because it needs a build and a run): check `Dist2D(Feet, HeroLoc)` in [400, 600] inside FindSpot, and record the distance in the log at the moment of spawn in `Begin`.
- **Picture (not satisfied).** `ambush.png` (run 205325Z) shows the rock wall and a torch, with HUD HP 13/13 and "Something finds you in your sleep!". No creature is clearly visible at the right size, even after the camera turned to the nearest one. The cause is not found. Hypotheses: the camera turn does not hold after the teleport; creature Z or position is off (SpawnAmbushCreature round-trip); lighting. Planned diagnostics: print creature world locations, hero location and controller yaw at the picture moment (text rows); if needed one extra diagnostic shot with `orchestration/unreal_shot.sh <label>`. The one deliverable picture stays `ambush`.
- **Fight.** The earlier run 140727Z ended with the hero dead (HP 8 to 0). Run 205325Z: HP 13 to 8 with no death yet. No mid-fight heal in the test. Fight to the end, XP, loot: NOT RUN.
- **Reload rule:** NOT RUN (the creatures are not in FigureSpots, so a reload should remove them; not tested).

## 5. Final gap table (this piece)
| Requirement (brief) | Status | Evidence |
|---|---|---|
| Ambush starts from a broken dungeon rest | implemented (EXECUTED) | 205325Z row 4 |
| One group, one kind, at most 3, awake | implemented (EXECUTED) | row 5: 3 x mon_1, hunting |
| Placed 4 to 6 m, inside room | partial | row 5 FAIL: 395 cm |
| Ordinary creatures, normal XP/loot | NOT RUN | - |
| Gone on level reload | NOT RUN | - |
| Picture of the ambush | partial | ambush.png, no clear creature |

## 6. ISSUES
- Owner: Producer. Rule question: a rest outside every room (corridor, mine mouth town_entrance) gives no ambush ("hero is not in a room"). Keep, or ask for a nearest-room fallback?
- Owner: Producer. "Nearby" is read as same area (area_upper or area_lower) of the floor as the hero; to confirm.
- Owner: Producer. PROPOSAL values needing approval: 25% ambush chance (existing DungeonAmbushPct), 4 to 6 m ring, 150 cm spacing, 3 creature cap.
- Owner: me (next run). Fix the distance check in FindSpot; add the diagnostics and one new picture; rebuild with `orchestration/unreal_build.sh`; rerun the test; read the results and view the picture.
- Owner: me. `Tests/t008_rest_test.py` was missing; I created it rather than extending it.
- Owner: shared-header owner. `DDSceneCreature.h` IsHunting UFUNCTION edit; `DDSceneLayout` gets a new public method.
- Owner: Dev Theatre or other agents. Build failures in DDTalk.h and DDDemoHUD.cpp (not mine; later builds passed). Minimap footprint overlap warnings at 5,2 and 6,4 (not mine).
- Owner: Producer. Bare-figure fallback in AddFigure (if CreatureSpecFor fails) and the figure-mesh ownership assumption are unverified edge cases.

FACT-FINDERS: research - Unreal: does a first-person camera keep a controller yaw set by SetControlRotation right after a teleport, and what is the usual reason a spawned skeletal creature is missing from a first-person frame at 4 to 6 m? Needed to fix the picture; I have run out of budget for this session.

Only the Producer marks "seen working". I have not.

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-rest-ambush.md; Source/DelveDeeperTest/DDAmbush.cpp; Source/DelveDeeperTest/DDSceneLayout.cpp/.h; Source/DelveDeeperTest/DDSceneCreature.h; Source/DelveDeeperTest/DDDemoDirector.cpp/.h (project: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/); Tests/t008_rest_test.py; Saved/Screenshots/T008/ambush.png; Saved/Screenshots/T008/t008_rest_test_results.txt; work/unreal_logs/test_t008_rest_test_20261225T205325Z.log
ISSUES: see section 6 (distance check and picture open, owner: development-software-engineer; corridor rule and "nearby" rule, owner: Producer).
REVIEW: not requested.
