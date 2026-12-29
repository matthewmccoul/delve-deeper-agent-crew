piece: whole-game
The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`, tests in `Tests/`. The game's data tables are the `.json` files the code reads with `UDDMapLibrary::ReadDataFile`; find where they live before you write. You asked for this job. The first floor must be winnable by any hero, and nobody has checked that end to end.

1. Read the floor the game really uses (its map, doors, hidden places, traps, chests, monsters and the boss's stairs) and write `work/T008/design/floor.json`: the rooms, what joins them, and each lock. Then a small check in `work/T008/tests/floor_check.py`, run with `python3 -I`, that says whether a Warrior, a Thief and a Mage can each get from the entrance to the stairs, with and without a magic key.
2. In `work/T008/design/places.md`: where the second and third traps go (one gust trap works already; choose two different kinds that a player can find, disarm, walk around or set off), one stuck door and one locked door if the floor lacks them, and secret doors that hide something worth finding.
3. One puzzle, finished on paper: a test version stands in the Storeroom. Say what the player sees, what they do, what opens, and the hint. Simple is good.

Give exact places in the game's own coordinates and data format, so the Software Engineer can put them straight in. Do not change the project's files yourself.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
