version: v1 (2026-12-27) · task: T008-des-fatigue · piece: rest · author: development-systems-designer
status: the team's decision (the lead gave decisions to the team: temp note lead-team-decides). The numbers can be tuned.
inputs read: brief T008-des-fatigue; GDD (Player Facing Actions: Rest; Systems: Recovery and death, Time); demo_done_list.md row 7; DDGameStore_World.cpp InnRest / DungeonRest (470–528), :682, :701; DDCombat.cpp:370 (swing timer), :562 (spell cooldown); rules.json `inn`, `dungeon_rest.fatigue_restored: "TBD"`; items.json swing_s; flee-rules.md (fight start/end)
evidence: STATIC (read the code). Unreal: NOT RUN (design piece).

## The rule
**Fatigue** is a whole number 0–100 kept on each character and saved with them. It starts at 0.

**Builds up (dungeon only):**
- +1 for every 30 s of real play while the character is alive and `Place == Dungeon` (the clock stops while the game is paused or a menu is open, and never runs in town).
- +3 each time a fight ends with the hero alive (won or fled; "fight ends" as in flee-rules.md §1). If that event is not built yet, the time tick alone is enough to ship.
- Capped at 100.

**One effect, Weary:** while Fatigue ≥ 60, the hero's action timers run 25% slower: the weapon swing time (`SwingSeconds`, DDCombat.cpp:370) and each spell's cooldown (DDCombat.cpp:562) are multiplied by 1.25. Nothing else changes. It does not grow past that, does no damage and never stops an action.
- Log once on crossing 60: "You are growing weary. Your blows come slower." HUD stats line shows "Fatigue N"; the word "Weary" shows beside HP while it applies.

**Clears:** a **successful** rest sets Fatigue to 0: the inn (`InnRest`) and a dungeon rest that comes out `Rested`. Log: "You wake rested." An **ambushed** rest changes nothing (Fatigue stays as it was, the day still passes). The paid healer does not touch it (healer-rules.md: fatigue untouched). Revival sets it to 0 (the body has lain for days).

## Why the floor stays winnable
- Weary takes 30 min of dungeon time with no fights (about 18 min with a fight every minute). Worst case is a sword at 1.25 s instead of 1.0 s: about 20% less damage per second. No death and no lock comes from fatigue alone.
- The inn is free (`inn.cost_gold: 0`) and always succeeds, so walking to town always clears it. A dungeon rest clears it 75% of the time (`ambush_chance_pct: 25`).

## Parameters (rules.json, new block `fatigue`; set `dungeon_rest.fatigue_restored` to "all")
| Key | Value | Range |
|---|---|---|
| fatigue.max | 100 | fixed |
| fatigue.per_seconds_in_dungeon | 30 (+1 each) | 15–60 |
| fatigue.per_fight_end | 3 | 0–10 |
| fatigue.weary_at | 60 | 40–90 |
| fatigue.weary_timer_mult | 1.25 | 1.1–1.5 |
| fatigue.cleared_by | successful rest, revival | |

## Test criteria (QA)
1. New character: Fatigue 0. Stand in town 2 min: still 0.
2. In the dungeon, stand still 5 min (unpaused): Fatigue 10 (±1). Pause or open a menu for 1 min: no change.
3. End a fight alive (kill or X-flee): Fatigue +3 on top of the time tick.
4. Set Fatigue to 59 (test hook), wait 30 s: it reads 60, the log shows the weary line once, "Weary" shows. Bare-hands swings now take 0.75 s (was 0.6); a spell's cooldown is 1.25× its `cooldown_s`.
5. Fatigue never reads above 100.
6. Weary, then rest at the inn: Fatigue 0, "Weary" gone, swing back to 0.6 s, the day +1.
7. Weary, dungeon rest that comes out Rested: Fatigue 0. Force an ambush (test hook): Fatigue unchanged, the day still +1.
8. Weary, pay the healer: Fatigue unchanged.
9. Save and load: Fatigue keeps its value. A revived character has 0.

## Open (team)
- Fatigue is not an "affliction" here, so the healer leaves it; if the team later wants the healer's "all afflictions" to include it, change one line.
