piece: search-and-traps
See that locks and stuck doors work in the game. The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. The code is built already; this job plays it.

Write one short test, `Tests/t008_locks_test.py`, with the moves in `Tests/dd_moves.py` (read `temp_notes/t008-test-scripts.md` first; `Tests/t008_disarm_test.py` is a good model). Four rows are enough:
1. A warrior at a locked chest is told he has not been trained to pick locks, and the chest stays shut.
2. A thief at the same chest tries until it opens. A failed try can be repeated.
3. The same two at a locked door.
4. A stuck door is forced: a failed try can be repeated, and it opens in the end.

Mend a small fault if you find one. Report a larger one with the line where it goes wrong. Run the test once after your last edit. Write the report to `work/T008/software_report_sw-locks.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
