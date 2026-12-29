# What the research team could not find, read by the Producer in the UE 5.8 engine source on this computer (December 27, 2026, 7:03 PM Eastern)

Read in the code, not run.

- **A mesh made while the game runs works in a packaged game, with one condition.** `UStaticMesh::BuildFromMeshDescriptions` (Engine/Private/StaticMesh.cpp, line 8917): in builds without the editor "we can only perform fast mesh builds", so `Params.bFastBuild` must be true. Its default is false (StaticMesh.h, line 1845). Set `bFastBuild = true` and `bCommitMeshDescription = false`, so that the editor takes the same road as the shipped game.
- **Procedural mesh components are the dear kind.** `ProceduralMeshComponent.cpp` line 395 sets `bDynamicRelevance = true` and draws through `GetDynamicMeshElements` (line 309). Each is gathered again on every frame. A static mesh component can keep its draw commands. So the change should help the processor even where draw calls are not grouped.
- **Grouping is on by default** for compatible static meshes: `r.MeshDrawCommands.DynamicInstancing` = 1 (Renderer/Private/SceneRendering.cpp, line 293). Epic's page, found by the research team, says that it needs the same mesh and compatible materials.
- **Draw calls in the CSV** are the category `DrawCall` (RHI/Private/GPUProfiler.cpp, lines 126 and 128). It is on in one kind of build and off in the other, so a missing row does not mean zero.
