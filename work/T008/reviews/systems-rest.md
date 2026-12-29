version: v1
task: T008 (piece: dungeon-rest), brief work/T008/briefs/T008-sys-rest-look.md
author: development-systems-designer
status: review
inputs read: GDD (Scope; 02 Game Mechanics: Player Facing Actions, Systems/Recovery and death/Time, Progression, Encounter Choices (Flee); Runtime AI: Daily Relationships); work/T008/design/day-rules.md; work/T008/software_report_sw-rest-ambush.md; work/T008/software_report_sw-fights.md (change 4); Saved/Screenshots/T008/t008_rest_test_results.txt; Source/DelveDeeperTest/DDAmbush.cpp; DDMenuShop.cpp 890-931 (rest page); DDGameStore_World.cpp 234-265 (DungeonRest); temp notes t008-*.
evidence: STATIC (code and report reading). The test results are the engineer's EXECUTED run 205325Z; I ran nothing.

## Against the GDD (fixed facts)
| GDD fact | Built | Verdict |
|---|---|---|
| Dungeon rest advances one day, good or broken | `DungeonRest`: `AdvanceDay(DungeonRestDays, ...)` in both branches | OK |
| Only a good rest heals 10 + CON, restores, applies pending levels, lifts the cap | Roll comes first; the ambush branch returns before heal, mana and `ApplyPendingLevels` | OK |
| Daily assessments run after both outcomes | Both branches go through `AdvanceDay` (same path as the inn); deed `rest:dungeon` counted either way | OK (STATIC) |
| Town rest always succeeds; dungeon rest carries ambush risk | Ambush only in `DungeonRest`; 25% from rules.json (PROPOSAL, already listed in day-rules.md section 6) | OK |
| Ambush leads to combat in real time; flee stays possible | Ordinary `ADDSceneCreature`s, set awake; normal fight and flee code applies | OK |
| Message log shows rested or ambushed rest | `LogEvent("rest", "ambushed ...")` and the "Something finds you in your sleep!" line | OK |

Nothing in the build contradicts the GDD or day-rules.md. The ambush effect matches my section 2 PROPOSAL (one group of one local kind, no free heal, "ambushed" in the log).

## The Producer's three rulings
1. **No ambush outside a room.** Fine for the demo, but note what really happens. `DungeonRest` rolls before `DDAmbush::Begin` is called, so a corridor rest that rolls an ambush still **breaks the rest** (no heal, no level, day passes) and shows "Something finds you in your sleep!", and then no creature comes. That does not break the design: the GDD's cost of an ambush is losing the benefits, and here the fight is just left out. It is a small puzzle for the player, though. It is also a loophole: a hurt hero who rests in a corridor can never be ambushed into a fight. For the rough demo I accept it. Later fix (PROPOSAL, owner Software Engineer): fall back to the nearest room, or give no ambush at all in corridors by rolling only when `Begin` can place a creature.
2. **Creatures from the same area.** Fine. It fits "local encounter rates" and "where the actions occurred". The run took mon_1 from mess_hall into entry_hall, both in area_upper. Bandits and the boss are left out, which is right: an ambush must not count as attacking the faction.
3. **395 cm against 400 cm.** Close enough. 5 cm is less than one step, and the creatures walk as soon as they spawn. It is no help to the hero and does not change fairness.

## Fair to a new hero?
- **Count.** Run 205325Z had 3 crawlers against a level-1 hero (HP 13 to 8 at once). The earlier run 140727Z killed one. That was before sw-fights change 4. `Begin` now spawns `Clamp(hero level, 1, 3)`, so a level-1 hero meets **one** crawler. One crawler from full HP left the hero at 4 and 7 HP in the fights runs. That is hard but survivable, and it is fair. Change 4 has NOT been played in an ambush (sw-fights report section 6); it is STATIC only.
- **The real risk is HP when the ambush comes.** Players rest in the mine because they are hurt, and a broken rest heals nothing. A level-1 hero at 4 HP who meets one crawler (about 5 a hit) will probably die, even when fleeing, because each enemy gets one free attack. That is the GDD's intended trade ("dungeon resting carries ambush risk"). The inn is free, safe and heals in full, and death can be recovered from with Wait or Switch. So it is fair, not a defect. Balance watch (PROPOSAL): if playtests show new heroes dying to ambushes a lot, lower the chance at level 1 or delay the first swing. Do not change it now.
- **First strike.** The test read "attack after 0.0 s" with the creatures 4 to 6 m away and walking at about 36 cm/s. So the hit landed during the rest's own polling, before the script's timer started. The page closes before `Begin`, so the player should have control. QA should confirm the hero can act (flee or swing) before the first hit lands. The GDD says flee fails only when the hero cannot act.

## What works
The rest order is right (roll first, nothing granted when broken, day and judges either way). Choosing the kind is data-driven from the floor map. The ambushers are not saved, so they cannot stack up across reloads (reload is NOT RUN). Every outcome is logged with `[T008 ambush]`. Scaling the count with level is a good fairness lever.

## Not checked (not faults of this piece for the rough demo)
- Ambush fight to the end, XP and loot from ambushers, removal on reload: NOT RUN (engineer's report section 4).
- The picture with no creature visible is out of scope by the brief ("by the rules and not by the picture").

## ISSUES
- Corridor rest: the rest is broken but no fight comes (above). Owner: Producer decides; Software Engineer to change if asked.
- Ambush with change 4 (level-scaled count) not yet played. Owner: QA Tester.
- First strike before the player can act: confirm. Owner: QA Tester.
- Still open in day-rules.md section 7: is it the CON stat or its modifier (the code uses the stat), fatigue, and whether the ambush strikes first. Owner: user, through the Producer.

REVIEW: approve
