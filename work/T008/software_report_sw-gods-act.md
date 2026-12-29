version: 1 | task: T008 | author role: development-software-engineer (piece: watchers, job sw-gods-act) | status: built (compile only; not tested in the editor)
inputs read: work/T008/briefs/T008-sw-gods-act.md; demo_done_list.md (items 3 and 4); work/T008/design/gods-act-rules.md (Systems Designer spec, PROPOSAL); work/T008/design/decisions-gods-act.md; temp notes gdd-first, lead-team-decides, t008-side-by-side, t008-own-report, t008-giant-chests, t008-job, t008-debug-readout, t008-town-daylight, t008-walls; GDD 02 Assessment Consequences, Loot, Runtime AI; 04 Technical Strategy; DDWatchers.h/.cpp, DDWatchersAll.h/.cpp, DDRules.h/.cpp, DDGameStore_Play.cpp, DDGameTypes.h, watchers.json; build logs work/unreal_logs/build_20261227T075525Z.log, build_20261227T080116Z.log, build_20261227T080446Z.log
evidence: STATIC (reads and edits); SIMULATED (python3 -I rotation runs; JSON check); EXECUTED (compile and link only, logs below). Not run in the editor.

# 1. What this piece is
Done-list items 3 and 4 for the gods' acts on the world:
- item 3: a god's favour or disfavour moves drops, a stat, a haggle or negotiation chance, and places an enemy.
- item 4: monsters drop loot from their own tables, moved by favour.

Built: drops, stat, checks, and the gift (which already worked). Not built: place_enemy (deferred, see section 5).

# 2. Pieces and what each did
All edits were made in one pass, in place, in `Source/DelveDeeperTest/` (and the data file in `Plugins/DelveDeeperContent/Content/Data/`). Shared files were changed by small Edits only. Nothing was copied into work/T008/code/.

| File | Change |
|---|---|
| DDGameTypes.h (FDDWatcherState) | added `int32 LootBias`, `FName StatKey`, `int32 StatBonus` (existing fields kept) |
| DDRules.h / DDRules.cpp | new `RollDropsBiased(Rng, Monster, BiasPts, OutGold, OutItem)`; `RollDrops` now calls it with bias 0 (same draws, same order). Gold chance and item chance each shift by the bias, clamped 0..100 |
| DDWatchers.h | FDDWatcherConfig `BoostStat`; declared `LootBiasFor(Hero)` and `StatBonusFor(Hero, StatKey)` |
| DDWatchers.cpp | config reads `boost_stat`; the judge resets the god's effects each day, then sets loot_bias (clamped ±10), check_bonus (clamped ±1; check picked by the action's Target, fallback `(Day/3)%3`), stat_bonus (its StatKey and ±1 when the key is the god's boost_stat); `LootBiasFor` and `StatBonusFor` sum over the hero's watchers; save writes `loot_bias`, `stat_key`, `stat_bonus`; load reads them |
| DDWatchersAll.cpp | stand-in: action is `On[(Day + god_index) % N]` over enabled actions only; check Target `(Day/N + god_index) % 3`; amount is the stand-in amount for loot_bias, check_bonus and stat_bonus; validation checks amount range for those kinds |
| DDGameStore_Play.cpp | `StatModOf` adds `DDWatchers::StatBonusFor(Character, StatKey)` to the modifier; `ResolveMonsterKill` calls `RollDropsBiased(..., LootBiasFor(*Character), ...)` |
| watchers.json | `boost_stat`: Brannoc str, Quill int, Vauthe dex; each god's action lists (favour: loot_bias_up, check_bonus_up, stat_bonus_up, give_item; disfavour: loot_bias_down, check_bonus_down, stat_bonus_down, place_enemy); `allowed_actions` gained stat_bonus_up (0..1, stand-in +1) and stat_bonus_down (-1..0, stand-in -1), enabled. place_enemy stays `enabled: false` |

The Systems Designer's spec (gods-act-rules.md) was read. I appended a status section (section 7) and did not overwrite it. decisions-gods-act.md was updated: D3 (stat) built, D4 (place_enemy) deferred, D5 (check rotation) fixed.

I did the whole piece myself. No Haiku coders were used, because the shared files needed one careful hand.

# 3. Evidence
- EXECUTED (compile and link): `orchestration/unreal_build.sh`. `work/unreal_logs/build_20261227T080116Z.log`: compiles DDDemoCharacter.cpp, DDGameStore_Play.cpp, DDRules.cpp, DDWatchers.cpp, DDWatchersAll.cpp with no error or warning lines for my files; `Result: Succeeded`. `work/unreal_logs/build_20261227T080446Z.log`: `Target is up to date`, 0 actions, `Result: Succeeded`. The earlier `build_20261227T075525Z.log` had `DDDemoCharacter.cpp(496,56)` "cannot access private member UDDGameStore::ActiveCharacter" (another lane's file, not mine). It is absent from the later builds, which compiled that file cleanly.
- SIMULATED (python3 -I, inline runs, no log file): the stand-in's check rotation. Favour list (4 enabled actions): each god's check_bonus_up covers haggling, negotiation and searching. Disfavour list (3 enabled actions, place_enemy off): each god's check_bonus_down covers all three within 3 occurrences.
- STATIC: JSON of watchers.json parses (`python3 -I -c "json.load(...)"`, PASS). Code read and edits checked against the headers.

# 4. Differences from the Systems Designer's spec
- Section 4 (per-kind weight columns by favour band; rare key, round shield, sword): not built. Monster drops use the existing per-kind tables (FDDMonster.Items) with an added favour bias on the gold and item chances. This gives the favour effect the GDD asks for; the favour-only rare items are not in the data.
- Stand-in N: the rotation uses the number of enabled actions (4 favour, 3 disfavour), not a fixed count.
- Check rotation: `(Day/N + god_index) % 3` in the stand-in, and the fallback `(Day/3) % 3` when no Target is set. The old fault (check tied to the same day number as the action) is fixed.

# 5. NOT BUILT: place_enemy (deferred)
This is a named gap against done-list item 3 ("places an enemy"). Reason (decision D4): a working rule needs a daily spawn at a named node through `ADDSceneLayout::SpawnAmbushCreature` (node ids are real: mess_hall, collapsed_gallery, slag_passage, ore_lift, smelter_hall, storeroom), a saved record and respawn on load (the level is rebuilt on load), removal on kill and at the next day advance, and the kill hook in `ResolveMonsterKill`. Those touch DDDemoDirector.cpp and the layout files, which other lanes are editing now. A rough version would let the stand-in pick an action that does nothing, which breaks the no-rule-left-out rule. place_enemy stays disabled in the data, so the stand-in never picks it. The next pass should do it once the shared files are free.

# 6. NOT RUN
- No editor run: loot bias, stat bonus and check bonus are not tested in play.
- place_enemy: not built.
- The rare favour-only items and the per-kind weight columns: not built.
- The player is told nothing about which god acted (by design, per the GDD). The debug line `god_act <god> <action> <detail>` that QA needs is not written.

# 7. Open items and owners
- place_enemy: build it in the next pass (Software Engineer). Questions for the team: does a placed creature persist across reload or reset each day; which nodes may the stand-in use (FACT-FINDERS: Systems team).
- Is deferring place_enemy acceptable against done-list item 3? (FACT-FINDERS: Systems Analyst.)
- Weight-column drop tables by favour band (Systems Designer decides whether it is wanted; the additive bias is in place now).
- Ledger: `agent_design/tests/run_ledger.csv`, look at the T008 rows for sw-gods-act and the build runs above.

# 8. Outputs
- Source: DDGameTypes.h, DDRules.h, DDRules.cpp, DDWatchers.h, DDWatchers.cpp, DDWatchersAll.cpp, DDGameStore_Play.cpp (in `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/`)
- Data: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/watchers.json`
- Records: work/T008/design/gods-act-rules.md (section 7), work/T008/design/decisions-gods-act.md, work/T007/packets/unfinished.md (row added), this report.
