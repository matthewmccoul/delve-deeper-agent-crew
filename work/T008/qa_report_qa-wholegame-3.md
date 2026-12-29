# QA report: whole game, run 3 (qa-wholegame-3)

- Version: v1, 2026-12-26 (runs dated 2026-12-27Z)
- Task: T008-qa-wholegame-3, piece: whole-game
- Author role: development-qa-tester
- Status: built (two runs done; the second one reached YOU WIN)
- Inputs read: `work/T008/briefs/T008-qa-wholegame-3.md`, `work/T008/fact_finding/qa-wholegame-2.1-ctp.md`, `work/T008/software_report_sw-fights.md`, `work/T008/software_report_sw-after-death.md`, `Tests/t008_whole_game.py`, `Tests/dd_moves.py`, `work/unreal_logs/shots/test_t008_fights_crawler_test_20261225T231155Z/t008_fights_crawler_results.txt`, `Saved/Logs/*.log`, the GDD sections in my role file, and the T008 temp notes
- Evidence: **EXECUTED** for both runs (folders below). The last script fix (counting stacked potions) is **STATIC** only; it compiles but has not been run.

| run | folder | rows | FAIL | falls | end |
|---|---|---|---|---|---|
| 1 | `work/unreal_logs/shots/test_t008_whole_game_20261227T010349Z/` | 162 | 26 | 4 | Ada died at e11 each time. Boss rows invalid (dead hero). |
| 2 | `work/unreal_logs/shots/test_t008_whole_game_20261227T012741Z/` | 105 | 8 | 0 | **YOU WIN**, day 3 |

Each folder holds `t008_whole_game_results.txt` (the rows), `editor.log` and the timed shots. The named pictures are in `Saved/Screenshots/T008/`. Both runs ended with EXIT=0.

## What I changed in the script (mine to mend)

- **The hero is used the way a player would use them.**
  - Ada is made through the store and goes through `apply_active` (CTP a).
  - She checks the usual starting numbers: warrior, 16 HP.
  - She buys a hatchet and a cap and wears both, and buys a second potion.
  - `_careful_fight` drinks up to 2 potions at low HP. `_walk_pt` hits back against a non-golem that hurts her on a walk.
  - The golem check walks round the ore golems.
- **When she dies** (`_fell` / `_resume` / `_guarded`):
  - The walk stops and gets a row saying so. A stalled walk is a FAIL (CTP c).
  - The death page is answered with Wait, or with Switch to the spare hero Cole as a player would choose (CTP b).
  - The walk starts again from the last place where she was alive.
- **The route** goes round the ore lift: e02, e04, e63, e170, e108, e22, e18, e14. This is the detour; the reason is in run 1.
- **False FAIL mended after run 2.** `buy_item con_potion` counted pack slots, but potions stack in one slot. Run 2's picture shows "Healing potion x3" in hotbar slot 2, so the buy did work. The new `_buy_spare_potion` counts the potions themselves. STATIC only: compiles, not yet run.

## Run 1: what happened (EXECUTED)

1. Town, shop and the first crawler went as in run 2 below.
2. The script took the direct spine through the ore lift. **The two Mine wraiths at e10/e11 killed Ada every time** (4 falls in all).
3. **Fall 1, Wait:** Ada was revived for 10 gold taken from her body. PASS.
4. **Fall 2, Wait:** no revival, because her body held 4 gold and the fee is 10. That is correct, not a fault.
5. **Switch to Cole:** the switch worked, and so did the healer's revival of Ada. PASS.
6. The boss rows were taken with a dead hero, so I don't count them. This is why run 2 takes the detour.

## Run 2: step list (EXECUTED)

| # | step | result | what happened |
|---|---|---|---|
| 1 | Ada made, active, starting numbers | PASS | STR13 DEX9 CON14 INT9 WIS9 CHA9, human warrior, HP 16, 20 gold, day 1 |
| 2 | Talk to Hobb, the shopkeeper, the innkeeper, the healer and the seer | PASS | each said one line |
| 3 | Talk to the figure (town) | **FAIL** | clicked, but said nothing (0→0) |
| 4 | Buy and wear a hatchet; buy and wear a cap | PASS | gold 20→14→12; worn: hatchet, plank shield, cap |
| 5 | Go down into the mine | PASS | 82 floor doors |
| 6 | Doors e02 and e03 on foot | PASS | |
| 7 | Golems kept away | PASS | 7 alive, nearest 1981 cm, none hunting her |
| 8 | Crawler fight, mess hall | PASS | crawler dead in 5 swings and 4 s; **HP 16→4**; no potion used |
| 9 | Loot after the fight | **FAIL** | no loot pile anywhere in the dungeon |
| 10 | Walk to the chest | **FAIL** (script) | my walk gave up 748 cm from DDChest_0 |
| 11 | Stand at the chest and open it | PASS | gold 12→16; chest sound played |
| 12 | Save | PASS | |
| 13 | Open another door after the save (e21) | **FAIL** (script) | my walk gave up 539 cm away |
| 14 | Load | PASS | door back to its saved state; gold and pack the same |
| 15 | Rest in the dungeon | PASS | day 1→2, HP back to 16, **no ambush** |
| 16 | Go up to town; rest at the inn | PASS | day 2→3 |
| 17 | Clerk: open the character page | PASS | page=creation |
| 18 | Clerk: Back | **FAIL** | page still open after Back; the script closed it |
| 19 | Buy a second potion | FAIL (false) | 16→13 gold, and the potion was there (x3 in the picture); script mended since |
| 20 | Down again; e02, e04; golem check | PASS | |
| 21 | Detour: e63, open way e170, open way e108, e22 (room_9_5), e18 (toll_hall), e14 | PASS | no creature attacked her on the way |
| 22 | Does the boss face her (in the doorway, then beside him)? | **FAIL** ×2 | boss yaw 0, bearing to the hero −90: 90° off both times |
| 23 | Boss prompt | PASS | "E Speak to the bandit boss / R Other ways (1 of 2)"; Pay the toll (100 gold) |
| 24 | Q to pay with only 13 gold | PASS | he refuses: "You are 87 gold short." |
| 25 | SETUP: +87 gold | NOT RUN (setup) | **not something a player can do** (see blocker 1) |
| 26 | Q pays the toll | PASS | 100→0; "The way down is open." |
| 27 | e15 into the descent; E at the descent | PASS | "[Demo] You go down the descent. YOU WIN - the demo is over." |

**Can a player get from the first step to the stairs and win?** On foot, yes: by the detour, with a working toll and a working win screen.

But Ada reached the boss with 13 gold, against a toll of 100. **The test had to add 87 gold to pay.** The fight with the boss, the other way past him, was not tried. So the whole road has been walked, but not yet earned.

## The three things that most keep this from being a whole game

1. **A player can't pay the toll.**
   - No fight leaves loot (step 9): no pile after the crawler in either run.
   - The only gold on the road was 4 from one chest. After a starting purse of 20 and the shop, Ada had 13 at the boss; the toll is 100.
   - The loot is a game fault, for the Software Engineer: the GDD says "Defeating a group earns its full XP, and its loot comes from authored drop tables".
   - How much gold a first floor should give against a 100-gold toll is a balance question for the Systems Designer. The GDD leaves prices TBD.
2. **The direct road kills a level-1 warrior.**
   - The two Mine wraiths in the ore lift (e10/e11) killed Ada in every run-1 try.
   - The detour (e63, c_9_2, c_9_3, c_9_4, room_9_5, e18) gets through with no fight at all, though c_9_3 is within the wraiths' 1100 cm sight.
   - Nobody has said which road is meant. If the detour isn't intended, or a player doesn't find it, the game can't be won at level 1. This is a design finding for the Systems Designer and World Designer, not a bug.
3. **The boss turns his back on the hero, at the end of the game.**
   - In-game measure: yaw 0 where he should face −90, both from the doorway and beside him.
   - Pictures: `boss_room_enter.png` and `boss_paid.png` show the back of his bald, tattooed head and his chainmail.
   - Bug, for the Software Engineer.
   - Smaller faults that also mar a whole game: the town figure says nothing (step 3), and the clerk page won't close on Back (step 18).

## Answers to the brief's questions

- **Does the bandit boss face a hero who walks in through the door? No.**
  - With a living hero walking in through e14, he stands at (6400, 4800) with yaw 0, and the bearing to the hero is −90.
  - He is 90° off, from the doorway and from beside him.
  - It is the same as in `paid_meet.png`.
- **"DDSceneDoorway: Internal Error - ObjectInstance is null!"**
  - Not in the crawler run: its rows and log have 0 matches.
  - Not in either whole-game run.
  - It appears exactly once in `Saved/Logs`: in `DelveDeeperTest_4.log` line 7539, at 2026-12-25 16:04:40.661. That was the minimap test (`t008_minimap_test.py`), 67 ms after a save/autosave on day 2. So it follows a save, which may be a clue for the doorway's owner.
  - Crawler-run rows, looked at once:
    - Kel, 16 HP, with a knife, lost fight 1. Its death event gave `spot=adventurers_hall`, a town room, for a death in the mine. Possible bug, for the Software Engineer.
    - Fights 2 and 3 were won in 6.6 s and 8.8 s.
- **The creatures that come upon a resting hero are still unseen.** The dungeon rest was not ambushed in either run: run 2 went day 1→2, slept and healed.

## What the pictures show (I looked)

- **Town start** (`01_town_start.png`): Ada at a door with "Open", HP 16/16, 20 gold, day 1, knife and plank shield, Mend and Healing potion x1 on the hotbar.
- **After the crawler** (`fight_crawler_end.png`):
  - Miners' mess hall, HP 4/16, XP 40/150, 12 gold, hatchet worn, floating "4" damage number. Fight feedback is there.
  - The floor isn't in view, so the picture can't show a loot pile either way; the row checks the world.
- **Timed shots**:
  - 20:31:16: Entry hall, HP 4/16, 16 gold, "Info: The lid creaks up.", so the chest opened.
  - 20:33:43: day 3, 13 gold, HP 16/16, Entry hall, before the long walk.
- **Boss room** (`boss_room_enter.png`, `boss_paid.png`):
  - The boss is seen from behind, with a door beyond him.
  - The prompt and the toll messages read correctly, and gold goes 13→100 (setup)→0.
- **Win** (`descent_win.png`): darkened screen, "YOU WIN", "Ada went down the descent on day 3. You paid the bandit boss his toll, and he let you by…", "Press E to go back to the town".
- **Popups:** none in any picture I looked at.
- **Debug lines:** the "Storeroom puzzle" and "Quest (Mysterious Figure)" lines are on screen and not judged (temp note).

## Editor log (run 2)

No new warnings or errors. Three known kinds:
- TSR 16-bit VALU, NVIDIA.
- DDEVENT minimap footprints overlap at 5,2 (foreman_office / puzzle_clue_site) ×2.
- DDEVENT minimap footprints overlap at 6,4 (smelter_hall / puzzle_controls_site) ×2.

## Routing

| id | class | finding | owner |
|---|---|---|---|
| WG3-1 | bug | No loot pile after a won fight (both runs) | Software Engineer |
| WG3-2 | design | 100-gold toll against about 16 gold of income on the road. How should a level-1 player pay or pass? | Systems Designer |
| WG3-3 | design | Ore-lift wraiths kill every level-1 warrior on the direct spine. Is the e63 detour the intended road? | Systems Designer, World Designer |
| WG3-4 | bug | Boss yaw 0, faces away from the door (90° off) | Software Engineer |
| WG3-5 | bug | Town figure says nothing when talked to | Software Engineer |
| WG3-6 | bug | Clerk page stays open after Back | Software Engineer |
| WG3-7 | bug (possible) | Crawler-run death recorded with spot=adventurers_hall | Software Engineer |
| WG3-8 | bug | ObjectInstance is null, once, after a save in the minimap test (12/25 16:04:40) | Software Engineer |
| WG3-9 | script | Chest walk and e21 walk stall (FAIL rows); potion-stack false FAIL, mended but not run | QA (me) |
| WG3-10 | untested | Resting ambush still never seen; boss fight path not tried | QA, next run |

Not a fault: the second Wait in run 1 not reviving (body 4 gold, fee 10).

STATUS: built
OUTPUTS: work/T008/qa_report_qa-wholegame-3.md, /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_whole_game.py
ISSUES:
- WG3-1, WG3-4 to WG3-8: Software Engineer.
- WG3-2: Systems Designer.
- WG3-3: Systems Designer and World Designer.
- WG3-9: me, next run.
- WG3-10: the next QA run should force a dungeon ambush and try the boss fight.
- Process: another agent's `unreal_shot.sh` (label `t008_locks_running`) wrote a picture into my run folder at 20:31:16 while my editor was open. One editor may have been shared by two tests. Producer to check.
- FACT-FINDERS: CTP + Systems Analyst - are the two Mine wraiths in the ore lift (e10/e11) meant to kill every level-1 warrior on the direct spine, and is the e63/c_9_2..c_9_4/room_9_5/e18 detour the intended road? A player who doesn't find the detour can't win at level 1.
- FACT-FINDERS: CTP + Systems Analyst - with no fight loot and one 4-gold chest on the road, a level-1 hero reaches the bandit boss with about 13 gold against a 100-gold toll. Which road past him (toll, fight, standing) should a first-floor player be able to afford, so QA can test the win without a gold top-up?
