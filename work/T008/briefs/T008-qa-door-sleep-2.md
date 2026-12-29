piece: door-sleep

The lead's words, December 28, 2026: "make the doors sleep until something opens, closes or shakes them". Everything after this line is the Producer's.

Your last run approved the change, and three checks were never reached because the hero died. Run only those three. Do not repeat what passed. Earlier request: the Systems Analyst's answer about keeping the hero alive is in `work/T008/fact_finding/qa-door-sleep-1-systems-analyst.md`: read it first. In short, never stand in or beside a cell that holds an encounter in `floor1_map_16.json`.

1. A locked door: pick or unlock it with the game's own action, then it opens, can be walked through, and sleeps again. A failed try does not shake a door in this game; that was the Producer's mistake in the first brief, so do not test for it.
2. A found hidden door (mark it found by hand if the search does not find it): it opens with E, the hero walks through, and it sleeps.
3. Save and load: an unlocked or broken door loads open and passable, and a shut one loads shut and blocks. Also open a plain door with E, save and load, and say only what happens: your finding F2 says it may load shut. That is older than this change, so it does not count against it.

If the hero dies, stop the script there and mark the rest NOT RUN. One editor run. Setup trouble is NOT RUN, never FAIL. Review: `work/T008/reviews/qa-door-sleep-2.md`. Asking never means stopping. We are smarter together. Stop limit: 2400 seconds. End with one line, `REVIEW: approve` or `REVIEW: reject - <why>`.
