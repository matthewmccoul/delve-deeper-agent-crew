piece: fights
A new hero dies too fast. The Systems Designer worked out why, with 4,000 pretend fights for each case: `work/T008/design/fights.md`. The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`, data in `Plugins/DelveDeeperContent/Content/Data/`. Start changing files within your first few steps.

The Producer has decided these for the rough demo. All of them are easy to change back, so keep the old numbers in a note in your report.

1. In `monsters.json`, the cave crawler (`mon_1`): `dmg_min` 3 to 2, `dmg_max` 6 to 5, `attack_s` 1.0 to 1.2.
2. In `dungeon_layout.json`, the mess hall (`enc_mess_1`) has one crawler near the door. The second one stands in a room four or more doors from the entrance.
3. The two ore golems (`enc_gallery_1`) leave the collapsed gallery. They stand in two different rooms, four or more doors in, so that nobody meets two at once.
4. An ambush while resting (`work/T008/software_report_sw-rest-ambush.md`) brings no more creatures than the hero's level, and never more than three.

Watch out for what is tied to those creatures: their group, the peace a group can make, loot, traps, and tests that look for `mon_1` or `mon_2` in the old place. Leave the bandits and the boss as they are.

It builds, EXIT=0. Then let a new warrior with the usual starting numbers (16 health) fight the crawler in the mess hall three times from a fresh start, and write down the health left each time. Report: `work/T008/software_report_sw-fights.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
