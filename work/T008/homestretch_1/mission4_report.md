# Report: can a new character win, and what is a finished demo?

**Notes check:** n1.md to n7.md are all present. None is missing.

**Source limit:** I could not open the project files the notes cite (status_report.md, the test scripts, the layout JSON, the results files). A search of the user folder timed out, and a search of the team's folder found nothing. Every project claim below rests on what the notes cite. Where notes disagree, I say so and do not settle it.

## Part 1: Win paths, steps and evidence

**Win rule.** Any way past the bandit boss wins: pay the toll, be allied, fight, or attack hostile (GDD 08_Final_GDD_Extracted.txt lines 44, 385-390, 773-774; n1, n2, n3).

**Toll amounts by standing** (faction_stages.json lines 2-6, per n1): threatening 100 gold, neutral 50, friendly 20, allied 0, hostile no toll offered. Threatening tiers are marked EXPERIMENTAL. Bandit standing starts at 30, which is threatening (t008_toll_paid_test.py lines 3, 38-39, per n1).

**Shared road, town to boss room** (n2, from QA walks):
- Town talks, buy and wear, mine entry, doors e02/e03, golem check, detour e63 to e14, boss prompt, pay 100, descent win. Walked by QA whole-game run 2 (qa_report_qa-wholegame-3.md lines 43-71).
- Road-purse detour with gold from the barracks. Walked by QA (qa_report_qa-road-purse.md lines 49-58).
- Only QA walked these steps. The crew scripts did not walk the road: toll_paid_test.py logs "walk to boss NOT RUN (placed)" (n2).

**Gold sources:**
- Barracks purse, said to be 100 gold (status_report.md line 86, per n1). The amount is not in dungeon_layout.json; the file gives position (6400,3080) only (~line 992). Unverified.
- Other purses (loot_store_1/2, loot_cache_1, loot_new_01 to 04) sit in the layout with no amounts (n1).
- Purse respawns after reload (qa-road-purse BUG-1, lines 106-115, per n3). This is a gold farm, which would make the toll easy.
- Monster gold: 33% chance of 1-4 per kill, boss 100% of 1-4 (monsters.json, status PROPOSAL v2, per n1). Not implemented in play as far as the notes show.
- Fights left no loot in QA (wg3 row 9, per n2 and n3). This conflicts with the monsters.json proposal and is not resolved.
- Ada had 13 gold at the boss (qa-wholegame-3).

**Path by path:**

| Path | Steps and evidence | Run by |
|---|---|---|
| **Paid toll** | Walk to boss, refused at 13 gold, pay 100, descent win (QA run 2). Crew test: stand by boss, press Q, gold falls 100, descent wins (t008_toll_paid_test.py lines 130-161, warrior only). | QA: 87 gold added by a test setting (WG3 row 25). Crew: placed hero, no walk. **Never paid with gold earned in play.** |
| **Fight** | Crew: t008_toll_fought_test.py heals each swing to full (test-only, lines 98-115). Status line 339 says it passes only with that heal. | Crew only. **No real boss win recorded.** QA never reached the boss fight (WG3-10). |
| **Allied** | Crew: t008_toll_allied_test.py (gift days, nightly judging). Results not opened. | Crew only. QA never ran it. Allied rumour path not run (status 11:17 PM). **No level-1 route to 80+ standing found.** GDD gift and favour rules are designed, not tested. |
| **Hostile** | Crew: t008_toll_hostile_test.py. Status line 339 says it passed in the editor. Only first half read (n2). | Crew only. QA never ran it. |

**Reaching the boss at all, by the two roads:**
- Direct ore-lift spine: crew t008_whole_game.py line 50 walks it. Two mine wraiths in the ore lift killed a level-1 warrior 4 of 4 times (n1, docstring lines 48-49). QA run 1 also died (qa-wholegame-3 lines 84-87; qa-road-purse lines 69, 117-119). Starting potions could not beat the wraiths (qa-road-purse lines 80-91).
- Detour (e63, c_9_2 to c_9_4, room_9_5, e18): got through with no fight (QA). This is the only walked way to the boss.
- **Conflict:** Status (Dec 26 11:42 PM, line 86) says the direct road and secret way are "closed" to a new warrior. n3 also reads status item 9 as "open". n2 reads the direct road as lethal, not gated. n1 says nothing on record says it was meant. I cannot open the status file, so this stays open.

**Classes:** Only the warrior has been tested. The GDD (line 302) lists Warrior, Thief, Mage. Thieves can pick the locked chest and warriors can break it, tested by script only (status 1:23 AM). Nothing found on mage or thief routes through the toll or fight. Unsure whether either can win.

**Never run at all:**
- Paid toll with gold earned in play.
- Real boss fight won by any class.
- Allied standing 80+ reached by a level-1 character.
- Secret door e09: not found in 30 searches at about 6% each (qa-road-purse lines 71-78).
- Any mage or thief run through the toll, fight or allied route.
- Hostile route played by hand.

**Crew scripts vs QA:** Only QA has walked the road by hand. The crew scripts place or heal the hero (toll tests, fought test), or cover the lethal spine (whole_game). They do not prove a level-1 character can get to the boss.

## Part 2: Lead's open decisions that block a win path

From n3 (status_report.md, Dec 27 1:23 AM entry). I could not check the entry itself.

**On the path:**
1. **Direct road vs secret way.** Which is meant to be open to a new character? This decides whether a level-1 player can win without a near-certain death. Not in the waiting list as a win issue. The status and QA disagree (see Part 1).
2. **Toll gold.** 100 gold is required, fights left no loot, and only 13 gold was in hand at the boss. Routed as WG3-2 to the Systems Designer, but n3 says it is not in any "waiting on you" list.
3. **Purse respawn on reload** (BUG-1). Decides whether the toll is a farm. Not on the waiting list as far as n3 shows.
4. **Boss faces away, 90 degrees off** (WG3-4). Affects whether the E-press prompt is reachable as intended.
5. **Starting potions vs ore-lift wraiths** (qa-road-purse lines 80-91). Decides whether the spine is survivable.

**Possibly on the path, untested:** analyst's new targeting (boss reached by an E press, qa-wholegame-3 line 67); disarm failure, only if a trap is on the route. QA found no trap on the road.

**Not on the path (per the sources):** pale hand (appearance only, cause not settled); Hobb rumours and dead bodies (optional, GDD 352-354); alignment in fewer monsters (spawn rates, GDD 212-215); failure analyst question, god-gift notice, morning page (process).

## Part 3: Outside practice on demo "done" and ordering

**Caveat:** These sources were read by a team member in an earlier pass. I re-opened one of them today, and it failed. Treat the rest as reported, not checked.

**"Done" criteria**
- Unity Learn, "How to craft a playable demo" (https://learn.unity.com/course/building-your-mobile-game-into-a-business/unit/concept-pre-production-setting-your-mobile-game-up-for-success/tutorial/how-to-craft-a-playable-demo-of-your-game). Earlier note: "done" means the demo answers one question; polish one mechanic; timebox 3-5 days. **Today the page returns "no longer available."** The claims cannot be checked now. I drop the 3-5 day figure and the priority order (core, metagame, content) as unverified.
- Gorniak, Game Developer, Dec 14 2017 (https://www.gamedeveloper.com/design/how-to-finish-your-game-5-tips-for-indie-developers). Plan stages; freeze features when the plan says so; "done" is a call you make yourself. Read by a team member, not re-checked.
- Bugnet Steam demo QA checklist, May 2 2026 (https://bugnet.io/blog/qa-checklist-for-a-demo-release-on-steam). Clean stop at the demo end; scope boundary holds (no full-game content reachable); no debug features in the build; save and crash capture work. Read by a team member.
- GameCloud Next Fest demo pass (https://www.gamecloud-ltd.com/what-to-qa-before-steam-next-fest-demo.html). Cold-install the exact build you will publish; test the build ID you upload; leave one fix cycle. Read by a team member.

**Ordering**
- Devany, Game Developer, June 26 2023 (https://www.gamedeveloper.com/programming/-lessons-learned-from-reducing-scope-mid-development-). Cut features through timeboxed Go/No-Go checks, max five days each, with stated conditions. Read by a team member.
- Estevez, HacknPlan, May 14 2016 (https://hacknplan.com/blog/understanding-vertical-slicing). Build each feature end to end, one at a time. Says it is not about a publisher-facing demo.
- No source compares critical-path-first with breadth-first for a demo. My synthesis: finish the features the demo must show, end to end, then add breadth at placeholder level, with Go/No-Go checks on the rest.

**By-hand acceptance playthrough**
- No source gives a by-hand script for a dungeon crawler. Smoke-test guide (https://bugnet.io/blog/how-to-set-up-smoke-tests-for-game-builds) is automated, under five minutes.
- My synthesis (n5, not from a source): cold install; new game; walk the first floor (move, doors, loot, fight, stairs); save, quit, reload; reach the demo end and check a clean stop; try a locked area for leaks; check the store page matches; log build ID and result per step.

**Automated tests passing but the game not playable**
- Multiverse Studios devlog, Mar 18 2026 (https://multiverse-studios-site.pages.dev/devlog/mvee-playtest-rendering-fix.html). 1,100+ automated tests passed; a human playtest then found rendering failures within five seconds of load. Studio blog, not official.
- Unity QA guide (https://unity.com/how-to/testing-and-quality-assurance-tips-unity-projects). Official. Manual play needed for UI bugs and unbalanced gameplay; unit tests check code paths, not design intent.
- Grumpy Gamer, Jan 4 2018 (https://grumpygamer.com/unit_testing_games/). Opinion. Unit tests miss most logic and visual bugs.
- Here this matches the project: QA's by-hand walks found the purse, toll and boss-facing problems that crew scripts (which place or heal the hero) did not.

## Unsure

- Whether a thief or mage can win by any path. No source says.
- Whether the barracks purse holds 100 gold. Only the status report says so.
- Whether the direct road is meant to be closed. Status and QA disagree.
- Whether allied standing is reachable at level 1.
- Whether the crew toll script walked the road. n1 and n2 read it differently.
- Results files were not opened, so the claimed passes (allied, hostile, the 5:20 PM toll pass) are unverified.
- The Unity source could not be re-checked; its figures are dropped.
