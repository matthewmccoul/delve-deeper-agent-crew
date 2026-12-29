Run folder: C:/src/Rep-One/fact_finders/reader_squad/runs/2026-12-27_09-59-PM_ET
2 readers assigned, 2 reader runs, $0.0445, 234 seconds
Biggest step, in tokens: Manager 37166, reader run 1 22440, reader run 2 10851

## Door wall and plug geometry: answer for the next brief

**Short answer.** The wall and plug thickness are known from code. The door origin's position against the wall face is not known, because the caller that sets it was not in any piece read. The QA test's "120 cm out" does not measure out from the wall. Its normal runs along the wall line.

- **Wall and plug:** 50 cm thick before growth. Each piece grows 2 cm per face, so the built wall is 54 cm, with faces at ±27 cm about the piece's centre.
- **120 cm along the wall normal:** lands 66 to 120 cm beyond the pawn-side wall face, depending on where the origin sits inside the wall (93 cm if it is on the mid-plane). It is clear of this wall's collision. What lies beyond the wall within that distance was not read.
- **120 cm along the test's axis:** likely inside collision. It lands in the wall beside the opening, not out from the door.
- **Minimum safe distance for a shared helper:** 54 cm from the origin along the door's local X (the wall normal), on the pawn side. That is the worst case for any origin inside the wall. Add the hero's capsule radius, which was not read. If the origin is confirmed on the wall's mid-plane, 27 cm is enough.

### Known from the code

Line references were checked by the Manager unless marked "reader 1" (reported, not re-checked).

**Wall and plug**
- `WALL_THICKNESS` = 50.0 cm, `ddfloor_geom.h:30`.
- `PieceGrow` = 2.0 on every side, `ddfloor_walls.cpp:65-66`. Applied at `:164-165`, so the wall's bottom is `SLAB_BOTTOM_Z − 2` = −12. Physical wall = 54 cm.
- Plug thickness is `WALL_THICKNESS` (`ddfloor_walls.cpp:258`). Nominal top 210 (`:259`, `:288`), 212 after growth (`:165`). Physical Z range about −12 to 212 (reader 1).
- Lintel nominal 210 to 410, physical 208 to 412 (`:183-184`, reader 1).

**Door**
- Infill: X ±20 (`FillDepth` = 20, `ddfloor_doors.cpp:29`; built at `:206-207`). Y from ±80 to ±100. Z 0 to 210. Infill is 40 cm deep, so it sits 7 cm inside each physical wall face when centred. Reader 1 said 5 cm, which used the ungrown ±25 face.
- Leaf collision block: X ±4, Y ±55, Z 0 to 210 (`:158-160`), `BlockAll` (`:161`). The leaf is 8 cm thick along X and 110 cm long along Y.
- Hinge and frame at Y = −55 (`:139-140`, `:148`).
- Spawn location is (`Centre.X`, `Centre.Y`, `DOOR_FLOOR_TOP_Z`). Yaw 0 when `bWalkAlongX`, else 90 (`:447-448`).
- Open leaf: 90° swing (`OpenAngle`, reader 1). A 110 cm leaf hinged at Y = −55 would reach about 110 cm out along the walk axis. This is derived, not stated. Collision is switched off when open (reader 1, `:432-437`, not re-checked).
- The origin is the centre of the door's section in X and Y. Its X position against the wall face is set by the caller.

**Test file (`t008_qa_hidden_doors_test.py`)**
- `normal()` returns (−sin yaw, cos yaw) (`:98-100`). The code's own comment at `ddfloor_doors.cpp:150` says yaw 90 turns +X into +Y, so this formula is the door's local +Y. The door's leaf and infill are thin along local X. So the test's normal runs along the wall line, not out from it. Reader 2 called this the forward axis, which is wrong.
- The 120 cm stand-off is a plain teleport with no sweep (docstring `:118-119`; call `:124`). The sweep runs only when the distance exceeds 120 (`:125-127`).
- The printed distance (`:133`) is measured on the same wrong normal, so the test cannot catch the mismatch.

### Likely, not confirmed

- The test's 120 cm point on the wall line is inside collision. The opening's clear edge is about ±98 cm (±100 less 2 cm growth per side). The point is 22 cm past that edge. It is inside collision if the wall run beside the opening is at least that long. The QA reply that reports being pinned inside collision is not in the pieces.
- The origin lies on the wall line, as the test assumes. Nothing measured it.

### Not known

- The caller's `Centre` placement relative to the wall faces. The caller code was not in any piece.
- `DOOR_FLOOR_TOP_Z` (origin height), `DOOR_THICKNESS`, `DOOR_WIDTH` and `DOOR_SLIDE_SECONDS`. These are defined in `dd/ddfloor_doors.h`, which nobody read. Comments at `ddfloor_doors.cpp:22-23` give half-thickness 7.5 and half-width 100 (so 15 cm thick and 200 cm wide). Not checked.
- `floor1_map_squares.json` has grid cells only, no centimetres and no cell size. It cannot give distances.
- What lies beyond the wall within 120 cm. The hero capsule radius. Mesh extents, which live in content assets.
- The GDD, the brief and the earlier replies were not in the squad's assignment. This report says nothing about design intent.
- Both code files are marked "PROPOSAL, NOT RUN" (`ddfloor_doors.cpp:1`, `DDFloorDoor.h:1`). These numbers are what the code says, not what a build does.

### Corrections to the reader reports

- Reader 1's "5 cm inside the wall face" should be 7 cm (±20 against the grown ±27).
- Reader 2's "forward axis" should be the local right axis, +Y. The test uses the wrong axis.
