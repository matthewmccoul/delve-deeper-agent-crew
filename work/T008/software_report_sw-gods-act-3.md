version: 2
task: T008
author role: development-software-engineer (piece: watchers)
job: sw-gods-act-3
status: version 2 - code written and built; in-editor test (d) run twice: run 1 (b22uuwlj6) had two false FAILs from a test-detection bug, run 2 (bgyftiuqi, after the test fix) PASSES every in-game row; see section 6
inputs read: work/T008/briefs/T008-sw-gods-act-3.md; work/T008/fact_finding/sw-gods-act-2.1-analyst.md; work/T008/fact_finding/sw-gods-act-2.2-squad.md; work/T008/software_report_sw-gods-act-2.md; work/T008/design/decisions-gods-act-2.md; work/T008/design/gods-act-rules.md; work/T008/design/gods_act.json; game copy Plugins/DelveDeeperContent/Content/Data/gods_act.json; DDGodsAct.cpp/.h; DDWatchers.cpp/.h; DDWatchersAll.cpp/.h; DDSceneLayout.cpp (SyncPlacedEnemies); DDGameStore.cpp (RunNight); DDRules.cpp (1627-1670); DDGameTypes.h; DDDemoDirector.cpp; DDGameStore_Play.cpp; DDDemoGameMode.cpp; DDGameStore_World.cpp; Tests/t008_gods_act_2_test.py; Tests/dd_moves.py
evidence labels used: STATIC, SIMULATED, EXECUTED (build only)

## 1. What the brief asked and what was done

| Brief task | Result | Label |
|---|---|---|
| (a) Remove `Node.ToString() == HeroNode` from SyncPlacedEnemies; skip the hero's node once, on the night, in PickPlaceNode | DONE. Condition removed in DDSceneLayout.cpp SyncPlacedEnemies (now `if (Node.IsNone() || !bDungeon)`, with a D-5 comment). HeroNodeFor (DDGodsAct.cpp, ~line 119) gives the hero's node: NAME_None unless Hero.Place == Dungeon; uses the live pawn position when present, else Hero.Position. PickPlaceNode (DDGodsAct.cpp ~140) seeds Taken with that node. Threaded RunNight -> AssessAll(..., HeroNode) -> JudgeOne -> ApplyAct -> PickPlaceNode. No cap added (brief: none needed). | STATIC; build EXECUTED (Succeeded); in-game behaviour depends on section 6 |
| (b) Take-next when an action cannot be done; keep rotation | DONE. DDWatchersAll.cpp `OfferedActions` (~line 145) returns the god's action list for the band in list order (stand-in amounts). DDWatchers.cpp JudgeOne take-next block (~989-1043): tries the picked action; if it cannot be done (ApplyAct returns false), tries the next one in the list once; if that cannot either, logs "does nothing tonight". ApplyAct (DDWatchers.cpp ~850-914) is the only place the actions are applied. Rotation (`(Day + GodIdx) % On.Num()`) unchanged. | STATIC; build EXECUTED |
| (c) LootBias moves gold and item chance; keep the design/game copy check | LootBias: VERIFIED STATIC. DDRules.cpp RollDropsBiased (1633-1646) adds Bias to both GoldPct (line 1638) and ItemPct (line 1642), clamped 0-100. Also confirmed by the simulation below (SIMULATED). Copy check: the design `gods_act.json` and the game copy `Plugins/DelveDeeperContent/Content/Data/gods_act.json` were read in full; they are identical line for line (53 lines each, same text). Byte equality NOT confirmed (wc/cmp are blocked on /mnt/c by the sandbox). | STATIC (loot bias, copy); SIMULATED (loot bias numbers) |
| (d) One short in-editor run: hero stands in the placed enemy's own room, no walking; hit it and it stays; kill it and show the drop; gone after the next rest | Test: `Tests/t008_gods_act_3_test.py`. Run 2 (`test_t008_gods_act_3_test_20261227T102245Z`): placed at ore_lift, hero stood in its room (120 cm, no walk), hit and it stayed, killed (40 XP, 2 gold dropped on the ground at its spot), gone after the next rest (for the kill reason only). Drop shown in run 2; not shown in run 1 (random roll empty). | EXECUTED (editor, visible); see section 6 |
| (e) Roll each kind's table many times at hostile (band 0) and allied (band 4); print counts side by side | DONE as a SIMULATED Python re-implementation. Output: `work/T008/sim/drop_roll_sw-gods-act-3.txt`. Script: `work/T008/sim/drop_roll_sw-gods-act-3.py` (run with `python3 -I`). 200,000 rolls per cell. Not the game's FRandomStream. | SIMULATED |

## 2. Files changed (project: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/)

Source/DelveDeeperTest/:
- DDGodsAct.h — `class UWorld;` forward decl; `FName HeroNodeFor(const UWorld*, const FDDCharacter&)`; `PickPlaceNode(..., FName HeroNode = NAME_None)`.
- DDGodsAct.cpp — includes (DDDemoDirector.h, EngineUtils.h, Engine/World.h, GameFramework/Pawn.h, Kismet/GameplayStatics.h); HeroNodeFor; PickPlaceNode seeds the hero's node.
- DDSceneLayout.cpp — SyncPlacedEnemies: removed HeroNode lookup and the condition.
- DDWatchersAll.h / .cpp — `OfferedActions(Entity, Stage, Day)` (DDJudge namespace).
- DDWatchers.h / .cpp — ApplyAct (new, static); JudgeOne takes HeroNode and runs the take-next block; AssessAll takes HeroNode.
- DDGameStore.cpp — `#include "DDGodsAct.h"`; RunNight passes `DDGodsAct::HeroNodeFor(GetWorld(), Hero)` to AssessAll.

Tests/ (project):
- Tests/t008_gods_act_3_test.py — new (written once, then two edits to its checks, see section 6). Flow: start warrior in town; up to 4 inn rests until Quill's act is place_enemy; go down; expect exactly one placed mon_1 (spot placed_god_neutral_<node>); stand at 120 cm in its room; one swing; check it is alive and still in the level; fight to the kill line (`_fight_to_kill`, which reads the "DDEVENT kill <kind> slain" log line); check the ground pile at its spot for the drop; go up; rest at inn; go down; check no placed Quill creature remains. Rows gods3_setup, gods3_set_n, gods3_place_log, gods3_placed, gods3_hit_stays, gods3_kill, gods3_drop, gods3_gone_after_rest, gods3_not_run.

Work (crew):
- work/T008/design/decisions-gods-act-2.md — version 2 (D-5 hero-node skip recorded; D-6 cap is the existing decision; see ISSUES on the numbering).
- work/T008/sim/drop_roll_sw-gods-act-3.py and .txt — new (SIMULATED).
- work/T008/software_report_sw-gods-act-3.md — this file.

## 3. Build

- `orchestration/unreal_build.sh` — log `work/unreal_logs/build_20261227T100152Z.log`: Result: Succeeded; 8 actions (DDCreatePreview, DDDemoInteractable, DDGameStore_Errand, DDMenuCreate, Module.DelveDeeperTest, link); Total 39.31 s. My edited .cpp files are not in the action list, which implies they were compiled earlier from current sources. Label: EXECUTED (project target build); per-file compile inferred, not seen directly.
- The test file is Python; it needs no rebuild.

## 4. Drop rolls (check e) — SIMULATED

Output: `work/T008/sim/drop_roll_sw-gods-act-3.txt`. Measured vs exact, 200,000 rolls per cell.

| Kind | Outcome | Hostile (band 0) | Allied (band 4) |
|---|---|---|---|
| mon_1 Cave crawler | gold | 32.92% (exact 33%) | 33.05% (33%) |
| | item (any) | 9.96% (10%) | 9.99% (10%) |
| | torch_dark | 6.06% (6%) | 0.86% (0.83%) |
| | wpn_knife | 2.93% (3%) | 1.68% (1.67%) |
| | con_potion | 0.98% (1%) | 4.11% (4.17%) |
| | con_key | 0% | 3.35% (3.33%) |
| mon_2 Ore golem | gold | 33.24% (33%) | 32.98% (33%) |
| | item (any) | 9.96% (10%) | 9.94% (10%) |
| | wpn_hatchet | 6.64% (6.67%) | 1.71% (1.67%) |
| | arm_leather | 2.24% (2.22%) | 2.45% (2.5%) |
| | hlm_iron | 1.08% (1.11%) | 2.42% (2.5%) |
| | shd_round | 0% | 3.36% (3.33%) |
| mon_3 Mine wraith | gold | 32.85% (33%) | 32.95% (33%) |
| | item (any) | 10.04% (10%) | 9.94% (10%) |
| | shd_plank | 6.06% (6%) | 1.56% (1.54%) |
| | hlm_cap | 2.97% (3%) | 2.25% (2.31%) |
| | con_crystal | 1.01% (1%) | 3.01% (3.08%) |
| | wpn_sword | 0% | 3.12% (3.08%) |

Gold average when gold drops: 2.49–2.50 (range 1–4) in every cell.

Loot bias (mon_1, allied): bias −5 → gold 28.05% / item 5.02%; bias 0 → 33.05% / 9.99%; bias +5 → 38.03% / 15.00%. Gold and item chance move together, as the rule says (rules line 40).

Notes:
- Base items the table does not name keep their base weight (BandedMonster). For mon_1, mon_2 and mon_3 every base item is named by the table, so the table weights replace them at each band. The simulation applies the same rule, so no base weight appears in the counts.
- Python random is not the game's FRandomStream. The counts are SIMULATED, not what the game draws.
- The item table's weights come from gods_act.json; the base weights from monsters.json (summary in the script's header).

## 5. Review findings and what was not changed

- Analyst O-5 (still open, team decision): the design spec says `checks[(Day / 4 + god_index) % 3]`; the code's JudgeOne fallback uses `(Day / 3) % 3`. Not changed; the brief did not ask. The take-next path sets the check from the Target name, so only the fallback path uses Day/3.
- Analyst asked whether Hero.Position is current at a dungeon rest start: NO (static). Saved only on arrival and EndPlay (DDDemoGameMode.cpp 395–414). HeroNodeFor prefers the live pawn when one exists, so the hero's node is correct during a dungeon rest. Still open: O-4 (stale Position; no re-sync when stepping onto a placed node).
- O-2: explicit cap of one place_enemy per night. Holds by construction under the stand-in (one judge per entity per day). Explicit cap when the LLM judge arrives.
- O-3: a non-active hero's PlacedNode is not cleared at AdvanceDay (only the active hero's).
- O-6: AreaOfSpot for placed spots unverified.
- O-7: drops by favour were not measured in the game (only in the simulation above).

## 6. In-editor test (d)

Run 1 — `orchestration/unreal_test.sh t008_gods_act_3_test.py`, task b22uuwlj6, log `work/unreal_logs/test_t008_gods_act_3_test_20261227T100805Z.log`, results `work/unreal_logs/shots/test_t008_gods_act_3_test_20261227T100805Z/t008_gods_act_3_test_results.txt`, EXIT=0. Rows:
- start_hero, gods3_setup, gods3_set_1, rest_at_inn (day 1->2), gods3_place_log: PASS. Editor log: `DDEVENT god_act god_neutral place_enemy: place_enemy at ore_lift`.
- go_down, gods3_placed: PASS (one placed creature `placed_god_neutral_ore_lift`, kind mon_1).
- gods3_hit_stays: PASS (after one swing: creature alive, still in the level, hero hp 13). Note: this run's check used `IsMonsterDead(spot)`, which is never set for placed spots; it was changed to the actor's `is_dead` before run 2.
- fight mon_1, gods3_kill: FAIL, **test-detection bug, not a game fault**. The editor log shows the kill: `DDEVENT kill mon_1 slain by Brann: 40 XP, 0 gold` at 10.08.45.703, then `T007 creature placed_god_neutral_ore_lift dies to c1` at 10.08.45.708. The shared `dd_moves.fight_until_done` looks only at `is_dead` and `IsMonsterDead(spot)`, and ResolveMonsterKill (DDGameStore_Play.cpp ~1085–1088) writes no death record for `placed_` spots (it calls ClearPlacedFor instead), so the kill was never seen and the fight ran to its 60 s limit (55 swings).
- gods3_drop_lines: PASS, but a **false pass**: it accepted any DDEVENT line. The kill had dropped nothing (0 gold, no item; ground at the spot empty; gold 20->20; pack 1->1). That is a valid random outcome (about 40% at band 0), not a bug.
- gods3_gone_after_rest: PASS (0 placed creatures for Quill after the next rest). Weak: the kill had already cleared the placement, so this row does not show removal of a living creature.
- gods3_not_run: NOT RUN.

Fix made after run 1 (file `Tests/t008_gods_act_3_test.py`, my own): new helper `_fight_to_kill` detects the kill from the "DDEVENT kill <kind> slain" log line (hero-death check included; no IsMonsterDead). The hit-stays check now uses the actor's `is_dead`. The drop row is now `gods3_drop`: PASS if the ground pile at the spot is non-empty, otherwise NOT SHOWN (a result, not a failure). The shared `dd_moves.py` was NOT edited.

Run 2 — `orchestration/unreal_test.sh t008_gods_act_3_test.py`, task bgyftiuqi (queued behind two tests; exit 0), log `work/unreal_logs/test_t008_gods_act_3_test_20261227T102245Z.log`, screenshots `work/unreal_logs/shots/test_t008_gods_act_3_test_20261227T102245Z/` (5 files), results `Saved/Screenshots/T008/t008_gods_act_3_test_results.txt`. Rows (all as logged):
- start_hero, gods3_setup, gods3_set_1, rest_at_inn (day 1->2), gods3_place_log: PASS. Placed at ore_lift.
- go_down: PASS (town to dungeon, doorway walk, place now DUNGEON). gods3_placed: PASS (one placed creature `placed_god_neutral_ore_lift`, kind mon_1). The hero stood in its room at 120 cm; no walk through the level.
- gods3_hit_stays: PASS (after one swing: alive True, still in level True, hero hp 13).
- gods3_kill: PASS. `DDEVENT kill mon_1 slain by Brann: 40 XP, 2 gold`; gold 20->20 and pack 1->1 (the gold went to the ground pile, not the pack, as the rule says).
- gods3_drop: PASS. Ground at `placed_god_neutral_ore_lift`: one pile, gold 2, no item.
- go_up, rest_at_inn (day 2->3): PASS. go_down: PASS.
- gods3_gone_after_rest: PASS (0 placed creatures for Quill). Weak, as in run 1: the kill had already cleared it.
- gods3_not_run: NOT RUN. END: PASS (15 rows).
- Editor log warnings in run 2 (the same four as run 1; not checked against a pre-change run, so their origin is unverified): LogD3D12RHI TSR 16-bit VALU on NVIDIA (driver); LogTemp `DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)` (x2) and at `6,4 (smelter_hall, puzzle_controls_site)` (x2); LogCharacterMovement `Max iterations 8 hit ... for 'DDDemoCharacter_0', movement 'Walking'`. None names my code. Not run through `editor_log.py` separately; the unreal_test output printed them.
- Screenshots: 5 files in the run 2 folder; not opened for this report.

Result: every in-game row of (d) is EXECUTED and PASS in run 2, with the drop shown in that run. The rows that remain weak or NOT RUN are listed in section 7.

## 7. NOT RUN

- Removal at the next rest of a placed creature that was NOT killed (run 2's gone-after-rest row only shows the kill cleared the placement; the living-creature case is not tested).
- Hero resting inside the placed room (the skip at night in-game; only the code path, STATIC).
- Drop in game over many kills (one kill per run; the drop counts are SIMULATED in section 4).
- Gift path and take-next in game (STATIC only; the test does not force a case where the first action cannot be done).
- Hero resting inside the placed room (the skip at night in-game; only the code path, STATIC).
- Take-next in game (STATIC only; the test does not force a case where the first action cannot be done).
- Loot bias, check bonus, stat bonus on a night with no place_enemy (no in-game run).
- Drop counts in the game (SIMULATED only).
- Byte equality of gods_act.json copies (NOT RUN: wc/cmp blocked; content read line for line).

## 8. Ledger

Ledger check (Dec 27): `agent_design/tests/run_ledger.csv` has rows for the earlier jobs `T008-sw-gods-act` and `T008-sw-gods-act-2`, and NO rows yet for `T008-sw-gods-act-3` (a Grep for `gods-act-3` and `gods_act_3` found none). This run's own row is written when the run ends, so look for `T008-sw-gods-act-3` as the label prefix. The Unreal build and test runs are not in the ledger: they are logged in `work/unreal_logs/` (build_20261227T100152Z.log; test_t008_gods_act_3_test_20261227T102245Z.log).

## 9. ISSUES

- FACT-FINDERS: analyst - confirm that the hero-node skip (D-5 in decisions-gods-act-2.md) and the take-next in ApplyAct/JudgeOne match the brief, and whether the one-cap-by-construction is enough until the LLM judge arrives (O-2).
- FACT-FINDERS: squad - review the edited files listed in section 2 against the rules (gods-act-rules.md lines 27, 33, 40) after the in-editor run.
- Numbering collision: the brief calls the hero-node decision "D-6". In decisions-gods-act-2.md, D-6 is the cap (O-2). The hero-node decision is recorded as D-5. Owner: Producer, to confirm which number the brief means.
- O-5 (Day/3 vs spec Day/4 for the check name in the fallback): team decides; owner: Producer, to route to the Systems Designer.
- O-4 (stale Hero.Position; no re-sync on stepping onto a placed node): owner: software engineer, next job.
- O-3 (non-active hero's PlacedNode not cleared at advance): owner: software engineer, next job.
- Test (d) run 1 had false FAILs from a test-detection bug (placed spots have no death record); fixed in the test file, run 2 passed. Owner: software engineer (done). FACT-FINDERS: squad - review the kill path in ResolveMonsterKill (DDGameStore_Play.cpp ~1073–1147): a placed kill clears the god's node and writes no death record or deed, so `IsMonsterDead`-style checks never see it. Ask whether a placed kill should write a death record. Owner: Producer to route.
- FACT-FINDERS: analyst - the drop only rolls on a kill (about 40% at band 0), so one kill shows a drop only sometimes. Ask whether the team wants the test to repeat kills until a drop shows, or accept NOT SHOWN as a result. Owner: Producer to route to the Systems Designer.
- Byte equality of gods_act.json (design vs game copy) is still NOT confirmed; the sandbox blocks cmp/wc on /mnt/c. Owner: Producer, or a non-sandboxed check.
- Team decision needed: the test asserts the placed creature appears within 4 rests (band 0 rotation). If the team wants a faster or forced test, the Producer routes that to the Systems Designer.

STATUS: built (code compiles per the project build; in-editor test (d) run 2 PASS on every in-game row, EXECUTED; QA has not tested this, and the open items in section 9 remain)
OUTPUTS: work/T008/software_report_sw-gods-act-3.md; work/T008/sim/drop_roll_sw-gods-act-3.py; work/T008/sim/drop_roll_sw-gods-act-3.txt; Source/DelveDeeperTest/DDGodsAct.h, DDGodsAct.cpp, DDSceneLayout.cpp, DDWatchersAll.h, DDWatchersAll.cpp, DDWatchers.h, DDWatchers.cpp, DDGameStore.cpp; Tests/t008_gods_act_3_test.py; work/T008/design/decisions-gods-act-2.md
ISSUES: see section 9.
