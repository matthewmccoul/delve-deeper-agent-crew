version: 1
task: T008
piece: watchers (sw-god-gift)
author role: development-software-engineer (Process B, standard work)
status: built (compiled; test run executed; not QA-tested)
inputs read: work/T008/briefs/T008-sw-god-gift.md; GDD 03 AI Architecture, Coordination and Human Review, 04 Technical Strategy, 02 Game Mechanics (Systems, Resources, Progression; Death and Persistent World State), Runtime AI: Daily Relationships; temp notes for T008 (debug readout, giant chests, Hobb naming, job note); Source/DelveDeeperTest DDWatchers.cpp/.h, DDWatchersAll.cpp, DDGameTypes.h, DDGameStore_Play.cpp, DDTalk.cpp (TalkLootTaken); Plugins/.../Data/watchers.json, items.json; Tests/dd_moves.py, Tests/t008_god_gift_test.py
evidence label: STATIC (code and data reading); EXECUTED (build 011411Z, compile only; test run 2 and run 1 in the visible editor, see section 4)

# T008 god gift: software report

## 1. What was built

A god who judges the hero at night and picks `give_item` while the band is friendly or allied (band >= 3) places one gift: one item on one dungeon creature kind (`mon_1`, `mon_2` or `mon_3`). Bandits and the boss are never chosen. The creature carries the item until it is killed; the item never lies on the floor and never enters the hero's pack. The gift is saved with the hero's watcher state.

Changes, all in the project `Source/DelveDeeperTest/` and `Plugins/DelveDeeperContent/Content/Data/`:

| File | Change |
|---|---|
| `Plugins/DelveDeeperContent/Content/Data/watchers.json` | Each god has a `"gift"` object (`_status` PROPOSAL, `items`, `monsters`). Good: `con_potion, shd_round, arm_leather, hlm_iron` (healing and protection). Neutral: `con_key, torch_dark, con_crystal` (useful tools). Evil: `wpn_sword, wpn_hatchet, wpn_knife` (weapons). All three: `mon_1, mon_2, mon_3`. Lines 286–289, 367–370, 447–450. |
| `DDGameTypes.h` (~395–398) | `FDDWatcherState` gains `FName GiftItem` and `FName GiftMonster`. Empty `GiftItem` = no gift out. |
| `DDWatchers.h` (~50–51) | `FDDWatcherConfig` gains `GiftItems` and `GiftMonsters` (T008 gods only). |
| `DDWatchers.cpp` | Include `DDRules.h`. Config loader parses `"gift"` (lines ~148–172). `PlaceGift` (~788–820) picks one item and one kind with a fixed `FRandomStream` seeded by day and god id, sets the two fields, logs `DDEVENT god gift placed`. `JudgeOne` (~887–891) calls it when the answer is `give_item`, the new band is >= 3 and no gift from this god is out. Save writes `gift_item` and `gift_monster` (~1094–1096); load reads them back (~1138–1142). |
| `DDGameStore_Play.cpp` `ResolveMonsterKill` (~1016–1032) | Before the usual loot is settled, each gift out on this kind drops its item as its own ground pile beside the usual loot, logs `DDEVENT god gift <kind> found by <hero>: <item> dropped on the ground (from <god>)`, and clears the gift. This runs whether or not loot was given up in talk (`TalkLootTaken`). |
| `Tests/t008_god_gift_test.py` | Test script (see section 4). |

## 2. Design choices (PROPOSAL, for the record)

- Gift state lives on the hero's watcher state, so it is per character and saved with the watcher state. It is not cleared by the nightly `ActionId` reset.
- "Gift out" = `GiftItem` non-empty. While one is out, a further `give_item` night gives no second gift.
- The item and kind use a deterministic `FRandomStream` (day and god id). `AssessAll` has no store RNG, so this avoids a new dependency. Run 1 gave `con_potion` on `mon_3`; run 2 gave `hlm_iron` on `mon_2`, from different seeds.
- Several gifts on one kind are all spent by one kill.
- The item and creature lists are PROPOSAL data. Bandit and boss are excluded in code too (`PlaceGift` skips `bandit`, `bandit_boss`, and `wpn_fist`), so a data edit cannot put a gift on the faction.
- Alternative rejected: storing the gift on the monster instance (spawned creatures are rebuilt from the encounter state, so the gift would be lost on a reload or a re-spawn). Storing it on the hero's watcher state keeps it saved and loaded with the rest of the relationship state.

## 3. Evidence

- STATIC: code and data reading of all the edited files. Symbols and line numbers above were re-grepped on 2026-12-26.
- EXECUTED (compile): `work/unreal_logs/build_20261227T011411Z.log`, Result: Succeeded, with these sources.
- EXECUTED (test run 2, after the test fix): log `work/unreal_logs/test_t008_god_gift_test_20261227T015436Z.log`; results `work/unreal_logs/shots/test_t008_god_gift_test_20261227T015436Z/t008_god_gift_test_results.txt`; editor log copy in the same folder; EXIT=0; 47 rows, all PASS. Key rows:
  - Nights 1–5: `give_item` not picked (scores 47, 49, 51, 54, 57).
  - Night 6 (score 60, `give_item`): gift `hlm_iron` on `mon_2`; pack unchanged at placement (1 -> 1); placement line `DDEVENT god gift placed: god_good gives hlm_iron to mon_2 on day 7`.
  - Two extra nights (check_bonus_up at 63; give_item at 66): gift unchanged, no new placement line.
  - Save and load: gift `hlm_iron` on `mon_2` kept after load.
  - Go down; creature of the gift kind present (30 creatures). `ResolveMonsterKill mon_2 at fig_enc_room_4_3_1` through the store; ground check `hlm_iron x1 at fig_enc_room_4_3_1`; found line `DDEVENT god gift mon_2 found by Ada: hlm_iron dropped on the ground (from god_good)`; pack unchanged (1 -> 1); gift spent.
- EXECUTED (test run 1, before the test fix): log `work/unreal_logs/test_t008_god_gift_test_20261227T013808Z.log`; results `work/unreal_logs/shots/test_t008_god_gift_test_20261227T013808Z/t008_god_gift_test_results.txt`; 47 rows, 45 PASS, 2 FAIL (rows "gift held, extra night 1/2"). Cause: the test counted its own result echo line (`LogPython: ... god gift placed ...`) as a new placement. The game logged one placement line only. The gift stayed the same in both extra nights (`con_potion` on `mon_3`). This was a test bug, not a game bug; fixed by filtering `LogPython` lines in the test (`game_lines`). Run 1 also showed the full path: placed night 6, held, saved and loaded, ground pile at the kill, found line `DDEVENT god gift mon_3 found by Ada: con_potion dropped on the ground (from god_good)`, gift spent.
- Editor log warnings in run 2 (from the copy in the run 2 folder): LogD3D12RHI TSR, a LogHttp timeout on the generate_204 check, and two LogTemp "minimap footprints overlap" warnings (foreman_office / puzzle_clue_site; smelter_hall / puzzle_controls_site). I did not change minimap or HTTP code. I have not checked whether these appear in earlier runs; treat them as existing until someone confirms.

## 4. What the test does and does not show

- It shows the store path from judge to placement to save and load to kill to ground pile to spent, with the item on the ground checked through `UDDGameStore.GroundAt`/`ground_at` (store data), not by looking at a picture.
- The kill goes through `UDDGameStore.ResolveMonsterKill`, the same call `ADDSceneCreature` makes (DDSceneCreature.cpp:172). It is NOT a physical sword swing and does not test combat.
- Screenshots from run 2 are in `work/unreal_logs/shots/test_t008_god_gift_test_20261227T015436Z/` (`shot_20-55-02.png`, `shot_20-55-33.png`, `shot_20-56-04.png`). I have not judged them for the item on the ground.
- One screenshot taken with `unreal_shot.sh t008_god_gift_mid` landed in ANOTHER lane's run folder (`work/unreal_logs/shots/test_t008_locks_test_20261227T011935Z/manual_t008_god_gift_mid_20-22-45.png`). It is not evidence for this test and is not used here.

## 5. NOT RUN

- QA test: not run by me (QA tests). These runs are engineering checks only.
- Physical combat (a swing that kills a creature with a gift on it): not run.
- Build after the last source edits: the cosmetic indentation edit below was not made, so no rebuild is needed for it; the last source change compiled in 011411Z.
- Save-format schema: I did not check for a JSON Schema covering `watchers`; if one exists it needs `gift_item` and `gift_monster` (string, may be empty).
- The `Hobb Teague` naming temp note: not part of this feature; not changed here.

## 6. Known issues in my own work

- Cosmetic: the `PlaceGift` block (~785–820) and the `JudgeOne` call site (~887–891) are indented one tab too deep. Two Edit attempts failed on tab matching and I left it. It compiles; fix it when no editor test is running, then rebuild (one-editor rule).

## 7. Ledger

Ledger rows to look at: `agent_design/tests/run_ledger.csv`, label prefix `T008-sw-god-gift`.

## 8. Open ISSUES

- The gift item and creature lists are PROPOSAL. They await the Systems and Narrative Designers: which items suit each god, and whether `mon_1` to `mon_3` are the right kinds to carry gifts.
- A gift kind is random by seed; the test passes for any kind.
- Whether a gift should also be shown to the player (dialogue or demeanor) is not in this brief and is not built.

FACT-FINDERS: Narrative and Systems designers - review of the PROPOSAL gift item and creature lists in watchers.json (lines 286–289, 367–370, 447–450), and whether gifts should carry any player-facing hint, since the GDD says daily changes are shown through demeanor and dialogue.

STATUS: built
OUTPUTS: work/T008/software_report_sw-god-gift.md; Plugins/DelveDeeperContent/Content/Data/watchers.json; Source/DelveDeeperTest/DDGameTypes.h; Source/DelveDeeperTest/DDWatchers.h; Source/DelveDeeperTest/DDWatchers.cpp; Source/DelveDeeperTest/DDGameStore_Play.cpp; Tests/t008_god_gift_test.py; work/unreal_logs/test_t008_god_gift_test_20261227T015436Z.log; work/unreal_logs/shots/test_t008_god_gift_test_20261227T015436Z/t008_god_gift_test_results.txt
ISSUES: (1) Lists in watchers.json are PROPOSAL, owner Systems and Narrative Designers. (2) Save-format schema, if any, needs gift_item and gift_monster; owner Software Engineer (me) to check. (3) Cosmetic indentation in DDWatchers.cpp, owner Software Engineer, after no editor test runs. (4) Editor warnings in run 2 (minimap footprints overlap; LogHttp timeout; LogD3D12RHI TSR) to be checked against earlier runs, owner Producer or QA. (5) QA to test the feature; no QA verdict is claimed here.
