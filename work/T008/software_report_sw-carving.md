version: 1
task: T008
piece: puzzle (job sw-carving)
author role: development-software-engineer
status: blocked (the narrow mend needs a shared-gate change that the Producer has not agreed; carving not yet readable)
inputs read: work/T008/briefs/T008-sw-carving.md; work/T008/fact_finding/sw-puzzle.1-ctp.md; the Development Systems Analyst's answer (agent_design/tests/logs/T008-inquiry-systems-sw-puzzle-1__20261225T230723Z.json); Source/DelveDeeperTest/DDDemoInteractable.cpp (DDSightTargetOf, DDTargetInSight); Source/DelveDeeperTest/DDSceneLayout.cpp (FinishComponent, AddStaticPart); Tests/storeroom_puzzle_test.py; Saved/Screenshots/T008/storeroom_puzzle_results.txt
evidence label: EXECUTED (editor run, log work/unreal_logs/test_storeroom_puzzle_test_20261226T121035Z.log; results Saved/Screenshots/T008/storeroom_puzzle_results.txt); the cause reasoning is STATIC (code read) and SIMULATED (where the layout piece sits)

# 1. What changed
- `Tests/storeroom_puzzle_test.py` only (Python test script). No game source changed by me in this job. No build run, because no C++ changed; the build is not needed for a test-script-only change. NOT RUN: `orchestration/unreal_build.sh`.
- Probe fix: `_sight_goal` could not read `linked_door` from Python, so a door marker fell back to itself and the probe judged the marker, not the door. It now finds the door by number (marker e19 -> actor `DDFloorDoor_19`). This was my fault and it is now fixed: at carving position 1 the rebuilt winner (e19) agrees with the game focus (e19).

# 2. The look (EXECUTED, run 20261226T121035Z)
| Place | Target | Sight | What the ray hits | Winner |
|---|---|---|---|---|
| Carving, 150 cm, bearing 0 (pawn 3910,1262,100) | obj_carving (3760,1262,80) | BLOCKED | DDSceneLayout_0 / StaticMeshComponent_6 at (3860,1262,141) | e19 (door, 109 cm, angle 145, outside cone, passes via its door); game focus e19: agrees |
| Carving, 150 cm, bearing 180 (pawn 3610,1262,100) | obj_carving | BLOCKED | DDSceneLayout_0 / StaticMeshComponent_6 at (3660,1262,141) | none; game focus none: agrees |
| Pick rack, 150 cm, bearing 0 (pawn 4700,2950) | ctl_pick | PASS, clear to aim (4550,2950,65) | none | ctl_pick; agrees |
| Pick rack, 150 cm, bearing 180 (pawn 4400,2950) | ctl_pick | PASS | none | ctl_pick; agrees |

Other things in reach: ctl_cart and ctl_furnace pass sight but are outside the cone (68 and 112 degrees). e07 is blocked by `DDFloorDoor_17 / Blocker`; e08 is blocked by `DDFloorDoor_5 / WoodMesh`.

**Cause.** The carving's own unseen cube (120 x 15 x 120 at (3760,1262,80)) lies inside the solid slab `foreman_office_carving_3` (200 x 20 x 160, layout piece in dungeon_layout.json). The slab is a scene-layout static part with QueryAndPhysics collision (`DDSceneLayout.cpp` line 231), so the gate's ray stops on its face. The slab is not attached to the carving, so `DDTargetInSight` counts it as blocking. The lever passes because its own model is part of the lever actor, so the hit counts as attached. This is consistent with the hit points (x=3860 and x=3660 are the slab's two faces).

# 3. Play (EXECUTED, same run)
- PASS: start, go_down, objects found (4 of 4), pick_rack_first, furnace_wrong (reset), wrong_order_resets, pick_rack_solve, ore_cart_solve, furnace_solve (state solved, door_open True), solve_opens_e08, picture storeroom_open (PIC PASS; NOT YET VIEWED by me), save_game, load_game, save_load_holds (solved and open before and after).
- FAIL: read_carving and read_carving_again. The hero never looked at obj_carving (looks at none), so E was not pressed, the carving was not read, and `carving_read.png` was NOT taken.
- So the storeroom chain works, but the carving cannot be read. The puzzle is not complete end to end.

# 4. The mend: not made, needs agreement
Brief step 2 says: treat the slab as part of its own target, but any change to the shared gate `DDTargetInSight` needs the Software Engineer's and the Producer's agreement, flagged in ISSUES first. This is that flag. Options considered:
- **A (proposed, narrowest):** the carving's own slab alone is let through. DDSceneLayout tags the component of the piece `foreman_office_carving_3` (for example a component tag `DDPiece:foreman_office_carving_3`). DDDemoDirector gives obj_carving a sight-piece tag at spawn (a small Edit to the shared DDDemoDirector.cpp). The gate accepts a hit on a component with that tag, as it accepts an attached actor. Walls, shut doors and every other piece still block. Changes: DDSceneLayout.cpp (piece tag), DDDemoDirector.cpp (one line), DDDemoInteractable.h/.cpp (a property and the gate check).
- **B (rejected):** set the slab to ignore visibility. It would let sight pass a 20 cm wall face to things behind it, which the Systems Analyst warned against.
- **C (rejected):** move the carving's aim point to its front face. A ray that stops on a surface is unreliable and does not follow the brief.

# 5. NOT RUN
- Build (`orchestration/unreal_build.sh`): no C++ changed by me, so not run.
- Play to `carving_read.png` via `orchestration/unreal_shot.sh carving_read`: not taken; the read failed.
- Viewing `storeroom_open.png`: the picture exists but I have not inspected it; judge it only at the current build (after 10:10 AM Dec 25).

# 6. Editor log
`python3 -I orchestration/editor_log.py`: one warning only, `LogD3D12RHI: TSR 16-bit VALU is disabled on NVIDIA` (a driver note, not new to this task). The DDEVENT minimap footprint overlaps from run 2 (5,2 foreman_office; 6,4 smelter_hall) did not appear in this summary; they are the layout's known footprints and are not checked here.

# 7. Ledger
Rows to look at: `agent_design/tests/run_ledger.csv`, label prefix T008-sw-carving (none written by me for this job).

# 8. Earlier change not mine
The pick rack/furnace spot swap in `DDDemoDirector.cpp` (~415-436) is an earlier job's unreviewed change. I did not make it and did not review it in this job.

# 9. Open ISSUES
- **Owner: Producer and Software Engineer.** Agree or refuse option A above (a shared-gate change to DDTargetInSight, DDDemoDirector, DDSceneLayout). Until agreed, obj_carving cannot be read and the puzzle is not complete. This is the only blocker.
- **Owner: Producer.** The DDDemoDirector pick rack/furnace swap is unreviewed (earlier job).
- **Owner: QA.** The storeroom chain passes (levers, door, save/load). The carving read does not. QA must not mark this seen-working.
- **Owner: Producer, for the Systems Analyst.** The probe's door lookup by number is a naming convention (`DDFloorDoor_<n>`), not the game's linked-door pointer. It is good enough for the look step; the game's pointer is the authority.

FACT-FINDERS: research - How do the Unreal Python API's `line_trace_single` results expose the hit component's tags (so a probe can name a tagged piece)? This matters for checking option A from the probe side; the look already reads actor and component names.

STATUS: blocked
OUTPUTS: work/T008/software_report_sw-carving.md; Tests/storeroom_puzzle_test.py (in the project at /mnt/c/src/a8_freeform_unreal/DelveDeeperTest); Saved/Screenshots/T008/storeroom_puzzle_results.txt; Saved/Screenshots/T008/storeroom_open.png; work/unreal_logs/test_storeroom_puzzle_test_20261226T121035Z.log
ISSUES: see section 9 above.
