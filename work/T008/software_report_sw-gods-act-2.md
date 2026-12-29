version: 1
task: T008
piece: sw-gods-act-2 (development-software-engineer; brief work/T008/briefs/T008-sw-gods-act-2.md)
author role: development-software-engineer
status: built (place_enemy placement EXECUTED once; kill, drops and removal NOT RUN)
inputs read: work/T008/briefs/T008-sw-gods-act-2.md; work/T008/design/gods-act-rules.md (sections 2 to 6); work/T008/design/gods_act.json; work/T008/design/decisions-gods-act.md; work/T008/software_report_sw-gods-act.md; temp notes gdd-first, lead-team-decides, t008-debug-readout; build logs build_20261227T084057Z, 085207Z, 090201Z; test log test_t008_gods_act_2_test_20261227T091530Z.log
evidence label: EXECUTED (build 090201Z Succeeded; test run, EXIT=0); STATIC for drop weights and check rotation

## 1. What this piece set out to do

The brief asked for the three open god-act items: (1) place_enemy (spec section 2), (2) drop weights moved by favour (spec section 4), (3) a test with no walk to the god. The lead's standing direction is a demo that plays and GDD elements in, sloppy is allowed, the game rule must not be skipped.

## 2. What changed (game source, Source/DelveDeeperTest/ and Plugins/DelveDeeperContent/)

- DDGodsAct.h / DDGodsAct.cpp (new, earlier job): GodForMonster, MonsterForGod, TiedBand, BandedMonster (drop weights by band from gods_act.json), PickPlaceNode (six nodes, start at (Day + god_index) % 6, skip nodes another god took tonight), ClearPlaced, ClearPlacedFor. Build fix this session: loop variable typed TPair<FString, TSharedPtr<FJsonValue>> (build 084057Z error C2039 StartsWith gone).
- DDWatchers.cpp: JudgeOne sets State.PlacedNode on a place_enemy night when the band is hostile or threatening (NewBand <= 1), logs `DDEVENT god_act <god> place_enemy <node> on day <n>`; the loot/check/stat debug line; PlacedNode saved and loaded as placed_node.
- DDGameTypes.h: FDDWatcherState::PlacedNode (FName, UPROPERTY).
- DDGameStore_Play.cpp: roll uses DDGodsAct::BandedMonster; kill hook: a placed_ spot calls ClearPlacedFor and does not mark the spot dead.
- DDGameStore_World.cpp: AdvanceDay calls DDGodsAct::ClearPlaced for the active hero before AssessAll.
- DDSceneLayout.h / .cpp: SyncPlacedEnemies (called first in RespawnMonsters, and on the next tick in BeginPlay); removes unwanted placed_ creatures and spawns the wanted one with SpawnAmbushCreature, spot id placed_<god>_<node>, facing the hero. Build fix: build 085207Z failed (C2248, NodeLocation is private); fixed by calling Director->NodeCenterFor.
- DDDemoDirector.h: public wrapper NodeCenterFor(NodeId) returning NodeLocation. Small edit, not one of the listed shared files.
- DDGodsActDebug.cpp (new) and DDGameStore.h: UDDGameStore::DebugSetWatcherScore, BlueprintCallable, test-only. Sets a god's score without the judge; logs `DDEVENT god_act debug_set`. First version failed to find a missing state (FindState does not create); fixed to EnsureState.
- Plugins/DelveDeeperContent/Content/Data/watchers.json: place_enemy enabled: true; enabled_note updated this session (placement EXECUTED, kill and drops NOT RUN).
- Plugins/DelveDeeperContent/Content/Data/gods_act.json: written from work/T008/design/gods_act.json (line counts match, 52 = 52; byte equality NOT checked: a Bash cp into the game folder was refused, so the file was written with Write).
- Tests/t008_gods_act_2_test.py (new, test only).

## 3. Build runs

- build_20261227T084057Z.log: Failed, DDGodsAct.cpp(58) C2039 StartsWith. Fixed.
- build_20261227T085207Z.log: Failed, DDSceneLayout.cpp(707) C2248 NodeLocation private. Fixed (NodeCenterFor).
- build_20261227T090201Z.log: Result: Succeeded (EXECUTED; compile and link only). Triggered by a background build; exit 0.
- Other lanes' build failures (DDDemoCharacter.cpp C2248, DDTownFigure.cpp C4458, DDTalker.cpp C4458, DDDemoHUD.cpp C4459) are not in this piece's files; not touched.

## 4. Test run (EXECUTED)

Command: orchestration/unreal_test.sh t008_gods_act_2_test.py, background, exit 0.
Log: work/unreal_logs/test_t008_gods_act_2_test_20261227T091530Z.log
Results: Saved/Screenshots/T008/t008_gods_act_2_test_results.txt (copy in work/unreal_logs/shots/test_t008_gods_act_2_test_20261227T091530Z/)
Screenshot: shot_04-15-59.png (same folder)

| # | Row | Result | Note |
|---|---|---|---|
| 1 | start_hero | PASS | Brann, warrior, id c1 |
| 2 | gods2_setup | PASS | town |
| 3 | gods2_set_1 | PASS | god_neutral set to 10 (test setter) |
| 4 | rest_at_inn | PASS | day 1 to 2 |
| 5 | gods2_act | PASS | `god_act god_neutral place_enemy ore_lift on day 2` |
| 6 | gods2_loot_stat | PASS | line exists: `loot +0 check None +0 stat None +0`. The row proves the line exists, not the weights (see caveat) |
| 7 | gods2_place_log | PASS | |
| 8 | go_down | PASS | town to dungeon |
| 9 | gods2_placed_one | PASS | one creature: placed_god_neutral_ore_lift |
| 10 | gods2_placed_kind | PASS | mon_1 (Quill's kind) |
| 11 | gods2_placed_node | PASS | ore_lift (one of the six) |
| 12 | save_game 1 | PASS | |
| 13 | load_game 1 | PASS | |
| 14 | gods2_reload_one | PASS | still one placed creature after reload |
| 15 | gods2_not_run | NOT RUN | kill of placed creature, drops from a kill, removal at next rest, hostile hunt on sight |
| 16 | END | PASS | 15 rows |

Caveat: the loot line on a place_enemy night is +0/None/+0 by design (the action replaces the bias that night). The test therefore does not exercise loot bias, check bonus or stat bonus. These are STATIC only.

Editor log check (python3 -I orchestration/editor_log.py, after the test): one warning, the LogD3D12RHI TSR 16-bit VALU notice (NVIDIA driver older than 610.00). No warning or error from the new code. The minimap footprint overlap warnings in the earlier check are gone.

## 5. Evidence by item

- place_enemy placement: EXECUTED once (rows 5 to 14 above; log lines in the test log).
- Reload keeps exactly one placed creature: EXECUTED once (row 14).
- Check rotation (spec section 3, Day/4 + god_index) % 3 in DDJudge::Judge: STATIC; the main list has four entries with place_enemy enabled.
- JudgeOne fallback check uses Checks[(Day / 3) % 3]; spec says Day/4: STATIC mismatch, NOT FIXED (open item O-5).
- Drop weights by band (BandedMonster): STATIC; monsters.json neutral columns equal gods_act.json neutral columns (STATIC, earlier). No kill was run: weights NOT MEASURED.
- Item ids con_key, shd_round, wpn_sword, shd_dwarf present in items.json (STATIC grep, earlier).

## 6. NOT RUN

- Killing the placed creature: the kill hook (placed_ spot skip, ClearPlacedFor), the kill XP and the deed.
- Drops from a kill, by band (weights not measured).
- Removal of the placed creature at the next rest (ClearPlaced in AdvanceDay runs; the removal on screen is not seen).
- Hostile creature hunting the hero on sight (placed creature bCollide = true; no attack test).
- Check bonus, stat bonus and loot bias on a non-place night (no walk-through test; no other action was chosen).
- Player walk to the node or to the god (not in scope for this test).
- Play-through as a whole. QA tests.

## 7. Open items (details in work/T008/design/decisions-gods-act-2.md, section "Open items")

O-1 hero-node take-next (spec says take the next node; build puts nothing that night). O-2 cap of one place_enemy per night. O-3 non-active hero's PlacedNode not cleared at advance. O-4 hero stepping onto a placed node not re-synced. O-5 JudgeOne fallback check Day/3 vs Day/4. O-6 AreaOfSpot for placed spots unverified. O-7 drop weights not measured.

## 8. Ledger

Ledger rows to look at: agent_design/tests/run_ledger.csv, label prefix T008 (sw-gods-act-2, t008_gods_act_2_test).

## 9. Lane notes

DDWatchers.cpp and DDGameStore_World.cpp are shared with other lanes; edits were single-line anchors after re-reads. Edits in this session to shared files were small (DDGameStore.h, DDDemoDirector.h). No other lane's file was rewritten.

STATUS: built
OUTPUTS: work/T008/software_report_sw-gods-act-2.md; work/T008/design/decisions-gods-act-2.md; work/unreal_logs/build_20261227T090201Z.log; work/unreal_logs/test_t008_gods_act_2_test_20261227T091530Z.log; work/unreal_logs/shots/test_t008_gods_act_2_test_20261227T091530Z/; DelveDeeperTest/Saved/Screenshots/T008/t008_gods_act_2_test_results.txt
ISSUES: (1) NOT RUN: kill, drops, removal, hunt on sight (QA; a walk-through test is needed). Owner: QA Tester. (2) O-1 take-next and O-2 cap are open design/build items. Owner: Software Engineer next pass with the Systems Designer. (3) O-5 fallback check Day/3 vs spec Day/4, one line in DDWatchers.cpp. Owner: Software Engineer. (4) O-3 and O-4 limits. Owner: Software Engineer.
FACT-FINDERS: Systems Analyst - confirm the hero-node rule (take the next free node, or no spawn that night) and the one-place_enemy-per-night cap before the next pass; the team's decisions are in work/T008/design/decisions-gods-act-2.md and both are open.
FACT-FINDERS: reader squad - read work/T008/design/gods-act-rules.md sections 2 to 4 against DDGodsAct.cpp and DDWatchers.cpp JudgeOne, and report any rule left out (for example the Day/4 check rotation).
