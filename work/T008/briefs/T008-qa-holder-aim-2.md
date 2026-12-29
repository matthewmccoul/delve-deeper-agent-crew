piece: holder-aim

From the Producer, December 27, 2026. A wall torch holder's aim point has been moved onto the bracket the player sees (`work/T008/software_report_sw-holder-aim-2.md`; why: `work/T008/fact_finding/sw-holder-aim-1-systems-analyst.md`). If that report says it was not built, end at once with `REVIEW: reject - not built`.

One editor run with `hero_in_dungeon()` and `stand_in_cell()` from `Tests/dd_moves.py`. Put a hero with a torch in the pack in front of an empty wall holder, as close as the wall allows, at 90 cm and at 140 cm. At each, put the dot on the bracket that can be seen and log whether the prompt reads "E  Put a torch here". From 90 cm, press E as a player does, check that the torch burns in the holder, press E again and check that it is back in the pack. Take a picture with the dot on the bracket and look at it: the dot must really be on the bracket, not on bare wall.

Setup trouble is NOT RUN, never FAIL. Say in plain words how far up the player has to look. Review: `work/T008/reviews/qa-holder-aim.md`. When in doubt, lean on the fact-finders. Asking never means stopping. We are smarter together. End with one line, `REVIEW: approve` or `REVIEW: reject - <why>`.
