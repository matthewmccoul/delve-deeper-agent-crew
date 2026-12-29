version: 4 (supersedes version 3; version 3 is kept as work/T008/design/talk-rules_v3.md) | task: T008 | piece: negotiate | author role: development-systems-designer
status: PROPOSAL. Nothing here is an approved rule. Numbers are stand-ins for playtest. The Producer's nine settled choices (round 1 of the Critic's talk review) are written in as PROPOSAL; the user has not approved them.
inputs read: work/T008/briefs/T008-sys-talk-4.md; work/T008/critic/talk_round2.md; work/T008/design/talk-rules.md v3; work/T008/design/talk_rules.json v3; work/T008/design/day-rules.md v1; 08_Final_GDD_Extracted.txt (negotiation, Wait, judging, boss, faction)
evidence: STATIC (inspection of the GDD and the Critic report) and SIMULATED (worked examples recomputed in python3 -I). NOT RUN in Unreal.
data: work/T008/design/talk_rules.json (every number below is in it, and the two files must say the same)

## 0. Already in the game (not changed)
Search formula, XP table and level cap, Wait length, flee XP (5), door break, shop, healer, haggling, races: see rules.json and talk_rules.json. Talk uses the same stat modifier, floor((stat - 10) / 2).

## 1. Standing
Each monster type (cave crawler, ore golem, mine wraith) and the bandit faction has one score, 0-100, per character. Stages are 20-point bands: hostile 0-19, threatening 20-39, neutral 40-59, friendly 60-79, allied 80-100. Start: monsters hostile 10; bandits threatening 30.
- Hostile: attacks on sight. Only gifts (before the first blow) work.
- Threatening and up: asking for peace and buying are open.
- Neutral and up: asking about the dungeon opens.
- Friendly and up: asking for loot opens.

## 2. Days, the cap, and closed options
**2a. What passes a day (GDD 227, 339, 608).**
- A day passes at every rest attempt (town or dungeon; successful or ambushed).
- A day also passes at a Wait after a death. A Wait is ONE daily update for the whole wait, however long it was.
- A new day resets the gift limit and the cap below. Each day's judging runs once.

**2b. Cap.** Talk and gifts can raise a group's score only up to the top of the next stage up from the stage the group was at when the day began: hostile 39, threatening 59, neutral 79, friendly 99; allied 100 (top of the scale). Excess gain is lost. A group therefore rises at most one stage a day from talk and gifts.

**2c. One gift per group per day.** Falls (failed rolls, loot given) and the nightly judging are not capped by 2b.

**2d. Closed options (GDD 275-276: "until favor improves").** When asking for peace, asking about the dungeon or asking for loot fails, that option closes for that hero and that group. The game records the group's score as it was just before the failure: the closing score. (Changed by the Producer, December 25, 9:16 AM Eastern, after the Systems Analyst showed that one point from the nightly judging would have opened it again.)
- The option stays closed until the group's score is back at the closing score or above it, so the hero has to win back what the failure cost. A rise comes from a gift, a deed, or the nightly judging.
- A new day alone does NOT open it.
- "A deed" means any other authored action that raises that group's score. The demo has none for these groups yet.
- The same rule holds for all three closed options: peace, dungeon, loot.
- A closed option shows the closed-state line (the Narrative Designer writes it; see ISSUES).

## 3. Gifts (no roll of their own)
- Gift value: gold is its amount; an item is its shop buy price (Software Engineer confirms the field).
- Each stage has a bar the gift must reach: hostile 5, threatening 15, neutral 30, friendly 45, allied 60 gold.
- Below the bar: a trifle. It does nothing to the score and nothing to the roll.
- **A thing they like always counts, whatever it costs** (the Producer, December 25, 12:05 PM Eastern). A potion is worth 3 gold and a crystal 4, below the lowest bar of 5, so the crawlers and the wraith could never have been pleased. Gold must still reach the bar. One gift a day keeps it in hand.
- At or above the bar, the score moves by fit: liked +15, neutral +5, disliked -5. The day cap (2b) applies to any rise.
- **Gifts count in the roll (GDD 271-272 names them).** For the rest of that same day, a gift given to that group adds to every talk roll for that group: liked +10, neutral +5, disliked -5. A trifle adds nothing. A roll made before the gift is not changed.
- **A gift is always gone.** Liked, neutral, disliked, trifle, or refused: the hero hands it over and it is lost. The group may break it, drop it down a crack, or keep it with a sneer. No gift comes back to the hero.
- Likes: crawler potion (dislikes weapon); golem gold (dislikes magic); wraith magic (dislikes potion); bandits gold (dislike weapon).
- Hostile gift: only before the first blow. The hero throws it down. A liked gift at or above the bar stops that creature for this encounter. Otherwise it changes the score only (by fit, subject to the cap). A trifle does nothing. The gift is gone in every case.
- After the first blow, no gifts for that encounter.

## 4. Talk roll
chance % = clamp(35 + 5 x CHA mod + 3 x WIS mod + 2 x INT mod + 2 x (level - 1) + stage term - difficulty + gift term today, 5, 85)
- Stage term, from the group's stage at the moment of the roll: threatening -10, neutral 0, friendly +10, allied +20.
- Difficulty: peace 0, hint 0, loot 15.
- Gift term today: +10 liked, +5 neither, -5 disliked, 0 if no gift at or above the bar was given to that group today (section 3).
- Level: the same level value the search formula uses (`SearchChancePct`'s Level). Which value the caller passes is an ISSUES item.
- Max 85 (no sure thing for a strong character). Min 5 is kept as a floor (PROPOSAL).
- The old talk-past roll (Charisma only) is removed. See section 9.

## 5. Choices
- **Ask for peace** (threatening and up; roll). Success: score +10, no fight this visit, XP 5 once per group and stage. Failure: score -5, the option closes (2d). If the failure drops the score into hostile (0-19), the group attacks on sight (PROPOSAL; hostile is "attacks on sight", GDD 264; a failure lowers favor, GDD 275).
- **Give a gift** (section 3). Available from hostile.
- **Ask about the dungeon** (neutral and up; roll). Success: one authored hint (room, monster area or secret door), XP 10 once per group, stage and hint. Failure: score -5, the option closes (2d). No fight starts.
- **Buy** from the group (threatening and up; no roll). Price = the higher of: stage factor x the item's shop sell value (threatening 150%, neutral 125%, friendly 110%, allied 100%), and the shop's current sell price for that item including any haggle bonus that day. The charisma shop adjustment does not apply.
  - **Refused only when the hero has less gold than the price.** Otherwise the sale completes: gold goes to the group, the item to the hero.
  - A completed purchase does not change the score (GDD 278: buying does not lower favor). XP 0.
- **Ask for loot** (friendly and up; roll, difficulty 15). Success: the group's drop table, the same loot a fight gives, once per hero per group (PROPOSAL, section 6); score -10; XP 10.
  - Failure: score -10 and the option closes (2d). **No fight starts** for a refused loot ask.

## 6. Loot (rule 3)
PROPOSAL: a hero can get a group's loot once: by talk or by kill, whichever comes first, one time for each hero and each group. Nobody gets both. The GDD gives no count of how often a group's loot can be taken; the user decides. After talk loot, that hero's later kills give no loot from that group (kill XP handling is an ISSUES item).

## 7. XP (rule 4)
- Stage change, once per hero per group: hostile to threatening 10; threatening to neutral 20; neutral to friendly 30; friendly to allied 40.
- Peace: 5 once per group and stage. Each hint: 10 once per group, stage and hint.
- A new day does not bring these back.
- Good talker path, threatening to allied by talk, no fight: 95 XP. Bandit fight: 25 XP. Cave crawler fight: 40 XP. GDD: negotiation should exceed combat for a skilled talker.

## 8. Nightly judging, the boss, and the faction
- Nightly judging on each day advance (rest attempt or Wait): the judge gives a target T. Move = clamp(T - last judged score, -20, +20). Score changes by the move. Last judged score changes by the same move. A judged rise that lifts the score back to a closing score or above it reopens that closed option (2d).
- Talk, gifts and judging stack; none wipes out another. With no new deeds, T equals the last judged score and the move is 0.
- Boss toll by bandit stage (GDD 385-390):
  - Hostile: attacks on sight; no toll offered.
  - Threatening: 100 gold.
  - Neutral: 50 gold.
  - Friendly: 20 gold.
  - Allied: 0; lets the adventurer through.
- At the gate a hero can pay the toll, talk (the choices in section 5), or fight. At allied the hero passes free.
- A fight against the boss is a route of its own: attacking him makes the bandits present hostile (below).
- Going down the descent wins the demo, however the toll was met (GDD 390).
- Bandits present when attacked become hostile; the faction answers at its next daily judging.

## 9. Function to remove
The Charisma-only talk-past roll, named `TalkPassChancePct` in the CTP and the brief, is removed. The name is not in the code copies the Systems Designer searched (T007 and T006 Source). Software Engineer confirms the exact name in code and removes it, so that `ask_for_peace` is the only talk path.

## 10. Worked examples (SIMULATED, recomputed in python3 -I)
Both meet the bandits at threatening (score 30). Judging is 0 in both. The good talker has 150 gold found in the dungeon (floor gold is not set here).

**Poor talker.** CHA 8 (-1), WIS 8 (-1), INT 9 (-1), level 1, 20 gold. Roll for peace at threatening: 25 - 10 = 15%.
- Day 1: peace fails (15%). Score 30 -> 25. Peace closes at closing score 30. The bandits stay threatening; they do not attack.
- Day 2 (rest): score 25 (cap 59). Gift 15 gold (threatening bar 15; bandits like gold): liked, +15 -> 40 (neutral). Stage XP 20. Gold 20 -> 5. The score 40 is above 30, the closing score, so peace is open again.
  - Roll changes with the gift: peace at neutral with the liked gift today = 25 + 0 + 10 = 35%. (Not rolled in the example; shown to test section 4.)
- Boss: the neutral toll is 50. The hero has 5 gold, so cannot pay. The hero may fight, or find gold and return.

**Good talker.** CHA 16 (+3), WIS 12 (+1), INT 13 (+1), level 3, 150 gold. Roll for peace at threatening: 35 + 15 + 3 + 2 + 4 - 10 = 49%.
- Day 1: peace succeeds (49%). Score 30 -> 40 (neutral). XP 5 + 20 = 25. No fight.
- Day 2 (rest): score 40 (cap 79). Gift 30 gold (neutral bar 30; liked): +15 -> 55. Gold 150 -> 120. Gift term +10 for day 2 rolls (none made in the example).
- Day 3 (rest): score 55 (cap 79). Gift 30 gold (neutral bar 30; liked): +15 -> 70 (friendly). Stage XP 30. Gold 120 -> 90.
  - Loot branch, same day after the gift: roll at friendly with the liked gift today = 35 + 15 + 3 + 2 + 4 + 10 - 15 + 10 = 64% (was 54% without the gift). Success: bandit drop table once; score -10 (to 60, still friendly); XP 10. Failure (36%): score -10 (to 60); loot closes until the score is back at 70. No fight.
- Day 4 (rest): score 70 (cap 99). Gift 45 gold (friendly bar 45; liked): +15 -> 85 (allied). Stage XP 40. Gold 90 -> 45.
- Boss: allied, toll 0, lets through. Gold spent 105 (the threatening toll is 100). Talk XP 95.
- Trade-off for playtest: on day 2, gift 30 (-> 55) then pay the neutral toll of 50 at the boss. Total 80 gold, but the hero is not allied and the path costs less gold. Playtest should check that gifts are not cheaper than the toll.

## 11. Unchanged (version 2)
Haggling, healer, door break, races: as in talk_rules.json (unchanged values).

## 12. Changes in version 3 (this round)
1. Closed after a failure (2d): all three options (peace, dungeon, loot) close until the score is back at the closing score (the score just before the failure), by gift, deed or judging. A new day alone does not open them. Replaces "closed until next day" and "closed until friendly again".
2. A day passes at a rest attempt and at a Wait after a death; a Wait is one daily update (2a). Removed "only at a rest attempt, as in the GDD".
3. Gifts count in the roll (3 and 4): liked +10, neutral +5, disliked -5, trifle 0, for the rest of that day. The gift term REMOVED in version 2 is restored in this form. The 5 to 85 limits stay.
4. A gift is always gone (3). The no-gift-returns rule is stated plainly.
5. Buying is refused only when the hero has less gold than the price (5). Refusal trigger added in section 5 and in the JSON.
6. Removed in version 4 (section 13).
7. A refused loot ask lowers the score and starts no fight, unless the score falls into hostile (5). The same hostile rule is proposed for failed peace and dungeon asks (PROPOSAL; see ISSUES). Version 4 withdraws it for the dungeon and loot asks (section 13).
8. Cap wording: "the top of the next stage up". Numbers unchanged (2b).
9. Loot once: one time for each hero and each group (6). Unchanged in substance; stated in the Producer's words.
10. Worked examples re-run with the new roll: poor talker day 2 roll at neutral with a liked gift 35%; good talker loot branch day 3 with the gift 64% (was 54%). Good talker's path, gold and XP are unchanged. The poor talker's boss route was changed in version 4 (section 13).

## 13. Changes in version 4 (this round, from the Critic's round 2 report)
1. Boss walk-away route removed from both files (sections 8 and 10, the open questions). The gate offers pay, talk, or fight; the hero passes free only when the bandit boss is allied. The GDD does not decide a walk-away, so the demo has no authored answer to it (open questions).
2. Hostile-on-failure: kept for the peace ask only (section 5). Hostile means "attacks on sight" (GDD 264); a failure lowers favor (GDD 275). The dungeon and loot asks have no hostile clause, because their stated deltas (-5 from neutral, -10 from friendly) cannot reach hostile.
3. Loot once per hero and per group: kept, marked PROPOSAL (section 6); the GDD gives no count.
4. Robbery and repeated offence (GDD 285) are not in the talk rules. They are judged at night with the other deeds in day-rules.md (section 5, "Faction triggers").

## Open questions (ISSUES)
- Level for the talk roll: which value the caller passes to `SearchChancePct` (highest class level, or the per-class level). Systems Designer with Software Engineer; owner decides the rule.
- Name of the old talk-past function in code (`TalkPassChancePct` per the CTP; not found in the copies searched). Software Engineer.
- Kill XP after talk loot: does a bandit kill still pay XP once the hero has had the loot? Proposal: yes.
- Hostile gifts: the stop rule is proposed here; playtest.
- Item gift value: shop buy price proposed; Software Engineer confirms the field and the category mapping.
- Judging moves plus one talk or gift stage can give two stages in one day (talk plus judging, each capped separately). Proposal: allowed; playtest.
- Rest cycling: each rest is a day, so a hero can rest to climb one stage per day, costing the calendar only. Playtest whether time is a real cost.
- The boss's own favor feeding the faction score (GDD says it factors): not modelled here. Systems Designer with owner.
- Failed peace ask that drops the score into hostile: attacks on sight (PROPOSAL). The user decides. Dungeon and loot asks cannot reach hostile with the stated deltas, so no such clause is written for them (version 4).
- The demo has no authored answer to a hero who walks away from the gate without paying. The boss stays where he is.
- Gold for the poor talker: 20 start gold. Floor gold amounts for the examples are assumed (150).
- Approval: the GDD names a human coordinator as the approver of rule changes. Not the Producer's call; not recorded here.
- Nothing has been run in Unreal. The formula and tolls need a playtest.
