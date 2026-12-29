piece: hands
**This job was begun on December 25 and stopped partway at 6:58 PM Eastern, for want of tokens and not for any fault. Its files are on the disk. Before you start, read what the last engineer was doing: `work/T008/packets/stopped_jobs_dec25.md`, under `sw-hand-5`, and the report that this brief names, if it is there.** `NewCharacter` now also wants a race. `dd_moves.call` adds "human" for the older tests.
The Style Guide Agent sent the hands back a second time: `work/T008/reviews/style-hands-2.md`. The dark hero's hands are right. The light hero's hands still read as a cold white glove beside the shopkeeper. The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`.

Three rounds went into the tint. The Development Systems Analyst says to look at the material instead, because the numbers and the picture disagree: the hand's own colour is 0.740, 0.520, 0.380, which is warm, it is multiplied by 0.960 in all three, and it still comes out blue-grey on the screen (131, 135, 150, beside the shopkeeper's 119, 115, 123).

Do this, in this order:
1. In a running game, by a small test script, list what the light hero's hand material and the shopkeeper's skin material each have: the parent material, every scalar, colour and texture setting and its value, and the light channels and the "affects" settings of the two meshes. Put the two side by side in your report. The difference is the cause, or close to it.
2. Mend that difference, so that a hero and a townsperson with the same skin come out the same in the same light. The cap at 0.96 (`DDViewArms.cpp`, from sw-hand-cold-4) flattens the skin to grey-white; take it out if it is not needed any more. The town's light stays as it is. That is the lead's ruling.
3. If the blade's material has a roughness or metal setting, make the steel duller, so that its edge has no bright white line.
4. Take the three pictures once more, each from a fresh start, and write their times in your report: `beside_shopkeeper_light_hero.png`, `beside_shopkeeper_dark_hero.png`, and `mine_light_hero.png`.

**Added by the Producer, 5:55 PM Eastern, from the logs. The last part is a guess to test.**
- The cap touches only the lightest skin (`DDViewArms.cpp`, lines 318 to 325). In the mine the same skin is written as 0.497, 0.546, 0.585 at a dim of 0.45. Without the dim that is 1.104, 1.213, 1.300, which leans to blue. So taking the cap out, and nothing else, would make the town hand bluer.
- That number is a ratio: the wanted skin divided by the base 0.740, 0.520, 0.380. Multiplied by the base it gives 0.817, 0.631, 0.494, which is a warm light skin. If the ratio were written in place of the base, and not multiplied with it, a light hand would come out white and cold, as it does. Step 1 settles it: read the value that `BaseColorFactor` really holds on the hand in town. About 0.71, 0.50, 0.36 means that it was multiplied. 0.96 in all three means that it was not.
- The three pictures in the review were taken at 4:16 and 4:17 PM. The model in the hand is `hand_wpn_knife`, so "knife" is right.

Dirt, scars and worn cuffs need new textures, so they wait. You make no assets.

It builds, EXIT=0. Report: `work/T008/software_report_sw-hand-5.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
