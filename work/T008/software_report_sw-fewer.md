version: 1
task: T008
piece: fewer-monsters (job sw-fewer)
author: development-software-engineer
status: built (not tested: QA Tester has not tested this)
inputs read: work/T008/briefs/T008-sw-fewer.md; work/T008/design/day-rules.md (section 4); Plugins/DelveDeeperContent/Content/Data/rules.json (suppression, respawn); dungeon_layout.json; floor1_map_16.json; monsters.json; Source/DelveDeeperTest/DDGameTypes.h, DDGameStore.h, DDGameStore.cpp, DDGameStore_World.cpp, DDGameStore_Play.cpp, DDWatchers.cpp, DDSceneLayout.cpp, DDSceneCreature.cpp; Tests/dd_moves.py; Tests/t008_day_play_test.py; temp_notes T008 (test-scripts, job, one-editor, run-command, giant-chests, hobb, debug-readout)
evidence: EXECUTED for the build and the test run (logs below); STATIC for code reading

## What was built

1. **Area on the kill record.** `FDDDeed` (DDGameTypes.h 366-372) has `Area` (FName, NAME_None for old saves) and `Pending` (int32). A kill is written once per (Id, Area) record: `kill:<MonsterId>`. `AddDeed` (DDGameStore_Play.cpp 610-632) adds to `Pending` for kills, and on an existing record increments Count and Pending together. `ResolveMonsterKill` (DDGameStore_Play.cpp 987-989) takes the area from `AreaOfSpot(SpotId)` and passes it to `AddDeed` and `MarkMonsterDead`. Save and load of `area` and `pending` are in DDGameStore.cpp (DeedToJson about 306-316; DeedFromJson 318-327: missing fields load as NAME_None and 0, so old saves load).
2. **Suppression at day advance.** `AdvanceDay` (DDGameStore_World.cpp 247-313) per day: `RecoverSuppression()` first (Pct *= 1 - recovery/100, recovery 20), then on the first day of the call `ApplyKillCuts()`, then a respawn roll for each dead entry with chance `RespawnPctPerDay * (1 - Cut/100)`, where `Cut = GetSuppressionPct(MonsterId, Area)`. `ApplyKillCuts` (350-415) totals the Pending kill deeds per (kind, deed area): added = min(kills x 10, 30 type cap); Pct = min(Pct + added, 60 total cap); Pending is cleared on every deed. Alignment has no part (see ISSUES, conflict with day-rules.md section 4).
3. **Test.** `Tests/t008_fewer_test.py` in `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/` (about 230 lines). Reads the numbers from rules.json at run time. AreaOfSpot is C++ only and is not callable from Python, so the test works out each spot's area the way BuildSpotAreas does (dungeon_layout.json figure -> floor1_map_16.json node -> area) and checks the area the store records for each kill against it.

## Evidence

- **Build, EXECUTED.** `orchestration/unreal_build.sh`, log `work/unreal_logs/build_20261227T001420Z.log`, exit 0, "Target is up to date" with 0 actions. The DLL `Binaries/Win64/UnrealEditor-DelveDeeperTest.dll` is newer than every source file this task touched (checked by Glob sort on modification time). So the current C++ is what was run.
- **Test run, EXECUTED.** (Run label and folder below.) `orchestration/unreal_test.sh t008_fewer_test.py`, visible editor, run label `test_t008_fewer_test_20261227T001709Z`. The top-level `work/unreal_logs/test_t008_fewer_test_20261227T001709Z.log` is 0 bytes; the content is in the run folder `work/unreal_logs/shots/test_t008_fewer_test_20261227T001709Z/` (t008_fewer_test_results.txt 4.6 KB, editor.log 657 KB, window_log.txt, two screenshots). Cite those, not the empty file. Exit 0; the script reached END with 58 rows, all PASS. The editor log shows one warning, unrelated (`LogD3D12RHI: TSR 16-bit VALU is disabled on NVIDIA ... drivers older than 610.00`).

### What the run showed (rows from the results file)

- Four kills of mon_1 (cave crawler) through `resolve_monster_kill`, spots fig_enc_new_04_1, fig_enc_new_07_1, fig_enc_new_07_2, fig_enc_new_01_1. Each dead record's area is area_bandit. Kill deeds: 4, pending 4, one area.
- Save slot 1, load: 4 dead, pending 4, cut 0.00.
- Day-by-day cut for mon_1 / area_bandit: 30.00, 24.00, 19.20, 15.36, 12.29, 9.83, 7.86, 6.29, 5.03, 4.03, 3.22, 2.58, 2.06, 1.65, 1.32, 1.06, 0.84. Each equals the rule (30 x 0.8^(n-1)) within 0.05.
- mon_2 in area_bandit and mon_1 in area_upper: cut 0.00 after day 1.
- Dead count and respawns add up on every day (dead + respawned today = previous dead).
- Save slot 2 on day 4 (cut 19.20, dead 4). Two more days, then load slot 2: day 4, cut 19.20, dead 4 restored.
- Numbers return: cut 0.84 on day 18 (17 advances); dead 1 + respawned 3 = 4.
- Respawns: 3 over the run.

## Findings and open points

- **Respawn rolls are not the same on a replay after a load.** Before the save-and-load, day 5 gave 1 respawn; after loading slot 2 and resting the same day again, day 5 gave 0. The cut is the same in both (15.36). This is the rule working, but the random outcomes differ. Whether the random state should be saved is not in the GDD. Producer to decide (ISSUES).
- **Test randomness.** "some came back" FAILs if no respawn happens over the run. With a 17-day run this is very unlikely, but the test is not fully deterministic unless the seed fixes the rolls.
- **`SnapshotCountOf` (DDWatchers.cpp 260-270)** reads only the first deed record. Kill deeds now have one record per (Id, Area), so a rule that counts kills by area would see only the first one. No rule counts `kill:` ids today, so nothing is affected yet. Latent; not changed here.
- **Area of a spot.** The test derives the area from the data files, not from the store. The store's `AreaOfSpot` is not a UFUNCTION (DDGameStore.h), so it cannot be called from Python. The test checks the recorded area against the derived one.
- **Map file.** `BuildSpotAreas` reads `floor1_map_16.json` (DDGameStore_World.cpp 205). The test uses the same file. `floor1_map.json` and `floor1_map_squares.json` also exist and are not used for areas.
- **Spot id = figure id** (DDSceneLayout.cpp 754-755 and 568; DDSceneCreature.cpp 79, 172). Confirmed by reading; the run found the dead records under those ids.
- **Kill drops in the town.** Kills in TownLevel call DropOnGround at the origin (known open item from my earlier notes). The screenshot `shot_19-18-06.png` (Day 14) shows a "Take what is here" pile in front of Ada. Probably that drop. Not judged here.

## NOT RUN

- Old save (no `area` field) loading: no old save file used; reading only (DeedFromJson defaults).
- Ambush rests and dungeon-level respawn visuals: not run.
- Respawned monsters' placement on the floor in the dungeon: not run; the test is in the town level and reads records only.
- Visual check of the dead/respawned monsters in the dungeon: not run.
- Balance of the numbers: the numbers are PROPOSAL in rules.json (`_status`), not approved.

## Conflict to resolve

day-rules.md section 4 says the cut is per "kind (and alignment, where the group has one)". The brief says alignment has no part. The GDD says "matching creature types and/or alignments". The code keys by (Kind, Area) only, following the brief. Needs a decision from the Producer and the Systems Designer before alignment is added.

## Ledger

Label prefix T008; the test run label is `test_t008_fewer_test_20261227T001709Z`. Look at `agent_design/tests/run_ledger.csv` for that row. I did not write to the ledger.

## Files

- `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_fewer_test.py` (new)
- `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/` (DDGameTypes.h, DDGameStore.h, DDGameStore.cpp, DDGameStore_World.cpp, DDGameStore_Play.cpp; the earlier-task edits, built now)
- `work/T008/software_report_sw-fewer.md` (this file)
- Logs: `work/unreal_logs/build_20261227T001420Z.log`; run folder `work/unreal_logs/shots/test_t008_fewer_test_20261227T001709Z/` (results, editor log, screenshots). The top-level test log file is empty (0 bytes).

STATUS: built
OUTPUTS: work/T008/software_report_sw-fewer.md; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_fewer_test.py; work/unreal_logs/shots/test_t008_fewer_test_20261227T001709Z/t008_fewer_test_results.txt; work/unreal_logs/shots/test_t008_fewer_test_20261227T001709Z/editor.log
ISSUES:
- Producer and Systems Designer: alignment conflict (day-rules.md section 4 vs brief vs GDD). Code is by (Kind, Area) only until decided.
- Producer: should the random state be saved so a replay after load gives the same respawn rolls? Not in the GDD.
- QA Tester: test the numbers and the old-save load (not run here); check the town-drop pile at the origin.
- Producer: the dungeon-level respawn visuals and ambush rests are NOT RUN.
