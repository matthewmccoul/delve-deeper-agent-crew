v1 | T008-sys-first-spell | development-systems-designer | PROPOSAL (team decision; the lead said the crew decides) | inputs: rules.json, spells.json, DDRules.cpp MaxMana, DDMenuCreate.cpp | evidence: EXECUTED (python3 check over the live JSON, output in this run's reply)

# Every hero can cast their first spell once at full mana

**Problem.** Full mana at level 1 = class mp[0] + mod(mana stat), where mod = floor((stat-10)/2). The creation page lets each stat go down to the race's start_min (DDMenuCreate.cpp:161). The Analyst found the Warrior case, and the Thief is worse:
| Race/class (lowest mana stat) | Before | Cost | After |
|---|---|---|---|
| Human Warrior (WIS 6, mod -2) | 5-2 = **3** | Mend 4 | 6-2 = 4 |
| Dwarf Warrior (WIS 7, mod -2) | 5-2 = **3** | Mend 4 | 6-2 = 4 |
| Yeti Warrior (WIS 8, mod -1) | 5-1 = 4 | Mend 4 | 6-1 = 5 |
| Elf Thief (WIS 5, mod -3) | 4-3 = **1** | Unlock 3 | 6-3 = 3 |
| Human Thief (WIS 6, mod -2) | 4-2 = **2** | Unlock 3 | 6-2 = 4 |
| Dwarf Thief (WIS 7, mod -2) | 4-2 = **2** | Unlock 3 | 6-2 = 4 |
| Yeti Thief (WIS 8, mod -1) | 4-1 = 3 | Unlock 3 | 6-1 = 5 |
| Any Mage (INT 12+, required) | 12+1 = 13 | Firebolt 4 | 13 (no change) |

**Options weighed.** (a) Lower spell costs: Mend 4 to 3 fixes the Warriors, but Unlock would have to fall to 1 for the Elf Thief, which makes it close to free. (b) A floor in code (full mana never below the start spell's cost): covers everything, but it needs code, and it hides the problem behind a special case. (c) **Chosen:** raise the low end of the two mana tables. It changes data only, three numbers, and leaves every spell, cost and rule in place.

**Change made (rules.json, data only):**
- classes.warrior.mp[0] (line 84): 5 to 6. Table now 6,6,7,...,14.
- classes.thief.mp[0] (line 180): 4 to 6, and mp[1] (line 181): 5 to 6, so mana never drops on level-up. Table now 6,6,6,7,...,13.
- Levels 3+ (Warrior) and 4+ (Thief) are unchanged, and so is the Mage.

**Checked:** both files parse as JSON; every race/class pair the page allows meets its spell cost; all mp tables still go up or stay level. The worst cases have exactly one cast. That is the intent: a weak caster can cast once, not often.

**QA criteria.** Make a Human Warrior and an Elf Thief with WIS at the race minimum: the HUD shows 4 and 3 mana, and Mend or Unlock casts once with full mana.
**Open.** Temporary god stat penalties (GDD, Assessment Consequences) could push a low-WIS hero under the cost again. That is accepted as a consequence, not a bug. A code floor is the fallback if the team wants a guarantee.
