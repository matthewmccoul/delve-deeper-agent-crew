piece: hands
The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`. In town the hero's own hand looks gray-blue, like a glove. Two engineers have measured it, and the measuring has gone as far as it is worth. This job mends it by eye.

Read the Systems Analyst's answer first: `work/T008/fact_finding/sw-hand-cold-2.1-analyst.md`. Then look at `work/T008/reviews/pictures/skins_1319.png`. It has the shopkeeper's skin and the hero's hand in one picture, in the same place at the same moment. By the Producer's reading her hand is about 117, 114, 124 and the hero's 82, 94, 115. One spot each, so take it as a hint: the hero's hand is bluer and darker than hers in the same town, so some of the cause is in how the hand is drawn.

The goal: a hero with light skin, standing beside the shopkeeper, has a hand that looks like the same kind of skin as hers.

1. Compare how the townspeople's skin is made (`DDBodies`, `DDAssets.cpp`) with the hand's (`DDViewArms.cpp`: the 0.45 dim, the tint, how shiny the material is). Say in two lines what differs.
2. Mend the hand only, in town only if the torchlit look in the mine is right as it is. Leave the town as it is.
3. One run, one picture beside the shopkeeper with a light-skinned hero, one with a dark-skinned hero, and one in the mine to see that it has not got worse. Look at them yourself. If the hand still looks like a glove, change it once more and look once more, then stop and report what you have.

No boxes, no medians, no probe runs. Tests and builds go only through `orchestration/unreal_build.sh` and `orchestration/unreal_test.sh`. Report: `work/T008/software_report_sw-hand-cold-3.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
