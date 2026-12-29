piece: dungeon-rest
An ambush breaks a rest in the dungeon, and now it must start a fight. The plan of the engineer before you is good, with the exact lines, so you need to read little else: `work/T008/software_report_sw-rest-2.md`. The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Do item 4 of its plan: fill `DDAmbush::Begin(UWorld*)` in `DDAmbush.cpp`, which the job before you made and which is called when a rest is broken.

The Producer has settled the rules: one group of one kind, a kind that lives in the same area of the floor as the hero (`work/T008/design/floor.json`), three creatures at most, awake, 4 to 6 meters from the hero, inside the room and not in a wall. If no kind lives in that area, use the one from the nearest room that has one. They are ordinary creatures: they give their usual XP and loot, and they are gone when the level is loaded again.

Build, then extend `Tests/t008_rest_test.py`: after a broken rest there are living creatures near the hero, and they attack. One picture. Write your report to `work/T008/software_report_sw-rest-ambush.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
