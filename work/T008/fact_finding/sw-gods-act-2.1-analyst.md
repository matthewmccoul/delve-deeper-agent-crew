**Summary.** The code needs fixing on the hero-node rule. It doesn't need a cap on place_enemy. What I found is from reading the code only: nothing was run, and no helpers or web searches were used. I wrote no files.

## The hero-node rule (D-5): do take the next free node, and choose it once, on the night

**What the spec says.** `gods-act-rules.md`, line 27, says to skip the node the hero is standing in, and any node another god used tonight, and take the next one. The GDD's only rule on placement is that gods place enemies "within reason", from authored options within authored limits. It says nothing about the hero's node. So this is the team's rule, inside what the GDD allows.

**What the code does.** It's worse than D-5 says. D-5 reads as if nothing is placed that night. In fact the check happens at a different time from the choice:
- `PickPlaceNode` (`DDGodsAct.cpp:114-140`) never looks at where the hero is. It always picks a node, and it saves the node.
- The hero check is in `SyncPlacedEnemies` (`DDSceneLayout.cpp:665`), and it runs again whenever the code is called. That happens from `RespawnMonsters`, which is bound to `OnChanged`. `OnChanged` fires on about 21 calls in `DDGameStore_Play.cpp`, including `DamageCharacter` (797), `SpendMana` (852), `AddItem`, `MoveCharacter` and `ResolveMonsterKill`.
- `NodeIdAt` (`DDDemoDirector.cpp:722`) returns the room whose rectangle contains the hero. The placed creature is spawned at the centre of its room (`NodeCenterFor`).

**What that probably means (my reasoning, not seen in a run).** When the hero walks into the room to fight the god's creature, the first hit, spell or pickup fires `OnChanged`. That creature is then no longer wanted, so the code destroys it at line 696 while the fight is still going. When the hero leaves the room and anything else changes, it comes back at the centre. The creature blinks out of existence and can't really be killed in its own room. If that happens, it breaks the place_enemy rule ("until killed"), the kill XP and the kill deed. Row 15 of the job's test report, the kill test, was NOT RUN, so no test has caught this. O-4 in `decisions-gods-act-2.md` has the cause the wrong way round: the creature isn't left un-synced when the hero steps onto its node. It is synced, and it gets removed.

**Answer.**
1. Remove the `Node.ToString() == HeroNode` condition from `SyncPlacedEnemies`. Placement becomes a fact for the night that doesn't depend on where the hero stands.
2. Do the skip once, inside `PickPlaceNode`, using the hero's saved place. `FDDCharacter` already has `Place` and `Position` (`DDGameTypes.h:490-492`), and the game mode saves them through `MoveCharacter` (`DDDemoGameMode.cpp:412, 435`). If `Hero.Place == Dungeon`, treat the node at `Hero.Position` as taken, which takes the next free node. The director's `NodeIdAt` can supply that node, or the store can be given it. If the hero rested in town, nothing is skipped.
3. This is a small change, it follows the spec, and it is what D-5 already tells the next pass to do. It also makes O-4 go away.

How sure I am: high that the destroy path exists in the code. Medium that it actually fires during a fight: that depends on combat calling `DamageCharacter` or `SpendMana` while the hero is inside the room's rectangle, which is very likely but I haven't seen it happen.

## The cap of one place_enemy per night (D-6): the stand-in already keeps to it, so no code is needed now

- The stand-in's action is `On[(R.Day + GodIdx) % On.Num()]` (`DDWatchersAll.cpp:382-383`), with Good 0, Neutral 1, Evil 2.
- In `watchers.json`, each god's disfavour list ends in `place_enemy`, at index 3 of 4 (lines 349-350, 434-435, 513-514). All four entries are enabled.
- Three gods with different offsets, 0, 1 and 2, cycling through four slots means at most one god lands on index 3 on any day. So **at most one place_enemy per night, by construction.** One more path is safe too: when an action can't be done, the "take the next" step goes from index 3 to index 0, not to another place_enemy.
- `PickPlaceNode` also skips nodes other gods have taken. That covers the case where two placements are both live.

**Where this can break.** A real LLM judge later, or a god's list changing length or order (for example, one action switched off so N becomes 3). Spec section 6, line 63, already leaves the cap as "if playtests agree". **Answer:** D-6 can stay unbuilt. Record in D-6 that the cap holds by construction under the stand-in, and that the cap should be built when the Anthropic API judge is plugged in. The lead's standing note says the gods have to leave space for that API. It would be one check in `JudgeOne`: if another god's `PlacedNode` was set tonight, fall back to the next action. How sure I am: high, since this is arithmetic on the code as it stands.

## Questions for the team
- Is the hero's saved `Position` up to date when a dungeon rest starts? Rest is the moment that matters. The save calls I found are at `DDDemoGameMode.cpp:412/435`, and I didn't check what triggers them.
- When the creature hunts the hero "on sight", it may walk into another room. With the condition removed from `SyncPlacedEnemies` this no longer matters, which is one more reason to remove it.

## Proposals
- **PROPOSAL (code, no change to constraints or authority):** move the hero-node skip out of `SyncPlacedEnemies` and into `PickPlaceNode`, using `Hero.Place` and `Hero.Position`. The next pass's kill test (row 15) should fight the creature inside its own room, so it catches the vanishing case.
- **PROPOSAL:** update D-6 to "holds by construction under the stand-in (`DDWatchersAll.cpp:383`); build an explicit cap when an LLM judge replaces it."

STATUS: done
OUTPUTS: none
ISSUES: Software Engineer (next sw-gods-act pass) – the hero-node check in `DDSceneLayout.cpp:665` probably destroys the placed creature in the middle of a fight. Move the skip into `PickPlaceNode`, and run the kill test inside the creature's room. Software Engineer / Producer – add to D-6 that the one-per-night cap holds by construction under the stand-in, and that an explicit cap is due with the LLM judge.
