## Summary
`ddsq::RoomRect` lives in the content plugin, not in the game's Source folder, which is why the engineer couldn't find it. In world space, a map position is the floor actor's location plus the map position, at 1:1 scale, with no axis flipped. Built that way, room_1_7's south wall is at y 5250 and the doorway into it from c_1_6 is only x 700–900 wide. So the chest the last test ran against, at (950, 5165), was inside rock. **Since that run, `chests.json` has changed.** chest_03 is now at (950, 5295), which is inside the room, and chest_04 has moved too. I couldn't find who made the change. The new spot still has a fault: yaw 270 points the chest's front at the wall, 45 cm away. Before the next test, the question to settle is whether a chest's front should face away from its back wall (yaw 90 here) and who owns that fix.

Version 1 · T008-inquiry-systems-sw-chest-lock-2-1 · Development Systems Analyst · Inputs: the brief; `ddsquare_layout.h`; `DDFloorMapActor.cpp`; `DDDemoDirector.cpp`; `DDChest.cpp`; `chests.json`; `floor1_map_16.json`; `t008_locks_test.py`; `editor.log` from test_t008_locks_test_20261227T051558Z; the live log of sw-chest-lock-2; `briefs/T008-sw-chests-2.md`. Evidence: STATIC, unless marked otherwise.

## What I noticed
- **Where RoomRect is defined:** `Plugins/DelveDeeperContent/Source/DelveDeeperContent/Public/Core/dd/ddsquare_layout.h`, lines 35–43. The constants are Pitch 800, Room 700, HallLen 100 and HallWid 200. RoomRect is cell × 800 ± 350.
- **How map units become world cm:**
  - `DDFloorMapActor.cpp:377` sets `Origin = GetActorLocation()`. Lines 382–383 add N.x·800 and N.y·800 to it. There is no scale and no flip.
  - Chests skip the origin. `DDChest.cpp:121` calls `SetActorLocation(InPlace.Position)` with the raw `pos`.
  - So chests and walls only line up if the floor actor sits at world (0,0,·). That is likely (SIMULATED): the hero at (812, 5105) stood on built floor. But I didn't read the floor's real location from a level or log, so it is not confirmed.
- **Footprints the game actually builds** (from `DDFloorMapActor.cpp` 78–83 and 149–153; door rule at 409–474):
  - room_1_7: x 450–1150, y 5250–5950. The south wall is at **5250**, so the test is right.
  - c_1_6 is a corridor, built as a 300 square: x 650–950, y 4650–4950.
  - Join e89, going south to north:
    - bridge with no door: y 4950–5050, x 670–930;
    - arm: y 5050–5150, x 650–950;
    - door bridge (plain door e89): y 5150–5250, x **700–900**.
- **The run's position was in rock.** The editor log line 2383 says `[DemoPlace] … chest_03 pos=X=950 Y=5165`. y 5165 is in the door-bridge band, and x 950 is 50 cm east of that bridge. The `[DemoPlace]` line (`DDDemoDirector.cpp:591–603`) only logs. It moves nothing, so 5165 was the data value at the time. The Producer's own brief `T008-sw-chests-2.md` also quotes chests.json as (950, 5165).
- **The data has changed since then.** `chests.json` lines 44–63 now say:
  - chest_03: pos (950, **5295**), yaw 270;
  - chest_04: pos (4500, **5105**). The run logged it at 5165.

  Both new values sit 45 cm inside a 700 room: 5250 + 45 for chest_03, and 5150 − 45 for chest_04. So whoever changed them used the current layout. I found no Edit or Write to chests.json in the T008 live logs. The editor is unknown. It may have been a Bash write, the Producer, or a run outside these logs.
- **The new chest_03 faces the wall (STATIC arithmetic).** Yaw 270 means the front faces −y (from the file's own `units` line). From y 5295 that points at the south wall, 45 cm away. A hero can't stand in front of it, and anything aimed at the chest's front would aim at stone.
  - chest_04's yaw 270 is correct: its back wall is room_6_6's north side (y 5150), so −y points into the room.
  - chest_03 copied chest_04's y and yaw, though its room is on the other side of its wall. Under the old 800-cell layout, room_1_7 began at y 5200, so even then 5165 was outside it.
- **`back_wall` is stale, and nothing reads it.** Its value of y 5200 matches the old 800-wide rooms. A grep of `DDChest.cpp` finds no reader. The engineer can ignore the disagreement between 5200 and 5250. 5250 is the real wall.
- **The director's room boxes don't match the build.** `DDDemoDirector.cpp:354–378` gives every node, corridors included, a 700 RoomRect. That makes c_1_6 x 450–1150, y 4450–5150, but the built corridor square is 300 wide. Anything that uses the director's boxes for "which room is this point in" will be wrong near corridors. I didn't check what uses them (inferred risk).
- **The engineer was looking at a path that doesn't exist.** The sw-chest-lock-2 log runs `wc -c` on `…/DelveDeeperTest/DelveDeeperContent/Content/Data/chests.json`, which is missing `Plugins/`. That probably explains why they took the chest position from the test comment and not from the data.
- **Something that works:** each analyst answer has narrowed the question. First: "why does the prompt say door?" Then: "is the chest in sight?" Now: "here are the exact rock coordinates." Each step was cheap and decisive.

## Patterns
- **Copied placement data with no geometry check (inferred).** chest_03's y and yaw are chest_04's values. The `status` line at `chests.json:4` says it plainly: "Walls are not in the data; back_wall lines are declared … and need confirming." Nobody confirmed them when the rooms shrank from 800 to 700. Earlier chest faults in this task came from the same hidden mismatch: the hero falling, the focus going to the door, the test standing in the void.
- **Two sources of truth for positions.** The data, the test comments and the briefs each quote a chest position, and they drift apart. Right now the data says 5295, while the test comment, the Producer's brief and the last run say 5165.

## Questions I asked
- *What would change if this were fixed?* Moving the chest alone won't open it while its front faces stone. The yaw has to change too.
- *Who benefits from this, and who decided it?* The data's author called the back walls unconfirmed. No one owned confirming them, and that gap is the root.
- *What is the evidence, and is it current?* That question found the edit to chests.json made after the run. Any brief that quotes (950, 5165) is now out of date.
- *Is there a simpler way?* A chest's position could be derived from its room and its wall side, instead of hand-typed world cm (see the proposal).

## What I looked into
I didn't send out helpers or run web searches. The question was settled by reading the code, the data and the editor log. Where the data edit came from and where the floor actor really sits remain open. They would need git history or a level read, and I had no tool for either.

## Questions for the developer
- Who changed chests.json after the 05:16 UTC test, and was it meant to stand? I couldn't find the edit in the live logs.
- Should a chest always face away from its back wall? If so, chest_03 needs yaw 90.

## Proposals
- **PROPOSAL 1:** for the next sw-chest-lock run, set chest_03 to pos (950, 5295) and **yaw 90**. Change the test's `ROOM_CENTRE` to room_1_7's real centre (800, 5600), so the hero stands inside the room, north of the chest, facing it. Correct the test comment as well.
  - Alternative: (800, 5900) with yaw 270 against the north wall, well away from the door gap.
  - No change to constraints or authority. This is routine work inside the Producer's agreed move.
- **PROPOSAL 2:** fix the engineer's path. The data is at `Plugins/DelveDeeperContent/Content/Data/chests.json`. Put that path in the next brief.
- **PROPOSAL 3** (later, not needed for the GDD element): have one script check every chest's position against the built room boxes from `DDFloorMapActor` (300 corridors, 700 rooms). Then drop `back_wall`, or recompute it from those boxes. Alternatively, change `DDDemoDirector`'s NodeRects to use the 300 corridor square. Either one ends this class of fault. It affects the World Designer's data, so the Producer routes it.
- e13 (the stuck door) wasn't part of this question, and I didn't look into it.

STATUS: done
OUTPUTS: none
ISSUES:
- Software Engineer / Producer: chest_03 now sits at (950, 5295) inside room_1_7, but yaw 270 faces it into the south wall 45 cm away. It needs yaw 90 (or another position), and the test's ROOM_CENTRE needs changing from (800, 5100) to (800, 5600).
- Producer: chests.json changed after the 05:16 UTC run (chest_03 went from 5165 to 5295, chest_04 from 5165 to 5105), and I couldn't find who did it. Briefs and test comments that quote (950, 5165) are out of date.
- Software Engineer: the correct data path is `Plugins/DelveDeeperContent/Content/Data/chests.json`. The path used in sw-chest-lock-2 was missing `Plugins/`.
- World Designer (via Producer): `back_wall` values come from the old 800-wide rooms, and the code doesn't read them. Recompute them or drop them.
- Software Engineer: `DDDemoDirector` NodeRects use 700 boxes for corridor nodes, but the floor builds them 300 wide. Any check of which room a point is in will be wrong near corridors.
- Not confirmed: the floor actor's world location. It is probably at (0,0), but that is unverified, and chest positions only line up with the walls if it is.
