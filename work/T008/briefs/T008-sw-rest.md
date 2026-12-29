piece: dungeon-rest
Build sections 2 and 4 of `work/T008/design/day-rules.md`: resting in the dungeon, with the risk of an ambush, and fewer monsters of a kind after many are killed. The numbers are in `work/T008/design/day_rules.json`: put them into the game's own data beside `rules.json` and read them from there. A day passes through one function, `AdvanceDay` in `DDGameStore_World.cpp`: call it for a dungeon rest too, good or broken. This is a big job for a small room: build the dungeon rest first and see it build, then the monsters. If your room runs out, stop and say where you are.

The Producer has settled what the Systems Designer left open: "10 + Constitution" means the stat itself; fatigue has no number yet, so a rest gives back mana as well and nothing else; an ambush brings one group of the kind that lives nearby, a few steps away, and the fight starts the usual way.

The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`, tests in `Tests/`. The player needs a way to rest in the dungeon: one key or one line in the menu, not possible while something is hunting them, and one plain sentence before they choose, saying it can be broken. The words go in `words.json`.

What counts as done, in one run: a safe rest heals, moves the day on and applies a waiting level; a broken one moves the day on, gives nothing and starts a fight; after killing several of one kind and resting, fewer of them stand on the floor the next day, and the numbers come back over the days that follow; all of it is still so after a save and a load. One picture of the choice, one of an ambush.

**One record for deeds.** The GDD (line 32) says the recorded actions include the area where they happened. So a kill is written down once, in the same record the watchers are judged from (`FDDDeed` in `DDGameTypes.h`), with the area added to it. Do not start a second list. An older save without the area still loads.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
