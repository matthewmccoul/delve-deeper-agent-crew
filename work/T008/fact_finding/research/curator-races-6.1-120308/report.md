# Report: hip skin beside the trousers (Human, Dwarf), curator-races-6

## Answer

- The documented standard method is MakeHuman's body-side **Delete vertex group**. Vertices hidden by a garment go in the group, and MakeClothes deletes them when the clothing is applied. I confirmed this on the MakeClothes page.
- Our own build already uses a version of this, but by distance: a body vertex within 3.5 cm of a cloth vertex is hidden. Skin that sits further out is never hidden, so the hip wedges are not covered.
- No source says whether extending the trouser top is the usual fix. The team's own reply suggests it (see below), but that is the reply's opinion, not a source.
- Nothing in the files says which of two causes applies (see Unsure).

## Findings (verified by me)

- The reply (agent_design/tests/logs/T008-curator-races-6__20261225T165001Z.json, "result" field) says the hip wedges match skin (about 114,48,14; arm 124,54,16), lie outside the cloth beyond the 3.5 cm rule, and suggests "pull hip skin in under the trousers, or extend the trouser top". Status: needs-revision.
- build_races.py, lines 828-830: HIDDEN_KEEP_JOINTS (neck, head, forearms, hands), COVER_DIST = 0.035, EDGE_KEEP = 0.04.
- build_races.py, lines 885-887 and 887: COVER_DIST is measured to the nearest cloth vertex, not to the surface. Any body vertex within 4 cm of a hem, collar or cuff edge is kept, by design.
- build_races.py, lines 840-854: for Human and Dwarf, all clothes_1 pieces count as cover (trousers included). The shirt is cut at the trouser top.
- build_races.py, lines 904 and 1069-1080, 1148-1150: TROUSER_TOP = 1.064; the shirt hem is cut at the trouser top for Human and Dwarf. The Elf has no trousers or boots (lines 842-843, 1152-1156).
- MakeClothes "clothes.html" (fetched with WebFetch): the Delete group; "Don't assign a vertex to the Delete group unless all faces containing it are hidden"; clothing must be all quads; Show ZDepth sets the stacking order. The page does not use the phrase "Hide Faces Under Clothes".
- MakeClothes "makeclothes_deletegroups.html" (WebFetch): "use delete-groups if you create non-transparent tight clothes"; deleted vertices "are not lost". No publication date on the page.
- Game code (DDBodies.cpp, lines 89-95, per note n3): applies tints only. No geometry hiding found.

## Where the notes disagreed

- **Main fix.** n3 calls topology-based face deletion the main alternative. n1 and n2 call the MakeHuman Delete group the closest documented match. These are the same family of method. n2 thinks extending the trouser top is simpler; n1 says the same, with no source.
- **Attribution.** n2 credits the "warning about faces containing a vertex" to the Delete-groups page. It is on clothes.html, not there.
- **Claims I could not confirm.** n2's "each clothing vertex must belong to exactly one group" and "crevice selection is hit-or-miss" are not on either page I fetched. n1's "Hide Faces Under Clothes" option is not on clothes.html. I dropped all three.
- **Snippets not opened.** The Unreal forum, Godot forum, Fab, Renderosity and ClipFix items (n1-n3) are search snippets or vendor claims. I did not use them.

## Not found

- Any MakeHuman or glTF guidance on pulling skin under a trouser top in a glTF body.
- Any Epic or Khronos guidance on extending a trouser top.
- Any file that lists which hip vertices sit outside the cloth, or their distances. The build logs only a count.
- The brief (T008-curator-races-6.md) and the GDD were not re-checked by me. n3 reports the brief names no method and the GDD does not mention trousers or cloth geometry.

## Unsure (my reasoning, not from a source)

- Two causes fit the code. (a) The hip wedges are more than 3.5 cm from the nearest cloth vertex, because the cloth is sparse or narrower than the hip. (b) The wedges sit within 4 cm of the trouser-top edge, which EDGE_KEEP exempts on purpose. Cause (b) would be fixed by extending the trouser top. Cause (a) would be fixed by a wider cover rule or a Delete-group style hide.
- A cheap check: in build_races.py, for each hip vertex, log its distance to the nearest cloth vertex and to the nearest cloth edge. Flag those with cloth distance above 0.035 and edge distance below 0.04 (n3's proposal). I have not run it.
- A 3.5 cm distance rule cannot catch a lip at the hem (n3). A ray or visibility test would be more reliable, but I have no source for that either.
