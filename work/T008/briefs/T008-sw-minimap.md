piece: minimap
The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`, tests in `Tests/`, pictures in `Saved/Screenshots/T008/`. The minimap is written and not in the game yet: `work/T007/parts_in/DDMinimap.h` and `.cpp`, with the joining lines in `work/T007/parts_in/JOIN_minimap.md`. Join it, build, and see it work.

The GDD settles the one open question the writer had: "Map discovery is shared by all characters in a world" (Shared world state). So the fog belongs to the Game and not to the hero.

The line numbers in the joining file are from yesterday and several files have changed since. Find each place by its text.

What counts as done, in one run: in the dungeon a small map shows where the hero is and which way they face; squares clear as the hero walks; a key makes it bigger and smaller; what was cleared is still clear after a save and a load, and for a second hero in the same Game; hidden rooms and secret doors do not show until they are found. Pictures: `map_small.png` after a few steps, `map_big.png`. Look at both yourself and say what they show.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. Reports that bear on this are named above.
