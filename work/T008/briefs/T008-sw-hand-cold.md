piece: hands
The hero's hands look cold in town, a pale grey, and the lead has noticed. Two causes are already known, and this job is about what is left.

What is known, all from the Producer, December 25:
- Until 10:10 AM Eastern, giant chests stood over the town and shut out the sun. That is mended. Look at no older picture of the town.
- `Saved/Screenshots/T008/sky_square.png`, `sky_gate.png` and `sky_back.png` are from 10:11 AM. The same patch of the right hand measures 148 140 143 and 146 138 141 (red, green, blue) in the sun, and 94 100 115 when the hero looks the other way.
- The skin tones in `looks.json` run from #F2D2B6 to #573822. All of them are warm, with much more red than blue. By torchlight in the dungeon the same hand measures warm.

So the skin is warm in the data and nearly grey in town. Find out where the warmth goes, by measuring and not by guessing, and say what you found. Then mend it where the cause is, so that all five skins look like skin in town, in the sun and in the shade. The dungeon's look must not change.

Take one picture of the lightest hand and one of the darkest in the town square, and one of each looking the other way. Name them `Saved/Screenshots/T008/hand_town_*.png`, and give the measured colours beside the ones above.

If the cause lies outside the hand and mending it would change how the whole town looks, don't change it: write down what it is and what it would do, and the Producer decides.

Use the moves in `Tests/dd_moves.py`, and read the note about test scripts first.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
