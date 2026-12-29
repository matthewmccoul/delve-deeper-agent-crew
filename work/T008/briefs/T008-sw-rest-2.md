piece: dungeon-rest
A short job: let the player rest in the dungeon. The engineer before you built the rest itself, `DungeonRest(CharacterId, bHunted)` in `DDGameStore_World.cpp`: a safe one heals, gives a waiting level and moves the day on; an ambush gives nothing and moves the day on. Its report is `work/T008/software_report_sw-rest.md`. Nothing calls it yet. The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`.

The Producer has settled what was open. "Hunted" means that a living creature is chasing or fighting the hero right now; a creature that has not noticed the hero does not count. "Nearby" means a kind that lives in the same area of the floor, as `work/T008/design/floor.json` has it. Fatigue has no number yet, so leave it out.

1. One key to rest while in the dungeon: Z, if nothing uses it. It asks first, in one plain sentence that says the rest can be broken, with a yes and a no. If the hero is hunted, it says so and does nothing.
2. An ambush puts one group of a kind that lives nearby a few steps away, awake, and the fight starts the usual way.
3. The sentences go in `words.json`. Plain stand-in words are fine; list them in your report for the Narrative Designer.
4. A test, `Tests/t008_rest_test.py`, with the moves in `Tests/dd_moves.py`: rest until there has been one safe rest and one ambush, check health, day and level after each, and check that a hunted hero is refused. One picture of the question and one of the ambush.

`InnRest` and `DungeonRest` both call `AdvanceDay` and `ApplyPendingLevels`. That is fine. Leave it.

Killing many of a kind so that fewer come back is the next job and not yours. Write your report to `work/T008/software_report_sw-rest-2.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
