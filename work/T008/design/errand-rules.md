# Errand rules: the Mysterious Figure's three errands, in turn

Version 1 | T008-des-errands | piece: watchers | Systems Designer | **PROPOSAL: the team decides (lead's note `lead-team-decides.md`); this is not a lead approval**
Inputs read: brief; `fact_finding/inquiry-systems-homestretch-2.1-squad.md`; GDD "Watchers and Town Characters", "Assessment Consequences"; `figure_ore_lift_quest.json`; `DDQuestComponent.h`, `Core/quest.cpp` 641-694 (reward roll); `DDTownFigure.cpp`; `items.json`; `shop_stock.json`; `monsters.json`; `watchers.json` 235-282; `watcher_lines.json` 74-183; `DDGameStore_Play.cpp` 663-669, 1060 (`AddDeed`, `kill:<id>`). Evidence: STATIC (reading) + SIMULATED (Python odds, below).

**GDD:** "He asks the adventurer to do things for him, such as slay a monster, bring him an item, or go to specific coordinates and return to report what was there, and never reveals what these tasks are for. Usually he gives no reward, saying there is still much work to be done; rarely, he rewards the adventurer with rare items."

## 1. The turn of errands (per character; relationships are per character)
- **One errand at a time.** A character holds at most one errand from him: offered, declined or active.
- **Order, coming round again:** `report` (the ore lift, as today) → `slay` → `bring` → `report` → ... Round `k` counts from 0 and goes up by one each time the `bring` errand ends.
- **Slay target, round k:** `mon_1` Cave crawler, then `mon_3` Mine wraith, then `mon_2` Ore golem (hardest last), repeating (`k mod 3`). `{node_name}` = a room where `dungeon_layout.json` places that type; any room if none.
- **Bring item, round k:** `wpn_knife`, then `con_crystal`, then `hlm_iron` (`k mod 3`). Each one drops from one of the three monster types and is also sold in the shop. Where it came from does not matter.
- **Report, round k ≥ 1:** the ore lift errand again, with its record cleared. A later round can name another node; that is not required for the demo.
- **Next offer:** on the first press at the grate on a **later calendar day** than the day the last errand ended. On the same day he says one `nothing_to_give` line. That makes one errand a day at most.
- **Hostile (score 0-19):** no new offer; a `hostile_no_offer` line plays (existing rule, `figure_ore_lift_quest.json` 42). An errand that was already offered still works.
- **Declined:** the same errand stays on offer at the grate until it is accepted. It does not advance the turn.

## 2. Finishing each kind
| Kind | Progress (sets state `observed_present`) | Done at the grate |
|---|---|---|
| report | arriving at the node while it is active (as today) | press E: Report |
| slay | any kill of the named type by this character while it is active. Hook: the `AddDeed(kill:<MonsterId>)` call in `DDGameStore_Play.cpp` 1060. Kills made before accepting do not count. | press E: Report. He takes the hero's word. |
| bring | none in the dungeon | press E with one **unequipped** copy of the item in the bag. The item is removed from the bag, then the errand is done. Equipped only, or none: the `not_done_yet` line, and nothing is taken. |

- **Too slow (fills the quest file's TBD `active_long_threshold`):** an errand active for 5 or more calendar days with no progress gets the `fig_report_nothing` / `not_done_yet` wording. Wording only.
- **Withdrawn:** at the daily update, an errand active for **10 calendar days** with no progress is withdrawn. Record `errand:dropped` once, play the withdraw line the next time the hero is at the grate, and move the turn on.
- **Death:** the errand stays with the dead character's record. A switched-to character has their own turn of errands.

## 3. Reward (makes `SetRewardConfig` live)
- When the errand is done, roll once: `FMath::FRand()` in [0,1), which the core already takes. **Item chance 0.10, the same at every stage.** Stage changes the wording only, as the quest file's stage rule says.
- **Rare items** are the three dearest wearables in `items.json` (price 18 or more): `arm_mail` (18), `hlm_dwarf` (20), `shd_dwarf` (22). The core picks among them with equal odds (`quest.cpp` 682). The item goes into the hero's bag. If the roll gives no item, the `reward_lines.none` line plays. No gold and no XP: the GDD gives errands neither.
- Call `SetRewardConfig(0.10, [arm_mail, hlm_dwarf, shd_dwarf])` once after `LoadQuest`, for every kind of errand.
- Why 10%: SIMULATED, P(at least one item) = 1-(0.9)^n: 34% over 4 errands, 47% over 6, 57% over 8. "Rarely" holds: about one item in a normal run, often none. Parameter range 0.05-0.15.
- **Why it is rare when the shop sells it too:** there is no rarity flag in `items.json`. "Rare" here means the dearest gear, which the shop stocks one of each and never restocks. A gift saves 18-22 gold. That is worth having, and it does not break the game.

## 4. His opinion (uses the deeds already in `watchers.json` 244-268; none are added)
| Event | Deed (send with `AddDeed`) | Points | Cap per night |
|---|---|---|---|
| Accept | `errand:accepted` | +1 | 1 |
| Done (reported or handed over) | `errand:done` | +3 | 2 |
| Decline | `errand:refused` | -1 | 1 |
| Withdrawn after 10 days | `errand:dropped` | -2 | 1 |

The same `errand:done` and `errand:refused` deeds also move the Evil god's opinion (`watchers.json` 462-471: +2 and -2). That is the GDD's link: the NPC affects his alignment's god. No code sends these four deeds today (grep for `errand` in `Source/DelveDeeperTest` finds nothing), so his score never moves. Sending them is part of this piece.

## 5. Lines (his voice: short, cold, never why)
Use the existing lines in `watcher_lines.json` 82-174: `fig_slay_creature_a` for slay, `fig_bring_item_b` for bring (it has no node blank), `reward_lines`, `nothing_to_give`, `after_done_repeat`, `hostile_no_offer`. Three new lines are needed. They are PROPOSAL, and the Narrative Designer may reword them:
- Handover (narration): "A long green hand slides through the bars, takes the {item}, and is gone."
- Withdrawn: "Too slow. Someone else will do it. Do not ask who."
- Bring with the item equipped only: "Not the one on your back. A spare. I do not strip the living."

## 6. Two bugs to fix in the same build (STATIC, `DDTownFigure.cpp`)
- Line 53, `++Day` on every quest step: Day counts lines, not days. Pass the calendar day from the store, or the 5-day and 10-day rules cannot work.
- Lines 98, 103 and 114 pass Stage `0`: pass the Figure's real stage (score band, `StageFromScore`). Without it the warm and hostile wording never shows.

## 7. Test criteria (QA)
1. Ore lift reported. On the same day he gives `nothing_to_give` and no offer. On the next calendar day the slay offer names Cave crawler.
2. A Cave crawler killed **before** accepting does not count. One killed after accepting lets the hero report. The errand is done, and the next errand offered is bring `wpn_knife`.
3. Bring with only an equipped knife: `not_done_yet`, and the knife stays. With a spare in the bag: the knife is gone and the errand is done.
4. After bring, round 1: report (ore lift), then slay Mine wraith, then bring Mana crystal.
5. Forced roll 0.05: the hero gets one of the three rare items, the item line plays, and the log names it. Roll 0.5: the `none` line plays and the bag is unchanged. Over 200 forced-random completions, between 12 and 30 items (expected 20).
6. The deed counters after accept, done, decline and withdraw read +1, +3, -1 and -2 in that night's Figure assessment input. A second done on the same night still counts (cap 2); a third does not.
7. Score set to 10 (hostile): no offer, and a `hostile_no_offer` line plays. An already active errand can still be reported.
8. An errand idle for 10 days is withdrawn at the daily update, `errand:dropped` is recorded, and the next errand in turn is offered.
9. A second character has their own turn, starting at the ore lift.

## Open
- Whether later report rounds name new nodes (default: the ore lift again). World Designer.
- The three new lines: Narrative Designer to confirm.
