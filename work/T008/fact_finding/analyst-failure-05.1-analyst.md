Version 1 · Task T008-inquiry-systems-analyst-failure-05-1 · Author: Development Systems Analyst · Inputs read: `work/T008/briefs/T008-inquiry-systems-analyst-failure-05-1.md`, `briefs/T008-sw-body-spot.md`, `software_report_sw-walk-faults-2.md` (fault 3), `failures.md` #15, `analysis/failure_report_05.md` (G3), `analysis/systems_06.md` (~551–580), and these source files: `DDGameStore_World.cpp`, `DDGameStore_Play.cpp`, `DDGameStore.cpp`, `DDGameTypes.h`, `DDBodies.cpp`, `DDSeer.cpp`, `DDMenuShop.cpp`, `DDLoot.cpp` (to line ~80), `DDDemoGameMode.cpp`, `DDSceneCarry.cpp` · Evidence: STATIC throughout (code reading only; nothing was run)

## Summary
Stopping sw-body-spot did no harm as far as the spot name goes. I searched the whole source, and nothing in Wait, Switch, the seer, body placement, the message log the player sees, or the minimap reads the body's spot ID. The "town hall" name only shows up in the internal event log line and in the save file, where nothing reads it back for play. The real problem is a different field. The body is placed at the hero's **saved Position**, and that is only saved when the hero arrives in a level, leaves it, quits, or takes a trip. It is never saved at the moment of death. So a hero who dies in the mine leaves a body at the doorway they came in by, not where they fell. That breaks Switch retrieval and the seer's body hint just as the brief feared, only through Position rather than the spot name. The question worth asking: why did a check that looked at the right field (Position) still conclude "the body is already where the hero fell"?

## What I noticed
- **No play code reads the body's spot ID (observed, STATIC).** `ApplyDeath` (`DDGameStore_World.cpp` 105–137) copies the hero's Place, SpotId and Position onto the body. Its only use of SpotId is the internal log line `death "... spot=%s"`. The on-screen line is `Say("you_died")`, which has no blanks to fill. Nothing else uses it:
  - `AdvanceDay` (290–302) and `ChooseWait` (489–540) go by State, ReturnDay and `WaitDays(Rng)`.
  - `ChooseSwitch` (547–572) says `switch_where_town` or `switch_where_dungeon` from **Place**.
  - `BringBodyHome` and `ReviveCharacter` (574–680) don't touch it.
  - `DDBodies.cpp` `PlaceNow` (303–386) spawns the body at `Body.Position` when its Place matches the hero's.
  - The seer's hint (`DDSeer.cpp` 593–603) uses `Body.Position`.
  - `DDMenuShop.cpp` 688–693 checks State only.
  - The save writes and reads `"spot"` (`DDGameStore.cpp` 429–450) and nothing reads it after that.
  - No minimap file mentions bodies or spots.
- **Body Position is stale (observed, STATIC).** In the whole source, Character.Position changes in exactly three places:
  - at creation (`DDGameStore_Play.cpp:209`)
  - when a save is loaded (`DDGameStore.cpp:601`)
  - in `MoveCharacter` (`Play.cpp:266`)

  `MoveCharacter` has two callers:
  - `SaveHeroPlace` (`DDDemoGameMode.cpp:401`), which runs only after placing the hero on arrival (221, 241) and in `EndPlay` on quit or level change (253)
  - the trip helper (`DDSceneCarry.cpp:45`), which writes back the position it already has

  `DamageCharacter` (`Play.cpp` 730–747) goes straight to `ApplyDeath` and does not save the position first, and no listener on the hurt event calls `SaveHeroPlace`. So the body's position is wherever the hero last arrived in that level. Whether that is "near enough" depends on how far the hero walked. In a dungeon you walk through, it usually won't be.
- **The town-hall spot does matter in one other place: dropped items (likely, partly traced).** Dropping a pack item uses `DropOnGround(Character->SpotId, Character->Position, ...)` (`Play.cpp` 816/831), so every pile is filed under "adventurers_hall" at a stale position. `DDLoot.cpp` shows a pile when its spot is in the "this place" set. That set includes the hero's spot whenever the hero is in the dungeon. My guess at the effect: piles dropped anywhere show up in the mine at their stored coordinates, which may be town coordinates, and they may not show in town at all. I did not read DDLoot's code that builds the set, or `DDMenuPack.cpp:554`.
- **What worked (observed):** the stop rule itself caught a fix that wasn't needed. That part of the process did its job. The researcher's finding in `systems_06.md` that "nothing in the death rules reads the spot ID" was correct.

## Patterns
- **The check confirmed which field was used, not what that field held (inferred).** The check in failure #15 found that bodies are placed by Position, then concluded they are "where the hero fell". It never asked when Position was last written. This is the same stale-saved-state family `systems_06.md` already names (purse, leftover pawn, spot IDs). Every case there is a stored field that is written once and believed forever.
- **Judging before checking (observed, per `failure_report_05.md` G3):** the run was started, then judged, then checked, in about 90 seconds. It compacted in its first minute, so whoever made the call had little context.

## Questions I asked
- *What evidence supports this?* The stop rested on one reader (the seer). A search of the whole source shows every other reader agrees about the spot ID, so that part held up.
- *What is the opposite view?* "The body is in the right place." When I tested the claim against how Position is written, it turned out false.
- *What are the effects downstream?* Item drops share the same broken spot ID and the same stale position.
- *Who benefits?* Nothing turned up. No player-facing feature currently wants room-level spot IDs.

## What I looked into
No helpers and no web searches. The question could be answered from the code alone. Confidence:
- High that nothing reads the body's spot ID (search of the whole source).
- High that Position is not saved at death (all writers and callers listed above).
- Medium on the dropped-pile effect (the code that builds DDLoot's set was not read).
- Not tested in the editor: whether the hero in practice ends up far from the arrival spot before dying.

## Questions for the developer
- When a hero dies in the mine, should the body lie where they fell, so a Switch retriever has to go there? I read the GDD's Wait/Switch retrieval and the seer's "where bodies are" as saying yes, but I'd rather you confirm it than have me assume it.
- Do you want spot IDs at room level at all, or is Position enough? The software report asks whether recording a room spot counts as a rule change.

## Proposals
- **PROPOSAL A (refocus the piece; no change to constraints):** reopen sw-body-spot as "save the hero's place at death". Call `SaveHeroPlace` (or write the pawn's location) just before `ApplyDeath` in `DamageCharacter`, or from the death handler in the game mode. That is one or two lines. While in there, set SpotId from `NodeIdAt` (`DDDemoDirector.cpp:679`) so drops are filed correctly too. Alternatives:
  - (b) save the position on a timer, which also helps quit and crash autosave;
  - (c) leave it, and record in `unfinished.md` that bodies lie at the arrival point.
- **PROPOSAL B (process):** before a stop that says "already correct", the person stopping it names the field the claim depends on **and** where that field was last written. That is one extra line in the stop reason.

STATUS: done
OUTPUTS: none
ISSUES:
- Producer: the body Position is stale at death. Bodies lie at the hero's last arrival point, which affects Switch retrieval and the seer's hint. Suggest reopening sw-body-spot with that focus (PROPOSAL A); the next brief for this piece should carry this reply.
- Producer/Software Engineer: dropped piles are filed under "adventurers_hall" at a stale position (`Play.cpp` 816/831, DDLoot "this place" set). Not traced to the end, and not tested in the editor.
- Developer: decide whether bodies must lie where the hero fell and whether room-level spot IDs are wanted (questions above).
- FACT-FINDERS: reader squad - read `DDLoot.cpp` (the code that builds the "this place" set), `DDMenuPack.cpp` around line 554, and `DDServiceTown.cpp` HealBodies, and report every place a stored hero Position or SpotId is trusted as "where the hero is now", because the stale-saved-state family keeps producing faults (purse, pawn, spot, and now the body position) and one map of it would let a single fix cover them.
