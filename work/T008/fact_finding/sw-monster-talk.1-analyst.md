The trade isn't too generous. It's harsh compared with selling at the shop, though it can't be exploited, and one rounding choice makes it pointless for the cheapest items. Behind that sits a disagreement between the design and the code about what the buy price even is.

---

**Version 1 · Task T008, piece `negotiate` · Author: development-systems-analyst (single inquiry)**
**Inputs read:** the inquiry brief; `work/T008/design/negotiate-rules.md` v1; `talk_rules.json` v4, `items.json`, `shop_stock.json` and `monsters.json` (the content data in `Plugins/DelveDeeperContent/Content/Data/`); `DDTalk.cpp` (TalkOffer, CategoryOf, the code that loads the trade numbers); `DDRules.cpp` (SellPrice, BuyPriceFor, SellPriceFor, ChaShopAdjPct); `DDGameStore_Haggle.cpp`; the last part of the sw-monster-talk reply (`STATUS: blocked`, it ran out of working room before building).
**Evidence:** STATIC (reading code and data) and SIMULATED (I worked the numbers by hand). My `python3` call was refused with "requires approval", so nothing was run and the tables below are hand arithmetic. Not run in Unreal. All figures assume Charisma modifier 0 and no haggle win that day.

## Summary
Trade worth is never more generous than selling at the shop with the current data. In most cases the hero would do better to sell the item in town and pay the group in gold. The cheapest items are worth 0 in trade below allied, because the formula rounds down and most demo goods sell for 1–5 gold. There is no money pump today. The bigger problem is a handoff gap. The designer's worked examples take the group's price **P** to be the shop's retail price ("potion, P = 3"). The code (`TalkOffer`, DDTalk.cpp:370-373) uses the shop's *buy-back* price as the floor, so P comes out at 50–100% of retail, and the potion costs 2. The best question this raised: should the trade really cost more than the shop route, and should an item worth 0 be offered as a trade at all?

## What I noticed
- **The code's price differs from the design examples.** Observed in DDTalk.cpp:371-373: `P = max(1, ShopPays, ceil(sell × (BuyPct − incline)/100))`, where `ShopPays` is what the shop *pays the hero* (SellPriceFor plus haggle). This matches talk_rules v4 ("At allied the factor is 100%, so the floor binds exactly"). It does not match negotiate-rules.md §4. Its examples say the potion costs 3 and the golem's jerkin costs "max(shop price, …)". Under the code they cost 2 and 5. QA criteria 5 and 6 will fail or pass depending on which reading the tester uses.
- **The trade worth W is not in the code yet.** The numbers are loaded (DDTalk.cpp:113-125), but nothing computes W. sw-monster-talk ended blocked before building. That makes this the cheap moment to change the formula.
- **Group prices, in code:** buying from a monster is always at or below the shop's retail price:

| Group (buy inclination) | Item (sell / retail) | P threatening / neutral / friendly / allied |
|---|---|---|
| Crawler (none) | potion, knife, torch (1 / 2–3) | 2 / 2 / 2 / 1 |
| Golem (inclined) | hatchet (3 / 6) | 5 / 4 / 3 / 3 |
| | jerkin (5 / 10) | 7 / 6 / 5 / 5 |
| Wraith (disinclined) | crystal (2 / 4) | 4 / 3 / 3 / 3 |
| | leather cap (1 / 2) | 2 / 2 / 2 / 2 |
| Bandits (inclined) | sword (7 / 14) | 10 / 9 / 7 / 7 |

- **Trade worth W = floor(sell × StagePay × Taste), for an "other" item (threatening / neutral / friendly / allied):**
  - sell 1 (knife, torch, cap, potion): **0 / 0 / 0 / 1**
  - sell 3: 1 / 2 / 2 / 3
  - sell 7: 4 / 5 / 6 / 7
  - A **disliked** item (×0.5) with sell 1 is 0 at every stage. Weapons are disliked by the crawlers and the bandits, and a spare weapon is the most likely thing a fighter carries.
  - So below allied, trading a knife to anyone means giving it away and still paying the full P.
- **The trade almost always loses gold against the shop route** (sell the item for `sell`, then pay P). The loss is `sell − W`, and more when W ≥ P, because no change is given back.
  - The trade only beats the shop when StagePay × Taste is over 1, which needs a liked item at neutral or above, or an inclined group at allied.
  - The liked items that can be traded are cheap: the crawlers' potion (sell 1) and the wraiths' crystal (sell 2, and wraiths are disinclined to trade). Gold, the golems' and bandits' liked thing, is excluded from trade. After rounding down, nobody gains.
- **No money pump today.** A pump would need W of the given item to reach P of a received item with a higher sell value. With these sell values and these liked categories it doesn't happen.
  - It could later, if values grow on deeper floors. At allied with a liked item the trade pays 1.5× sell, P = sell, and nothing in the rules limits trades per day or the group's stock. That repeat is an inference; I found no daily trade limit in negotiate-rules.md or the code I read.
- **The rounding is inconsistent.** The shop rounds to the nearest gold (DDRules.cpp:1679, 1690: "Brief T007: round to the nearest"). The trade rounds W down and P up, so both roundings go against the player, and at 1–5 gold that rounding is most of the price.

## Patterns
This looks like the same kind of slip seen before: a formula written in proportions, checked by worked examples, but the examples used a different meaning of "sell price" than the code. That is an inference. The phrase "the shop's current sell price" is ambiguous: price the shop sells at, or price the shop pays? Each role read it differently, and neither file defines it.

## Questions I asked
- **Who benefits from the trade?** Only a hero deep in the dungeon who can't reach town. In a one-floor demo with town close by, that benefit is small. So in practice the trade is harsh.
- **What does the GDD compare it with?** The GDD's "yields less net loot" compares trading with talking a group into giving up its loot, not with the shop. The GDD doesn't require the trade to lose to the shop. "Friendlier groups offer better prices and trades" is met: P falls and W rises with stage.
- **What happens downstream?** QA's criteria 5 and 6 depend on P, and the docs and code define P differently. That will show up as a "defect" that is really a spec disagreement.

## What I looked into
No helpers and no web searches. The question could be answered from the records, and I had no write access for inquiry briefs.

## Questions for the developer
None need the lead. Every choice here is within the team's authority under the lead-team-decides note.

## Proposals
- **PROPOSAL 1 (designer and engineer): define P in one sentence in negotiate-rules.md** and fix the §4 examples to match. Two options:
  - (a) keep the code: the floor is the shop's buy-back price, so monster goods sell at 50–100% of retail;
  - (b) change the code: the floor is the shop's retail price, which the md examples assumed.
  - (a) is already built, and it makes "much easier" from the GDD true. (b) makes the shop and the monsters feel like one economy.
  - No change to constraints or authority.
- **PROPOSAL 2: round W to the nearest gold, like the shop, with a minimum of 1 for any item that has a sell value.** Alternatively, refuse the trade when W = 0, with a "they don't want that" line.
  - Either one ends the "give it away and pay full price" case before playtest.
  - Either one is a one-line change while W is still unwritten.
- **PROPOSAL 3 (cheap guard): one trade per group per day, or a limited group stock.** This closes the future allied-plus-liked pump. Not urgent with the current numbers.
- **Otherwise leave the multipliers alone until playtest.** The trade is harsh but not broken. Whether players use it is a playtest question, and the brief and the gdd-first note say not to tune for polish now.

STATUS: done
OUTPUTS: none
ISSUES:
- Designer and engineer (Producer routes): the meaning of P differs between negotiate-rules.md §4 and the code (DDTalk.cpp:371-373); decide before QA writes trade tests.
- Engineer: W is not built yet, so apply the rounding choice (Proposal 2) when writing `TalkTrade`.
- Analyst: the numbers are hand-worked because the `python3` call needed approval. Re-check them with a script if a run allows it.
