**Version 1 · Task T008 · Development Systems Analyst · inquiry `T008-inquiry-systems-sw-fight-view-5-1`**
Inputs read: the brief; the sw-fight-view-5 reply (searched, not read whole); `DDDemoCharacter.cpp`, `DDSceneCreature.cpp`, `DDGameStore_Play.cpp`, `DDGameStore_World.cpp`, `DDMenu.cpp`, `DDBodies.cpp` (search hits only). Evidence: STATIC (code inspection). Nothing was run, and no files were written.

## Summary
Creatures leave a dead hero alone and the fight ends cleanly. The code shows this on two separate paths. A player in the real game cannot heal a dead hero. Every way a player could do it is blocked: the hotbar, the pack, the healing spell, inn and dungeon rest, and the healer's services. The only gap is in the store itself: `HealCharacter` and `UseItem` don't check whether the hero is dead. Only a test script can reach that gap, which is how sw-fight-view-5 ended up with a hero who is dead at 13 of 13 HP. A one-line guard in each function closes it, but the more useful fix is in the test: it should never let the hero die.

## What I noticed
1. **Creatures don't attack a dead hero (observed).** In `DDSceneCreature.cpp`, the tick at lines 564–570 sends any creature that is noticing, chasing, winding up or striking back home (`StartReturn`) once the hero is dead. `StartStrike` (lines 299–304) checks again before a blow lands. So the golem couldn't have hit the dead hero after the first frame, and it walked home.
2. **The fight ends cleanly (observed).** In `DDDemoCharacter.cpp:481`, `UpdateFight` treats the fight as on only while `!HeroDown() && InFight()`. When the hero dies it prints "The fight is over." once and skips the fatigue line, because of the `!HeroDown()` check at line 534. If death comes during a flee, the code clears `bFightOn` with no flee XP (lines 716–721). One small point: the log will say "The fight is over." even though the hero lost. That is a wording matter, not a bug.
3. **The player can't heal a dead hero (observed):**
   - Hotbar (`QuickKey`, line 798), pack key (`PackKey`, line 616) and search all go through `NoPageOpen()`. It returns false while the hero is down (lines 441–447).
   - Death closes any open menu and opens the death page (`DDBodies.cpp:290–294`). The death page isn't a tab page (`DDMenu.cpp:828`), so its tabs can't lead to the pack.
   - The healing spell refuses a dead hero (`DDGameStore_Play.cpp:1082`), and so does `SpendMana` (line 857).
   - Inn rest (`DDGameStore_World.cpp:501`) and dungeon rest (line 532) refuse a dead hero. So do the town services at lines 954 and 1018.
   - Revival is the one real way back. It clears `bDead` and sets HP and mana to full together (`DDGameStore_World.cpp:921–923`), so it can't leave a hero full of HP and still down.
4. **The gap (observed).** `HealCharacter` (`DDGameStore_Play.cpp:820–834`) and `UseItem` (line 497) are the only HP-changing store functions with no `bDead` check. `ApplyDeath` sets HP to 0 and `bDead` true (`DDGameStore_World.cpp:156–157`). After that, a direct call to `HealCharacter` raises HP and leaves the dead flag set: a hero at full HP who is still dead. The sw-fight-view-5 reply says the same thing ("`HealCharacter` only raises HP and does not clear the dead flag"). The Producer's guess that the test's own heal call produced 13/13 fits the code. `HealCharacter` is also marked `BlueprintCallable`, so a Blueprint or a Python test can reach it. A player can't.

## Patterns
This is the third time on this piece that a test result was really about how the test was set up. Earlier fight-view runs needed mends to aim and placement, and this run's hero died before anything was measured. My inference is that these test scripts set up the world through the store's raw calls (teleport, heal). Those calls skip the game's own guards, so the test ends up in states a player can never reach, and then measures them. Nobody checked whether the hero was alive before the 60 swings started. The run spent its budget measuring a dead hero.

## Questions I asked
- *What would happen if this went wrong (a full-HP dead hero in real play)?* The hero would be stuck. Wait or Switch still work, because they key on `bDead`, not on HP, so the player could still get out. It would look broken, but it wouldn't trap the game.
- *Who benefits from the unguarded `HealCharacter`?* Only test scripts. Nothing in play relies on healing a dead hero.

## Questions for the developer
None. The code answers both questions.

## Proposals
**PROPOSAL A (smallest edit, inside the current task's authority; it changes no constraint):** in `DDGameStore_Play.cpp`:
- line 823: `if (!bHasGame || !Character || Character->bDead || Amount <= 0) return 0;`
- line 500: `if (!Character || Character->bDead || !Character->Pack.IsValidIndex(PackIndex)) return false;`

That way the store can never produce a dead hero with HP. It changes nothing a player can do.

**PROPOSAL B (for the sw-fight-view-6 test, and the more useful fix):** keep the hero alive for the whole measurement. Raise HP before going into the golem's reach, not after, or stand the hero just outside reach. Then fail fast: before the first swing, log `ActiveHeroIsDown()` and HP, and stop the test if the hero is down. If A goes in, a heal after death will do nothing at all, so the test has to set things up before the hero can die.

Alternative: leave the store as it is and only fix the test. That's cheaper today, but a future test could fall into the same state.

STATUS: done
OUTPUTS: none
ISSUES: Proposals A and B go to the Software Engineer through the Producer, in the brief after sw-fight-view-6 (or that one, if it hasn't started). None of this needs the lead's approval.
