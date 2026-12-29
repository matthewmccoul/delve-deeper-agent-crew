piece: chests
The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`, tests in `Tests/`, pictures in `Saved/Screenshots/T008/`. The treasure chests are joined to the game and it builds. The one test could not reach a chest: the hero fell through the floor at the chest's front (about X 1100, Y 5164) and was put back in town at (5600, -2050) half a second later. The full story is section 6 of `work/T007/tests/join-a.md`.

This is the crew's own question about it, asked last night and not answered yet: "Why does the pawn fall through the floor at the chest front, and why does the game reset it? Is this a level collision gap, a stand-point error in the test, or a game reset rule?"

The Producer's guess, and only a guess: the test moved the hero from town straight into the dungeon. The game keeps town and dungeon as two scenes and puts one away while you are in the other, so there may have been no dungeon floor there at that moment. Read how `DDDemoGameMode.cpp` and `DDSceneCarry.cpp` do the trip before you change anything. If that is it, make the test go down the way a player does, or call what the game calls. If it is not, say what it is.

What counts as done, in one run: a hero in the dungeon walks up to a chest, opens it, takes what is in it, sees it empty, and finds it still empty after a save and a load; a locked one opens with a magic key, which is used up. Pictures: a shut chest, an open one. Look at both yourself and say what they show. Move the chest's words from the code into `words.json` while you are there.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. Reports that bear on this are named above.
