# T008 minimap: why the known chest doesn't show on the big map

Version 1 · task T008-inquiry-systems-sw-map-marks-2-1 · author role: Development Systems Analyst · piece: minimap

**Inputs read:**
- the inquiry brief `work/T008/briefs/T008-inquiry-systems-sw-map-marks-2-1.md`
- `work/T008/briefs/T008-sw-map-marks-2.md`
- `work/T008/software_report_sw-map-marks-2.md`
- `DDMinimap.cpp` and `DDDemoDirector.cpp` (lines 333-344 and 1616-1629)
- the editor log `work/unreal_logs/shots/test_t008_minimap_test_20261227T013622Z/editor.log`
- `t008_minimap_result.txt` from the same folder
- the picture `Saved/Screenshots/T008/map_big.png`

**Evidence label:** STATIC (code, log and picture inspection) plus SIMULATED (the shape geometry). Nothing was executed by me.

## Summary
Yes, the chest is under the hero arrow. But the arrow is not too big. When `map_big.png` was taken, the hero was standing in the chest's own map square. The editor log puts the hero at X 5293.9, Y 486.1 at 01.37.32, which is cell 7,1. chest_01 at X 5300, Y 635 is also in cell 7,1. The code draws the arrow on top of anything in the hero's square, on purpose. So "Chests known: 1" is true and the chest is drawn, just covered. Shrinking `ArrowRadiusCells` would not fix it. The planned "two squares away, one square away" pictures would not show it either, because the arrow covers nothing in the next square. The real question is a design choice: what should the map show when the hero stands on a chest's square?

## What I noticed
- **The hero and the chest share a square (observed, STATIC).**
  - `editor.log`:
    - `DDChest_0 id=chest_01 pos=X=5300 Y=635`
    - the fog line `known=21 hero=7,1` and `DDEVENT chest_known chest_01`, both at 01.37.24
    - the hero holding at X 5293.9, Y 486.101 from 01.37.28 to 01.37.32, the moment the `map_big` screenshot was taken
  - The hero and the chests are put on the grid by the same rule: `round((pos - floor origin) / 800)` (`DDDemoDirector.cpp` 333-344 and 1616-1629).
  - Both round to cell 7,1: 5300/800 = 6.6 and 5293.9/800 = 6.6 both give 7; 635/800 = 0.79 and 486.1/800 = 0.61 both give 1.
  - The floor origin of about 0,0 is inferred from the earlier fog lines (`hero=7,0` at X 5600, Y 0, and `hero=7,2` at Y 1600). I did not read it off the floor actor itself.
- **The chest is drawn, then covered (observed, STATIC).**
  - In `Rebuild()`, the chest is drawn only if it passes the `IsKnown(Ch)` test. "Chests known" is counted with the same test (lines 788-793).
  - `DrawArrow` comes after the cached map shapes. Its comment says it "sits over a chest or the stairs in the same square".
- **The picture agrees (observed, STATIC, I looked at it).**
  - The arrow is in the square straight below the "Way up" sign, pointing up (yaw -90), and fills most of that square.
  - No gold shows anywhere on the big map or the small map.
- **One square away, the chest would show (SIMULATED).**
  - With its dark edge, the arrow reaches about 0.84 cell forward from the centre of its square. It pokes at most about 0.07 cell into the next square.
  - The gold chest parts sit within ±0.24 cell of their own square's centre.
  - So the arrow can only hide a chest in the hero's own square. Pointing straight up or down, it covers all of it.
- **The engineer read it right.**
  - Their numbers 1091 and 1124 are real hero Y positions, not the mesh actor names that happen to match them.
  - "The chest is half a cell north" is true in world units, but both points still round to the same square.
- **Things that work.** Every colour they measured matches. Fog clears as the hero walks, and the chest became "known" at the moment it should (`t008_minimap_result.txt`, 17 rows, all PASS).

## Patterns
The fog test walked the hero six steps north and happened to stop on the chest's square, and the picture was taken there. Inferred: this is the same lesson as the giant-chest note. A test step passed (fog cleared, chest known, count 1) while the picture showed something else. This time the code and the log explain the picture, so it is not a bug. It is a case nobody had asked for. A "beside the chest" picture was planned as the test, but the case that matters is "on the chest".

## Questions I asked
- *What is this actually measuring?* The count and the glyph come from the same test, so the count proved the chest was drawn. Only the draw order hid it.
- *What would change if we did the proposed fix?* Shrinking the arrow, as the engineer suggested, makes it harder to read on the small map and still covers a chest in the same square unless it becomes tiny. It answers the wrong question.
- *Is this redundant with something already decided?* The code comment shows the arrow-on-top order was chosen on purpose. Whether anyone has approved what the player sees in that case, I could not find.

## Questions for the developer
- When the hero stands in a chest's square (or the way up or down), should the big map still show the chest? Or is "you are here" enough, since the chest is right there in front of the player in the 3D view?

## Proposals
**PROPOSAL 1 (for the UI/UX Designer, then the user).** Pick one:
- **(a)** Keep it as it is. The arrow wins its square, and the chest shows again as soon as the hero steps away. This costs nothing.
- **(b)** Draw the chest over the arrow, or as a small gold outline peeking out from the arrow's edge.
- **(c)** Draw the arrow as an outline, or partly see-through, so whatever is under it shows.

Not recommended: shrinking `ArrowRadiusCells` on its own.

This is how the map looks to the player, not an engine fault. It needs no constraint or authority change, but it is the designer's choice, not the engineer's.

**PROPOSAL 2 (for the Producer's next brief).** Add a "same square" picture to item 4's beside-the-chest pictures: hero two squares away, one square away, and standing in chest_01's square (cell 7,1, for example X 5300, Y 500). The existing run already gives that third picture: `map_big.png` from the 01.36 run is exactly that case. Without it, a change of arrow can't be judged.

STATUS: done
OUTPUTS: none
ISSUES:
- UI/UX Designer: decide what the map shows when the hero is in a chest's or stairs' square (PROPOSAL 1). The user decides if they want a say.
- Producer: in the next sw-map-marks brief, keep `ArrowRadiusCells` unchanged until that choice is made, and add the "same square" picture (PROPOSAL 2). Pass on that the chest was correctly drawn and is not missing.
- Producer: the engineer could not find the reply of `T008-inquiry-systems-sendback-9`. I did not look for it.
- Unknown: the floor origin of about 0,0 was inferred from the hero's positions, not read off the floor actor.
