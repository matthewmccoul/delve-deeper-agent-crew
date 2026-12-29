piece: hands
One small change to the hero's hand in town, and then this piece goes to the Style Guide Agent.

The Producer measured the two pictures of 3:38 PM. The dark hero's hand is brown (73, 69, 72 where the light falls), so the color you write does reach the screen and no material has to be opened. Only the light hero's hand is wrong. It is (137, 146, 165), a blue white, and the shopkeeper's hand beside it is (119, 115, 123). The log of that run shows why: `skin_write=(1.105 1.214 1.300)`. The lightest skin tone is written brighter than the skin's own texture, most of all in blue.

In `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDViewArms.cpp`, near line 316: in town, write no channel of the skin above 0.96. The darker tones stay as they are, because their numbers are already below that. Leave the mine, the sleeve, the town's light and everything else alone.

Build it (EXIT=0), run `Tests/t008_hand_sw3_test.py` once, and look at the two pictures beside the shopkeeper. Report: `work/T008/software_report_sw-hand-cold-4.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
