piece: whole-game
Every play test so far wrote its own way of moving the hero and pressing things, and each one lost time to the same mistakes. Write them once, for everybody: `Tests/dd_moves.py` in `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`.

The working pieces are already in the scripts that ran: `Tests/t007_play4b*.py`, `t007_play3b*.py`, `t007_chest_test.py`, `t007_hands_test.py`, and the test keys in `Source/DelveDeeperTest/DDTestInput.cpp` (`dd.key`, `dd.click`, `dd.type`). Grep them for what you need, take what works, and do not read them whole.

One plain function for each: start the game with a new hero of a given class; the store as an instance (calling `has_game()` on the class fails: that is what stopped the last run); stand in front of a person, a door, a chest, a creature or the stairs, on solid floor, looking at it; talk and choose a line; buy, sell, wear; go down and come up as a player does; fight until one side falls; pick up what lies there; rest at the inn; save and load; read the hero's gold, hit points, level, day and place; take a named picture and wait until the file is there; write one PASS or FAIL line and go on. At the top, a ten-line example.

Then a short script, `Tests/t008_moves_try.py`, that uses each once. Run it with `orchestration/unreal_test.sh t008_moves_try.py`, mend your functions, and run it again until most of them work. A mistake in a test script is yours to mend as often as it takes. Say which moves work and which do not yet. No game code changes in this job.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
