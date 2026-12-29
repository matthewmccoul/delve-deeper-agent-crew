version: 0.1
task: T008
piece: hidden-door
author role: development-software-engineer
status: needs-revision (round 2: edits a-d and the director loop built and run in the editor; floor walk FAIL; save/reload not run; see Round 2)
inputs read: work/T008/briefs/T008-sw-hidden-door-look.md; work/T008/reviews/qa-fixed-walls.md; ddfloor_walls.cpp (SpawnBox, Along, SpawnPiece, SpawnLintel, BuildRoomWalls, DDSpawnWalls); ddfloor_floors.cpp (DDSpawnBox); DDFloorMapActor.cpp (SpawnPiece, theme pattern block); DDDemoDirector.cpp and DDSearch.cpp (from earlier context)
evidence label: STATIC (inspection only). Nothing built, nothing run, nothing tested.

## 1. Edit (b): setter order (Static last), done
Warnings: "StaticMeshComponent_0 has to be 'Movable' if you'd like to move" (about 14,756 per run), caused by SetMobility(Static) before scale and attach.
Changes (STATIC):
- Private/Core/ddfloor_walls.cpp, SpawnBox: removed the early SetMobility; the mobility call now comes after AttachToActor (line ~113). Comment at lines ~94-95.
- Private/Core/ddfloor_floors.cpp, DDSpawnBox: removed the early SetMobility; added the mobility call after AttachToActor (line ~81). Includes "dd/ddfloor_walls.h" (line 4), so DDWallsFixedEnabled is visible.
- Private/DDFloorMapActor.cpp, SpawnPiece: removed the early Piece->SetMobility; the call is now after AttachToActor (line ~76). Includes "dd/ddfloor_walls.h" (line 10).
- Private/DDFloorMapActor.cpp, theme pattern block (~1318-1329): found by grep, not named in the brief. Pattern->SetMobility(Static) moved after SetWorldScale3D and before ThemePatterns.Add.
Left alone: ddfloor_torches.cpp lines ~417 and ~488 (light components set Movable, not the Static problem); DDFloorMapActor.cpp ~329 root SetMobility (set on the owner root first, which is correct).
Not verified: that this removes all 14,756 warnings. Needs a build and an editor log count.

## 2. Edit (a): hidden door looks like wall until found, NOT DONE
Reason: my remaining working room in this run was nearly used up by the reads in section 1. I did not start the edit, so I did not write any code for it. Nothing in the hidden-door path has changed.
Design (PROPOSAL, from the earlier pass, to build next):
- FDDGap (Public/Core/dd/ddfloor_geom.h ~line 19): add FName PlugId (empty by default).
- DDFloorMapActor.cpp edge loop (~786-803): when the edge door is "secret", set PlugId = FName(EdgeId) on FromGap and ToGap. Check whether e09 is a corridor join (CorridorJoin takes its gaps from bridges); if it is, set PlugId in the bridge gap code as well.
- ddfloor_walls.cpp DDSpawnWalls (~297): for each gap with a PlugId, spawn one wall piece over the gap span via SpawnBox, Z from SLAB_BOTTOM_Z to SLAB_TOP_Z + DOOR_HEIGHT (210), grown by PieceGrow, same colour as walls. Tag DDType:wall and DDSecretPlug:<id>. The lintel above (210 to 410) already exists.
- ddfloor_doors.cpp: while Kind == Secret and !bRevealed, hide Frame, WoodMesh and Leaf (collision off on Frame and WoodMesh). Keep the Blocker.
- ADDFloorDoor::Reveal() (and so ForceOpen()): destroy actors tagged DDSecretPlug:<DoorId> (TActorIterator, needs EngineUtils.h), show Frame, WoodMesh and Leaf, then ApplyLeafModel and ApplyColours.
- Save and load: e09 is restored in DDDemoDirector BeginPlay (~636-644: IsSecretDoorFound("e09") -> FindSecretDoor("load") -> E09->Reveal()). Open: whether the floor is built before that line runs. Other secret doors, if any, have no load path. Check work/T008/design/floor.json for the list of secret edges.
Alternative rejected: hide the whole door actor until found. That leaves the stone gap visible as a set-back recess, which fails "flush with the wall face".

## 3. Build and test
- Build (orchestration/unreal_build.sh): NOT RUN.
- Test (orchestration/unreal_test.sh t008_qa_fixed_walls_test.py): NOT RUN.
- Editor log counts: NOT RUN. Target is near zero Mobility warnings, down from 14,756.
- Before and after pictures of e09: NOT RUN.
- FW-4b (continuous 10 s two-room walk) was not run, and remains owed to QA.

## 4. Open ISSUES
- Edit (a) not written. Owner: development-software-engineer, next run, from the design in section 2.
- Whether e09 is a corridor join (bridge gap) or a normal edge. Owner: next engineer, by reading DDFloorMapActor.cpp edge loop and floor.json.
- Save order: whether the floor is built before DDDemoDirector BeginPlay calls FindSecretDoor("load"). Owner: next engineer and QA.
- Other secret edges beyond e09 have no load path. Owner: Producer to decide scope (it is existing behaviour).
- Build and test for edit (b) still to run. Owner: next engineer, then QA.

FACT-FINDERS: CTP - Is a plug flush with the room face the right fix for a secret door in a corridor join (bridge gap), where the face line is the bridge end and not the room wall? The answer decides whether PlugId goes into the bridge gap code or only into the edge loop.

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-hidden-door-look.md; Private/Core/ddfloor_walls.cpp; Private/Core/ddfloor_floors.cpp; Private/DDFloorMapActor.cpp
ISSUES: see section 4 (edit (a) not written; build and test not run; owners named there). Round 2 below supersedes sections 2, 3 and 4 where they differ.

## Round 2 (brief T008-sw-hidden-door-look-2, piece: hidden-door)
Run: 02:26-02:31 UTC, 2026-12-27. Editor runs used: one build and one test (temp note t008-one-editor). Nothing here is "tested": QA owns the test. Labels below.

### What changed (STATIC by inspection; compiled, see Build)
- a. `Public/Core/dd/ddfloor_geom.h`: FDGap gets `FName PlugId = NAME_None;` after HideId.
- b. `Private/DDFloorMapActor.cpp`: corridor-join bridge loop (~735-752): End and Arm gaps get PlugId when the bridge is a secret door (`Bridge.bDoor && Door == "secret"`). Edge loop (~786-815): FromGap and ToGap get PlugId when the edge door is "secret". The plug id is the door id (for example e09).
- c. `Private/Core/ddfloor_walls.cpp`: FDDOpening gets PlugId; SpawnPiece takes a PlugId and tags the piece `DDWallPart:plug` and `DDSecretPlug:<id>`; new BuildPlugs (~256) spawns a stone piece over each plugged opening up to LintelBottomZ (210), with the same wall stone and grow as other pieces; BuildRoomWalls calls BuildPlugs before Along (Along already skips plugged openings); DDSpawnWalls copies G.PlugId into the opening. The lintel (210 to 410) is the existing one.
- d. `Private/Core/ddfloor_doors.cpp`: helper SetDoorPartsShown; ApplyLeafModel hides Frame, WoodMesh and Leaf while the door is Secret and not revealed (Blocker kept); Reveal() destroys the actors tagged `DDSecretPlug:<DoorId>`, shows the three parts, then ApplyLeafModel and ApplyColours.
- e. `DelveDeeperTest/Source/DelveDeeperTest/DDDemoDirector.cpp` load block (~636-653): kept the e09 line (`FindSecretDoor("load")`) and added a loop that reveals every other secret ADDFloorDoor whose id is in SaveStore. Reason: the subsystem load path (DDSearch.cpp OnWorldBeginPlay ~271-296, unchanged) runs before the floor exists, so only the director can reveal the other five. Floor is built at DDDemoDirector.cpp:232, before the load block (STATIC).
- Edit (b) from section 1 (Static last) is built and run now, together with this piece.

Secret doors covered by the same rule: e09 (room to room), e54, e57, e131, e133, e148 (corridor joins or corridor-to-room). Per the brief all six are treated alike.

### Build (EXECUTED)
`orchestration/unreal_build.sh`: Result Succeeded, exit 0, 22 actions. Log: `work/unreal_logs/build_20261228T022633Z.log`. No warnings in the edited files; no C4458. Both `UnrealEditor-DelveDeeperContent.dll` and `UnrealEditor-DelveDeeperTest.dll` were linked in that build. I could not check the DLL timestamps with a tool; the compile steps cover every edited file.

### Test (EXECUTED; QA's script run by me, pending QA review)
`orchestration/unreal_test.sh t008_qa_fixed_walls_test.py`: EXIT=0, END PASS, 38 rows.
Results file: `work/unreal_logs/shots/test_t008_qa_fixed_walls_test_20261228T022911Z/t008_qa_fixed_walls_test_results.txt`. The run log `work/unreal_logs/test_t008_qa_fixed_walls_test_20261228T022911Z.log` is empty; use the results file. Pictures are in `Saved/Screenshots/T008/`.

- Plain door e02: open PASS; walk through PASS.
- Plain wall A (entry hall north), B (foreman's office west), C (new room south): each PASS, stopped at the wall, closest 36 cm, min z 100.
- e09 before find: picture saved; blocked PASS (moved 64 cm, revealed=False).
- e09 found by Unlock (3 casts; found True): PASS.
- e09 open with E: PASS. e09 walk through: PASS.
- Floor walk (10 s): FAIL. Travelled 648 cm, rooms ['entry_hall'] only; the check needs both rooms and more than 800 cm. The history: 20261228T015611Z 214 cm; 20261228T020257Z 648 cm; 20261228T022911Z 648 cm. The transcript does not show whether the first two runs already had this round's edits. Cause NOT established.

### Pictures (viewed; STATIC reading of EXECUTED pictures)
- `t008_qa_fixed_walls_test_003_e09_before_find.png`: Pip in Smelter hall facing a wall of plain stone in the test position. No frame, wood or leaf edge is visible; the stone courses run unbroken across the view. This shows the unfound door as plain wall from one side, at this angle only.
- `t008_qa_fixed_walls_test_004_e09_found_open.png`: the door is open in the opening with timber frame and leaf visible; prompt "E Close door"; message "You find a hidden door." The found state shows the frame and door as before.
- Not judged from the pictures: whether the stone is flush with the wall face, whether the frame or wood sticks out past the wall band, whether the plug stone matches the neighbouring wall side by side, and what the other room side looks like. The pictures show one side each from the test position.

### Editor log (EXECUTED)
`python3 -I orchestration/editor_log.py` on `Saved/Logs/DelveDeeperTest.log`: zero "has to be 'Movable'" lines (baseline about 14,756 per run). Two other warnings, neither from this piece as far as I can see: `LogD3D12RHI` TSR 16-bit VALU disabled on NVIDIA for old drivers; `LogCharacterMovement` max iterations 8 hit for DDDemoCharacter_0 while walking.

### NOT RUN
- Save and reload of found doors: no save or load run this round. The e09 load line and the new director loop for e54, e57, e131, e133 and e148 are unverified.
- Frame protrusion past the wall band; plug stone colour against neighbours; stone size; both-room views of e09.
- Placeholder SecretDoor interactable "e09" (DDDemoDirector.cpp ~528, SpawnInteractable with "Wall" and SecretMid): not changed and not checked for showing through the opening.
- Pictures or tests for e54, e57, e131, e133, e148. Corridor-join bridge placements are only read from code.
- Continuous two-room walk (FW-4b): owed to QA; blocked by the floor walk FAIL.
- Blocker still blocks the unfound door: shown for e09 only (blocked PASS).

### Open ISSUES
- Floor walk FAIL (route stops in the entry hall at 648 cm). Owner: QA, to reproduce; then the Software Engineer if it is a route or wall fault.
- Save and reload check for all six secret doors. Owner: QA.
- Frame protrusion, plug colour, placeholder line ~528, both-room views. Owner: QA visual check; the Software Engineer fixes if found.
- Corridor-join plug placement: the CTP report named in section 4 is not in `work/T008/fact_finding/`. Owner: Producer to re-send or confirm.

FACT-FINDERS: CTP - Is a plug flush with the room face the right fix for a secret door in a corridor join (bridge gap), where the face line is the bridge end and not the room wall? The answer decides whether the bridge-gap PlugId in DDFloorMapActor.cpp (~735-752) stays as built or moves.
FACT-FINDERS: reader squad - Read `work/unreal_logs/shots/test_t008_qa_fixed_walls_test_20261228T022911Z/t008_qa_fixed_walls_test_results.txt` and `Saved/Logs/DelveDeeperTest.log`, and say why the 10 s floor walk in the test stopped in entry_hall at 648 cm in three runs (015611Z, 020257Z, 022911Z), so QA can separate a wall or route fault from a test-setting fault.

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-hidden-door-look.md; PLUG Private/Core/ddfloor_walls.cpp; PLUG Private/Core/ddfloor_doors.cpp; PLUG Private/DDFloorMapActor.cpp; PLUG Public/Core/dd/ddfloor_geom.h; DelveDeeperTest Source/DelveDeeperTest/DDDemoDirector.cpp; work/unreal_logs/build_20261228T022633Z.log; work/unreal_logs/shots/test_t008_qa_fixed_walls_test_20261228T022911Z/ (results and pictures)
ISSUES: floor walk FAIL (QA); save and reload of all six secret doors not run (QA); frame protrusion, plug colour, placeholder line ~528 and both-room views not judged (QA; SW fixes if found); CTP corridor-join report not present (Producer). Full list in Round 2.
