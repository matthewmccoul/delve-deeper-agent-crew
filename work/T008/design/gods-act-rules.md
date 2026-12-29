# The gods act on the world: rules v1

- **Version:** 1. **Task:** T008-des-gods (piece: watchers). **Author:** Systems Designer.
- **Status:** PROPOSAL. This is a team decision under the lead-team-decides note, not the lead's words.
- **Inputs read:** the GDD ("Assessment Consequences: Gods", "Loot", "Runtime AI"), the brief, `demo_done_list.md` rows 3, 4 and 14, `work/T008/design/watchers.json`, the game's `watchers.json` and `monsters.json`, `DDWatchers.cpp`, `DDWatchersAll.cpp` (the stand-in), `DDRules.cpp` (RollDrops), `DDGameStore_Play.cpp` (StatModOf, ResolveMonsterKill), the haggle, search and talk uses of `CheckBonusFor`, `work/T008/design/floor.json`, and `work/T008/reviews/systems-designer-gift.md`.
- **Evidence:** STATIC (code and data read). The pick rotation and drop odds are SIMULATED with python3 (inline runs, no log file). Nothing was run in Unreal.
- **Data:** `work/T008/design/gods_act.json` holds every number below.

## 1. What already works, and one fault
Two actions work today. A **check bonus** of ±1 (about ±5 percentage points) goes to haggling, negotiation or searching. **give_item** (PlaceGift) also works. `loot_bias` and `place_enemy` are switched off.

**Fault (Software Engineer):** the stand-in picks `On[Day % N]`, and the check is `Checks[Day % 3]`, both from the same day number. With all three favour actions on, check_bonus_up comes only when Day%3==1, so its check is always "negotiation", and haggling and searching are never boosted. All three gods also pick the same kind of action on the same night. The fix is in section 3.

## 2. The five actions (one small version each)
Each god acts at most once per day advance, for the active character only. The effects of the night before are always cleared first. Effects from the three gods add together.

| Action | Used when (god's band for this hero) | Size | Lasts | Where it applies |
|---|---|---|---|---|
| loot_bias_up / _down | friendly-allied / hostile-threatening | **±5 percentage points** added to the monster's `item_pct` and `gold_pct`, kept within 0..100 (data limit ±10) | until the next day advance | `FDDRules::RollDrops`: one added number, `LootBiasFor(Hero)` |
| check_bonus_up / _down | same | **±1** to one check: haggling, negotiation or searching (about ±5 pp) | until the next day advance | already wired (Haggle:60, World:1349, Talk:358) |
| stat_bonus_up / _down (**new**) | same | **±1 to the modifier** of the god's own stat: Brannoc STR, Quill INT, Vauthe DEX | until the next day advance | in `StatModOf` (DDGameStore_Play.cpp:31): add `StatBonusFor(Hero, Key)`. That covers hit chance, damage, spell damage and max mana. Current mana is kept within max when the effect ends. |
| give_item | friendly-allied | 1 item from the god's gift list (unchanged) | until picked up | PlaceGift, unchanged |
| place_enemy | hostile-threatening only | **1 creature**, the god's kind: Brannoc mon_2 golem, Quill mon_1 crawler, Vauthe mon_3 wraith. It is placed at one node. | until killed, or removed at the next day advance | the spawn system (below) |

**The stat** is the GDD's "stat bonuses and penalties" and the done-list's "a stat". Why the modifier and not the raw stat: one hook covers every use, the save never changes, and a rest cannot leave behind a stat that went over the race maximum.

**place_enemy details.** The node is `nodes[(Day + god_index) % 6]` from mess_hall, collapsed_gallery, slag_passage, ore_lift, smelter_hall, storeroom. Skip the node the hero is standing in, and any node another god used tonight, and take the next one. Never in town, the sewer grate, hidden rooms or the bandit area. Never a bandit or the boss. The creature is hostile and attacks on sight. Its XP is normal, and it drops from its own table (section 4). A kill counts as an ordinary kill for deeds and suppression. It is saved, so a reload does not lose it or make a second one.

## 3. How the stand-in chooses (it must be able to pick every action)
- Band 3-4 uses the favour list `[loot_bias_up, check_bonus_up, stat_bonus_up, give_item]`. Band 0-1 uses the disfavour list `[loot_bias_down, check_bonus_down, stat_bonus_down, place_enemy]`. Neutral does nothing.
- Filter the list to the enabled actions. Then **action = list[(Day + god_index) % N]**, with god_index good 0, neutral 1, evil 2.
- **check = Checks[(Day / 4 + god_index) % 3]** (integer division).
- If the action cannot be done (a gift from that god is already out, or no node is free), take the next action in the list, once. If that one cannot be done either, the god does nothing tonight.
- The amount is `stand_in` (±5 loot, ±1 check, ±1 stat). The count is 1. The validation is unchanged: the action must be on the list and enabled, the kind must match, and the amount must be within min..max. A real LLM may later pick any amount within min..max.
- In the game's `watchers.json`, set `enabled: true` for loot_bias_up/down and place_enemy, add stat_bonus_up/down, and add them to each god's favour and disfavour lists.

SIMULATED (python3, days 1-24, the lists above): every god reaches all four actions within days 1-4 and all three checks by day 12. On any one night, the three gods pick three different actions.

## 4. Drop tables moved by favour
Each monster kind is tied to one god, the same pairing as place_enemy: mon_1 to Quill, mon_2 to Brannoc, mon_3 to Vauthe. `RollDrops` reads that god's band **for this hero** and uses the matching weight column. The **neutral column is exactly today's `monsters.json` weights**, so nothing changes until a god's opinion moves. Gold is 33%, 1-4, and the item chance is 10%. loot_bias moves both of these.

| Kind (god) | hostile | threatening | neutral (today) | friendly | allied |
|---|---|---|---|---|---|
| mon_1 crawler (Quill) | torch 6, knife 3, potion 1 | 4/3/3 | torch 2, knife 3, potion 5 | 2/3/5 + **key 2** | 1/2/5 + **key 4** |
| mon_2 golem (Brannoc) | hatchet 6, leather 2, iron helm 1 | 5/3/2 | 4/3/3 | 3/3/3 + **round shield 2** | 2/3/3 + **round shield 4** |
| mon_3 wraith (Vauthe) | plank 6, cap 3, crystal 1 | 4/3/3 | 3/3/4 | 3/3/4 + **sword 2** | 2/3/4 + **sword 4** |

Disfavour pushes drops toward junk (torch, hatchet, plank). Favour adds one better item that drops only at friendly or allied. The chance of that rare item per kill (SIMULATED) is friendly about 1.7%, allied about 3.3%, and about 5% with a loot_bias_up. It is small on purpose. Raise `item_pct` if playtests find drops too thin.

## 5. Test criteria (QA)
Set a god's score with the debug or save tools, then rest.
1. **Each action fires.** At band 4, over 4 rests, each god logs loot_bias_up, check_bonus_up, stat_bonus_up and give_item once each. At band 0, it logs loot_bias_down, check_bonus_down, stat_bonus_down and place_enemy. At band 2 it logs no action.
2. **Checks rotate.** Over 12 rests at band 4, each god boosts haggling, negotiation and searching at least once.
3. **Loot bias.** With +5 active, 1000 seeded mon_1 kills give items about 15% of the time (±3) and gold about 38% (±3). With −5, about 5% items and 28% gold. After the next rest, back to 10% and 33%.
4. **Stat.** With Vauthe stat_bonus_up, the dex modifier shown in combat (hit chance) is +1. After the next rest it is gone. Max mana with Quill's INT bonus drops back without current mana going over max.
5. **Place enemy.** Quill at band 0 on the place_enemy night: one mon_1 stands at the named node, hostile. It is not in town or the bandit area, and not on the hero. A reload keeps one, not two. A rest with it alive removes it. Killing it gives normal XP and a kill deed.
6. **Drop tables.** At Brannoc band 2, golem drops match today's weights. At band 4, shd_round appears (seeded, about 3.3% of kills). At band 0, shd_round never drops, and hatchet makes up about 2/3 of the items.
7. **Validation.** An LLM reply of loot_bias +12, or a stat_bonus on a disabled action, is rejected and goes down the retry ladder.
8. **Per character.** Character B gets none of character A's god effects.

## 6. Open items
- The player is not told which god acted, by design ("hidden information is the point"). The morning page or the message log could hint at it without naming the god (Narrative / UI, done-list row 14). A debug log line `god_act <god> <action> <detail>` is needed for QA.
- "Within reason": the place_enemy nodes skip the bandit area so the toll scene is not broken. Adding one creature per god per night, up to 3, could be harsh on a level-1 hero. If playtests agree, cap it at one place_enemy per night across all gods.
- The gods' influence size (the GDD says TBD) is ±5 pp, ±1 and 1 creature. To be tuned in playtests.

## 7. Software Engineer status (T008, piece watchers, job sw-gods-act)
Evidence: STATIC (code and data read and edited); SIMULATED (python3 rotation runs, JSON check); EXECUTED for the compile only (`work/unreal_logs/build_20261227T080116Z.log` and `build_20261227T080446Z.log`, both `Result: Succeeded`). Not run in the editor.

**Built, as the spec says**
- check_bonus up/down: works. The rotation fault in section 1 is fixed: the check now comes from the action's Target, and the stand-in sets it from `(Day / N + god_index) % 3`.
- give_item: unchanged.
- stat_bonus_up/down (new): `FDDWatcherState.StatKey` and `StatBonus`, set by the judge from the god's `boost_stat` (Brannoc str, Quill int, Vauthe dex). Added through `DDWatchers::StatBonusFor` in `StatModOf`. Cleared on the next day advance. Saved as `stat_key` and `stat_bonus`. Stand-in amount +1 or -1; validated against min..max.
- loot_bias up/down: works, through `RollDropsBiased(..., LootBiasFor(Hero))`. Stand-in ±5, data ±10.

**Differences from the spec (and why)**
- Section 4 asks for per-kind weight columns by favour band. Not built in this pass. The code adds one percentage bias to the monster's existing gold and item chances (clamp 0..100). Per-kind tables are already in place (FDDMonster.Items). The favour-only rare items (key, round shield, sword) are not in the data. A weight-column version is a later pass if playtests want it.
- The stand-in filters the list to enabled actions, so the N in the rotation is the number of enabled actions (favour 4; disfavour 4, because place_enemy is `enabled: true` in watchers.json). (T008 sw-gods-act-5: corrected from "disfavour 3 until place_enemy is enabled", which was stale.)
- The check rotation uses `(Day / 4 + god_index) % 3` for the stand-in, and the same `(Day / 4 + god_index) % 3` fallback when no target is given. (T008 sw-gods-act-5: corrected from `(Day / N ...)` and `(Day / 3)` to `Day / 4`, as the Producer confirmed.)

**Not built**
- place_enemy (spec section 2 and test 5). Deferred. Reasons are in decisions-gods-act.md, D4. Still needed: a daily spawn at `NodeLocation(node)` through `SpawnAmbushCreature`, a saved record and respawn on load, removal on kill and at the next day advance, and the kill hook in `ResolveMonsterKill`. It stays `enabled: false` in watchers.json.

**Open for the design team**
- Does a god's placed creature persist across a reload, or reset each day? Which nodes may the stand-in use? (FACT-FINDERS: Systems team.)
- Is deferring place_enemy acceptable against done-list item 3? (FACT-FINDERS: Systems Analyst.)
