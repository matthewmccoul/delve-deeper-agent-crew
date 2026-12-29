version: 1
task: T008
author: development-software-engineer (job T008-sw-shop-key, piece watchers)
status: PROPOSAL, recorded as the team's decision under the lead's standing authorization (not the lead's words)
inputs read: work/T008/briefs/T008-sw-shop-key.md; watchers.json shopkeeper block; DDGameStore_World.cpp ShopSell; DDRules.h BuyPrice; DDWatchers.cpp line 145; DDWatchersAll.cpp line 215
evidence: STATIC

Decision 1, "sells low" (GDD Watchers: Shopkeeper): a sale counts as "sold:low" when the final price paid to the hero is below the item's base value (Rules.BuyPrice). The haggle result is already inside the final price, so a won haggle that lifts the sale above base value does not count. This follows the GDD and watchers.json wording literally. Rejected: judging against the standard sell price (SellPrice), which would fire only for low-Charisma heroes; and a haggle-only test, which would not match the words "less than its base value".

Decision 2, max_per_night default: 1. The live loader in DDWatchers.cpp (line 145) already defaults to 1; DDWatchersAll.cpp (line 215) and DDWatchersAll.h (MaxPerNight) are aligned to 1 so both paths agree. All six shopkeeper deeds in watchers.json set max_per_night explicitly, so this changes no current shopkeeper count.

Not changed: the sold:low rule text in watchers.json already says "less than its base value", so it matches Decision 1.
