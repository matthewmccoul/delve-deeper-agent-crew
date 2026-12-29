piece: fights

In a fight the hero must see what they are fighting. At 120 cm a cave crawler lies at or below the bottom edge of the screen, behind the hotbar and the message box, in a level view and tilted down 16 degrees (`Saved/Screenshots/T008/sw_float_hit.png`, `sw_crawler_tilt.png`). The report before you: `work/T008/software_report_sw-float-1.md`.

1. Decided by the Producer: solve it with where the two stand, and leave the camera to the player. When a fight begins, the creature takes a fixed place far enough off to be seen whole above the hotbar in a view tilted down a little, with every weapon's and creature's reach still working from there. Start from about 250 cm for a low creature, and set it by the creature's height. If a wall or a table is in the way, take the farthest free place. If reach is a rule in the data that this would break, tilt the hero's view down to the creature once, when the fight begins, and let the player look freely after that. Say which you did and why. No rule of the fight changes: rolls, timers, damage, flee.
2. "hit 4" and "miss" stand high over the creature and across the Debug Notes box. They belong just over the creature that was struck. With the creature farther off this may come right by itself. Leave the Debug Notes box alone: it is the lead's.
3. The yellow frame around a chosen crawler ran from the top to the bottom of the screen (the 7:03 AM pictures). Fit it to the creature.
4. Gifts: one gift a day to a group stays the rule. In the same run give an item, rest a day in town, then give gold at or above the bar, and read both in the log. Both count.

Answers to your questions from the last job: slow motion slows the float too, so far as the tests show, and that is fine, 1.2 s stays. Developer log lines keep `mon_1`; only what the player reads needs the name. The one wide band at the top of the HUD is acceptable.

One build and one run: a warrior with enough health to finish fights one crawler and one golem, with a picture of each while a "hit" shows, in slow motion as before. Look at the pictures: is the whole creature on the screen? Ten lines: `work/T008/software_report_sw-fight-view-1.md`.

Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Other engineers have files open in the same tree: save whole edits at once, and check that your files were in the build that you test. `unreal_test.sh` waits its own turn. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
