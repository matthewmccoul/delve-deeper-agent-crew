piece: watchers

Show that a god's favor and disfavor move real numbers, both ways. This finishes done-list rows 3 and 4. sw-gods-act-4 built the rest (`work/T008/software_report_sw-gods-act-4.md`); its test compared one night at score 10 with one at 90, and the act at 10 happened to be `place_enemy`.

The rules are written: `work/T008/design/gods-act-rules.md` sections 2, 3 and 5. A god in the bottom two bands goes through loot_bias_down, check_bonus_down, stat_bonus_down and place_enemy, one a night; a god in the top two through loot_bias_up, check_bonus_up, stat_bonus_up and give_item. So four rests at each end show every one.

1. A test switch that hands back the numbers now in force for one hero: the item and gold chance of a cave crawler, the hit chance against it, the haggle chance, the chance of asking a group for peace, the search chance at difficulty 1. They come from the same functions the game uses, not from a copy of the formula.
2. A test switch that rolls the drops of one monster kind N times for one hero, by the game's own roll, and hands back the counts of gold and of each item. It gives the hero nothing.
   The inside of both is in `#if !UE_BUILD_SHIPPING`.
3. `DDWatchersAll.cpp` (about 184 and 430-443): the stand-in's check follows Day / 4 like the rest.
4. The test, by script, no walking: one god at a time set to 10, four rests at the inn, then to 90, four rests; the other two held at 50. After each rest write the act and the numbers, beside the numbers of a hero whose gods are all at 50. PASS: each of the three shifts goes down at 10 and up at 90 by the amount in the rules, and is gone after the next rest. A negative bonus shows in the log with its minus sign. Then 2,000 drops of each of the three kinds with no bias, and of one kind at -5 and at +5: each kind drops only from its own list in `monsters.json`, and the counts lie near their chances.

One build, one run. Correct line 78 of `gods-act-rules.md` to Day / 4. Report in ten lines with the table of numbers: `work/T008/software_report_sw-gods-act-5.md`. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Other engineers have files open in the same tree: save whole edits at once, and check that your files were in the build that you test. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
