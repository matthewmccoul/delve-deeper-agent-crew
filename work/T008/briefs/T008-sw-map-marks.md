piece: whole-game

The GDD's list of what a player sees has "Visible loot, chest, and trap indicators". The map marks chests (`DDMinimap.cpp`, `SetChests` near 382) and nothing else of these. Add two marks, on the small map and the big one, and in the map's key:

1. **A found trap:** a plate the hero has noticed, while it can still go off. Gone when it is disarmed or sprung. A plate nobody has noticed must never show.
2. **Loot on the ground:** a pile that is there to be taken, in a place the hero has already uncovered. Gone when taken.

Use shapes and colours from the map's own set, plain and easy to tell apart. After a reload the marks show what the game remembers.

And one mend while you are there: the puzzle's two places share a square with their rooms (5,2 and 6,4), and the map then names the square after the puzzle and not after the room (near 297-310). Let the room keep its name.

Your file is `DDMinimap.*`, with small reads from `DDTraps` and `DDLoot`. Leave `DDGameStore_World.cpp`, `DDDemoDirector.cpp` and `DDDemoHUD.cpp` alone: others are in them. If you need a line there, say which in your report.

One build, one run: notice a plate, drop an item, and take one picture of the small map and one of the big map with both marks; then disarm or spring the plate and take the item, and log that both marks are gone. Eight lines at most in `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/software_report_sw-map-marks.md`. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. `unreal_test.sh` waits its own turn. Other engineers are building in the same tree: stay in your files, save whole edits at once, and if a build fails in a file that is not yours, wait a few minutes and build again. To make a hero on the creation page: a name, an alignment, the class's main stat to 12, the class, Begin. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
