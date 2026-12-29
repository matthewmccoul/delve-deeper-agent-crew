piece: door-sleep

The lead's words, December 28, 2026: "make the doors sleep until something opens, closes or shakes them". Everything after this line is the Producer's.

One check is left from `work/T008/reviews/qa-door-sleep-2.md`: save and load. Mend check 3 of your own script `Tests/qa_door_sleep_2_test.py` in a copy, `Tests/qa_door_sleep_3_test.py`, and run only that check. Take the doors from the `DDFloorDoor` actors that are really in the level, not from the map file, and none beside a cell that holds an encounter.

1. An unlocked door, saved and loaded: open and passable.
2. A shut door, saved and loaded: shut, and it blocks the hero.
3. A plain door opened with E, saved and loaded: say what happens. If it loads shut, that is your finding F2. It is older than this change and does not count against it, but report it plainly with the line of code that decides it.
4. When all is still after the load, no floor door ticks.

Before the run, print the doors chosen and stop the script at once if one is missing. If that happens, you may mend it and run once more: two editor runs at most. Setup trouble is NOT RUN, never FAIL. Review: `work/T008/reviews/qa-door-sleep-3.md`. Asking never means stopping. We are smarter together. Stop limit: 1800 seconds. End with one line, `REVIEW: approve` or `REVIEW: reject - <why>`.
