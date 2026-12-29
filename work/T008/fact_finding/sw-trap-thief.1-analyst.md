# Thoughts on the trap_dart_01 re-trigger in thief game 0

Version 1 · Task T008 · Author: development-systems-analyst (inquiry `T008-inquiry-systems-sw-trap-thief-1`)
Inputs read: the brief at `work/T008/briefs/T008-sw-trap-thief.md`; the reply log `agent_design/tests/logs/T008-sw-trap-thief__20261227T020550Z.json`; `work/T008/software_report_sw-trap-thief.md`; the code in `DDTraps.cpp`, `DDGameStore.cpp` (972–984, 1331), `DDGameStore_Play.cpp` (181–234), `DDDemoGameMode.cpp` (264–350), `DDMenu.cpp` (140–160, 262–278, 335–408) and `DDMenuCreate.cpp` (660–683); and `Tests/dd_moves.py` (401–434).
Evidence: STATIC (code reading) and SIMULATED (reasoning about the frame order). I did not open the editor log; I relied on the line numbers the software report quotes from it. No helpers were sent and no web searches were needed.

## Summary
It is both, in layers. The test caused it, and the game has a smaller version of the same gap that a player could hit. The "warrior's pawn" in the question is a misreading. The game has only one player pawn, and every new game numbers its characters from `c1` again. So the `character=c1` in the second sprung event, 17 ms after the new game was saved, is the **new thief**. The thief took 3 damage before it was ever placed. A test fix is enough to make the rerun valid. A small game fix is worth considering separately, and it should not hold up the rerun. The best question this raised: should a trap plate fire at all when the active hero does not stand in the plate's level?

## What I noticed
- **There is one pawn, and character ids start again each game.** Observed. `DDGameStore_Play.cpp:181` builds the id as `c%d` from `Game.NextCharacterNumber`. `DDGameStore.cpp:1331` sets that back to 1 in every new game. The plate checks "the player pawn" (`GetPlayerPawn(World,0)`, `DDTraps.cpp:328–337`), whoever that pawn currently belongs to.
- **Why the plate fired.** Observed in code, with the timing inferred. `NewGame` replaces the whole game state, so the sprung list is empty again and the dart counts as armed. It also bumps `GameSerial` (`DDGameStore.cpp:972–984`). The plate's `TickState` then resets only its "noticed" flag. Every tick it checks `IsPlayerOnPlate()` and springs as long as there is an active character id (`DDTraps.cpp:374–421`). It never asks whether that character is actually in this level.
- **The test opens a window of about 1 second.** Observed. `start_hero` calls `new_game` and `new_character` in the same frame, which makes the thief `c1`, active, and placed in town. It then waits 0.6 s and 0.4 s before calling `apply_active` (`dd_moves.py:415–429`). The world is not paused during those waits. The pawn is still standing on the dart plate, where the warrior part left it. So the very next tick springs the dart on the thief. A 17 ms gap is about one or two frames, which fits this exactly.
- **The real game has a shorter version of this window.** STATIC/SIMULATED, not observed. Pressing "Begin" on character creation runs `NewCharacter`, then `ApplyActiveCharacter`, then closes the menu, which unpauses the world (`DDMenuCreate.cpp:668–682`). If the hero's place (Town) is not the level the pawn is in (Dungeon), `ApplyActiveCharacter` does not move the pawn. It fades out and opens the other level after a 0.6 s timer (`DDDemoGameMode.cpp:299–338`, `HoldBeforeOpenSeconds = 0.6f`). For those 0.6 s the old pawn is still in the dungeon and the plates are ticking. If the pawn is on a plate that is armed in the new game, the new hero gets hit before reaching town. The same applies to loading a town save while standing in the dungeon. It is rare, but it can happen.
- **What works.** The armed gate did exactly its job: it marked game 0 NOT RUN instead of FAIL, and it pointed straight at this cause. The software engineer also saw the timing and did not guess at a fix or rerun without leave. That restraint is what made the cause traceable.

## Patterns
This is the second time on this piece that a find step failed because of leftover state rather than a trap defect. The first was the 45 failed presses, found in `sw-trap-looks` to be a dart that had already sprung. My inference: the test helpers treat "new game" as a clean slate, but the level, the pawn and the actors in it carry over. Only the store resets. Any test that runs several games in one editor session will keep hitting this until each game also resets the pawn's place.

## Questions I asked
- **"Who is this harmful to?"** The new thief, not the warrior. Asking it is what exposed the misreading of `c1`.
- **"Where is this in the world?"** In the gap between the store's state and the level's state. The store says the hero is in Town; the level still has the pawn in the Dungeon. Trap plates read the level for position and the store for being armed.
- **"When will this be a problem?"** In tests, after every multi-game sequence that ends in the dungeon. In play, only during the 0.6 s travel wait after New Game, Begin, or Load, while standing on a plate.

## Questions for the developer
- Should a trap ever fire while the screen is fading out for a level change, or while the active hero is in a different level? (I think not, but it is a rule question.)

## Proposals
1. **PROPOSAL (test, so the rerun is valid; no constraint change).** End `part_warrior()` by moving the pawn off the plate, with `m.go_up()` as the engineer suggests. Alternatively, have `start_hero` call `apply_active` in the same frame as `new_character`, before any `yield`. Doing both is the most robust. Either one alone fixes game 0.
2. **PROPOSAL (game hardening; the Software Engineer owns `DDTraps.cpp`; the Producer routes it).** In `ADDTrapPlate::TickState`, do not spring unless the active character's `Place` matches this level. A further option is to skip the first tick after a `GameSerial` change. Smaller alternative: only skip that first tick, which closes the test window but not the 0.6 s travel window. Second alternative: do nothing and live with a rare stray hit in play. This is not needed for the rerun.
3. **Record correction.** The software report's section 5 says the warrior's pawn re-fired the plate. It should say that the single pawn, left on the plate, fired it against the new game's hero `c1`, the thief, who took damage=3.

STATUS: done
OUTPUTS: none
ISSUES: (1) Fix the test ordering before the rerun (`part_warrior` ends with the pawn off the plate, and/or `apply_active` runs with no yield before it); owner Software Engineer, with the Producer's OK. (2) Optional game hardening so plates ignore a hero who is in another level; owner Software Engineer, routed by the Producer. (3) Rule question for the developer: can traps fire during a level-change fade? (4) Not verified: I did not read the editor log lines myself (6852, 6899 and 7040 in run 2). The time order comes from the software report.
