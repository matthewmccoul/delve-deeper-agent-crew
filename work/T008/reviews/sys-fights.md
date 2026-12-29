version: 1
task ID: T008-sys-fights-look (piece: fights)
author role: development-systems-designer
status: review, approve
inputs read: work/T008/briefs/T008-sys-fights-look.md; work/T008/software_report_sw-fights.md; work/T008/fact_finding/sw-fights.2-analyst.md; work/T008/design/fights.md; work/T008/code/fights_door_bfs.py; live rules.json, monsters.json, items.json, floor1_map_16.json (Plugins/DelveDeeperContent/Content/Data/); DDRules.cpp (PointBuyLegal, hit/damage); DDGameStore_Play.cpp (ResolvePlayerSwing, ResolveMonsterAttack); DDSceneCreature.cpp (sight trace, leash 1500); DDAmbush (count = hero level, 1–3)
evidence label: STATIC (map graph, code) and SIMULATED (inline Python, 20,000 fights per cell, live JSON, 2026-12-26). Unreal NOT RUN by me. All numbers are PROPOSAL.

# Review: fights (placements, legal hero, two crawlers)

## 1. The three new placements: confirmed

STATIC, from floor1_map_16.json. Note: the BFS in fights_door_bfs.py counts every edge as a door, including corridor cells (c_x_y), so "doors in" is really "edges in". That is fine as a distance measure.

- **Golem A, room_4_3 (3150, 2400).** Shortest route: entry_hall → mess_hall → slag_passage → c_5_3 → room_4_3, which is 5 edges, 3 of them past the first crawler. It is a side room off the slag passage, not on the main slag → smelter route, so a new hero has to choose to go in. OK. The golem walks at 120 and swings every 2.0 s, so a hero who looks in can back out.
- **Golem B, room_3_2 (2300, 1450).** 7 edges in. Doors e28, e34, e35, e110. OK.
- **Crawler 2, hidden_cache (5750, 4250).** You can only reach it through secret door e09 from smelter_hall into new_room and then plain door e16, or through the stuck door e13 from toll_hall. It is 6 edges in and 4 from the mess-hall crawler, with walls between, so the two cannot see each other (sight is a line trace). OK.

What works: all three are deep enough that a level-1 hero meets a single crawler first. The golems sit where a hero has to choose to go, and the second crawler is behind a secret door, which rewards searching as the GDD intends.

Watch items, not faults:
- **The golems share corridor c_3_3** (doors e165 and e35). Golem A is about 750 cm from its centre, inside the 900 sight range. Golem B is about 955 cm away, just outside. A fight that drifts into c_3_3 or near e35 could wake both, and v1 gives a level-3 warrior about 6% against two golems. If QA sees this happen, the World Designer could move golem B about 200 cm away from e35.
- **Crawler 2 is about 580 cm from plain door e16**, and the bandit camp centre is about 970 cm away. With sight 1200 and leash 1500, if e16 is open it can see a hero in new_room and chase them into the bandit camp, so crawler and bandits can end up in one fight. That is rare at level 1, and possibly fun, but it is untested.

## 2. fights.md mended (section 1a)

The v1 hero (15/10/15/9/9/9) costs 31 points, and the legality check in my simulation now refuses it ("points 31"). Re-run with the legal hero STR 13, DEX 9, CON 14, 9/9/9 (27 points, 16 HP) against the live crawler (14 HP, 2–5 damage, 1.2 s, DEX 14). Win % (HP left at a win):

| | 0.6 s no potion | 0.6 s potion | 1.1 s no potion | 1.1 s potion |
|---|---|---|---|---|
| one crawler | 87% (49%) | 100% (69%) | 45% (34%) | 88% (61%) |
| two crawlers | 7% | 45% | 0% | 3% |
| one golem | 0% | 2% | 0% | 0% |

These agree with the earlier v2 run within noise, except the potion cells, which differ by up to 8 points (a different potion trigger). fights.md now says so. The knife (0.6 s) is what the hero actually starts with, so the first column is the real one. The engineer's in-game fights (five wins in six at 16 HP, 4–11 HP left) fit the 87% / 49% row. The v1 evidence line and the W_std assumption are marked as v1 / void. The 27-point rule and starting HP are unchanged; they are the lead's to change.

One finding for the lead: **the point buy swings the first fight a lot.** A legal DEX-heavy warrior (15/14/15/6/6/6) wins 99% against one crawler and 46% / 91% against two (no potion / potion). A minimum warrior (STR 12, DEX 6, CON 6, 12 HP) wins only 63%. The game does not tell a new player this. That is a UI/help-manual matter, not a numbers fault.

## 3. Two crawlers kept apart: no reason against it

Keeping the numbers and the distance is sound. One crawler is a fair first fight (87% with the starting knife, rest to heal after). Two at once is a lesson in fleeing, which the GDD makes always possible (each enemy gets one free hit). The placement keeps them out of each other's sight.

Things that can still bring two crawlers together, none of them a reason to change the decision:
- **A dungeon-rest ambush** brings as many creatures as the hero's level. At level 2 (22 HP) two crawlers give 27% / 73% (no potion / potion), and at level 3 (28 HP) 55% / 90%. Since a level-1 ambush brings only one creature, this ramps up properly.
- **Gods placing enemies** could put a second crawler beside the first. The god limits are still TBD; when they are written, they should forbid stacking a second creature within sight of one already standing at level 1.
- **Respawn** (20% a day at the original spot) keeps the same spacing, so it is fine.

## What does not work / is missing
- Nothing is broken. The golem odds (0–2% at level 1) mean a golem is a "come back later" monster. That is fine if the player can tell, and the GDD's demeanor and creature condition on the HUD are what would tell them. That is for UI/UX to check.
- No in-game check of the golem rooms, the hidden_cache crawler or an ambush yet. Those are QA's.

REVIEW: approve
