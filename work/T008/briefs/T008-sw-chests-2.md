piece: chests
You asked (sw-chests.1) why the hero falls in front of the chest. **The Producer's answer, from `chests.json`:** chest_03 is at (950, 5165) with yaw 270, so its front faces -y. The test stood at X 1100, which is 150 cm to its side, against the wall of the room, and not in front of it. Your finding about the safety net was right, and it is yours to mend: that is a small choice inside the lead's directive, and the Producer has decided it.

The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`, tests in `Tests/`. Do these in order, and start with the first at once. Read only the lines you change.

1. `Tests/t007_chest_test.py`: save it as `Tests/t008_chest_test.py`. Stand the hero at the centre of the chest's own room first (the `node` in `chests.json`, its place in the map), and then 120 cm from the chest on the line towards that centre, looking at the chest. Use that for every chest.
2. `DDDemoDirector.cpp`, lines 1351 to 1376: whenever the hero stands on solid ground, remember that place as `SafeLocation`, so a fall anywhere puts them back where they last stood and not at the start.
3. The chest's action words in `DDChest.cpp` go into `words.json`, read the way the other pieces read theirs.
4. `orchestration/unreal_build.sh`, until it ends with EXIT=0. Two other Software Engineers are building at the same time. If a file of theirs stops the build, wait a few minutes and build again.
5. `orchestration/unreal_test.sh t008_chest_test.py`, once. If the hero still cannot reach the chest, mend the test and run it once more.

What counts as done: a chest opens, gives what is in it, is empty, and is still empty after a save and a load; a locked one opens with a magic key, which is used up. Pictures of a shut and an open chest in `Saved/Screenshots/T008/`. Look at both yourself and say what they show.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
