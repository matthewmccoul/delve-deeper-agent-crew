# QA report: road to the purse (T008-qa-road-purse)

- version: 1
- task ID: T008-qa-road-purse (piece: whole-game)
- author role: development-qa-tester
- status: built (the stop limit is used up: one run plus one re-run)
- inputs read:
  - the brief `work/T008/briefs/T008-qa-road-purse.md`
  - `work/T008/fact_finding/qa-wholegame-3.1-ctp.md` and `qa-wholegame-3.2-ctp.md`
  - `work/T008/qa_report_qa-wholegame-3.md`
  - the GDD parts my role file names
  - the T008 temp notes
  - code: DDDemoDirector.cpp/.h, DDRules.cpp, DDGameStore_World.cpp, DDGameStore_Play.cpp
  - data: rules.json, shop_stock.json, items.json, monsters.json, dungeon_layout.json, floor1_map_16.json
- evidence labels:
  - EXECUTED for both editor runs (logs below)
  - STATIC for the numbers read from code and data
  - no SIMULATED claims

## What I ran

| run | log | shots and results folder | exit |
|---|---|---|---|
| 1 | `work/unreal_logs/test_t008_road_purse_test_20261227T033129Z.log` | `work/unreal_logs/shots/test_t008_road_purse_test_20261227T033129Z/` | 0 |
| 2, the re-run | `work/unreal_logs/test_t008_road_purse_test_20261227T040739Z.log` | `work/unreal_logs/shots/test_t008_road_purse_test_20261227T040739Z/` | 0 |

**How the runs were set up**
- Script: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_road_purse_test.py`. I wrote it. It uses dd_moves and seed 7004.
- Each folder holds `t008_road_purse_results.txt`, with one row per check, and `editor.log`.
- There were no test-setting gold, healing or stat changes. I changed no game code.

**Why there was a re-run.** Run 1's script took only the direct road. When the search for e09 failed, it had no other way to the purse. Run 2 added the detour and 20 searches. That is a script fault only, which the brief's re-run allows.

**The hero.** New Warrior Ada:
- hp 16, INT 9, WIS 9
- 20 gold, 1 healing potion, a knife and a plank shield

**What I looked at**
- **Screenshots:** I read run 2's `shot_23-12-40.png` and `shot_23-13-11.png`.
  - The first shows Chamber 9,5 with HP 12/16 and 11 gold.
  - The second shows the ore lift with HP 3/16 and 111 gold, a wraith attacking.
- **Editor log:** nothing new. These 4 warnings were all there before:
  - TSR 16-bit VALU.
  - Minimap footprint overlaps at 5,2 and 6,4.
  - CharacterMovement max iterations.

## Answers

### 1. Can the hero reach the 100-gold purse in the barracks, and by which road? YES (EXECUTED, run 2)
**The road, all on foot:**
1. town, then entry_hall
2. e04, into collapsed_gallery
3. e63, into c_9_2
4. e170, into c_9_3
5. e108, into c_9_4
6. e22, into room_9_5
7. e18, into toll_hall
8. e12, into the barracks

**At the purse**
- The prompt read "E  Take the gold purse".
- The log said: "You take 100 gold. You now have 111 gold."

**On the way**
- The bandits in c_9_4 and toll_hall did not attack, and there was no toll fight.
- The cave crawler fig_enc_new_04_1 (mon_1) in room_9_5 hit Ada twice, for 4 and then 5 damage (editor.log 04:12:42 and 04:12:43). That took her from 12 to 3 hp.
- The script did not fight back or drink. That is a script gap (see the limits below), not a game finding.

**Conclusion.** This road never passes the ore-lift wraiths. A level-1 warrior reached the purse with 3 potions unused.

### 2. Does the secret route (e09) work? NOT SHOWN: untested past the search
- Ada pressed F 30 times within 200 cm of e09 (DDFloorDoor_6, kind secret): 10 in run 1 and 20 in run 2. Every press logged "You find nothing."
- **Her chance per search is 6%** (STATIC).
  - Formula: SearchChancePct (DDRules.cpp:1526), using the search values in rules.json: base 20, WIS mod −1 × 5, INT mod −1 × 4, level 0, warrior bonus 0, and difficulty 1 × 5 (kSecretDoorSearchDifficulty, DDGameStore_World.cpp:1159).
  - 20 − 5 − 4 − 5 = 6%, which is above the floor of 5.
  - At 6%, 30 misses in a row has a chance of about 16%. That is possible, so it does not show a bug.
- The doors behind e09 (e13, the stuck door, and e16) were never reached: NOT RUN.
- **Answer:** I could not show that the secret route works for this warrior. I also did not show that it is broken.

### 3. Can the ore-lift wraiths be beaten with potions bought from the starting gold? NO (EXECUTED, both runs)
- **The potion cap (STATIC, confirmed in both runs).** shop_stock.json lists con_potion at qty 3, price 3, "No restock", and each potion heals 12 (items.json). With the 1 she starts with, that makes 4 potions at most.
  - Both runs bought 3, taking gold from 20 to 11. The 4th buy failed on stock, as the data says.
- **Run 1, the direct road, with 4 potions at full hp:**
  - Wraith fig_enc_lift_1_1 attacked at the e10 doorway. Ada killed it, but used all 4 potions to do it (9 strikes, 6 hits, 29 damage dealt).
  - Wraith fig_enc_lift_1_2 then killed her (hp 7 → 0).
  - **FAIL.**
- **Run 2, from the barracks side through e11, at hp 3 with 3 potions:**
  - She died at once, with no potion drunk.
  - This attempt is not a fair test, because the script entered at low hp without drinking (script gap).
  - The run 1 result stands on its own.
- **Answer:** No, not with a straight fight. 4 potions bought one wraith. The detour in Q1 makes the wraiths avoidable for the purse.

## Results table (case, build, result, log, defect)
| case | build | result | log | defect |
|---|---|---|---|---|
| buy potions (3 ok, 4th refused) | editor, 2026-12-27 | pass | both results files | none (as the data says) |
| Q1 purse by detour | run 2 | pass | run 2 results file | none |
| Q2 e09 found by search | runs 1 and 2 | not-run (never found, 30 × 6%) | both results files | DF-2 |
| Q3 wraiths, direct road | run 1 | fail | run 1 results file | DF-1 |
| Q3b wraiths, barracks side | run 2 | fail (script gap) | run 2 results file | none (script) |
| purse taken stays taken after reload | run 2 | fail | run 2 results file | BUG-1 |
| doorway walks at e06 and e04 | runs 1 and 2 | fail rows, but the hero got through | both results files | none (script/nav, minor) |

## Defects and findings

**BUG-1: the purse comes back after the dungeon loads again.** Class: bug. Owner: Software Engineer.
- **Repro:**
  1. Take the purse in the barracks.
  2. Leave the dungeon. Run 2 did this by dying, taking Wait and then go_up; go_up is a teleport.
  3. go_down.
  4. Look at gold_purse: it is PRESENT AGAIN.
- **Expected:** GDD 04, Saving and loading: autosave preserves "inventory ... map discovery ... encounter state". One-time loot should stay taken.
- **Actual (STATIC cause):** DDDemoDirector.cpp:441 spawns gold_purse at (6400, 3080, 40) on every level load, without a check. `bPurseTaken` (DDDemoDirector.h:149) lives only on the director and is never saved.
- **Effect:** 100 gold can be farmed over and over.
- **Logs:** the run 2 results file, the "purse taken stays taken" row.

**DF-1: the ore-lift wraiths are past what starting gold can buy.** Class: design finding. Owner: Systems Designer.
- One wraith used up all 4 potions a hero can have. The second then killed her.
- The direct road to the purse is closed to a new warrior. The detour is open.
- Whether that is the intent is a design question. The GDD leaves balance values TBD, so this is not a fail against an approved rule.

**DF-2: a standard warrior's secret-door search is 6%.** Class: design finding. Owner: Systems Designer.
- With INT 9 and WIS 9 and the difficulty-1 penalty, it takes about 11 searches on average. In practice the route is close to hidden for good.
- The search formula is TBD in the GDD ("to be developed"), so this is untestable as a rule. I am reporting it as a finding.

**Minor**
- The failed 4th potion buy put no shop message in the log that I could find. The GDD's message log covers "shop transactions". Owner: Software Engineer, to confirm.

## What I did not run
- e09's secret route past the search: e13, the stuck door, and e16.
- The wraiths with a hatchet or better gear.
- Cole, or any second hero, on the purse road.
- A fair barracks-side wraith fight at full hp.

**Limits of what did run**
- go_up and go_down were teleports, not walks.
- Potions were bought through the store's shop_buy, not by clicking the shop page.
- The script drinks only inside a fight it has noticed. It neither fought nor drank in room_9_5, and it entered e11 at hp 3. A fix for the next script: drink below half hp before any door, and fight back whenever a strike lands.

## Who should look
- **Producer:** the verdicts and routing.
- **Systems Designer:** DF-1 and DF-2.
- **World Designer:** is the detour meant to make the wraiths optional for the purse?
- **Software Engineer:** BUG-1.
- **Systems Analyst:** whether the purse road and the potion cap together give the economy the lead wants.

STATUS: built
OUTPUTS: work/T008/qa_report_qa-road-purse.md; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_road_purse_test.py; work/unreal_logs/shots/test_t008_road_purse_test_20261227T033129Z/; work/unreal_logs/shots/test_t008_road_purse_test_20261227T040739Z/
ISSUES: see the final reply.
