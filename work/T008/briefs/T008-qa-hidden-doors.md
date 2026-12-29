piece: hidden-door

The secret doors now look like plain wall until they are found: `work/T008/software_report_sw-hidden-door-look.md`, the section "Round 2". e09 has been seen from the smelter hall and is good: plain stone before, a frame and a door after, blocked before, walked through after. Do not do that part again. What has not been seen is below.

Write one test and give it one run, in the editor window.

1. **The other side of e09,** before it is found: one picture from inside `new_room`, about 250 cm from the door, facing it. Plain wall?
2. **The five with a corridor:** e54, e57, e131, e133, e148 (places in `work/T008/design/floor.json`). For each, before it is found: one picture from each side it can be seen from, about 250 cm away, facing it, with a torch lit so it can be seen. Is it plain wall, with no frame, no hole, no stone standing out or sunk in, and no black gap? Then hold W at it: it must stop the hero. Then find it (the game's own find, by Search or Unlock, topped up as you need, or a logged call to the same find function if the rolls take too long), open it with E, and walk through to the other side. One picture of one of them after it is found.
3. **Save and load:** with e09 and at least two of the five found, save and load the way the game does (`Tests/dd_t008_saves.py` and `t008_sw_first_start_2_reload_test.py` show how; put the saves back as they were). After loading, the found ones show a frame and a door, and the ones not found still show plain wall.
4. **The ten-second walk** through two rooms with W held without a break, which was owed: aim the hero through the open door e02 at one go, with no steps in between.

Name each picture by the door and the side. A picture is looked at once; do not order more. If the run dies partway through a fault in your own script, one more run is allowed. The walls are full height; the 1/8 walls ended on December 21. Read the editor log. Review: `work/T008/reviews/qa-hidden-doors.md`, with a small table of the doors. When in doubt, lean on the fact-finders. Asking never means stopping. We are smarter together. Stop limit: 5400 seconds. End with STATUS, OUTPUTS, ISSUES, and one line `REVIEW: approve` or `REVIEW: reject - <why>`.
