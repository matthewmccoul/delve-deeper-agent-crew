version: v1 (2026-12-27) · task: T008-des-flee · piece: fights · author: development-systems-designer
status: the team's decision (the lead gave decisions to the team, temp note lead-team-decides / brief). The numbers can be tuned.
inputs read: brief T008-des-flee; GDD (Systems: Exploration and combat; Encounter Choices: Flee; Progression); demo_done_list.md rows 1–2; game code: DDSceneCreature.cpp (states, sight roll, chase, leash), DDSceneCreature.h (LeashCm 1500), DDDemoCharacter.cpp (keys), DDGameStore_Play.cpp (AwardEvent, ResolveMonsterAttack), DDGameStore_World.cpp:682 (no afflictions built), rules.json xp_events, monsters.json xp
evidence: STATIC (read the code). Unreal: NOT RUN (this is a design piece).

## What the game does now (STATIC)
- The hero has no fight state. WASD works the whole time, so "fleeing" just means running away: a creature gives up after 4 s out of sight (`LoseSightSec`) or 15 m from home (`LeashCm`). Nothing gives free attacks, and nothing awards flee XP.
- `rules.json xp_events.flee = 5` exists, but no code ever awards it.
- Creature fight states are already there: Notice → Chase → WindUp → Strike, and Return (going home). A creature gets into a fight by its sight roll (hostile groups), by the boss at stage 0, by being struck (`bAlerted`, and its group follows), or by a rest ambush.
- No stun or paralysis exists yet (DDGameStore_World.cpp:682).

## 1. Holding position: what starts and ends a fight
**In the fight:** a living creature counts as **in the fight** while it is in Notice, Chase, WindUp or Strike against the active hero. A fight is on while at least one creature is in the fight.

**Starts** when the first creature enters Notice (sight roll, boss at hostile, hero strikes a creature, or a rest ambush). Log: "A fight! You stand your ground."

**While a fight is on:**
- WASD and jump do nothing. Mouse look still turns the hero on the spot, so they can face each enemy.
- Swing, block, spells, quick slots (potions), talking to creatures (negotiate) and **Flee** all work.
- Rest is refused: "Not while you are fighting."

**Ends** when any one of these happens. Movement then comes back at once and the log says "The fight is over."
1. No creature is in the fight any more: they are dead, gone home (Return / leash / lost sight), or calmed by talk.
2. The hero flees successfully (section 2).
3. The hero dies (the death flow takes over).
4. Fail-safe: no creature has been within its melee reach for 15 s. Every creature still in the fight then goes Return. This keeps the hero from being frozen by a creature that cannot reach them.

## 2. Fleeing
- **How the player chooses it:** press **X** during a fight. X is free in DDDemoCharacter's key map. The HUD shows "X: Flee" while a fight is on. Pressing X outside a fight does nothing.
- **Can the hero act?** Fleeing fails **only** when the hero cannot act. That means the `CanAct(hero)` check is false: dead, stunned or paralysed. Stun and paralysis are not built yet, so today the check is false only for a dead hero. The check must still exist, so those afflictions plug into it later. When it fails: log "You cannot move to flee!" There are no free attacks, the fight goes on, and no XP is given.
- **Free attacks:** when the flee succeeds, **every creature in the fight** makes exactly one attack at once, in any order, wherever it stands. Each is an ordinary `ResolveMonsterAttack` roll for hit and damage, with **no block** (the hero has turned to run). If these blows kill the hero, the death flow runs as usual and nothing else in this section happens. Log: "You flee! 2 free attacks: 1 hit, 4 damage."
- **The hero gets away:** the fight ends and movement comes back at once. Every creature that was in the fight goes **Return** (home) and **ignores this hero for 10 s** (it makes no sight roll and starts no fight). If the hero strikes one of them, the fight starts again at once. The hero stays wherever they run to. There is no teleport.
- **XP:** award event `flee` = **5 XP**, once per successful flee, through `AwardEvent` (so the XP cap applies). For scale: a cave crawler kill gives 40 and an ore golem 90. 5 XP is "very low" (about 1/8 of the weakest kill). No XP when the flee fails or the hero dies from the free attacks.
- **Farming check:** each flee costs one free attack per enemy (a crawler hits about 64% of the time for 2–5), so fleeing over and over for 5 XP loses HP faster than it earns anything. No extra cap for now; QA watches it.

## Parameters (live keys; put in rules.json under `flee`, apart from xp_events.flee, which already exists)
| Key | Value | Range to tune |
|---|---|---|
| xp_events.flee | 5 | 0–10 |
| flee.key | X | any free key |
| flee.ignore_after_s | 10 | 5–20 |
| fight.no_reach_failsafe_s | 15 | 10–30 |
| flee.free_attack_blockable | false | |

## Test criteria (QA)
1. Wander with no creature in the fight: WASD moves. A crawler notices you: WASD stops working, mouse turns the view, and the log says "A fight!".
2. Swing, block, drink a potion and cast a spell during the fight: all work. Z (rest) is refused.
3. Kill the last enemy: WASD works again at once, and the log says the fight is over.
4. Strike a peaceful (threatening) creature: the fight starts. Run away is impossible without X.
5. Press X against two crawlers: the log shows exactly 2 free attacks, the HP lost equals the damage logged, you can walk at once, both crawlers walk home, and the selected class gains exactly 5 XP (less if the XP cap cuts it).
6. For 10 s after fleeing, standing in the crawlers' sight starts no fight. After 10 s it can.
7. Flee at 1 HP against 3 enemies, several times: you sometimes die from the free attacks, and then there is no flee XP and the death flow runs.
8. Force `CanAct` false (test hook): X logs "You cannot move to flee!", there are no free attacks and no XP, and the fight goes on.
9. Press X with no fight on: nothing happens, and no XP is given.
10. A creature that cannot reach the hero (blocked path): within 15 s the fight ends and the hero can move.

## Open (team)
- The free attack hits from any distance. That is the literal GDD ("each enemy"). If it feels wrong in play, limit it to creatures within 1.5× reach.
- Talking during a fight goes through the existing talk rules (talk-rules_v3.md). Whether a talk that calms the group ends the fight at once is covered by end rule 1.

**Decided (Producer, December 27, 2026):** a free attack comes from any distance, one from each enemy in the fight. The question of reach is closed.
