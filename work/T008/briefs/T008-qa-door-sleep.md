piece: door-sleep

The lead's words, December 28, 2026: "make the doors sleep until something opens, closes or shakes them". Everything after this line is the Producer's.

The Software Engineer's report is `work/T008/software_report_sw-door-sleep.md`. If it says the change was not built, end at once with `REVIEW: reject - not built`.

One editor run, with `hero_in_dungeon()` and `stand_in_cell()` from `Tests/dd_moves.py`. Check that a sleeping door still wakes every time it should, with the game's own actions where you can:
1. A plain door: E opens it, it swings all the way and the hero walks through; E closes it, it shuts all the way and blocks again.
2. Told to close with the hero in the opening: it waits, and closes once the hero steps out.
3. A locked or stuck door that is tried and fails: it shakes and comes back to rest.
4. A hidden door that is found: it shows, opens and can be walked through.
5. Save with one door open, load: it is open and passable, and a shut one is shut and blocks.
6. After each of these, once all is still, no floor door ticks.

Setup trouble is NOT RUN, never FAIL. Take a picture of an open door and of a shut one, and look at them. Review: `work/T008/reviews/qa-door-sleep.md`. When in doubt, lean on the fact-finders. Asking never means stopping. We are smarter together. End with one line, `REVIEW: approve` or `REVIEW: reject - <why>`.
