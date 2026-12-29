Run folder: C:/src/Rep-One/fact_finders/reader_squad/runs/2026-12-27_10-11-PM_ET
2 readers assigned, 2 reader runs, $0.0467, 185 seconds
Biggest step, in tokens: Manager 40933, reader run 1 24646, reader run 2 39238

**Job: what is the T006_DungeonLayout StaticMeshComponent_2 at y 1382 in the entry hall?**
Asked by the QA tester after job qa-hidden-doors-2 ended, Dec 27, 10:10 PM ET. Lines marked (R) come from a reader's report and I did not reopen them.

**Answer in brief**
Most likely, the blocker is the grey box that the layout code builds for the solid piece `entry_hall_shelf_2` in `dungeon_layout.json`, because no model for that piece was found. Nothing read proves this. The QA review names the component but gives no mesh, scale or collision setting. It also does not show that the object cuts the main route. The review tested only one straight walk up the middle of the hall, and the hall appears to be about 800 cm wide against a 100 cm piece.

**Known, and from where**
- **The hit** (`work/T008/reviews/qa-hidden-doors.md`, Item 4, lines 134–145). From (5600, 1348, 100) facing +Y, six visibility and camera line traces and one capsule trace all hit actor `DDSceneLayout_0` (label "T006_DungeonLayout", class DDSceneLayout, at 0,0,0), component `StaticMeshComponent_2`, at y 1382, 34 cm ahead (lines 135–139).
- **The picture** (line 140) shows a flat orange-brown, rock-textured face. The HUD reads "Location: Entry hall." The hit is not the far wall (about y 2000) and not a door (lines 141–142).
- **The first walk** (line 42) stopped at 1348 and was guessed to be the far wall. Item 4 shows that guess was wrong.
- **The review's claims.** Issues line 165 says the hall "is blocked at y 1382." The body says the component "stands across the middle of the entry hall" only as a SIMULATED inference, and that the rest of the hall and its exits were not tested (lines 143–144).
- **The actor** (`Tests/t006_dungeon_layout.py`, lines 22–25 and 69–71). It is spawned at the origin, labelled T006_DungeonLayout, with LayoutFile = dungeon_layout.json. So piece positions are world positions. The test's PASS only means the steps ran (lines 85–87, R).
- **The test's docstring** (lines 6–8 and 17). When written, DemoLevel held no layout actor and TownLevel did, placed by `t006_town_level.py` (not in these files). It says "nothing is claimed until the run log shows it."
- **The box rule** (`DDSceneLayout.cpp`, lines 937–955). A piece with no model becomes a box, with the comment "Box stand-in until the model exists" (line 939). Its centre is pos raised by half its height (line 954). Its scale is Size/100 (line 955). A static piece is coloured grey-brown (line 940). Collision is on when bSolid or bFloor (line 852, R).
- **The data** (`dungeon_layout.json`, lines 40–56). `entry_hall_shelf_2`: model "shelf", kind "static", pos [5600, 1400, 0], yaw 0, size [100, 35, 180], solid true, node "entry_hall." No piece in the reports has pos y 1382 (R).
- **The doors** (lines 2199–2234). door_e03 at (5200, 1345) and door_e04 at (6000, 1345), both yaw 90, size [20, 110, 210], solid.

**Likely**
- **The blocker is the box for `entry_hall_shelf_2`.** Applying the rule above gives a box at x 5550–5650, y 1382.5–1417.5, height 0–180: centre (5600, 1400, 90), scale (1, 0.35, 1.8). Its near face at y 1382.5 matches the review's impact at 1382. The hero's stop at 1348 is 34 cm short of that face, which fits.
- **The hall is about 800 cm wide.** That is inferred from the two side doors at x 5200 and x 6000, and from the review's span of y 400–2000 over two cells (line 141). A 100 cm piece in the middle would block a straight walk up the centre. It probably leaves room to walk around, so "across the middle" is likely an overstatement, and "cuts off the main route" is not shown.

**Not known (nothing in these files settles it)**
- The mesh asset, rotation, scale and collision of StaticMeshComponent_2. No file gives them.
- Whether this component is the shelf. The code gives components no name (lines 244–257, R), and the "_2" index is not explained.
- Whether a shelf model exists under /Game/T006. If it does, the real mesh would be placed at its native size, not Size/100 (lines 909–925, R). The review's rock texture fits a real model better than a flat-colour box, so this is open.
- Which level holds the actor the hero hit. The review does not name the map. The actor could be TownLevel's, from `t006_town_level.py`, or DemoLevel's if this test was run. The run log would settle it.
- Whether other pieces close the sides of the hall. Other solid pieces, such as `entry_hall_bench_1` at (5750, 1450) (lines 22–38, R), were not checked against a route.
- Why the layout places a solid shelf here. The code says only what to do when a model is missing. No file gives the design intent.
