version: 0.1
task ID: T008 (label T008-ux-map-look-5)
piece: minimap
author role: development-ui-ux-designer
status: review, approve
inputs read: work/T008/briefs/T008-ux-map-look-5.md; work/T008/reviews/ux-map-2.md (my last review); work/T008/software_report_sw-map-marks-2.md (measured colours); work/T008/software_report_sw-map-marks-3.md and -4.md (chest-over-arrow choice, arrow 0.7, alpha and fog questions); work/T008/fact_finding/sw-map-marks-2.1-analyst.md (hero and chest share cell 7,1); work/inputs/style_guide.md (palette table, line 19 "map fog"); pictures map_small.png, map_big.png, map_big_beside_chest.png in /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/ (opened with Read; the folder could not be listed, sandbox); temporary notes for T008 (debug readout not judged; pictures are from 2026-12-27 runs, after the 10:10 chest fix, so they count; dungeon pictures, town daylight rules not applied)
evidence label: STATIC (three pictures looked at by eye). Colours: the engineer's measured values (sw-map-marks-2, section 2), not my eye. Contrast ratios: EXECUTED (python3, WCAG formula, on the measured hex values). Pixel sampling by me: NOT RUN.

## Verdict on the three items sent back

1. **Way down: pass.** The coral square is gone (sw-map-marks-2: ColDown removed). The key row reads "Way down" beside mirrored steps, widest at the top, the reverse of "Way up". Measured: Bone #D8CBB0 with the Pit black #14110F edge, the same as the way-up mark. Shape carries the meaning, so it reads without colour.
   - Not seen on the map itself: the way-down cell is not known in any of the three pictures. This is fine because the glyph is the way-up code mirrored, and the key shows it. QA can check it in a picture with the way down discovered (can wait).
2. **Panel: pass.** Measured: panel #2A211B (Deep umber), 2 px border #4A4540 (Dungeon stone), unknown ground #4A4540. That is exactly what I asked for.
   - Bone on Deep umber is 9.83:1. The words in the key (ColText, not measured, light by eye) read clearly at 1280x720 in both big-map pictures.
   - The map edge shows: fog against panel is only 1.66:1, but the floor-to-fog edge is 6.82:1 and the stone border frames the area.
3. **Chest beside the hero: pass.**
   - map_big_beside_chest.png: the gold chest is one square north of the arrow, fully visible, and the arrow tip points into it.
   - map_big.png: hero and chest share a square, and the chest is drawn over the arrow. The arrow's tip and both base corners still show, so you can still read which way the hero faces.
   - Small map (map_small.png and the small maps in the two big pictures): the chest is visible beside the arrow, or on its square.
   - "Chests known: 1" now matches what the player sees.

## Choices the brief asked me to confirm or change

- **Known chest drawn over the hero arrow (arrow back at 0.7): CONFIRMED.** Analyst option (b).
  - A known chest is something the player wants. The facing still reads from the arrow's tip and corners.
  - Old gold against Torch amber is only 1.06:1, so colour alone would not separate the two. The chest separates by its Pit black edge (7.84:1 on gold, 8.3:1 on amber) and its box shape. Keep that edge; never draw the chest without it.
  - The same rule should hold for the way up and the way down when the hero stands on them. Today those stay under the arrow, because they are in `Shapes`, not `ChestShapes`. That is can-wait: the player is standing on the stairs and sees them in the 3D view.
- **Big-map panel alpha 1.0: CONFIRMED.** An opaque panel gives the 9.83:1 text contrast without the 3D scene bleeding through. 0.92 bought nothing a player needs.
- **Small-map fog colour: CHANGE to Dungeon stone #4A4540, as can-wait.** The style guide's palette table (line 19) names Dungeon stone for "map fog". Today the small map uses Deep umber, so the two maps differ.
  - Cream rooms on Dungeon stone are 6.82:1, which is still clear.
  - When this is built, the engineer must check in a picture that the small map's frame edge (ColIron, not measured) still stands out against Dungeon stone. If it does not, add a 1 px Deep umber outline outside the frame.
  - This does not block approval. The small map reads well today.

## Can wait (a player can do without these for the demo)
- Way-down mark on the map itself: QA picture with the way down discovered.
- Way up and way down drawn over the arrow on a shared square, like chests.
- Small-map fog to Dungeon stone (above).
- Big map fit: in both big pictures the lowest corridor runs to the bottom edge of the map area (y about 593). With more of the floor known, check that the big map scales or pans to show every known square (QA picture after a longer walk). Not judged as a defect here, because I cannot tell from these pictures whether known squares are cut off.
- Carried from ux-map-2: marks on the small map are small, shut-door and doorway key icons look alike, door kinds, zoom and pan, traps once found, hidden rooms appear only on entry, secret doors, and the Help page picture with "N map".
- "Way down" word: still a PROPOSAL until the Narrative Designer confirms it.

## Testable criteria (for QA)
- Same square: hero on a known chest's square, big map open. The gold chest with its dark edge is visible, and the arrow's tip shows which way the hero faces. (Seen in map_big.png.)
- Beside: hero one square from a known chest. The chest is fully visible next to the arrow. (Seen in map_big_beside_chest.png.)
- Way down: with the way down discovered, the mirrored-steps mark shows on both maps and is named from the key in a greyscale picture.
- Regression: the panel, border and fog measure #2A211B, #4A4540 and #4A4540, and the key rows, the "N map" hint and the location line stay as they are.

REVIEW: approve

STATUS: built
OUTPUTS: work/T008/reviews/ux-map-3.md
ISSUES:
- Software Engineer (can wait, next time DDMinimap.cpp is touched): set the small-map fog to Dungeon stone #4A4540 and check the frame edge in a picture. Optionally draw the way up and way down over the arrow on a shared square, as chests now are.
- QA Tester: pictures of the way-down mark once discovered (both maps, plus a greyscale check), of the big map after a longer walk (is every known square shown?), and of the Help page with "N map". All NOT RUN here.
- Narrative Designer: confirm the key word "Way down" (PROPOSAL).
- Producer: the three pictures were opened by path; the folder could not be listed (sandbox), so I relied on the files the brief named.
- FACT-FINDERS: none needed for this review.
