piece: minimap
Look once at the small map and the big map (key N) in the mine, as the player sees them: `work/T008/assets/minimap/small_1555.png` and `big_1556.png`. Judge them against the GDD's words on the map and `work/inputs/style_guide.md`.

What works already, from the test of 3:56 PM on December 25: only squares the hero has seen are drawn, the map grows while the hero walks, it survives a save and a load, and a second hero in the same game sees the same map. In the big picture the hero stands on the yellow square and looks up the page, and the arrow points the right way. Blue is the way up to town, brown is a door that is shut, and the debug box at the upper left belongs to the lead and is not judged.

This is a rough demo. Say what must change before it stays in, and what can wait. For example: can a player tell what the yellow square, the blue square and the pale bars mean, and is the arrow easy to see?

Write your findings to `work/T008/reviews/ux-map.md`. End with one line: `REVIEW: approve` or `REVIEW: reject - why`.
