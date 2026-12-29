version: 0.2 (sw-fixed-walls report)
task: T008
piece: sw-fixed-walls
author role: development-software-engineer (Process B, standard work)
status: round 2 built (see "Round 2" below): items 1-4 and the shared-mesh pattern build compile and pass the editor-mode tests at both switch values; the perf-view runs and the play checks are NOT RUN (no route); no draw-call figure exists for round 2. Round 1 items 2 and 3 were corrected: no material decision was needed.
inputs read: work/T008/briefs/T008-sw-fixed-walls.md; temp_notes/t008-perf-view.md; temp_notes/t008-walls.md (1/8 walls are test-only; full height for every rule); temp notes gdd-first, lead-team-decides, t008-debug-readout; engine SceneComponent.cpp (mobility rules); CsvProfiler.cpp; Plugins/DelveDeeperContent ddfloor_walls/floors/doors and DDFloorMapActor; Source/DelveDeeperTest DDPerfView.cpp/.h, DDGameStore.cpp, DDDemoGameMode.cpp, DDSceneLayout.cpp; build logs build_20261227T234305Z.log (PASS) and build_20261227T234326Z.log (duplicate, up to date); test logs and result files listed in "Test runs"; CSV files Profile(20261227_184852/185147/185435).csv; screenshots in the three shots folders.
evidence label: EXECUTED for the compile and link (build_20261227T234305Z.log) and for the editor-mode test runs (editor viewport, NOT play). STATIC for the code paths. SIMULATED for nothing. Nothing here is tested in a game session; QA tests.

## Changes made

1. Fixed shell (item 1). Walls, lintels, floors, ceilings and floor strips/room slabs are Static when the switch is on. Doors, secret doors, torch lights, flames and pattern components stay Movable (not changed, on purpose).
   - `Plugins/.../Private/Core/ddfloor_walls.cpp` `SpawnBox`: `SetMobility(DDWallsFixedEnabled() ? Static : Movable)`.
   - `Plugins/.../Private/Core/ddfloor_floors.cpp` `DDSpawnBox`: same line.
   - `Plugins/.../Private/DDFloorMapActor.cpp` `BuildFloor()`: the owner root is set Static first when the switch is on (a Static child cannot attach to a non-Static parent; engine SceneComponent.cpp ~2380-2396). `SpawnPiece` also sets Static under the switch. Logs `DDEVENT walls_fixed 0|1` once.
   - Why Static, not Stationary: pieces are spawned at play and attached to the owner. Static is valid for that (engine SceneComponent.cpp ~362-376 and ~356-360). Stationary was not chosen because these pieces never move.
   - Lighting risk: Static meshes spawned at runtime may light differently. The screenshots below do not show a clear lighting change, but this was not checked in a game session. Owner: QA Tester.
2. Switch (item 4). `Plugins/.../Public/Core/dd/ddfloor_walls.h` declares `bool DDWallsFixedEnabled();`. Console variable `dd.Walls.Fixed` (default 1) is read at floor build; `-DDWallsFixed=0|1` overrides it when present. Logged once as `DDEVENT walls_fixed 0|1`.
3. Perf view (item 5). New `Source/DelveDeeperTest/DDPerfView.h/.cpp`. Hooks in `DDDemoGameMode.cpp` (TryArrival), `DDGameStore.cpp` (SaveRoot redirected to `Saved/PerfView/SaveGames/DD` only when `-DDPerfView`, so player saves are untouched), `DDSceneLayout.cpp` (monster respawn and placed-figure spawn skipped in the perf view).
   - Room choice is a proxy count (mesh component centres inside the room box and a 90-degree cone, plus torch places). It is NOT a sightline test.
   - Build fix made this session: the file-scope `GWorld` in DDPerfView.cpp collided with the engine global `GWorld` (C2872). Renamed to `GPerfWorld`.
4. Items 2 and 3: NOT BUILT in round 1 (see below). CORRECTED in round 2: no material decision is needed. The visible surface is the procedural pattern over a hidden cube, and patterns already share `M_WallStone` and `M_FloorStone`; round 2 builds the shared pattern meshes and makes no new material.

## Build status

- PASS: `work/unreal_logs/build_20261227T234305Z.log` (`orchestration/unreal_build.sh` with the relative path). Line 22 `[1/4] Compile [x64] DDPerfView.cpp`; line 30 `Result: Succeeded`; link of UnrealEditor-DelveDeeperTest.dll; total 19.33 s; EXIT=0. Evidence: EXECUTED (compile and link only; no game run).
- Stale-log puzzle, resolved: `build_20261227T232650Z.log` still shows the old `GWorld` error. That log compiled an older copy; the file on disk was already correct (Grep: no `GWorld` left, `GPerfWorld` at all uses). The clean build above is the one that counts.
- Process error, reported: a second build (`btbf7to4v`) was started while the first (`bf9fsqabc`) was still running, against the rule not to start a second build while one runs. It waited on the build turn lock and was stopped by the harness at its background time limit. Its wrapper wrote `build_20261227T234326Z.log`: "Target is up to date ... Result: Succeeded", with no compile. It did not change any output. The first build's wrapper hung after the engine exited; I did not kill any process.
- Other build output: warning C4996 in DDTestInput.cpp(230,8) (`APlayerController::InputKey` deprecated). Pre-existing, not mine.

## Editor-log reads

- `python3 -I orchestration/editor_log.py` (before the runs): 1 distinct warning: `LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00.` Driver warning, pre-existing, not from this change.
- After each test run (editor log copied into each shots folder as `editor.log`): the same D3D12 warning, plus one NEW warning from my test scripts: `DeprecationWarning`: `EditorLevelLibrary.set_level_viewport_camera_info` is deprecated in UE 5.8. Not yet replaced. Owner: development-software-engineer (next run).

## Test runs (editor-mode, visible; NOT play)

The test scripts are `Project Tests/t008_fixed_walls_1_test.py` and `Project Tests/t008_fixed_walls_0_test.py` (run through `orchestration/unreal_test.sh`). They spawn one DDFloorMapActor far from the town at (100000, 100000, 0), set `dd.Walls.Fixed` to 1 or 0 with the console, build the floor, count pieces, tags, mobility and collision, fix the editor camera on the floor, and run `csvprofile start`, sample for 10 seconds, then `csvprofile stop`. They do NOT play, so collision-stops-hero and door-open checks were NOT run (see NOT RUN).

| Run | Task id | Folder | Result file | CSV | Result |
|---|---|---|---|---|---|
| switch 1, first | b4nlrok54 | shots/test_t008_fixed_walls_1_test_20261227T234827Z | Tests/t008_fixed_walls_1_result.txt | Profile(20261227_184852).csv | 1 failure: collision check (script parser bug, fixed) |
| switch 0 | bg3n5t4sq | shots/test_t008_fixed_walls_0_test_20261227T235122Z | Tests/t008_fixed_walls_0_result.txt | Profile(20261227_185147).csv | 0 failures, EXIT=0 |
| switch 1, rerun (parser fixed) | bvn3302gk | shots/test_t008_fixed_walls_1_test_20261227T235411Z | Tests/t008_fixed_walls_1_result.txt | Profile(20261227_185435).csv | 0 failures, EXIT=0 |

Counts, same in the switch 0 and switch 1 runs:
- pieces: 4001 (both)
- tags: DDDoor 264, DDId 755, DDSurface 673, DDType 3257, DDWallPart 696, DDWallRoom 2691, DDWallSide 2691 (both)
- door pieces 82, secret-door pieces 12, wall pieces 2691 (both)
- collision: NO_COLLISION 5381, QUERY_AND_PHYSICS 3935 (both)
- mobility: switch 0 = MOVABLE 9316 (all Movable); switch 1 = MOVABLE 5627, STATIC 3689. The change is as designed.
- Walls present: PASS in all three.

Screenshots: the wrapper's own 30-second shots in each run folder show the same fixed editor view (the floor from above, the test camera). The `manual_*` shots taken with `unreal_shot.sh` show the editor on TownLevel or "editor behind another window", so they do NOT show the test view and are not used as evidence. Confirmed: the switch 0 and switch 1 wrapper shots look the same to the eye at this size. No lighting change visible at this size.

Caveat: the first switch-1 run (184852) was a different editor state. Its draw-call figures differ widely from the other two runs (see the table) and are not explained. Do not average them.

## Draw calls and primitives (editor viewport, NOT the perf view, NOT a game session)

Source: stop-summary and sample rows of each CSV (`/tmp` helper, not a record). These are 10-second editor-viewport samples.

| Run | RHI/DrawCalls | RHI/PrimitivesDrawn | GameThreadTime ms | RenderThreadTime ms | GPUTime ms | FrameTime ms |
|---|---|---|---|---|---|---|
| switch 0 (185147) — NOT VALID | 158 | 1778 | 64.96 | 2.10 | 1.60 | 16.67 |
| switch 1, rerun (185435) — NOT VALID | 158 | 1778 | 7.62 | 1.36 | 1.16 | 16.67 |
| switch 1, first (184852) | 1933 | 52068 | 7.84 | 6.48 | 3.04 | 16.66 |

NOT VALID (marked in Round 3): the two 158-draw-call captures (185147 and 185435) were made while the scene was never drawn. Every 3D draw column is 0 and all 158 draws are `DrawCall/SlateUI` (analyst report `work/T008/fact_finding/sw-fixed-walls.2-analyst.md`). They say nothing about the walls, so the "did not fall" conclusion below is withdrawn. Only the 1933-draw run is a real scene sample, and it is itself unexplained. Earlier text kept below for the record only.

Plainly (as first written in round 1, now WITHDRAWN): in the captures that were thought comparable (switch 0 and switch 1 rerun), DrawCalls and PrimitivesDrawn did NOT fall: both 158 and 1778. The draw-call count did not fall in this capture. The GameThreadTime difference (65 ms vs 7.6 ms) is one noisy sample and is not claimed as a result. The first switch-1 run is an unexplained outlier and is not used. GPUSceneInstanceCount is 5645 in all three.

Why the count did not fall (STATIC reasoning, not measured): Static alone does not merge draw calls. Each piece still has its own dynamic material instance (BasicShapeMaterial with a per-piece Color), and the themed-surface pattern components still have their own dynamic material. Those keep the draw count up. This is the reason items 2 and 3 matter.

The perf view (item 5) was NOT run, so no perf-view draw-call or primitive figure exists yet.

## Test runs NOT RUN

- Collision stops the hero and plain/secret door open/close checks (play session): NOT RUN. The editor-mode scripts do not play. `Tests/door_walk_test.py` does a play-in-editor door check but was not adapted per switch.
- Perf view run (`-DDPerfView`): NOT RUN. The allowed wrappers run the editor, not `-game`, and no allowed script starts `-game` (Grep of orchestration/ for `-game` found nothing). Command line for the Producer or user, when a game session is allowed:
  `UnrealEditor.exe C:\src\a8_freeform_unreal\DelveDeeperTest\DelveDeeperTest.uproject DemoLevel -game -windowed -ResX=1920 -ResY=1080 -DDPerfView`
  (optional: `-DDWallsFixed=0` or `1`; `-DDPerfWarm=<s>` default 15; `-DDPerfSeconds=<s>` default 30). The CSV is expected under `Saved/Profiling/CSV/`; the exact name is printed as `DDEVENT perf_view_csv <path>`. The CSV name is not yet known.
- Screenshot of the same view per switch confirmed in a game session: NOT RUN.
- Eight-way speed test: NOT RUN (Producer's job; not started by me).

## Items NOT built

- Item 2 (one shared material per stone) and item 3 (keep the per-piece tint through custom primitive data on a shared material): round 1 stopped these on a "material decision". CORRECTED in round 2: that decision is not needed. Patterns already share `M_WallStone` and `M_FloorStone`; the visible surface is the procedural pattern over a hidden cube. Round 2 makes shared pattern meshes and no new material (see "Round 2" below). Round 1 did not change any material.
- Themed-surface pattern components (`RegisterThemedSurfaces`, one `UProceduralMeshComponent` per surface with its own dynamic material): these are the round 1 batching problem. Round 2 replaces them at switch 1 with shared Static meshes and shared checker materials (see "Round 2"); at switch 0 they are unchanged. Round 2 does NOT merge pieces or use instanced components, so each pattern is still one draw.

## Round 2 (brief `work/T008/briefs/T008-sw-fixed-walls-2.md`)

Scope kept to the brief: shared-mesh pattern build only; no merging; no instanced mesh components; no material created; no change to `DDMenu*` or `Config`; the eight-way speed test NOT run (Producer's job).

### What was built (switch `dd.Walls.Fixed`, default 1)

1. Pattern meshes shared. At switch 1, `RegisterThemedSurfaces` gives each registered surface a `UStaticMeshComponent` (Static, NoCollision, attached to the surface's hidden cube, placed at the exact box-centre `Origin`) that uses a mesh from `GetSharedThemeMesh`. A mesh is cached by key and built only for a new key. The key is the surface size (rounded per axis, min 1) and the origin offset modulo 800 cm per axis. Built with `UStaticMesh::BuildFromMeshDescriptions` (`ThemeMeshCache`, cleared in `ClearThemedSurfaces`).
2. Why modulo 800 and not 400 (the brief said "key on 400"): the T key checker square is 400 cm, so its pattern repeats every 800 cm. A 400 cm shift would swap the checker squares. 800 also covers any repeat that divides 800 (100, 400, 800). This is reasoned from the 400 cm UV unit (`ThemeGridUnit`) and the checker's 400 cm square, not measured.
3. Mesh counts for each choice (from the editor log, `walls_shared` line, same floor and same 3689 surfaces):
   - key modulo 800 (used): **126 meshes**
   - key modulo 400: 92 meshes
   - key modulo 100: 65 meshes
4. Same faces, UVs, normals and tangents as `BuildThemeBox`: the shared mesh is built with `BuildThemeBox` over a box centred on the offset, so vertices are ±half-size about zero and UVs are (offset ± half)/400, the same grid formula as `AddThemeQuad`. The component sits at the exact origin, so world UV = shared UV + (origin − offset)/400, which is an even integer (a multiple of 800 cm) plus rounding. Tangent (1,0,0) and binormal sign +1 match the procedural-mesh default (`ProceduralMeshComponent.h` lines 33-36, STATIC). Size rounding: the mesh uses `RoundToInt(2*Extent)` per axis, so it can differ from the cube's true extent by up to 0.5 cm in total per axis. The floor measured `max_origin_rounding=0.000`.
5. No collision on the pattern: `bBuildSimpleCollision = false`, and the component is NoCollision. The hidden cube keeps the collision, as before.
6. Works outside the editor (STATIC): the engine code relied on is `UStaticMesh::BuildFromMeshDescriptions` (`Engine/Classes/Engine/StaticMesh.h` line 1891), `UStaticMesh::FBuildMeshDescriptionsParams` (nested struct), and in `StaticMesh.cpp` the `#if !WITH_EDITOR` check that requires `Params.bFastBuild`. The code sets `Params.bFastBuild = true`, which is required outside the editor and also builds the render data. Modules added to `DelveDeeperContent.Build.cs`: `MeshDescription`, `StaticMeshDescription` (for `FStaticMeshAttributes`); `ProceduralMeshComponent` was already there. NOT run in a packaged Shipping build (see NOT RUN).
7. Checker material made only when T key is first pressed: `EnsureThemeChecker` creates 3 shared `UMaterialInstanceDynamic` (kinds: floor, wall, ceiling/wall_band; `ThemeCheckerKind`) the first time the checker is needed. At start the switch-1 floor makes no checker copies. The tint depends only on the surface tag (`ThemeCheckerTint`), so 3 shared instances are enough.
8. Pattern components are Static like their cube (under switch 1).
9. Switch 0: everything as round 1 (Movable, procedural pattern components, per-surface checker copies made at start). Checked: the switch-0 editor test shows all Movable and no `walls_shared` line.
10. Log once: `DDEVENT walls_shared <surfaces> <distinct meshes>`. Measured: `DDEVENT walls_shared 3689 126`. Also `LogDDFloor: walls_shared keys mod800=126 mod400=92 mod100=65 max_origin_rounding=0.000`.
11. T key: `ToggleSurfaceTheme` flips the look and back; verified by the editor test (True then False).

### Guard audit (brief: no shipped code inside `#if !UE_BUILD_SHIPPING` or `WITH_EDITOR`)

- No `UE_BUILD_SHIPPING` in the plugin Source.
- `WITH_EDITOR` appears at: `DDFloorMapActor.cpp` line 29 (include block, pre-existing), line 77 (`SetActorLabel`, editor-only label), line 253 (`SetIsTemporarilyHiddenInEditor`; the non-editor path still calls `SetActorHiddenInGame(false)`), line 872 (editor viewport framing), line 1421 (`ReportMessage` editor notification, pre-existing), and `Public/Core/dd/ddfloor_visibility.h` lines 21-23 (`SetIsTemporarilyHiddenInEditor(true)`; the `SetActorHiddenInGame(true)` call on line 20 is outside the guard, so the shipped hide still happens).
- None of these wraps code the shipped walls path needs. Round 2 adds no guard.

### Builds (`orchestration/unreal_build.sh`, no args)

- `work/unreal_logs/build_20261228T003842Z.log`: FAIL, EXIT=6. `FBuildMeshDescriptionsParams` undeclared (it is nested in `UStaticMesh`). Fixed to `UStaticMesh::FBuildMeshDescriptionsParams`.
- `work/unreal_logs/build_20261228T004008Z.log`: FAIL, EXIT=6. A duplicate build started by me while the first was still running (process error, see ISSUES). Same error; no change.
- `work/unreal_logs/build_20261228T004258Z.log`: PASS, EXIT=0, 16.74 s. Before the CPU-access fix.
- `work/unreal_logs/build_20261228T005126Z.log`: PASS, EXIT=0, 13.60 s. AFTER the fix (only DDFloorMapActor.cpp compiled; "Result: Succeeded"). Build of record.

### Editor-log warnings (reported)

- First switch-1 run (`test_t008_fixed_walls_r2_1_test_20261228T004644Z`, before the fix): 252 new warnings, 126 pairs of `LogStaticMesh: Warning: UStaticMesh::GetPhysicsTriMeshData: CPU data not available on selected LOD` and `LogPhysics: Warning: UBodySetup::GetCookInfo: ContainsPhysicsTriMeshData returned true...`. Cause: the index buffer was not CPU-readable (`bAllowCpuAccess` default false), so the editor's physics cook check warned about the 126 shared meshes. FIX: `Params.bAllowCpuAccess = true` (keeps the index buffer readable; no collision is built). Cost: CPU copy of index data for 126 meshes. Re-run `...20261228T005456Z`: 0 such warnings.
- Current: only the pre-existing `LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00.` No new warnings, no errors.
- Pre-existing, not mine: C4996 `APlayerController::InputKey` in `DDTestInput.cpp(230,8)` at build.

### Editor-mode tests (visible editor; NOT play; NOT the perf view)

Scripts: `Tests/t008_fixed_walls_r2_1_test.py` (switch 1) and `Tests/t008_fixed_walls_r2_0_test.py` (switch 0). Both spawn one DDFloorMapActor at (100000, 100000, 0), set `dd.Walls.Fixed`, build the floor, count pieces, mobility and collision, check walls and QUERY_AND_PHYSICS are present, and call `toggle_surface_theme()` twice. Both write their result file and run through `orchestration/unreal_test.sh`.

| Run | Task id | Stamp | Folder | Result |
|---|---|---|---|---|
| switch 1, before CPU fix | bd8b68cld | 20261228T004644Z | shots/test_t008_fixed_walls_r2_1_test_20261228T004644Z/ | DONE: 0 failure(s); 252 CPU warnings (fixed) |
| switch 1, after CPU fix | bw0htpkl0 | 20261228T005456Z | shots/test_t008_fixed_walls_r2_1_test_20261228T005456Z/ | DONE: 0 failure(s); no new warnings |
| switch 0 | bwb815j3y | 20261228T005723Z | shots/test_t008_fixed_walls_r2_0_test_20261228T005723Z/ | DONE: 0 failure(s); no walls_shared line |

Counts (switch 1, same in both switch-1 runs): pieces 4001; door 82; secret 12; wall 2691; mobility MOVABLE 1938 / STATIC 7378; collision NO_COLLISION 5381 / QUERY_AND_PHYSICS 3935; static mesh components 8922, distinct static meshes 144, procedural components 197; toggle True then False PASS.

Counts (switch 0): pieces 4001; door 82; secret 12; wall 2691; mobility MOVABLE 9316 (all); collision 5381 / 3935; static mesh components 5233, distinct static meshes 18, procedural components 3886; toggle True then False PASS.

Note on 144 vs 126: at switch 1 there are 144 distinct static meshes = 126 shared pattern meshes + 18 others. The 18 others match the 18 distinct static meshes seen at switch 0 (cubes and other static meshes). This is reasoned from the counts, not checked against the asset list.

### Perf view: NOT RUN, and no draw-call or primitive figure exists for round 2

- The command is not run because no allowed route starts a `-game` run with `-DDPerfView`. Checked this round: Grep of `orchestration/` for `DPerfView`, `-DDPerfView` and `-game` returns no files. `temp_notes/cleared/t008-perf-view.md` is retired. `unreal_test.sh` runs only the editor with fixed arguments; `unreal_package.sh` packages a build and does not run it.
- Command line for the run, once a route exists (both switch values, `-DPerfWarm=10 -DPerfSeconds=10` as the brief says; the flag uses the `-DDPerfView` form):
  `UnrealEditor.exe C:\src\a8_freeform_unreal\DelveDeeperTest\DelveDeeperTest.uproject DemoLevel -game -windowed -ResX=1920 -ResY=1080 -DDPerfView -DDPerfWarm=10 -DDPerfSeconds=10`
  Switch 1 adds `-DDWallsFixed=1`; switch 0 adds `-DDWallsFixed=0`. Both runs should also be given the same room (the perf-view room is a proxy count, not a sightline test).
- The CSV is expected under `Saved/Profiling/CSV/`. The exact name is printed by the game as `DDEVENT perf_view_csv <path>`; not known until the run.
- Expected draw-call effect (STATIC reasoning, a prediction, NOT a measurement): sharing meshes and materials reduces the number of distinct meshes and materials (126 meshes instead of one per surface), but Unreal still issues one draw per component without instancing or merging. Round 2 is forbidden from merging or instancing, so draw calls are expected to stay close to the round 1 figure (158 in the editor-viewport capture). I cannot say they fell. What stops it is the same as round 1: the one-draw-per-component rule, plus no perf-view run.
- Screenshots of the same view per switch: NOT RUN (needs the same game-session route).

### NOT RUN (round 2)

- Perf-view CSV draw calls and primitives, both switch values: NOT RUN (no route; see above).
- One picture of the same view per switch: NOT RUN (same reason).
- Plain door and secret door open at switch 1, and hero stopped by a wall at switch 1: NOT RUN. The editor-mode scripts do not play. They need a play session.
- Packaged Shipping build: NOT RUN (`orchestration/unreal_package.sh` not run by me). The Shipping-safety claim (points 6 and the guard audit) is STATIC only.
- Eight-way speed test (fps limit on/off × epic/medium × fixed/current walls): NOT RUN by me; the Producer runs it.
- Lighting of runtime-created Static meshes without lightmaps: not checked in a game session (QA Tester).
- The 1-in-8 test-only wall height: not changed, not compensated for (full reference height assumed for every rule).

### Tiling and rounding (STATIC, not measured in the engine)

- The 100 cm material repeat (wall and floor import scripts, `REPEAT_CM = 100`) is NOT verified in the engine: the T006 check (`work/T006/code-after-town/Tests/wall_stone_r3_result.txt` line 13) could not read the material's expressions (protected). The key modulo 800 covers 100 cm, so it is still correct if the repeat is 100, but this is unverified.
- Half-precision UVs: outside the editor, the per-LOD full-precision UV override is editor-only (`StaticMesh.cpp`, `#if WITH_EDITOR`), so UVs may be half precision. At UV values near 2 the half-float step is about 0.001 UV, which is about 0.4 cm on the surface. A small known deviation; not visible at this scale as far as can be told. Not measured.

## Round 3 (brief `work/T008/briefs/T008-sw-fixed-walls-3.md`)

Scope kept to the brief: `Source/DelveDeeperTest/DDPerfView.cpp` only (the `.h` is unchanged). Nothing else changed. No copies under `work/T008/code/`.

### Fix 1: the view was placed with torches=0

- Cause (STATIC, read from the code): the room pick counted `Floor->GetHolderPlaces()`, which lists the 95 empty holder spots, not burning torches. A fresh test hero has no player-placed torches, so a holder-based count is 0 by construction. The log line `DDEVENT perf_view_pick ... torches=0` was therefore not a fact about the walls.
- Fix: the pick now counts burning light (the fixed wall torches, which the floor spawns as attached `APointLight` actors in `DDSpawnTorches`, `ddfloor_torches.cpp`) plus lit `ADDTorchHolder` actors (`IsLit()`). A point light counts when its `UPointLightComponent` is registered and `Intensity > 0`. Town lamps are `UPointLightComponent`s on layout actors, not `APointLight` actors, so they are not counted. The floor's 95 empty holder spots are no longer counted.
- Choice rule: for each room (name order) and each facing (0, 90, 180, 270 degrees), score = pieces + burning torches inside the room rectangle and the 90-degree cone. Best score wins; ties keep the first (strict `>`), so the same build gives the same pick every run. The log line is unchanged: `DDEVENT perf_view_pick room=<id> yaw=<deg> pieces=<n> torches=<n>`.
- Known limit: pieces counts every registered mesh component on non-pawn actors. It is not split into walls, floor and ceiling. Do not read the `pieces=` figure as a wall count.
- NOT VERIFIED (no game session): that the torch light positions fall inside the room rectangle (the inward offset suggests yes); that the picked room has torches > 0. The next `-game` run shows it in the pick line.

### Fix 2: no picture

- The picture is asked for in `StopProfile()`, after `csvprofile stop`, so it cannot disturb the numbers. Scene only (`bInShowUI = false`).
- Path: `Saved/Screenshots/PerfView/perf_view_<YYYYMMDD-HHMMSS>.png` (the folder is created if missing).
- The CSV wait does not close the game until the file exists (`ShotDone()`, up to 60 polls at 1 s). Log: `DDEVENT perf_view_shot <path>` when the file is on disk, or `DDEVENT perf_view_shot_missing <path>` if it never appears.
- NOT VERIFIED: that the file is written and shows the hero in the chosen room. Needs the `-game` run.

### Build

- Command: `orchestration/unreal_build.sh` (once, in the background).
- Log: `work/unreal_logs/build_20261228T010845Z.log`. Exit code 0; `Result: Succeeded`; `[1/4] Compile [x64] DDPerfView.cpp`; `UnrealEditor-DelveDeeperTest.dll` present in `Binaries/Win64/`.
- Warnings: a grep of the log for `DDPerfView.cpp(` and `warning C` / `error C` found none from my file. Evidence: EXECUTED (compile and link only).

### NOT RUN (round 3)

- The `-game -DDPerfView` run: NOT RUN by me (I cannot start a game session). The Producer runs it. Once it has run, check: the pick line shows `torches` > 0; the CSV exists (`DDEVENT perf_view_csv`); the picture exists (`DDEVENT perf_view_shot`).
- Picture content and whether the hero is in the chosen room: NOT RUN.
- Room-rectangle containment of the torch lights: NOT VERIFIED (see above).
- Sightlines: the room pick is a proxy count, not a line-of-sight test. Full reference wall height (+410, ceiling on top, eye at +110) is assumed for any sightline reasoning; the 1/8 test walls are not compensated for.
- Round 1 captures: the two 158-draw-call captures (185147 and 185435) are marked NOT VALID in the Round 1 table above. The 1933-draw capture (184852) is not marked NOT VALID by this round; it is unexplained and not used.

## Round 4 (brief `work/T008/briefs/T008-sw-fixed-walls-4.md`)

Scope kept to the brief: `Source/DelveDeeperTest/DDPerfView.cpp` only, `PrepareHero` pick block and a new helper. Nothing else changed. No copies under `work/T008/code/`. The header comment (line 2, "PROPOSAL: not yet compiled") was left as is.

### Fix: the pick is decided by burning torches, not by pieces plus torches

- Cause (from the 8:12 PM run, Producer's report): the Round 3 score added pieces and torches together, so a passage (`room=c_11_5 yaw=90 pieces=30 torches=0`) could win on piece count and show a dark view.
- New rule (STATIC, read from the code):
  - `BestView(Rects, Points, Burning, bIncludePassages)` scores each room (ids in name order) at each facing (0, 90, 180, 270 degrees).
  - A candidate wins on more torches. Pieces settle only a tie (same torches, more pieces). A tie that is still level keeps the first candidate found, so the same build gives the same pick every run.
  - Torch count: the room's box grows by `TorchReachCm = 150` cm on each side, so a wall torch just outside its room counts. The torch must also lie in the 90-degree cone of the facing.
  - Pieces: counted inside the room's own box (unchanged from Round 3).
  - Passages (ids starting `c_`) are skipped on the first pass. A second pass includes them only when the first pass finds no torch in any room view.
  - If the winner still has 0 torches, the run fails with `DDEVENT perf_view_error no_torch_in_view room=<id> yaw=<deg> pieces=<n>`. A dark view cannot pass as a test.
  - Log line unchanged in format: `DDEVENT perf_view_pick room=%s yaw=%d pieces=%d torches=%d`.
- Checked by Grep: no leftover `BestScore`, `BestPieces`, `BestTorches`, `TorchCount` or `no_room_with_pieces` in the source tree. The new names `FPerfPick`, `TorchReachCm` and `BestView` occur only in `DDPerfView.cpp`.

### Build

- Command: `orchestration/unreal_build.sh` (once, in the background; no second build started).
- Log: `work/unreal_logs/build_20261228T011613Z.log`. Exit code 0; `Result: Succeeded`; `[1/4] Compile [x64] DDPerfView.cpp`; `[2/4] Link [x64] UnrealEditor-DelveDeeperTest.dll`.
- Warnings: a grep of the log found no `warning C` or `error C` lines. The only other hit on `DDPerfView` is the unity-exclusion list in the build header, which is not a warning. The DLL is present in `Binaries/Win64/` (Glob) and was relinked in this build. Evidence: EXECUTED (compile and link only).

### NOT RUN (round 4)

- The `-game -DDPerfView` run: NOT RUN by me (I cannot start a game session). The Producer runs it. Check the pick line for `torches` > 0, and that no `perf_view_error` line appears.
- Whether the chosen room holds the hero and the picture is right: NOT RUN.
- Known limit: a torch near a room boundary is inside the 150 cm reach of both neighbouring rooms, so it can count for two rooms. The pick then depends on the tie-break order (name order, then yaw).
- Known limit: `pieces=` is still the count of registered mesh components inside the room box, not walls, floor or ceiling. The pick is a proxy count, not a sightline test. Full reference wall height (+410, ceiling on top, eye at +110) is assumed for any sightline reasoning; the 1/8 test walls are not compensated for.

## Round 5 (brief `work/T008/briefs/T008-sw-fixed-walls-5.md`)

Scope kept to the brief: one change in `Source/DelveDeeperTest/DDPerfView.cpp`, `PrepareHero`, the burning-light loop. Nothing else changed. `ddfloor_torches.cpp` was read only and is not edited. No copies under `work/T008/code/`.

### Fix: every registered wall torch light counts, whatever its intensity

- Cause (Producer's round 4 report, checked by reading `ddfloor_torches.cpp`, STATIC): `DDUpdateTorchFlicker` sets each torch light to `BaseIntensity * Scale * F * Fade` (line 721). `Fade` is 0 for a torch at or beyond `TorchCullDistance` (1400 cm, line 698). `PrepareHero` runs before the hero is on the floor, so the camera is not near the torches and every torch light reads 0. The old `LightComp->Intensity > 0.f` test then dropped all 115 lights, so `no_torch_in_view` fired.
- Change (STATIC): the loop now keeps a light when `LightComp->IsRegistered()` is true. The intensity test is removed. The comment above the loop is rewritten to say so.
- Hand torch is not counted, by construction (STATIC): the loop iterates `TActorIterator<APointLight>`. The only `SpawnActor<APointLight>` in the project is the wall torch in `SpawnTorch` (`ddfloor_torches.cpp` line 411; Grep of `Plugins` and `Source`). The hero's hand torch is a `UPointLightComponent` added to the pawn in `DDAttachTorchFire` (`ddfloor_torches.cpp` lines 483 to 497), not an `APointLight` actor, so the iterator never returns it. The lamp in `DDSceneLayout.cpp` line 277 is also a component (`NewObject<UPointLightComponent>(Owner)`), not an `APointLight` actor, so it is not counted either.
- Far lights: unchanged. `BestView` still grows each room box by `TorchReachCm = 150` cm (line 142), so a light far from every room does not count.
- Log line format unchanged: `DDEVENT perf_view_pick room=%s yaw=%d pieces=%d torches=%d`; the guard line is unchanged too.

### Build

- Command: `orchestration/unreal_build.sh` (once; no second build).
- Log: `work/unreal_logs/build_20261228T011938Z.log`. Exit code 0 (`EXIT=0`); `Result: Succeeded`; `[1/4] Compile [x64] DDPerfView.cpp`; `[2/4] Link [x64] UnrealEditor-DelveDeeperTest.dll`.
- Warnings: a Grep of the log for `DDPerfView` with `warning` or `error`, and for `warning C` or `error C`, found nothing. Evidence: EXECUTED (compile and link only).

### NOT RUN (round 5)

- The `-game -DDPerfView` run: NOT RUN by me (I cannot start a game session). The Producer runs it. Pass check: the pick line shows `torches` > 0 and no `perf_view_error` line appears.
- Whether the chosen room holds the hero and the picture is right: NOT RUN.
- Known limit: the loop takes every `APointLight` actor in the level. None is in the source besides the torches, but a light placed by hand in the map (`.umap`, binary) would also count if it sits inside a room's reach box. I cannot read the map from here; the view run will show it as an extra count.
- Known limit (from round 4, unchanged): a torch near a room boundary can count for two rooms, and `pieces=` is still a proxy count, not a sightline test. Full reference wall height (+410, ceiling on top, eye at +110) is assumed for any sightline reasoning; the 1/8 test walls are not compensated for.

## Round 6 (brief `work/T008/briefs/T008-sw-fixed-walls-6.md`, piece: fixed-walls)

Purpose: the Producer's Shipping packaging failed at `DDFloorMapActor.cpp(1170,51)`: `error C2440: cannot convert from 'initializer list' to 'FStaticMaterial'`. The editor build could not show it, because the third constructor argument exists only under `WITH_EDITORONLY_DATA`. Scope kept to the brief: one line-group fix, a guard sweep, one build. No other code changed. No copies under `work/T008/code/`.

### Fix 1: the shared pattern mesh's material slot (`DDFloorMapActor.cpp`, `GetSharedThemeMesh`, lines 1170 to 1175)

- Before: `Mesh->GetStaticMaterials().Add(FStaticMaterial(UMaterial::GetDefaultMaterial(MD_Surface), SlotName, SlotName));`
- After: `FStaticMaterial Slot(UMaterial::GetDefaultMaterial(MD_Surface), SlotName);`, then `#if WITH_EDITORONLY_DATA` / `Slot.ImportedMaterialSlotName = SlotName;` / `#endif`, then `Mesh->GetStaticMaterials().Add(Slot);`. A comment above it says why.
- Why this keeps the stone (STATIC, engine source, `UE_5.8/Engine/Source/Runtime/Engine/`):
  - `Classes/Engine/StaticMesh.h` 486 to 498: the constructor's third parameter `InImportedMaterialSlotName` sits under `#if WITH_EDITORONLY_DATA`; the two-argument form exists in every build.
  - `Classes/Engine/StaticMesh.h` 506 to 515: `MaterialSlotName` is the member that the non-editor path uses. `ImportedMaterialSlotName` is also a member, and it is not behind an `#if` in the header; see ISSUES.
  - `Private/StaticMesh.cpp` 8639 to 8687 (`BuildFromMeshDescription`): each polygon group's slot name is taken from the mesh description and matched to `GetStaticMaterials()` with `M.MaterialSlotName == MaterialSlotName` (`IndexOfByPredicate`). The two-argument constructor sets `MaterialSlotName`, so the walls' slot is found.
  - `Private/StaticMesh.cpp` 8917 to 9016 (`BuildFromMeshDescriptions`): under `#if !WITH_EDITOR` it runs `check(Params.bFastBuild)`, and `bFastBuild = true` is set in the code. The fast path calls `BuildFromMeshDescription` with the same slot matching.
  - `Classes/Engine/StaticMesh.h` 1838 to 1891: the `FBuildMeshDescriptionsParams` fields the code sets (`bFastBuild`, `bBuildSimpleCollision`, `bAllowCpuAccess`, `bMarkPackageDirty`) are not behind an editor guard.
- Conclusion (STATIC): the walls keep their stone material in a non-editor build, because the slot is matched by name, which the two-argument constructor sets.

### Sweep: editor-only code in rounds 1 to 5 (own new code only)

Every conditional-compilation guard and every editor-only call in the brief's files was read. Result: no unguarded editor-only use. Nothing else changed.

| Where | What | Verdict |
|---|---|---|
| `DDFloorMapActor.cpp` 29 to 33 | `#if WITH_EDITOR` includes `Editor.h`, `NotificationManager.h`, `SNotificationList.h` | Guarded; correct. |
| `DDFloorMapActor.cpp` 77 to 79 | `SetActorLabel` | Guarded (`WITH_EDITOR`); correct. |
| `DDFloorMapActor.cpp` 253 to 255 | `SetIsTemporarilyHiddenInEditor` | Guarded; correct. |
| `DDFloorMapActor.cpp` 872 to 883 | `GEditor->MoveViewportCamerasToBox` | Guarded; correct. |
| `DDFloorMapActor.cpp` 1422 to 1432 | `GEditor`, `FSlateApplication`, `FSlateNotificationManager` | Guarded; correct. |
| `Public/Core/dd/ddfloor_visibility.h` 21 to 23 | `SetIsTemporarilyHiddenInEditor` | Guarded; correct. |
| `DDFloorMapActor.h` and `ddfloor_*.h/.cpp` | No `#if` lines; no editor-only API | Clean. |
| `DDPerfView.h/.cpp` (`Source/DelveDeeperTest/`) | No `#if` lines; no editor-only API, no `GEditor`, no Slate | Clean. |
| `DelveDeeperContent.Build.cs` | `MeshDescription` and `StaticMeshDescription` are in `PrivateDependencyModuleNames` (shipping). `UnrealEd`, `Slate`, `SlateCore` are only under `Target.bBuildEditor` | Correct as it stands; no change. |

Not mine, read only: `DDViewArms.cpp` line 358 reads `GetStaticMaterials()` for an existing mesh. It does not construct `FStaticMaterial`, so it has no constructor issue.

Load-by-path calls (`LoadObject` with `/Game/...` or `/Engine/...` paths, in `ddfloor_doors.cpp`, `ddfloor_torches.cpp`, `ddfloor_walls.cpp`, `ddfloor_floors.cpp`, `DDFloorMapActor.cpp`) are not editor-only, so they compile in Shipping. At run time in a packaged build, the `/Game/` paths only load if the assets are cooked; if one is missing the code uses its fallback (checker or cube). This is a runtime check, not a compile issue, and it is NOT verified here.

### Build

- Command: `orchestration/unreal_build.sh` (short form; run once, alone, in the background).
- Log: `work/unreal_logs/build_20261228T014724Z.log`. `EXIT=0`; `Result: Succeeded`.
- Steps: `[1/4] Compile [x64] DDFloorMapActor.cpp`; `[2/4] Link [x64] UnrealEditor-DelveDeeperContent.dll`; `[3/4] Link ... .lib`. The log has no `warning` or `error` lines.
- Evidence: EXECUTED (editor build only).

### NOT RUN (round 6)

- Shipping compile and link: NOT RUN by me. An editor build does not prove a Shipping build. The Producer's Shipping packaging is the proof; I did not run `unreal_package.sh`.
- The walls' stone in a packaged build: NOT RUN. The STATIC evidence above is the basis; a packaged run or a screenshot would confirm it.
- Any play or view test: NOT RUN (no change to behaviour beyond the slot's construction).

## ISSUES

- Owner: Producer. Round 5: run the view once with `-game -DDPerfView` and read the pick line. Pass: `torches` > 0 and no `perf_view_error`. Log for this build: `work/unreal_logs/build_20261228T011938Z.log`.
- Owner: development-software-engineer. Round 5 build PASS (`build_20261228T011938Z.log`); the view is unverified until the Producer's run.
- Owner: Producer. Round 4: run the view once with `-game -DDPerfView` and read the pick line. Pass: `torches` > 0 and no `perf_view_error`. If `perf_view_error no_torch_in_view` appears, the level has no torch in any room view within 150 cm, and the report should say so rather than pick a dark view. Log: `work/unreal_logs/build_20261228T011613Z.log` (build), this round's code is the build of record.
- Owner: development-software-engineer. Round 4 build PASS (`build_20261228T011613Z.log`); the view is unverified until the Producer's run.
- Owner: Producer. Round 3: run the view once with `-game -DDPerfView` (switch as needed). Read the pick line (torches > 0?), the CSV line and the screenshot line; the picture is the check that the hero is in the chosen room. Reply "built" is in place: the code compiled; the view itself has not run.
- Owner: development-software-engineer. Round 3 build PASS (`build_20261228T010845Z.log`); the view and picture are unverified until the Producer's run.
- Owner: Producer. CORRECTED in round 2: items 2 and 3 do not need a material decision (see Round 2). Round 1 wording withdrawn.
- Owner: Producer / user. The perf view needs a game session (`-game`). No allowed wrapper runs it. Decide whether to allow one, or accept NOT RUN.
- Owner: Producer / QA Tester. WITHDRAWN in Round 3: the 158 vs 158 captures are NOT VALID (scene never drawn; see the Round 1 table). Round 1 draw calls are therefore unknown, not shown to be unchanged. Round 2 shares the pattern meshes and materials but does not merge or instance (brief), so draw calls are expected to stay near 158. No round 2 figure exists yet; measure with the perf view once a route exists.
- Owner: Producer. Perf-view route needed: `-game -DDPerfView -DPerfWarm=10 -DPerfSeconds=10` at switch 1 and switch 0 (command in "Round 2"). No allowed wrapper runs it. Decide whether to allow one; otherwise NOT RUN stands.
- Owner: Producer / QA Tester. Play session needed for the plain door, secret door (switch 1) and hero-stopped-by-wall checks. `door_walk_test.py` can be adapted to set the cvar before play once a route exists.
- Owner: Producer. Packaged Shipping build not run. `orchestration/unreal_package.sh` packages but does not run; the Shipping claim is STATIC. A Shipping run (or the package output) is needed to confirm.
- Owner: Producer. Eight-way speed test (Producer's job): run after this round is accepted. Not run by me.
- Owner: development-software-engineer / Producer. Process error this round: I started a duplicate `orchestration/unreal_build.sh` (b72qcdh5m) while the first (b34n0f786) was still running. The duplicate failed on the same error (`build_20261228T004008Z.log`). No output was changed. No TaskStop tool exists to stop a running command; check that no UnrealBuildTool process is left before the next build.
- Owner: development-software-engineer. `MeshDescription` and `StaticMeshDescription` modules added to `DelveDeeperContent.Build.cs` (for `FStaticMeshAttributes`). `bAllowCpuAccess = true` keeps the index data of the 126 shared meshes CPU-readable (small memory cost); check at the next pass.
- Owner: QA Tester. Lighting of runtime-created Static meshes without lightmaps; mesh counts (126 shared) and the 100 cm material repeat are unverified in the engine.
- Owner: QA Tester. Collision and door checks need a play session per switch. `door_walk_test.py` can be adapted (cvar set before play) once a game session is allowed.
- Owner: QA Tester. Lighting change from Static on runtime-spawned meshes: check in a game session, not in the editor viewport.
- Owner: development-software-engineer (next run). Replace the deprecated `set_level_viewport_camera_info` in the round 1 test scripts (`t008_fixed_walls_1_test.py`, `t008_fixed_walls_0_test.py`). The round 2 scripts do not use it.
- Owner: development-software-engineer. The first switch-1 run's draw-call figures (1933 / 52068) are unexplained; not used.
- Owner: development-software-engineer. The PerfView save redirect in DDGameStore.cpp shares the `Saved` path with the settings job (sw-settings); not checked against it.
- Owner: development-software-engineer. The perf-view room pick is a proxy count, not a sightline test; say so in any result.
- Owner: development-software-engineer. Pre-existing C4996 warning in DDTestInput.cpp (not mine; left alone).
- Owner: Producer. A second build was started during the first; the first build's wrapper hung after the engine exited. Check that no UnrealBuildTool is still running before the next build.
- Owner: Producer. Ledger rows to check: `agent_design/tests/run_ledger.csv`, label prefix T008-sw-fixed-walls.

FACT-FINDERS: research - UE 5.8: do runtime-spawned Static meshes that share one material with per-instance custom primitive data batch into fewer draw calls, and what do the CSV profiler's default categories record for draw calls (so a missing row can be told apart from zero)?
FACT-FINDERS: development-systems-analyst - the draw-call count did not fall in the editor-viewport captures (158 vs 158) after making the shell Static, and the first switch-1 run gave 1933. Is the capture method (editor viewport, 10 s, cold start) the problem, and what should the perf-view run measure instead?

OUTPUTS (crew folder, relative): work/T008/software_report_sw-fixed-walls.md
OUTPUTS (round 1 and round 2 code, under /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/ outside the crew folder; listed relative to that project folder): Plugins/DelveDeeperContent/Source/DelveDeeperContent/Private/Core/ddfloor_walls.cpp; Plugins/DelveDeeperContent/Source/DelveDeeperContent/Private/Core/ddfloor_floors.cpp; Plugins/DelveDeeperContent/Source/DelveDeeperContent/Private/DDFloorMapActor.cpp (round 2: shared pattern meshes, checker on first T key); Plugins/DelveDeeperContent/Source/DelveDeeperContent/Public/Core/dd/ddfloor_walls.h; Plugins/DelveDeeperContent/Source/DelveDeeperContent/Public/DDFloorMapActor.h (round 2); Plugins/DelveDeeperContent/Source/DelveDeeperContent/DelveDeeperContent.Build.cs (round 2: MeshDescription, StaticMeshDescription); Source/DelveDeeperTest/DDPerfView.cpp; Source/DelveDeeperTest/DDPerfView.h; Source/DelveDeeperTest/DDGameStore.cpp; Source/DelveDeeperTest/DDDemoGameMode.cpp; Source/DelveDeeperTest/DDSceneLayout.cpp; Tests/t008_fixed_walls_1_test.py; Tests/t008_fixed_walls_0_test.py; Tests/t008_fixed_walls_r2_1_test.py; Tests/t008_fixed_walls_r2_0_test.py; Tests/t008_fixed_walls_r2_1_result.txt; Tests/t008_fixed_walls_r2_0_result.txt; work/unreal_logs/build_20261227T234305Z.log (round 1 build of record); work/unreal_logs/build_20261228T003842Z.log (round 2, FAIL, fixed); work/unreal_logs/build_20261228T004008Z.log (round 2, duplicate build, FAIL, process error); work/unreal_logs/build_20261228T004258Z.log (round 2, PASS before CPU-access fix); work/unreal_logs/build_20261228T005126Z.log (round 2 build of record, PASS); work/unreal_logs/test_t008_fixed_walls_r2_1_test_20261228T005456Z.log; work/unreal_logs/test_t008_fixed_walls_r2_0_test_20261228T005723Z.log; work/unreal_logs/shots/test_t008_fixed_walls_r2_1_test_20261228T004644Z/ (before CPU fix); work/unreal_logs/shots/test_t008_fixed_walls_r2_1_test_20261228T005456Z/; work/unreal_logs/shots/test_t008_fixed_walls_r2_0_test_20261228T005723Z/; work/unreal_logs/shots/test_t008_fixed_walls_1_test_20261227T234827Z/; work/unreal_logs/shots/test_t008_fixed_walls_0_test_20261227T235122Z/; work/unreal_logs/shots/test_t008_fixed_walls_1_test_20261227T235411Z/

STATUS: built
ISSUES: see the list above. Round 2 code builds (PASS 005126Z) and the editor-mode tests pass at both switch values (r2_1 005456Z, r2_0 005723Z). NOT RUN: the perf-view `-game` runs at both switch values (no allowed route; no round 2 draw-call or primitive figure exists; the draw-call effect is a prediction only); the plain door, secret door and hero-wall checks (no play session); the packaged Shipping build (the Shipping-safety claim is STATIC); and the eight-way speed test (Producer's job, not run by me). The draw-call count did not fall in the round 1 editor-viewport captures (158 vs 158). Items 2 and 3 are built in round 2; no material decision was needed.
