piece: fixed-walls

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. When in doubt, lean on the fact-finders.

## The lead's words (December 27, 2026)

> lets plan smaller only for now. also, lets plan to test and record cpu and gpu.
>
> I want every combination of: fps limit/no fps limit, epic settings/medium settings, fixed walls share texture/current walls, all tested.

> build the smaller wall change, then test all 8

## What follows is the Producer's, not the lead's

Your first round (`work/T008/software_report_sw-fixed-walls.md`) made the pieces Static and built the switch and the perf view. Items 2 and 3 stopped on a material decision. **That decision is not needed, and the Producer's first brief was wrong about it.** Read by the Producer in `DDFloorMapActor.cpp`, `RegisterThemedSurfaces` and `ApplySurfaceLook`:

- The surface a player sees is not the cube with its own tint. In the default look the cube is hidden and only gives collision.
- What is seen is the "pattern" laid over it, and the patterns already share `M_WallStone` and `M_FloorStone` as they are. So the per-piece tint is not on screen, and there is nothing to keep with custom primitive data.
- Each pattern is its own `UProceduralMeshComponent` with its own mesh. Different meshes cannot be grouped, whatever their material. This looks like the real obstacle. It was read, not measured.

Make no new material and change none.

## Build, only when `dd.Walls.Fixed` is 1
1. Draw each pattern with a `UStaticMeshComponent` whose mesh is shared by every matching piece. The pattern's UV is world distance and the stone repeats every 100 cm, so two boxes with the same size and the same position within that repeat have the same picture: they can share one mesh. Keep a cache by size and by offset within the repeat (rounded sensibly), and make a mesh only for a new key, for example with `UStaticMesh::BuildFromMeshDescriptions`. Check the repeat in the material before you rely on it, and check the T key's checker too: its square is 400 cm, so key on 400 if the checker needs it, and say how many meshes each choice gives.
2. The same faces, UVs, normals and tangents as `BuildThemeBox` gives now, so the look stays. No collision on the pattern. The mesh must be made in a way that works in the packaged Shipping game and not only in the editor: name the engine code you relied on.
3. Make the checker's dynamic material only when the T key is first pressed, not 3,689 of them at the start.
4. The pattern components become Static like their cube.
5. With the switch at 0, everything is exactly as it was before round 1: Movable, procedural patterns, checker copies made at the start.
6. Log once: `DDEVENT walls_shared <surfaces> <distinct meshes>`.

This is still the smaller change. Do NOT merge pieces or build instanced mesh components.

## Done when
- It builds. No code the shipped game calls sits inside an `#if !UE_BUILD_SHIPPING` or `WITH_EDITOR` block (that slip was made in another piece today).
- One perf-view run with the switch at 1 and one at 0 (`-DDPerfView`, short: `-DDPerfWarm=10 -DDPerfSeconds=10`). For each: the draw calls and primitives from the CSV, and one picture of the same view. If draw calls do not fall, say so plainly and say what you think stops it.
- The T key still swaps the look and swaps it back; one plain door and one secret door still open at switch 1; the hero is still stopped by a wall. What round 1 already showed and this does not touch need not be run again.
- The exact perf-view command line that you ran, and the CSV file it made, are in the report.
- New warnings in the editor log are reported.

The Producer runs the eight-way speed test after this; do not run it.

Paths: `C:\src\a8_freeform_unreal\DelveDeeperTest\Plugins\DelveDeeperContent\Source`, `Source\DelveDeeperTest\DDPerfView*`, `Tests`, and your report: add a "Round 2" section and correct what round 1 says about items 2 and 3. Do not edit `DDMenu*` or `Config`. Stop limit: 5400 seconds. Say what you ran and what you did not run. End with STATUS, OUTPUTS and ISSUES.
