piece: whole-game

**A dropped item must land at the hero's feet, and the map must show it.** The map marks job (`/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/software_report_sw-map-marks.md`) found that `UDDGameStore::DropItem` (`DDGameStore_Play.cpp` 883-918) uses `Character->Position`. Free movement does not update that, so the pile lands where the hero was last recorded, often the dungeon doorway. The Drop button on the Pack page (`DDMenuPack.cpp` 611-624) calls the same function, so a player meets this.

The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`.

1. **Mend `DropItem`.** For the active hero, use where the live pawn stands, as the dungeon rest does (`DDGameStore_World.cpp` 540-548). Mind the height: `DDDemoGameMode.cpp` 458 takes 100 off the pawn's height to get the feet. The pile must lie on the floor, where it can be seen and taken.
2. **Prove it and the map marks in one run.** Mend `Tests/t008_sw_mapmarks_test.py`: search until trap_pit_01 is noticed and still armed, step to the next cell, drop a torch, and take a picture of the small map and of the large map with BOTH marks on. Then deal with the trap and take the torch back, and take both pictures again with both marks gone. Look at the pictures.
3. **Say which way the trap went.** Read IsTrapDisarmed and IsTrapSprung after E. The last run called it a disarm, but the text on the screen said the floor dropped away. A failed disarm springs the trap by rule (`/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/design/decisions-rules.md` section 1), so either is right; the report should name the true one. The mark goes away in both cases.

Two other engineers are at work: sw-small-gaps (secret door XP, chests, Help page) and sw-secret-magic (the Unlock spell). Change only `DropItem` in `DDGameStore_Play.cpp`, by a small edit and never by writing the whole file again. If the build fails in a file that is not yours, wait a little and build again. `unreal_test.sh` waits its own turn. If the test needs a second run for a fault of its own, make it and say so.

Write `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/software_report_sw-drop-feet.md`, at most 20 lines, and end with the STATUS line. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
