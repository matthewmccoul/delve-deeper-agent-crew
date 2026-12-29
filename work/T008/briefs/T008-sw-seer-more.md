piece: seer
Four more kinds of hint for the seer. Her reading works and is approved (`work/T008/reviews/systems-seer.md`); leave the price, the chance and the blur as they are. The new lines are in `work/T008/design/seer_hints_more.json`. The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, and her code is `DDSeer.cpp`.

1. Merge the lines into `seer_lines.json`.
2. A monster: a living one on the floor, by the same blurred direction and distance as her other hints. A chest: one that is not yet open, from `UDDChestSubsystem::ListPlaces()`, which is there for you in town as well. A dead hero's body, where it lies. The hero's general standing with one god or with the bandits, from the scores the watchers keep.
3. From the review: take out the "spot id to confirm" note, use `kBlurPercent` in place of the bare 25, and take out `very_far` if nothing uses it.
4. Extend `Tests/t008_seer_test.py`: each new kind once, a failed vision (half the price, and the day is used), and a second reading on the same day (refused, nothing charged). Compare each hint with where the thing really is.

Write your report to `work/T008/software_report_seer_more.md`.

**The judges are joined (the Producer, 12:05 PM).** Each night `DDWatchers::AssessAll` judges the hero through `DDJudge::Judge`, for all seven, and saves the score, the reason and a god's act (`action_id`, `check_name`, `check_bonus`) in the hero's `Watchers`. `UDDGameStore::NoteDeed(id)` writes down a deed each time it happens; `watchers.json` lists the deeds each watcher hears of and the most it counts in a night. Already written down: coins, purchases, sales, haggling, a rest in the dungeon, a bandit attacked.
The hero's standing is `DDWatchers::FindState(Hero, id)` and `BandOf(Score)`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
