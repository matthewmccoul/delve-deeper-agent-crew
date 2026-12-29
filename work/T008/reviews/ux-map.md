version: 0.1
task ID: T008 (label T008-ux-map-look)
piece: minimap
author role: development-ui-ux-designer
status: review, reject for the current look (rough demo; the fixes are small)
inputs read: work/T008/briefs/T008-ux-map-look.md; work/T008/assets/minimap/small_1555.png; work/T008/assets/minimap/big_1556.png; work/inputs/style_guide.md (sections 1, 3, 7, 10); work/inputs/references/information_rules.md (I4); work/T003/specs/ui-shell.md (section 2, minimap rule for hidden rooms); 08_Final_GDD_Extracted.txt (HUD and map; Dungeon view; "exploration clears minimap fog")
evidence label: STATIC (two screenshots, inspected by eye) and STATIC (spec text). Colour readings are by eye, not measured from pixels: NOT RUN - pixel sampling (no image tool in this run). Treat hex-level claims as estimates.
debug box: not judged (lead's, per the T008 debug note and the brief). The "Demo: Floor 1..." banner was not judged either.

## What works
- Fog works as the GDD asks: only the seen rooms and walls are drawn, and the unseen area is a flat grey. This matches "expandable minimap with fog of war" and the ui-shell rule that walls show only where seen (I4).
- The big map has a title, the room name ("Entry hall"), a way-out line ("Way up: Mine mouth from town") and a count ("Chests known: 1"). These tell the player where they are and what the map holds. Good.
- The big map has room in its side panel (right, about 250 px empty) for a key. Nothing needs redesign to add one.
- The small map sits in the top-right corner away from the HUD text and keeps the Day and gold readout clear.

## Can a player tell what the marks mean?
| Mark | What the screen shows | Readable without a key? |
|---|---|---|
| Yellow square (you) | A pale yellow square with thin white lines above it (big map). Small map: a small yellow dot, no direction. | Partly. Most players will guess "me", but nothing says so. The yellow reads as lemon, not the Torch amber of the palette (estimate). |
| Arrow / facing | Thin white lines fanning up from the yellow square. They look like a splayed cone or a star, not an arrowhead. They sit on the cream room tiles. | No. White on near-white cream has almost no contrast, and the shape does not say "this way". Small map shows no facing at all. |
| Blue square (way up) | A large pale sky-blue block at the top of the entry hall (big map) and a small light-blue block on the small map. | Partly. The side text "Way up: Mine mouth from town" names the exit, but the blue square is not tied to that line by any label or icon. Colour is the only cue. The blue is pastel and outside the palette (P5, estimate). |
| Brown squares (shut door) | Two brown tiles, one at the top-right wall and one at bottom-left, sitting in the wall line. | Partly. The brown matches the dungeon wall colour, so a door can be lost in the wall. No legend. Only shut doors are shown; open doors, locked and stuck doors are not told apart (not a GDD requirement; can wait). |
| Pale bars | Cream bars set across the dark wall lines at regular spacing, in both the big and small maps. | No. Their meaning cannot be read from the picture. They could be openings, torches or a seen-wall marker, and nothing says which. A player cannot use them. |
| Dark lines | Walls of seen rooms. | Yes. |

## Must change before it stays in
1. **Add a key to the big map** (side panel, under "Chests known"). Three lines are enough: yellow = you (and the way you face), blue = way up to town, brown = shut door. Say what the pale bars are, or remove them if they are not meant for the player. Wording goes to the Narrative Designer; the key is not written here.
2. **Make the facing arrow readable.** Draw a solid chevron or triangle in a colour that is not cream (for example Torch amber on a Deep umber or Pit black backing, or a Bone outline with a dark edge), and make it larger than the thin lines now. Give the small map a facing mark too, so the player can tell the way they face without opening the big map.
3. **Do not use colour alone for the way up and the doors.** Give the blue exit a glyph (for example a stair or up-arrow icon) and give doors a door glyph, so the marks read in grey or to a colour-blind player. Keep the exit colour inside the palette (P5): the pastel blue should go; Torch amber is reserved for selection and the hero (P3), so pick something else, such as Old gold for exits, with a note in the Narrative/UI spec.
4. **Add "N map" to the control hint line.** The hint line at the top-left lists WASD, mouse look, space, E, Q, R and T, but not N. A player who does not know the key cannot open the big map. Also add it to the Help menu/manual (GDD: the manual teaches the game).
5. **Location line under the big map.** The top-left line reads "Location: -" while the big map is open, but "Mine mouth from town" in normal view. The map should show the same location name, or the line should hide cleanly. Software Engineer to check; it may be a stale value.

## Can wait (not a blocker for the demo)
- Contrast of the map text (Bone-grey on the grey panel) looks low (estimate about 3:1). Check with the palette rule T4 when the panel colour is set: the panel should be Deep umber, and the fog should be Dungeon stone (style guide section 1 and section 4 table), not the lighter grey seen now. The fog and the frame are the same grey, so the frame edge is hard to see. A darker fog or a hatch would make the edge clear.
- Chest markers. "Chests known: 1" is a count only. A small chest glyph at the known chest's position would help the player go and get it. It is only for chests already seen, so it does not leak hidden loot (I4). Can wait if the count is what is built.
- Open versus shut versus locked/stuck doors on the map: not in the GDD's map text. Later.
- Zoom and pan of the big map: not asked for. Later.
- Trap indicators on the map: only once found (I4). Not yet in the picture; check when traps show.
- Hidden rooms: not shown until found (ui-shell section 2, CD-62). Nothing in these two pictures tests that; a later check should walk into a hidden room and confirm it is drawn on entry and not before.

## Note on the picture date
Both pictures are from the 3:56 PM test on December 25, after the 10:10 AM chest fix (T008 giant-chests note). The chest size is correct in the map context; no chest is drawn on the map itself.

## Testable criteria for the fixes
- Big map shows a key with the three marks and the pale-bar meaning in the side panel. Pass: a tester who has not seen the game names all three marks correctly.
- Arrow is a solid shape that stands out from cream tiles at 1080p. Pass: the tester names the facing direction from the screenshot in under two seconds.
- N opens and closes the big map, and the hint line and manual both show N.
- Location line matches the normal-view location while the map is open.

REVIEW: reject - the map's yellow, blue and pale-bar marks have no key, the white facing arrow is nearly invisible on the cream tiles, and the way-up exit and doors rely on colour alone; the fixes are small, so this can return fast.

OUTPUTS: work/T008/reviews/ux-map.md
ISSUES:
- Lead / Software Engineer: add the key to the big map, make the facing arrow solid and readable, add the facing mark to the small map, and fix the "Location: -" line while the map is open.
- Narrative Designer: key wording for yellow, blue, brown and the pale bars (text not written here).
- UI/UX Designer (me, next pass): palette check of the panel, fog and exit colours once the Software Engineer has the values; I did not measure pixels (NOT RUN - pixel sampling).
- Systems Designer / World Designer: say what the pale bars are (openings, torches or a seen-wall marker), so the key can be written.
- Producer: the hint line is missing N; add it to the control hint and manual.
