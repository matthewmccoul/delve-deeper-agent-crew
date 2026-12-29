piece: chests
A very short job: see the newest chests in the game, shut and open. The game code is built already (`work/T008/software_report_sw-chest-new-tops.md`).

The look test, `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_chest_look.py`, pressed E at grass. It starts the hero in town, moves them to chest_01's place in the mine, and never goes down into the mine. Both pictures show town grass. The Development Systems Analyst's answer, with the Producer's note at its top, is `work/T008/fact_finding/sw-chest-new-tops.1-analyst.md`.

1. In the script, go down first, with `yield from m.go_down()` (`dd_moves.py`, line 819). Then stand about 150 cm from chest_01, facing it, with the camera down enough that the whole chest is in the picture.
2. Before the first press, write a row with what the hero has in focus. If it is not the chest, the row is FAIL and names what it is.
3. After the press, the row "chest opened" passes only if the log has `DDEVENT chest_hoard_hold` for that chest, or the store says that it is open. A saved picture is not proof.
4. Take three pictures: `chest_look_shut.png`, `chest_look_open.png` while the gold still shows, and `chest_look_empty.png` about five seconds later.

If the chest is in focus and still does not open, that is a fault in the game: find it and mend it. If it opens, change no game code.

Report: `work/T008/software_report_sw-chest-open.md`. Say what the pictures show, in a sentence each.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
