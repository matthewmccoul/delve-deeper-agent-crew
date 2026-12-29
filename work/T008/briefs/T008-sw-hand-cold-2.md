piece: hands
The hands again, with a clean start. The brief before this one, `work/T008/briefs/T008-sw-hand-cold.md`, says what is known, and all of it still holds. The engineer who had it found this before the room ran out, and changed no code: "the hand's colour is nearly white at the sun-lit patch, which fits an un-tinted specular or a neutral/cool sky term adding white on top of the warm base." It also saw that every hand slot is dimmed to 0.45 in the hand code. None of it is proven.

Prove it in one run of the editor. Write one script with the moves in `Tests/dd_moves.py`: the hero stands in the town square (as in `Tests/t008_town_sky.py`), and the script changes one thing at a time on the hand's own materials in the running game, takes a picture after each, and puts it back. For each picture measure the same patch of the hand. Then you know which one thing takes the warmth away.

If it is something on the hand, mend it there, build, and take the four pictures the first brief asks for. If it is not on the hand, change nothing, and write down what it is and what mending it would do to the town. The Producer decides.

Write your report to `work/T008/software_report_hand_cold.md`, a few lines as soon as you have the first measurements.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
