version: 0.1
task ID: T008 (label T008-ux-map-look-2)
piece: minimap
author role: development-ui-ux-designer
status: review, reject for two small fixes (way-down mark, map panel colour); plus one check (known chest under the hero arrow)
inputs read: work/T008/briefs/T008-ux-map-look-2.md; work/T008/reviews/ux-map.md (my first review); work/T008/software_report_sw-map-marks.md; work/T008/assets/minimap/big_2.png; work/T008/assets/minimap/small_2.png; work/inputs/style_guide.md (sections 1, 2, 3: P1 to P5, T4, U1, U2); work/T003/specs/ui-shell.md (minimap rule, CD-62); words.json (ui.help.keys, checked as JSON); temporary notes in force for T008 (debug readout not judged; giant-chest fix, so these pictures count as taken after the 10:10 AM fix; walls note)
evidence label: STATIC (both pictures looked at by eye; no zoom, no pixel sampling: NOT RUN - pixel sampling). Contrast ratios are computed from palette hex values and an estimated panel colour (SIMULATED for the panel colour). JSON validity of words.json: EXECUTED (python3 -I -m json.tool, parsed without error).

## What works now
- Hero arrow: a filled amber triangle with a dark edge, pointing up on the big map (the way the hero faces). Clearly readable on cream tiles, on both maps. The small map's arrow is the one mark a player can read without opening the big map. Pass.
  - Amber is the hero's selection colour (GDD: the controlled adventurer is clearly identified; style guide P3 allows selection and focus). Accepted.
- Way up: three outlined Bone steps at the top of the entry hall, and the same shape in the key. Readable, not colour alone. Pass.
- Key on the big map: five rows (You, Way up, Chest, Doorway, Shut door), each mark beside its word, all fitting in the side panel. Pass. The words are the Producer's and stay as written.
- Pale doorway bars and the dark shut-door box with a Bone line are different enough at 1080p on the big map. Pass (see can-wait for the key icons).
- "N map" is in the status line (small_2 shows "... T torch  N map") and in `ui.help.keys` in words.json. words.json parses as JSON. The help page itself was not opened in a picture: NOT RUN.
- Location line: the normal view in small_2 reads "Location: Mine mouth from town" at the doorway, and the big map's top-left line reads "Location: Entry hall" in the room the big map names "Entry hall". This matches. My first-review item 5 is fixed. Pass.
- Fog: unseen area is a flat grey, seen rooms and walls are drawn. Fog works. Pass.

## Must change before it stays in
1. **Way down: replace the coral square.** Coral is not in the style guide palette (P5, P1 to P2 apply) and it relies on colour alone. PROPOSAL, for the software engineer to build:
   - Shape: the same three outlined steps as the way-up mark, but mirrored: widest at the top, narrowing downward (the way-up mark is widest at the bottom). Same size, same Bone outline (#D8CBB0) with the Pit black edge (#14110F) the way-up mark uses. Shape carries the meaning; colour is the same as the way up, so the pair reads together.
   - Key row: a Bone mirrored-steps icon beside the word **"Way down"** (PROPOSAL: the Narrative Designer confirms or writes the word; "Way down" is chosen to pair with the existing "Way up" line and "Mine mouth from town" wording).
   - Do not use Old gold (reserved for currency and loot, style guide table) and do not use Torch amber (P3).
   - Test: the way-down mark is named from the key without colour: shape alone is enough.
2. **Big map panel and fog colour (T4 and U1).** The side panel behind the key and text is a mid grey-brown (estimate, by eye: about #756E60). Bone text on that grey is about 3.2:1 (computed from the estimate), below what T4 asks for body text. Bone on Deep umber (#2A211B) is about 9.9:1 (computed from the palette). Fix:
   - Panel fill: Deep umber #2A211B, with the 2 px Dungeon stone #4A4540 border (U1).
   - Fog inside the map: Dungeon stone #4A4540 (style guide table: "map fog"), so the fog and the panel differ and the map edge is visible.
   - This is the one value in the earlier review that I had put in "can wait"; it moves to must because the text cannot be read at 1080p as it stands.
3. **Check the known chest on the big map.** "Chests known: 1" is shown and the small map shows a chest one square below the hero (small_2, under the arrow). On big_2 I cannot see a chest mark anywhere; the square below the hero's arrow is where it should be, and the arrow is drawn on top. If the arrow covers it, a known chest next to the hero is hidden on the big map, which breaks "chests known" and the way to get it. Fix if confirmed: draw the arrow smaller, or outline it so a chest on the same or next square still shows. Software Engineer to check on the next run; I did not measure pixels.

## Can wait (not a blocker for the demo)
- Small map marks other than the arrow (way-up steps, chest, doorway bars) are only a few pixels on the small map, and the rooms are pale blobs. A player can read the arrow; the rest is hard to name without opening the big map. Later: a larger small map or a 6 px minimum for marks.
- Shut door and doorway icons are close in the key at this size (a dark box with a pale line versus a pale bar). Distinguishable on the big map; revisit when open, locked and stuck doors are added.
- Open, locked and stuck doors on the map: not in the GDD map text. Later.
- Zoom and pan of the big map: not asked for. Later.
- Trap indicators on the map: only once found (I4). Not in these pictures.
- Hidden rooms: not shown until found (ui-shell CD-62). These two pictures do not test it; a later check should walk into a hidden room and confirm it appears on entry and not before.
- Secret doors on the maps: not covered by the test; judge in a later picture.
- Help page: check the page itself in a picture to confirm "N map" shows where players look (manual teaches the game). Can wait for the next QA pass.

## Testable criteria for the fixes
- Way-down mark: a tester who has not seen the game names "way down" from the mirrored steps and the key, with the colour removed (greyscale screenshot). Pass: correct in under two seconds.
- Panel: the key and text on the big map read at 1080p; the map edge is visible against the outside of the frame. Pass: panel is Deep umber, fog is Dungeon stone, in the picture.
- Known chest: a chest on the hero's square or next to it is visible on the big map beside the arrow. Pass: a picture of a room with a known chest next to the hero shows the chest mark.
- Regression: the arrow, way-up steps, key rows, "N map" hint and location line stay as they are in big_2 and small_2.

## Evidence notes
- The two pictures (small_2.png, big_2.png) were taken after the 10:10 AM chest fix, so they count. They are dungeon pictures; the town daylight rules do not apply.
- The copies in work/T008/assets/minimap/ exist (small_2.png 1,237,937 bytes; big_2.png 588,579 bytes, both dated after the software report). I could not compare them byte for byte with the source in the DelveDeeperTest project: the Producer's check against the source still stands.

REVIEW: reject - the way-down mark is still off-palette coral and colour-only, the big map's panel is too light for Bone text (about 3:1 by estimate, against T4), and a known chest may be hidden under the hero's arrow; each fix is small.

STATUS: needs-revision
OUTPUTS: work/T008/reviews/ux-map-2.md
ISSUES:
- Software Engineer: build the way-down mark (mirrored Bone steps, same outline as way up), key row "Way down"; set the big map panel to Deep umber with a Dungeon stone border and the fog to Dungeon stone; check that a known chest next to the hero shows on the big map beside the arrow, and shrink or outline the arrow if it covers it.
- Narrative Designer: confirm or write the key word "Way down" (PROPOSAL here; the words are not written in this review).
- Producer: the copies of big_2.png and small_2.png exist, but the byte-for-byte check against the DelveDeeperTest source is still open (I could not read the source; sandbox).
- QA Tester: picture check of the known chest next to the hero, and of the Help page with "N map" (both NOT RUN here).
- UI/UX Designer (me, next pass): palette check of the way-down mark and the panel once the values are in; I did not measure pixels (NOT RUN - pixel sampling).
FACT-FINDERS: none needed for this review.
