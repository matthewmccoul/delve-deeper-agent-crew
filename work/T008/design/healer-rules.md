version 1 | task T008 (piece: healer) | author: development-systems-designer | status: PROPOSAL (the team's, under the lead's Dec 27 note; not the lead's words) | evidence: STATIC
inputs read: work/T008/briefs/T008-sys-healer.md; GDD (Scope, 02 Game Mechanics, Runtime AI, Coordination); game Source (DDServiceTown, DDGameStore*, DDRules.h, DDCombat grep); Plugins/DelveDeeperContent/Content/Data/rules.json (inn, death, dungeon_rest), items.json, talk_rules.json "healer"; work/T007/packets/unfinished.md rows 9, 15, 26, 34; reference DDMordorRun.cpp (grep only)

# Healer: what is healed and the price

## 1. The question
The GDD says "For gold, a healer instantly heals all afflictions. Rates are TBD in testing and balancing." Today the healer only revives bodies. What does the healer heal in this demo, and for how much?

## 2. What the GDD fixes (not open)
- The healer heals for gold, instantly, and heals **all** afflictions (Loot, Resources, and Town Services).
- "Town healing services remain available" sits beside rest healing (Recovery and death). So the healer also heals lost HP, without a rest.
- The healer is not an AI watcher and heals anyone, whatever their standing (Watchers and Town Characters). Standing does not change the price.
- Only a successful rest restores **fatigue**, grants pending levels and lifts the XP cap (Rest; Recovery and death). The healer does none of those things.
- Healing at the healer does not advance the day (Time: only a rest attempt or a Wait does). So nobody is assessed, nothing respawns and no suppression changes.
- Revival is a separate healer service with its own fee and rolls. It is already in the game (rules.json `death`), and this spec does not change it.

## 3. What afflictions exist in the game today (STATIC, grep of Source and Data, 2026-12-27)
- **Lost HP.** This is the one harm the game deals today: combat blows, trap damage (pit, dart volley, gust), dungeon ambushes.
- No poison, disease, paralysis, stun, curse, blindness or fatigue state exists in the game code or data. The GDD names "paralyzed or stunned" only as examples in the Flee rule, and the reference build (a Mordor port) carries poison, disease and paralysis. Per the brief, **none of these are added here.**
- Mana spent is not an affliction (PROPOSAL: the healer does not restore mana; mana crystals and rest do).
- A torch that has gone out is not an affliction.

## 4. Rule (PROPOSAL)
**Heal** (a new town action at the healer, beside revival):
1. The healer looks at the **active character**. They need healing if HP < max HP, or if they carry any affliction state the game holds.
2. If nothing needs healing: no charge. The healer says so (log row `healer result=nothing_to_heal`).
3. Price = `base + per_level x L`, where L is the character's **highest class level** (the GDD's multi-class rule: the highest value from any class).
4. The price is paid from the active character's own gold. If the purse is short: no heal, no partial heal and no charge (log row `healer result=short gold=<have> price=<price>`).
5. When it is paid: HP is set to max HP, and **every affliction state the character holds is cleared**. Today that is HP only. Any affliction added later (for example, if paralysis or stun ever gets built) is cleared by the same call with no new rule. Fatigue (if it is ever built), mana, pending levels and the XP cap are not touched.
6. The day does not advance. No watcher deed is recorded. The healer is not a watcher.
7. Log/message row: `healer character=<id> result=healed hp=<before>-><max> price=<price>`, plus one plain line in the message log (GDD Message log: "shop transactions" and services).

**Price values (PROPOSAL):** keep the numbers the team already set in `talk_rules.json` "healer": `heal_all_afflictions_gold: { base: 5, per_level: 3 }`. Charisma and standing do not change it. This file adds no new value. It says what the price buys and when it is charged.

| Highest class level | 1 | 2 | 3 | 5 | 10 |
|---|---|---|---|---|---|
| Healer price (gold) | 8 | 11 | 14 | 20 | 35 |

Why this is worth paying for when the inn heals in full for free (rules.json `inn`, the lead's override of 2026-12-23): the healer is **instant and costs no day**. A rest advances the calendar, runs all seven assessments, rolls respawns and changes suppression. Paying gold keeps the world as it is. That gives the player a real choice: spend gold or spend a day.

Comparison: a healing potion is 3 gold for 12 HP. A level-1 warrior (14 HP) costs about 8 gold at the healer against about 4 gold in potions, and at level 10 (68 HP) 35 gold against about 17. The healer costs more than potions on purpose. Potions are scarce, because the shop does not restock (3 of each cheap item). The healer is the sure, unlimited option.

Adjustable: `base` (proposed range 0 to 10) and `per_level` (proposed range 1 to 5), both in talk_rules.json. Alternatives weighed: (a) a flat 10 gold, the same as revival. It is simple, but trivial at level 10. (b) A price per missing HP (for example 1 gold per 4 HP). It is fair, but it means nothing for afflictions with no HP. Recommendation: keep `base + per_level`.

## 5. For the Software Engineer (STATIC notes, not code)
- `DDRules` does not load `talk_rules.json` "healer" yet (no `afflict` in Source). Read `heal_all_afflictions_gold.base` / `.per_level`.
- Add a talker action `healer_heal` beside `healer_revive` (DDServiceTown). Revival stays as it is. When the healer is used and bodies are waiting, the revival goes first, as it does today.
- Add one store call, for example `HealAtHealer(CharacterId, OutResult)`. It follows section 4 steps 1 to 7. Clearing afflictions is one function, so later afflictions plug into it.

## 6. QA criteria
1. Active character below max HP with enough gold: after the heal, HP = max, gold falls by 5 + 3 x highest class level, and the day number is unchanged.
2. Full HP: no gold taken, and a "nothing to heal" line.
3. Gold below the price: HP and gold unchanged, and a "short" line.
4. Warrior 1/Mage 3: the price is 14 (level 3).
5. After the heal: the XP cap, pending level and mana are unchanged, and no assessment or respawn runs.
6. Revival of a waiting body still works and still costs 10.

## 7. Open questions (ISSUES)
- Should the healer also restore mana? This spec proposes no, because mana is not an affliction.
- Fatigue appears in the GDD but not in the game (rules.json `dungeon_rest.fatigue_restored: "TBD"`). This is out of scope here, and the healer never restores it.
- Paralysis and stun are named in the GDD's Flee rule but not built. This spec does not add them. If they are built, the heal clears them with no new rule.
