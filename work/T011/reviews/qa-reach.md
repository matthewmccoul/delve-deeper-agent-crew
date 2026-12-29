version: 1
task ID: T011-qa-reach
author role: development-qa-tester
status: built (review)
inputs read: work/T011/briefs/T011-qa-reach.md; work/T011/software_report_sw-reach.md; work/T011/analysis/open_questions.md; GDD parts named in the role file; runs listed below.

# Review: reach (press E from the nearest side of a thing's box)

**What the lead wanted:** you can press E on a thing when you are close to the thing itself, however big it is, and not only when you are close to its middle ("i like the box. dont use the center, use the box").

## What I saw (project C:\src\a7_submission\DelveDeeperTest, script Tests/reach_tour_test.py)

Run A, stops 1-4: `work/unreal_logs/shots/test_reach_tour_test_20261228T191401Z/`
- **Person** (shopkeeper), 200 cm from her side: "E Talk to the shopkeeper". E made her answer "Shop's open...".
- **Town door**, 200 cm away, dot mid-door: "Open". E opened it, and the prompt then said "Close".
- **Dungeon chest**, 150 cm away: "E Open the chest". E opened it, and the log showed "You find 3 gold / Healing potion".
- **Torch holder**, 150 cm away: "A torch would fit here", with the dot just above the small holder (the forgiveness works). With 0 torches there was nothing to place, which is expected.

Run B, stops 5-6: `work/unreal_logs/shots/test_reach_tour_test_20261228T192709Z/`. The pictures are in the project's `Saved/Screenshots/T008/reach_tour_test_00{1..4}_stop{5,6}_*.png`.
- **Something very big:** Hobb's figure was made 4x in the running game (his box went from about 1.7 m to about 6.6 m wide). I stood 225 cm from his nearest side, which is 690 cm from his middle, with the dot on his upper body. The prompt said "E Talk to Hobb", and he answered E. The old rule would have left him out of reach. This is the lead's giant slime case, and it works.
- **Small in front of big:** the shopkeeper stood in front, with giant Hobb just behind her and the dot on her. The prompt said "E Talk to the shopkeeper", and E got her answer, not Hobb's. The big box does not steal the small thing.

Editor log: the TSR/NVIDIA driver warning and "Max iterations", which is no fault. No errors. No popups in the shots.

## Is this what we wanted?

Yes. A person, a door, a chest and a giant can all be reached from their near side. A small thing in front of a big one still gets the E, and torches keep their short reach.

Runs 2-4 of the same script broke before the giant could be made (the script looked for his figure the wrong way). That was a fault in the script, not the game, and it was mended. One line in the script was mended by me after the helpers' tries had failed.

REVIEW: approve
