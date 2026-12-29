# curator-races-8.1: inner clothes poking through outer clothes, open coat slits, cuff holes

## Answer

Nobody found an industry recipe for this exact case. The sources that exist point one way for a script without Blender. The simplest and safest step is to hide the body skin that the outer garment covers, using a list of covered faces, and to leave a margin of skin at the cuff and collar edges. Our build already does this (see below). Pushing a layer out along its normals is common but, per forum reports, fails at joints and in poses. Cloth-solver and deformer fixes need simulated cloth or a deformer graph, so they are a rebuild, not a patch. Slit-versus-export and cuff-hole distance rules were not found in any source.

## Findings (known, with sources)

- MakeHuman's own guidance: skin pokes through tight clothes when the body is morphed or posed. For non-transparent tight clothes, the doc recommends delete-groups so no skin intersects the garment. Deleted vertices stay in the file for collision. Skirts need a helper mesh. Source: https://static.makehumancommunity.org/assets/creatingassets/makeclothes/makeclothes_deletegroups.html (read by n1 and n2).
- A vertex belongs in the Delete group only if every face touching it is covered, since deleting a vertex deletes its faces. Source: MakeClothes overview, search snippet only, not read (n2).
- Forum evidence (not official): offsetting cloth along a fixed axis did not push it off the body; offsetting along vertex normals was suggested. Source: https://forums.unrealengine.com/t/clothes-mesh-overlapping-how-to-solve-4-26/273467 (UE 4.26, Jan 2022). A deformer or morph-driven offset works on some versions only: https://forums.unrealengine.com/t/using-deformer-graphs-to-achieve-cloth-simulation-on-meshes-with-morph-targets/1773590 (n3).
- Epic Geometry Script has Weld Edges, Snap Boundaries and Fill Holes. Weld Edges closes open boundary "cracks." Snap Boundaries moves open-edge vertices onto the nearest boundary within a tolerance. Source: Epic MeshRepair function list, UE 5.9 docs (n1). These pages say 5.9, not 5.8, so check them.
- An edge-weld fault was reported on a forum for UE 5.7. Source: https://forums.unrealengine.com/t/geometry-script-edge-welding-no-longer-works-in-5-7/2707621 (not official, n1).
- Our build (`work/T008/assets/races/build_races.py`): `shirt_clearance` (lines 791–821) pushes body skin out along normals to 1 cm under the cloth. `remove_covered_body` (lines 870–906) deletes body triangles within 3.5 cm of cloth, keeps anything within 4 cm of a hem, collar or cuff edge, and keeps the neck, head, forearms and hands (joints 5, 6, 9, 10, 13, 14). Below the trouser top +8 cm, skin is hidden with no distance test (n4).
- Seams: `close_shirt_seams` closes facing open-edge pairs within 4 mm (`SEAM_GAP`, line 1188). On the elf coat, only the placket band |x| < 0.10, 0.90 < y < 1.44 closes (`COAT_PLACKET`, line 1195). Collar, cuffs and hem stay open by design (n4).
- The shirt (`clothes_1.glb`) has 2,598 exact open edges in the T007 source (build_races.py lines 1184–1185). The run 8 reply gives the human shirt 1,900 to 938 after weld, the dwarf 943, the elf shirt 2,598 unchanged, and the elf coat 3,624 after weld with no before-figure (n4, log T008-curator-races-8).
- Garment origin: `work/T007/assets/_build/build_t007.py` lines 6–8 say the body comes from a MakeHuman build (CC0 base mesh and targets), and the garments come from `dress.py`, "own procedural work." So the coat and shirt are not MakeHuman community garments. The brief calls them community garments, and that label is wrong per this file (n4 is right; n1 and n2 did not check this).

## Where the notes disagreed

- Garment origin: the brief says MakeHuman community; build_t007.py says own procedural work. The source wins.
- delete_verts: n4 found `delete_verts` lists in downloaded T006 `.mhclo` files (e.g. `work/T006/.../mindfront_knitted_sweater_01.mhclo:1374`). Those are third-party files, not our garments. No delete list was found for the T007 shirt or coat, and `build_races.py` has no delete_verts use. n1 says the official term is "Delete" group, not delete_verts. Both can be true.
- Weld reliability: n1 cites a forum report that edge welding broke in 5.7. The run 8 numbers suggest the weld reduced open edges on the human and dwarf shirts but gave no before-figure for the coat. Whether it worked is not shown.

## Not found

- Any source on telling deliberate design slits from export splits, or on welding only the second kind. Our code uses position alone (n4).
- Any source on how far from a cuff edge to leave skin alone. The only figures are our own 4 cm margin and 3.5 cm deletion distance, which are our choices, not industry numbers.
- Why the elf hand has holes at the cuff. The hand and forearm joints are kept, so the deletion rule as written does not explain it (n4). Not shown.
- The reviewers' view of the elf placket (not in the files read).
- Whether any fix works without Blender on our static meshes. None was tested.

## Unsure (our reasoning, not stated by any source)

- The elf coat's open slits may be design or export. The file gives no answer, and the coat's open edges may be what the placket closure missed.
- Hiding covered skin with a face list is probably safest, since it removes skin rather than moving cloth. The risk is holes wherever the cover ends short of the cuff.
