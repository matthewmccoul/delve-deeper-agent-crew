piece: chests
Put the new chest models into the game. They are in `work/T008/assets/chests/` and take the place of the old chest base, lid and hoard, with the same names, sizes and pivots. The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Bring them in the way `Tests/` or the import scripts there brought in the old ones, and keep the old files where they are.

Do not touch the size and the turning in `DDChest.cpp` (`kModelScale`, `kModelTurn`, `kLidOpenRoll`): they were set right at 10:25 AM Eastern on December 25. The small light, `Glint`, flashes once when the lid goes up, and that is as it should be.

Then run `Tests/t008_chest_look.py` and look at its two pictures: the chest shut, and open. Report: `work/T008/software_report_sw-chest-looks.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
