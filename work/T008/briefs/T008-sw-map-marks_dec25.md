piece: minimap
The map works, and a player can't read its marks. The UI/UX Designer sent it back for that (`work/T008/reviews/ux-map.md`). The Development Systems Analyst read the code and corrected one thing: the yellow square is a chest the hero knows about, and not the hero.

The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`. This is a short job. Start changing files within your first few steps. Read only what is named here.

1. **The hero's arrow** (`DrawArrow` in `DDMinimap.cpp`, lines 497 to 512, used by both maps): a filled triangle in Torch amber from the palette in `work/inputs/style_guide.md`, with a dark edge, big enough to see at once on both maps. When a chest or the stairs share the hero's square, the arrow is drawn on top.
2. **Shapes, and not color alone.** The way up: a small set of steps or an arrow pointing up, in Bone with a dark edge, in place of the pale blue square. A known chest: a small chest shape in Old gold. A shut door: a bar with a line across it. An open doorway stays the pale bar. Colors from the same palette.
3. **A key on the big map**, under "Chests known", each mark beside its word: "You", "Way up", "Chest", "Doorway", "Shut door".
4. **The N key.** Add "N map" to the line of keys in `DDDemoHUD.cpp`, near line 543, and to the help or manual text if there is one.
5. **One rule for the name of the place.** The line at the top left says "Location: -" in most of a room, because it names a place only near the room's center (`DDDemoDirector.cpp`, lines 1482 to 1486). Let it use the map's rule, `PlaceName` in `DDMinimap.cpp`, lines 254 to 259, which names the whole room. Leave the rest of that box alone: it is the lead's.

It builds, EXIT=0. Run `Tests/t008_minimap_test.py` once and look at `map_small.png` and `map_big.png`. Copy them to `work/T008/assets/minimap/small_2.png` and `big_2.png`. Report: `work/T008/software_report_sw-map-marks.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
