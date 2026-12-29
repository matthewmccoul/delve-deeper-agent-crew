v1 | T008-sys-talk-xp | development-systems-designer | PROPOSAL (the team's decision; the lead said the crew decides) | read: brief, GDD 02 (Negotiation XP, Progression), talk_rules.json v4, DDTalk.cpp 24-40/98-140/560-630, monsters.json, rules.json levels/respawn/suppression, dungeon_layout.json figures | STATIC + SIMULATED (python3 -I sums); NOT RUN in Unreal

**Decision.** Stage XP in `talk_rules.json` `xp.stage_change_once_per_hero_per_group` goes from 10/20/30/40 to **120/240/360/480** (version 5). Unchanged: a stage pays once per hero per group (`PayOnce "stage_S"`), peace 5, hint 10, loot 10, trade 5, flee 5, gifts 0 XP, one stage up per day (day cap).
**Code reads it.** `DDTalk.cpp` 130-131 reads `<stage>_to_<stage>` with StageNames 40 (`hostile`...`allied`): keys match, so the JSON wins over the defaults (29). The numbers are read once (static, 100-103): restart the editor/game to see them.

**What is compared.** A "group" in talk is a monster type (one score per type per hero). Figures on the floor: 7 crawlers (40 XP), 7 golems (90), 7 wraiths (60), 8 bandits (25). Encounters are pairs. "5-day fight" = first clear + 3.5 figures re-killed (respawn 20%/day, assumed about halved by suppression).

| Group | One meeting: talk / kill the pair (before -> after) | To friendly (talk) | To allied (talk) | Fight: first clear / 5 days |
|---|---|---|---|---|
| Cave crawler | 15 -> **125** / 80 | 95 -> **755** | 155 -> **1255** | 280 / 420 |
| Ore golem | 15 -> **125** / 180 | 95 -> **755** | 155 -> **1255** | 630 / 945 |
| Mine wraith | 15 -> **125** / 120 | 95 -> **755** | 155 -> **1255** | 420 / 630 |
| Bandits (start threatening) | 35 -> **255** / 50 | 80 -> **630** | 140 -> **1130** | 200 / 288 |
One meeting = gift up one stage + peace (+1 hint for bandits). Friendly/allied sums include peace per stage, ~2 hints, loot 10, trade 5.

**Result.** Before, talking lost everywhere. After, talking wins in every column except golems, which still out-pay talk in one meeting (180 vs 125) and on the way to friendly over 5 days (945 vs 755); to allied it wins (1255). Accepted: golems are the hardest fight and dislike peace; a flat table can't fit all four groups.
**Level pace.** No single award crosses two level thresholds (simulated: pure one-group talkers, crawler and bandit). The largest is 480, paid at friendly to allied when a pure talker is at level 3 (span 600). Stage 1 (120) is under the level 1 step (150), so one gift at level 1 never fills a level. The XP cap (xp_need[level+1]-1) still stops anything more. A perfect talker with all four groups gets about 4,900 XP over ~4-5 days, about level 5-6 with one level per rest. The other levels (to 14,000 for level 10) still come from fights, traps and searching.

**Asks (not done here).**
1. Software Engineer: peace 5, hint 10, loot 10 are fixed in code (`DDTalk.cpp` 576, 592, 603). Read `xp.peace_xp.amount`, `xp.hint_xp.amount`, `xp.loot_xp.amount` from the JSON. Not needed for this decision.
2. Later, optional (code): scale stage XP by the group's kill XP (e.g. x3/x6/x9/x12) so golems fit too. Flat is good enough for the demo.
3. No change asked in `rules.json`, `monsters.json` or `traps.json`.
Test for QA: talk crawlers hostile to threatening, log shows `xp 120` (+5 if peace); the same stage again (after a fall and a new rise) pays 0.
