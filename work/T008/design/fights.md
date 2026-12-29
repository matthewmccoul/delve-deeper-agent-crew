version: v2 (2026-12-26, brief T008-sys-fights-look: the 31-point standard buy is replaced by a legal 27-point hero; section 1a added. v1 was never approved, so it is mended here, not forked.)
task: T008
piece: fights
author role: development-systems-designer
status: PROPOSAL (every item below; nothing approved; the user has not approved any number)

## 1a. v2: odds for a hero the game can make (live numbers, legality checked)

SIMULATED: inline Python, 20,000 fights per cell, run 2026-12-26. It reads the live `rules.json`, `monsters.json` and `items.json` from the Unreal project folder (crawler hp 14, dmg 2–5, attack 1.2 s, DEX 14), uses the `DDRules.cpp` hit and damage formulas (lines 1396–1416) and `ResolvePlayerSwing` / `ResolveMonsterAttack` (DDGameStore_Play.cpp 859–925), and **first runs the game's own checks**: `PointBuyLegal` (27 points, race start min/max), race takes class, class alignment, class minimum stat. A hero that fails is refused and not simulated. The v1 standard buy (STR 15, DEX 10, CON 15, 9/9/9) costs 31 and is REFUSED. Its rows in section 1 are void.

Hero: Human warrior, neutral, STR 13, DEX 9, CON 14, INT 9, WIS 9, CHA 9 (27 points, legal, 16 HP). Knife (1–3, 0.6 s) and plank shield; no block. Hit chance 56% (60 + 4 − 8); crawler hits it 64% (60 + 4 for DEX mod −1).

The hero's swing rate is the player's: the knife allows one swing every 0.6 s; the in-game test swung about every 1.1 s (6 swings in 6.6 s, run 231155Z). Both are given. The start pack holds one healing potion (12 HP); "potion" means it is drunk at 5 HP or less.

| Hero | Fight | Swing 0.6 s, no potion | Swing 0.6 s, potion | Swing 1.1 s, no potion | Swing 1.1 s, potion |
|---|---|---|---|---|---|
| Warrior 13/9/14/9/9/9, 16 HP (legal) | one crawler | 87% (49% HP left) | 100% (69%) | 45% (34%) | 88% (61%) |
| same | two crawlers | 7% | 45% | 0% | 3% |
| same | one ore golem | 0% | 2% | 0% | 0% |

Re-run 2026-12-26 (second run of this brief, 20,000 fights per cell, same model, the legality check refused the v1 buy with "points 31"). The first v2 run gave 88 / 99 / 44 / 84 for one crawler and 7 / 37 / 0 / 2 for two; the potion cells differ by up to 8 points between the two runs because the potion trigger was modelled slightly differently. The table above is the second run; read the potion cells as ±5.

Range of legal warriors, one crawler, no potion (0.6 s / 1.1 s): STR 15, DEX 14, CON 15, 6/6/6 (26 points, 16 HP): 99% / 84%; against two crawlers 46% / 7% without potion, 91% / 40% with it. STR 12, DEX 6, CON 6 (12 HP): 63% / 20% (first run only, not re-run). The point buy decides much of the first fight: a DEX-heavy warrior is hit 52% of the time instead of 64%.

Ambush check (rest-ambush count = hero level, DDAmbush.cpp): a level-2 warrior (22 HP, hit 58%) ambushed by two crawlers wins 27% / 1% without potion, 73% / 11% with it. Level 3 (28 HP): 55% / 5%, 90% / 26%.

In-game check: six fights, five won (run 231155Z and 225338Z). That lies between the two swing rates and cannot fix a percentage.

Reading: with the live numbers, the legal 16-HP warrior wins one crawler most of the time if the player swings at the knife's pace or drinks the start potion. A slow swinger who forgets the potion wins less than half. The 27-point rule and starting HP are unchanged (the lead's to change).

inputs read: work/T008/briefs/T008-sys-fights.md; GDD (Encounter Choices, Combat, Character Creation, Death, Demo scope); rules.json; monsters.json; items.json; spells.json; DDRules.cpp 1322–1391; DDGameStore_Play.cpp 566–605, 723–759, 858–950; floor1_map.json (nodes, edges); dungeon_layout.json (figure pieces)
evidence label (v1 sections 1 to 3; section 1a has its own label above): SIMULATED (inline Python, event-driven, 4000 fights per cell, random phase per fight, hero stands still and swings, no block, monsters attack on their timers). Unreal: NOT RUN - Unreal missing. No in-game check was made; the Unreal logs in the brief are the only play evidence.

## Test-hero assumptions (v1; the standard buy below is illegal, see 1a)
The brief's hero had 13 HP at level 1. Warrior HP is 14 + CON mod, so CON is about 8–9. The sim uses STR 12, DEX 10, CON 9 for the "as tested" warrior (W_test). A standard-buy warrior (STR 15, DEX 10, CON 15, HP 16) is W_std. Thief and mage use standard buys. Hit chance and damage use the DDRules.cpp formulas exactly; monsters count as level 1.

## 1. Odds for a new hero, one monster (win %, HP left at win as % of max)

Start gear: Warrior = knife + plank shield, no armour (no block modelled). Thief = knife + cap helmet (armour 1). Mage = staff, 14 mana = 3 firebolts.

| Hero (start gear) | Cave crawler mon_1 | Ore golem mon_2 | Mine wraith mon_3 | Bandit | Bandit boss | Two crawlers |
|---|---|---|---|---|---|---|
| VOID: Warrior, standard buy, 31 points, refused by the game; see 1a | 83% (50%) | 5% (24%) | 88% (53%) | 56% (36%) | 0% | 8% (27%) |
| Warrior, as tested, HP 13 (knife, none) | 47% (40%) | 0% | 53% | 9% | 0% | 0% |
| Thief, standard buy, HP 12 (knife, cap) | 77% (51%) | 5% | 81% | 48% | 0% | 8% |
| Mage, standard buy, HP 12 (staff) | 73% (56%) | 4% | 56% | 39% | 0% | 0% |

Reading: the standard warrior already beats one crawler most of the time. The loss in the brief is mostly the low-CON test hero (13 HP) plus a hero that stands still. Golem, boss and two crawlers are losses for every new hero. The mage's crawler win rate looks good only because firebolt does not stop at armour; its 3 casts are gone within one crawler fight.

## 2. Fewest number changes (PROPOSAL)

Goal: new hero wins the first fight about 70–80% of the time with about half HP left; two crawlers dangerous; golem and boss for a level or better hero.

| # | File | Field | Old | New (PROPOSAL) | Result for W_test |
|---|---|---|---|---|---|
| 1 | monsters.json (mon_1) | dmg_min | 3 | 2 | |
| 2 | monsters.json (mon_1) | dmg_max | 6 | 5 | |
| 3 | monsters.json (mon_1) | attack_s | 1.0 | 1.2 | 1x win 47% → 78%; HP left 40% → 47% |

Crawler alone: changes 1–3 together. Dmg 2–5 alone gives 66% (2x 2%); attack 1.2 alone gives about 60%. Changing hp 14 → 12 with dmg 3–5 gives 67%. Change 1–3 is the one that reaches the goal in fewest numbers.

Two crawlers: no single-number change makes them dangerous (about 20–40% win) while keeping one crawler near 75%. With change 1–3, two crawlers win 4–5%, not 20–40%. Two options, neither decided:
- (a) keep the numbers; the second crawler is placed only after a level or in a room the hero reaches later (placement, see part 3). Recommended.
- (b) raise the hero's HP (a creation or CON-minimum change in rules.json, creation block). Out of this piece; the standard warrior still wins only 8% against two crawlers.

Golem (mon_2): no number change. As is: level-1 hero 0%. Level-3 warrior (HP 26, hatchet 2–5, STR +2, leather armour 2): one golem 93% (47% HP left); two golems 6%. The golem is a level-or-better fight as a single monster.

Boss (bandit_boss): no number change. Level-3 warrior with the same gear: 1% win. Boss stays a later-level fight; the boss numbers are for the layout and standing rules, not this piece.

## 3. Monsters in the rooms nearest the entrance

Route from town_entrance (floor1_map.json edges): town_entrance → entry_hall (1 door, empty) → mess_hall or collapsed_gallery (2 doors) → foreman_office, slag_passage, or ore_lift (3 doors) → smelter_hall (4), barracks (4) → toll_hall, storeroom, new_room (5).

- mess_hall (2 doors): two cave crawlers (enc_mess_1, dungeon_layout.json fig_enc_mess_1_1/_2). This is the first real fight, and it is two crawlers.
- collapsed_gallery (2 doors): two ore golems (enc_gallery_1). Two golems are unwinnable for a level-3 warrior (6%). They stand at the same depth as the crawler pair.
- ore_lift (3 doors): two mine wraiths (enc_lift_1), reached through the gallery.

Answer: yes, the golem should stand further in. PROPOSAL: move the golem pair out of collapsed_gallery (dungeon_layout.json fig_enc_gallery_1_1 and _2) to a room at 4 doors or more (smelter_hall or past the ore lift), or keep one golem at the gallery and move the other. Also, PROPOSAL: the mess hall crawler pair becomes one crawler at the entrance, with the second placed deeper. Both are placement choices for the World Designer and the Systems Designer to confirm; they are not number changes.

## Open items
- The two-crawler target is not met by numbers (part 2). The decision between (a) and (b) belongs to the user.
- The as-tested warrior's CON (13 HP) and the stand-still test play are not design values; the design is judged on standard buys.
- Rest heal (10 + CON, GDD) versus the full-heal inn override (rules.json, user 2026-12-23) does not change these fight numbers.

FACT-FINDERS: none needed for this piece. Rule for the Producer: the two-crawler choice in part 2 needs the user's decision, not a fact-finder.

REVIEW: not requested (design output; review by Systems Analyst and QA through the Producer).

STATUS: built
OUTPUTS: work/T008/design/fights.md
ISSUES: (1) two-crawler target not reached by numbers; user to choose option (a) placement or (b) HP. Owner: Producer, to ask the user. (2) Golem pair in collapsed_gallery at 2 doors; move it deeper. Owner: World Designer (dungeon_layout.json) with Systems Designer confirming. (3) Mage firebolt odds depend on the 3-cast mana pool; QA to check in Unreal. Owner: QA Tester. Unreal check: NOT RUN - Unreal missing.
