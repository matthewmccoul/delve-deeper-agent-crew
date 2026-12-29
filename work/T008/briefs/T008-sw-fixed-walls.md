piece: fixed-walls

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. When in doubt, lean on the fact-finders.

## The lead's words (December 27, 2026)

> lets plan smaller only for now. also, lets plan to test and record cpu and gpu.
>
> I want every combination of: fps limit/no fps limit, epic settings/medium settings, fixed walls share texture/current walls, all tested.

> build the smaller wall change, then test all 8

## What follows is the Producer's, not the lead's

"Smaller" is what the Producer described to the lead as: mark the walls, floors and ceilings as fixed, and have them share one stone material, so that Unreal can group matching pieces itself. The larger change (merging pieces into groups ourselves, for example instanced mesh components) is NOT to be built now.

What was found by reading, not by timing: the floor builds 4,001 pieces, 2,691 of them walls. Each is its own actor, set to `EComponentMobility::Movable`, with its own `CreateDynamicMaterialInstance`. See `SpawnBox` in `Plugins/DelveDeeperContent/Source/DelveDeeperContent/Private/Core/ddfloor_walls.cpp`, `DDSpawnBox` in `ddfloor_floors.cpp`, and `SpawnPiece`, `RegisterThemedSurfaces` and the pattern pieces in `DDFloorMapActor.cpp`. The themed surfaces (3,689 of them) make further material copies: check whether each one also draws a second mesh.

## Build
1. Walls, floors and ceilings that never move become fixed (Static if it works for pieces spawned at play and attached to the owner, otherwise Stationary; say which and why). Doors, secret doors and anything that moves or is shown later must still work.
2. Pieces with the same stone share one material, so the engine can group them.
3. **The look stays.** Each piece now has its own worn-stone and moss tint through the `Color` parameter. Keep it, for example with custom primitive data on the shared material, which does not break grouping. If that needs a setting changed on an existing material, change it and say so. Make no new art; if a new asset is needed, say so in ISSUES for the Asset Curator.
4. **A switch, read when the floor is built**, so that both kinds can be tested in one build: console variable `dd.Walls.Fixed`, 1 = new (the default), 0 = exactly as it is today. It must also work from the command line, as `-DDWallsFixed=0` or `=1`.
5. **A fixed viewpoint for the speed test**: the command line option `-DDPerfView` starts straight in the dungeon with a test hero, with no creation page, no menu and no monsters attacking, standing in the same busy torch-lit room and facing the same way every time. Choose the view with the most pieces and torches in sight. It must not touch the player's saves. Write one log line when it is standing there: `DDEVENT perf_view_ready`. How it then times itself and closes is in `temp_notes/t008-perf-view.md`: read it.

## Working beside another job
sw-settings is running now, in `Source/DelveDeeperTest` (DDMenu) and `Config`. Do not edit `DDMenu*` or `Config`. If its half-finished code stops your build, wait and try again; do not mend it.

## Paths
`C:\src\a8_freeform_unreal\DelveDeeperTest\Plugins\DelveDeeperContent\Source`, `Source\DelveDeeperTest` (only what item 5 needs), `Tests`, the existing stone materials if item 3 needs it, and your report `work/T008/software_report_sw-fixed-walls.md`.

## Done when
- It builds.
- One run with the switch at 1 and one at 0: the same number of pieces, the same tags, collision still stops the hero, one plain door and one secret door still open, and one picture of the same view each way so the look can be compared once.
- From the engine, for each: draw calls and primitives in the perf view (for example `stat scenerendering`, or the CSV profiler), so we know the grouping really happens. If the number does not fall, say so plainly.
- The editor log is read, and new warnings are reported.

The Producer runs the eight-way speed test after this; do not run it yourself. Keep each test run short. Stop limit: 6000 seconds. Say what you ran and what you did not run.

End with STATUS, OUTPUTS and ISSUES.
