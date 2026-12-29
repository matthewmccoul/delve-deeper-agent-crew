version: v1 (2026-12-27) · task: T008-sys-afflictions · piece: whole-game · author: development-systems-designer
status: the team's decision (temp note lead-team-decides: the lead gave these calls to the team). Every number is a PROPOSAL and can be tuned. Not the lead's words.
inputs read: brief T008-sys-afflictions; GDD (Scope, 02 Game Mechanics, Runtime AI, Coordination); homestretch_2/mission7.out §4, 5, 13 (§13 is the avoid bug, not touched here); design/healer-rules.md, flee-rules.md, fatigue-rules.md; DDGameStore_World.cpp HealAtHealer 754–796, TryDisarmTrap 1596, SpringTrap 1683–1737; DDDemoCharacter.cpp FleeKey 652–738, CanAct 742; traps.json; monsters.json; rules.json (fatigue, flee, inn, death, dungeon_rest); analysis/systems_09.md; fact_finding/sw-healer.1-ctp.md
evidence: STATIC (read the code and data). Unreal: NOT RUN (this is a design page; no game file changed).

# Afflictions: Stunned and Poisoned

## The decision
There are **two afflictions**. Each one does a single job:
- **Stunned** is short and wears off by itself. It makes the flee rule true, because a stunned hero cannot act.
- **Poisoned** lasts for days. It makes the healer rule true, because the healer is the one quick cure.

Why not one affliction with a short part and a lasting part? It would need the same two timers and the same two effects, under one name that the player has to pull apart. Two plain names are smaller to explain and easier to test. Poison alone does not make the flee rule true, and a stun that lasts until the healer would trap a hero in the dungeon (CTP §4, §5).

**From the GDD (fixed):** "For gold, a healer instantly heals all afflictions"; "Fleeing fails only if the adventurer cannot act, for example when paralyzed or stunned"; the healer heals anyone, whatever their standing; the healer does not advance the day. **Everything else on this page is a PROPOSAL:** the names, sources, chances, durations, effects and price.

## 1. Stunned (short; it stops the hero from acting)
- **What the player sees and feels:** the view jolts and stays still. The word **Stunned** shows beside HP. Keys do nothing except mouse look and Esc (the pause menu). Enemies keep hitting.
- **Sources:**
  - **Ore golem (mon_2) blow.** After a hit that does damage, roll stun chance = clamp(20 − 5 × mod(Con), 5, 40) %. Constitution resists. Con 10 gives 20%, Con 16 gives 5%, Con 6 gives 30%.
  - **Pit trap (trap_pit_01), when the hero falls.** The hero is always stunned when they fall (`bResisted == false`, including a failed disarm). There is no extra roll, because the Dex resist roll already decided the fall. A pit the hero resisted does not stun.
- **How long:** golem 3 s, pit 2 s, counted in unpaused game-world seconds.
- **No stun-lock:** after a stun ends, the hero cannot be stunned again for **6 s**. A new stun during a stun is ignored and does not extend it. At worst the hero is stunned 3 s out of every 9 s, so they always get a window to swing, drink or flee.
- **What it stops:** `CanAct()` returns false. While it is false, these are all refused: moving (WASD, jump), swing, block (an active block drops), casting, quick slots and potions, talk and negotiate, **flee (X)**, rest (Z), search, disarm, and opening doors and chests. Menu pages (inventory and the rest) do not open. Mouse look and Esc still work. HP: none of its own.
- **What ends it:** time, death, the healer (which clears it too, though a hero is rarely stunned in town), and a reload (see Saving).
- **Words:** log on start: "You are stunned!"; log on end: "You can move again." X while stunned: "You are stunned and cannot flee!" (this replaces "You cannot move to flee!" when the cause is the stun; a dead hero cannot press keys anyway). HUD: "Stunned".

## 2. Poisoned (lasting; the healer cures it)
- **What the player sees and feels:** the word **Poisoned** shows beside HP in RotGreen (DDMenuStyle.h:28 already sets that colour aside for poison). HP slowly drains while the hero is in the dungeon.
- **Sources (roll each time a hit does damage; Constitution resists):**
  - **Dart volley (trap_dart_01).** For each dart that hits (is not resisted and does damage), roll clamp(50 − 5 × mod(Con), 10, 90) %.
  - **Cave crawler (mon_1) bite.** On a hit that does damage, roll clamp(15 − 5 × mod(Con), 5, 40) %.
- **How long:** **3 in-game days**. `PoisonDaysLeft` = 3 when the hero is poisoned. It drops by 1 each time the day advances: a successful rest, an ambushed rest, or (by days) a Wait. At 0 the poison is gone. A new poisoning sets it back to 3. Poison does not stack.
- **What it does:** −1 HP every **15 s** while the hero is alive, `Place == Dungeon` and the game is not paused and has no menu page open. This is the same clock as fatigue (fatigue-rules.md). In town it does nothing. **It never takes HP below 1**, so poison alone never kills. When it reaches 1, the log says once: "The poison has left you weak."
  - Scale: a level-1 warrior (14 HP) drains from full to 1 in about 3¼ min of dungeon time. A level-10 warrior (68 HP) takes about 17 min.
- **What it stops:** nothing. The hero can still act and flee.
- **What ends it:** **the healer** (instantly, for gold), 3 day changes, or death (death clears it, so a revived hero is clean). A rest does **not** cure it on its own; a rest only counts down its days. That is why the healer matters even though the inn is free.
- **Words:** log on start: "Poison burns in the wound!"; log on end: "The poison has worn off." HUD: "Poisoned". The healer line is in §3.

## 3. The healer (it changes HealAtHealer, DDGameStore_World.cpp:754)
- **Needs healing** if HP < max, **or** Poisoned, **or** Stunned. "healer_nothing" is said only when none of these is true.
- **Price:** the same single price for HP and afflictions together: `base + per_level × highest class level` (talk_rules.json healer.heal_all_afflictions_gold, 5 + 3 per level; level 1 costs 8 gold). A poisoned hero at full HP pays the full price. If they are short of gold, nothing happens and nothing is charged (as today).
- **When paid:** HP is set to max, `PoisonDaysLeft` to 0 and the stun is cleared, all in one function, `ClearAfflictions(Hero)`. Mana, fatigue, pending levels and the XP cap stay as they are, and the day does not pass (healer-rules.md).
- **Words:** a new key, `healer_cured`, used when an affliction was cleared: "The healer draws out the poison and closes your wounds. HP {before}→{max}. {price} gold." The existing `healer_healed` is used when only HP was lost. Log row: `DDEVENT healer ... result=healed hp=a->b poison=1 price=p`.

## 4. No hero is left with nothing to do
- A stunned hero is never stunned for long: 2–3 s, then a 6 s window with no stun.
- A poisoned hero can still act and flee, never dies of poison, and a free inn rest gives full HP. Three rests end the poison even with no gold. The healer is the quick fix, not the only one.

## 5. Saving (CTP §5)
- **Saved on the character** (FDDCharacter, in the save, default 0 for old saves): `int32 PoisonDaysLeft`.
- **Not saved, on purpose:** the stun end time, the stun-immune time and the poison tick timer. A reload ends a stun (at most 3 s, so nothing is lost) and restarts the 15 s poison tick. Engineer: set these to 0 when a game loads.

## 6. Data (new keys; the Software Engineer reads them)
- **rules.json** gets a new block `afflictions`: `stun_immune_s: 6`, `poison_days: 3`, `poison_tick_s: 15`, `poison_hp_per_tick: 1`, `poison_floor_hp: 1`, `con_resist_per_mod_pct: 5`.
- **monsters.json:**
  - mon_1: `"afflict": {"kind":"poison","base_pct":15,"min_pct":5,"max_pct":40}`
  - mon_2: `"afflict": {"kind":"stun","base_pct":20,"min_pct":5,"max_pct":40,"seconds":3}`
- **traps.json:**
  - trap_dart_01: `"afflict": {"kind":"poison","base_pct":50,"min_pct":10,"max_pct":90,"per_hit":true}`
  - trap_pit_01: `"afflict": {"kind":"stun","base_pct":100,"seconds":2,"no_con_roll":true}`
- **Where the hooks go:** monster blows are rolled in ResolveMonsterAttack (DDGameStore_Play.cpp), after a damaging hit. Traps are rolled in SpringTrap, in the dart loop and in the pit branch. `ADDDemoCharacter::CanAct()` returns `!HeroDown() && !Store->IsStunned(id)`, and every action key checks it.
- Log rows: `DDEVENT afflict character=<id> kind=<stun|poison> source=<mon_2|trap_pit_01|...> chance=<n> result=<applied|resisted|immune>`.

## 7. Tests (QA)
1. **Flee rule.** Fall in the pit (or use a test hook to stun) during a fight and press X. The log shows "You are stunned and cannot flee!", there are no free attacks and no XP, and the fight goes on. After 2 s, X flees as in flee-rules test 5.
2. While stunned, swing, block, potion, cast, talk, WASD and Z all do nothing, and mouse look turns the view. After it ends, all of them work.
3. **Stun-lock.** Force two golem stuns 1 s apart. The second one logs `result=immune`, and the stun ends at 3 s.
4. Golem hits at Con 10, about 200 of them (test hook): roughly 20% stun (`chance=20` logged). At Con 16: `chance=5`.
5. **Healer rule.** Poison the hero (dart hook) at full HP and pay the healer. Gold drops by the price, "Poisoned" is gone, the day is unchanged and `healer_cured` is said. With no affliction and full HP: "nothing to heal" and no charge.
6. Poisoned in the dungeon, stand still for 60 s (unpaused): HP −4. Pause or open a menu: no loss. In town: no loss. At 1 HP: stays at 1 and logs the weak line once.
7. Poisoned, rest 3 times at the inn: on the third day change "The poison has worn off." After 1 rest: still poisoned, with full HP.
8. **Save and load** while poisoned with 2 days left: still Poisoned, 2 days left. Reload while stunned: not stunned.
9. Death while poisoned, then revival: not poisoned.

## Open (team)
- The mine wraith and the bandits have no affliction, on purpose (it is the smallest set). Add one later through the same `afflict` key if play wants it.
- The fatigue rule stays separate (fatigue-rules.md: the healer does not touch it).
