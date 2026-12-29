piece: door-sleep

The lead's words, December 28, 2026: "make the doors sleep until something opens, closes or shakes them". Everything after this line is the Producer's.

`ADDFloorDoor::Tick` (`Plugins\DelveDeeperContent\Source\DelveDeeperContent\Private\Core\ddfloor_doors.cpp`) runs in full on every frame for all the doors, shut or not: 2.44 ms of each frame for 82 doors (`work/T008/fact_finding/frame-time-doors.md`).

1. A door ticks only while it swings, shakes, or has been told to close and waits for someone in the opening. When it has nothing left to do, it finishes its last step (hinge at its final angle, blocker right for open or shut) and turns its own tick off.
2. Everything that changes a door wakes it: open, close, shake, and every other place that writes `bTargetOpen`, `Progress`, `ShakeAge`, `SwingSign` or `OpenAngle`, such as loading a save, a hidden door that is found, breaking and unlocking. Search the whole project for the callers, not only this file, and list them in the report.
3. A new door does its first tick, so that its hinge and blocker are set, and then sleeps.
4. A door behaves and looks as before. No game rule changes. Leave `ADDSceneDoor` and the other things that tick alone: this job is the floor doors only.

Project: `C:\src\a8_freeform_unreal\DelveDeeperTest`. This goes into a finished game: guard anything that is only in the editor. Build once. Then one editor run with `hero_in_dungeon()` and `stand_in_cell()` from `Tests/dd_moves.py`: count the doors that tick when all is still (0 is wanted), open a door with E, close it, and count again. Setup trouble is NOT RUN, never FAIL. The QA Tester does the full check after you, and the Producer measures the time. Report: `work/T008/software_report_sw-door-sleep.md`. When in doubt, lean on the fact-finders. Asking never means stopping. We are smarter together. Stop limit: 2400 seconds. End with STATUS, OUTPUTS and ISSUES.
