piece: sound
The game is silent. Seventeen sounds are made and wait in `work/T008/assets/sounds/`; `sounds.md` there says which belongs to what. Put them in the game.

The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`, tests in `Tests/`.

1. An import script in `Tests/`, in the way of `t007_import.py`, that brings them into `/Game/T008/Sounds`. The three loops loop.
2. One small new file, `DDSound.h` and `DDSound.cpp`: play a sound by its name, at a place or for the player alone. A missing sound is one line in the log and never a crash.
3. One line at each place in the code where the thing happens: hit, miss, hurt, growl, death, chest, door, stuck door, lock, coin, spell, trap, level up, rest. The torch crackles while it burns, and town and dungeon each have their quiet loop. Find each place with Grep. Make each edit one line, because others are working in the same files.
4. Chest open, torch crackle and the town loop came out a little quiet: play them a bit louder.

What counts as done: it builds, one short run plays through a fight, a chest and a door, and the log names each sound as it plays. Nobody in the crew can hear, so say plainly that a person still has to listen.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
