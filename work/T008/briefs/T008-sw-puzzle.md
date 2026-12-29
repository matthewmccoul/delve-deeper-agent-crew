piece: puzzle
The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`, data in `Plugins/DelveDeeperContent/Content/Data/`. This is a short job, made to fit your room. Start changing files within your first few steps. Read only what is named here.

The demo's one puzzle guards the storeroom. Much of it exists: Grep for `DDPuzzleComponent` and `storeroom_puzzle.json`, and read section 5 of `work/T008/design/places.md`, which is how it should play: read the carving in the foreman's office, then use the pick rack, the ore cart and the furnace, in that order. The wrong order only starts it over. Solving it opens the storeroom.

Compare what is there with that section, and build what is missing: the three controls where the section puts them, each with its name when the hero looks at it; the carving that can be read; the line for each step; the door that opens. Words go in the data and not in the code. The debug box that shows the puzzle's state is the lead's; leave it alone.

Then play it once: the wrong order, then the right one, then a save and a load. One picture of the carving being read and one of the open storeroom. If `Tests/dd_moves.py` is there, use its moves.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
