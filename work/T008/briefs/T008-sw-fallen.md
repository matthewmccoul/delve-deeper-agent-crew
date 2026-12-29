piece: day
The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`. This is a short job, made to fit your room. Start changing files within your first few steps.

A fallen hero can still play. In the 8:06 AM chest test the hero died to a monster and opened the chest a second later; in the 8:14 AM run a hero with 0 health climbed the stairs back to town. The GDD says that when the hero dies the player chooses Wait or Switch, and nothing else.

`DDGameStore` already refuses most things to a dead hero (`bDead`). What does not are the parts that take the player's keys: walking, looking for something to use and using it (`DDDemoCharacter.cpp`), the chests (`DDChest.cpp`), the doorways between town and dungeon (`DDSceneDoorway.cpp`), and talking (`DDTalker.cpp`).

1. When the hero has died: no walking, no jump, no blow, no spell, no using, no prompt on the screen. Monsters lose interest.
2. The page with Wait and Switch opens by itself within about two seconds, over a dimmed view, and can't be closed without choosing. It may already do this in play and not in a test: find out which.
3. After Wait or Switch, everything works again for the hero who is then in play.

Then one run with `Tests/dd_moves.py`: let a monster kill the hero, show that E at a chest does nothing, choose Wait, and walk on. In the same run, with the hero healed before each step, open `chest_03` once more and take a picture of it open, from two metres and looking down at it. Two pictures: the death page, and the open chest. Look at both.

Another engineer has just worked on the Switch button (`sw-switch`); their reply is the newest word on that page.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
