piece: fewer-monsters
A short job: after a hero kills many of one kind, fewer of that kind stand on the floor in the days that follow, and their numbers come back slowly. The rules are section 4 of `work/T008/design/day-rules.md`. The numbers are already in the `suppression` section of `rules.json`, and `DDRules` loads them. The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`.

1. One record for deeds. The GDD (line 32) says the recorded actions include the area where they happened. Add the area to `FDDDeed` in `DDGameTypes.h` and write a kill down once, in that record. Do not start a second list. An older save without the area still loads.
2. When the day moves on (`AdvanceDay` in `DDGameStore_World.cpp`), work out the suppression for each kind and area. The chance that a killed creature comes back is its usual chance x (1 - suppression / 100). Alignment has no part in it.
3. A test, `Tests/t008_fewer_test.py`: kill several of one kind, pass a day, count that kind; pass more days and see the numbers return; save and load in between. A kill may be made through the store's own damage function: this tests the counting and not the fighting.

Write your report to `work/T008/software_report_sw-fewer.md`.

**The judges are joined (the Producer, 12:05 PM).** Each night `DDWatchers::AssessAll` judges the hero through `DDJudge::Judge`, for all seven, and saves the score, the reason and a god's act (`action_id`, `check_name`, `check_bonus`) in the hero's `Watchers`. `UDDGameStore::NoteDeed(id)` writes down a deed each time it happens; `watchers.json` lists the deeds each watcher hears of and the most it counts in a night. Already written down: coins, purchases, sales, haggling, a rest in the dungeon, a bandit attacked.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
