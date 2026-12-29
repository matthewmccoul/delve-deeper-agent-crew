# Review: god gift lists and rules (watchers.json `gift`)

- Version: 1
- Task: T008-sys-gift (piece: watchers)
- Author role: Systems Designer
- Status: review complete
- Inputs read: brief `work/T008/briefs/T008-sys-gift.md`; `watchers.json` lines 283-450 (three gods' `gift` and `action_mode`); the engineer's reply `agent_design/tests/logs/T008-sw-god-gift__20261227T001725Z.json`; `DDWatchers.cpp` `PlaceGift` and the `JudgeOne` call site (lines 785-909); the stand-in action pick in `DDWatchersAll.cpp` (lines 361-383); `items.json`, `monsters.json`, `chests.json` (to cross-check ids and value); GDD "Assessment Consequences", "Loot", "Encounter Choices", "Runtime AI".
- Evidence: STATIC (code and data reading). I did not run the game. The engineer's test (47/47 rows, log `work/unreal_logs/test_t008_god_gift_test_20261227T015436Z.log`) is their EXECUTED evidence, and I have not re-checked it.

## What gets placed
| God | Items (price in gold) | Creatures |
|---|---|---|
| Brannoc (Good) | healing potion 3, round shield 9, leather jerkin 10, iron helm 8 | mon_1, mon_2, mon_3 |
| Quill (Neutral) | magic key 6, dark wood torch 2, mana crystal 4 | same |
| Vauthe (Evil) | sword 14, hatchet 6, knife 3 | same |

- Every id exists in `items.json` and `monsters.json`, and every one already appears in an authored chest, hidden cache or drop table. No new item comes from this, and no stats are made up. **Within the GDD's authored limits: yes.** The gods pick only from lists written by hand, and the LLM / stand-in chooses only the `give_item` action, never the item.
- The code checks the lists for safety: it drops unknown ids and `wpn_fist`, and it refuses `bandit` / `bandit_boss`, so the boss and the faction can never carry a gift. That is a good guard.
- Value: the most a gift is worth is 14 gold (the sword, the best of the five weapons). A creature's own drop is 10% for an item, and 33% for 1-4 gold. So a gift is a real reward but a small one at levels 1-10. It does not break the game. Each list fits its god well enough for a PROPOSAL: Good protects and heals, Neutral gives tools (the key keeps faith with the GDD's "can still make their way through"), and Evil gives weapons.

## How often
- The stand-in picks `favour[Day % 3]`, so `give_item` comes on days where Day % 3 == 2, and only when that god is friendly or allied (score 60+). That is at most one night in three.
- **Only one gift per god is out at a time.** A new one is placed only after the hero kills the carrying creature kind. With three gods, three gifts at most can be out at once.
- All three gods share the same day number, so their give_item nights fall together. Taken as a whole that is fine. One thing to note: if two gods are friendly on the same night, both gifts are placed on the same night.
- A gift lasts until it is collected. It has no expiry. That suits the demo. The cost is a quiet build-up of nothing at all: an uncollected gift simply blocks the next one. That is a natural brake, and I recommend keeping it.

## What works
- The gift is held in data, saved per character, and spent only by that hero's kill, which matches the GDD's per-character relationships. The pick is seeded by day and god, so it can be repeated in tests. The gift drops as its own pile beside the usual loot, and it never goes straight into the pack. Gifts come only in the favour band, never at neutral.

## Findings (none of them blocking)
1. **Gifts reward killing only.** The gift is paid out only on a kill. A hero who takes the negotiation path, which the GDD means to pay more XP than combat, never gets a god's gift. Brannoc, the god of the shared loaf, then pays out for slaughter. PROPOSAL: when a group of the carrying kind gives up, trades or sells its loot through negotiation, the gift goes with it. Owner: Software Engineer, once the negotiation-loot path exists.
2. **The creature lists are not the gods' own yet.** All three gods use all three kinds. The GDD says "specific items in the possession of specific creatures". PROPOSAL, for theme only: Brannoc on mon_2 (Ore golem, the dwarves' own work), Quill on mon_1 and mon_2, Vauthe on mon_3 (Mine wraith, the dark below). This is optional for the demo, and the Narrative Designer has the final say on the fit.
3. **Torch is a weak tool gift** (2 gold, and chests are full of them). PROPOSAL: keep it, but if Quill's gift is meant to feel like a favour, weight it less, or swap it for a second key.
4. **The action `Count` is not used.** `PlaceGift` always places one item, whatever `Lim->Count` is in `allowed_actions`. That is fine at 1. Note it so nobody raises Count and expects more. Owner: Software Engineer, to read it or to document it.
5. **Player hint (the engineer asked).** The GDD says hidden information is the point, and daily changes show through demeanor and dialogue. So the game should not announce that a gift was placed. The god's existing favour line that night is enough. The "found" log line when the pile drops is right, because the GDD's message log records rewards. Later, Hobb's rumours and the seer ("where items are") are the proper channels, and they can name the gift's creature. Owner: Narrative Designer / UI-UX.

All values above are PROPOSAL. None is an approved rule.

REVIEW: approve
