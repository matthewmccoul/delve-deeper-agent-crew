# Report: UE 5.8 batching of runtime Static Meshes, and CSV draw-call rows

## Answer first
- Not settled. No source I could read says whether runtime-built Static Meshes sharing one mesh and one material, with per-instance custom primitive data (CPD), batch in UE 5.8.
- Documented conditions (Epic page, UE 5.9 header): auto-instancing merges draws only when objects reference the same Static Mesh and compatible materials (same textures and uniform buffers). The page does not mention CPD.
- Nobody found the CSV Profiler's default draw-call row. Treat a missing draw-call row as unknown, not zero.

## Missing notes
- None. n1.md to n4.md are all present.

## Findings, with sources
- Same mesh plus compatible material is the documented merge condition. Per-object uniform buffers (e.g. indirect lighting cache without lightmaps) block merging. Verify with `r.MeshDrawCommands.LogDynamicInstancingStats 1`. Source: https://dev.epicgames.com/documentation/unreal-engine/auto-instancing-on-oculus-in-unreal-engine (page header says UE 5.9; I read it with WebFetch).
- Draw-call stats were broken from UE 5.6. Staff reply (Luke Thatcher, Oct 22 2025; bug UE-350063). Fix "stat DrawCount" was implemented Nov 11 2025 and, per the Nov 13 2025 reply, "will be UE 5.8 when that change is officially shipped." Source: https://forums.unrealengine.com/t/frhidrawstatscategory-stopped-providing-stats-in-ue-5-6/2684677. This is a forum reply, not official docs; the 5.8 release itself was not checked.
- Same thread: `profilegpu` in 5.6 has a draw-call column per RHI breadcrumb (Oct 23 2025). Same source.
- Community test, UE 5.3, Feb 2024 (not official): non-Nanite meshes showed no batching even with one shared material; for Nanite, CPD variation batched like one material. Source: https://forums.unrealengine.com/t/how-to-batch-objects-in-unreal/1695200 (kurylo3d posts Feb 17 and 19 2024). A community reply said nothing is automatic beyond instancing (MostHost_LA, Feb 17 2024).
- Instanced Static Mesh (ISM) is the documented route to fewer draws: components "combine draw calls" of identical meshes. All instances in one component share mesh, material and settings. Source: n3 cites the Epic ISM overview (UE 5.9 docs); I did not open it.
- CPD on ISM: one forum user (Fafhrd, May 25 2024) said "Primitive Custom Data is ignored"; another (Kettenotter, same day) said "I couldn't reproduce your issue." Source: https://forums.unrealengine.com/t/tips-custom-primitive-data-and-per-instance-custom-data/1212364. No post in that thread says CPD breaks batching.
- Our files (n3, not all re-checked by me): the brief's plan is Static for fixed pieces plus one shared stone material, with tint via CPD. Each wall/floor piece calls `CreateDynamicMaterialInstance` on its own (ddfloor_walls.cpp:101; ddfloor_floors.cpp:58). Each pattern is a `UProceduralMeshComponent` (DDFloorMapActor.cpp:1121-1133). The reply log's switch runs record PrimitivesDrawn, GPUSceneInstanceCount and similar columns, but no draw-call column name appeared in the fragments n3 could read. The engineer's claim that Static alone does not cut draw calls is unverified.

## Where the notes disagreed
- n2's "94 draw calls down to 46" from the Epic CPD page: I opened that page. It is empty (title and table of contents only). Discarded.
- n2's "40 components, 7 draw calls" from the 1212364 thread: I read the thread. No such post exists. Discarded.
- n1 and n2 on CPD and batching: n1's UE 5.3 findings and n2's CPD-ignored reports both come from forum posts, and neither is tested on 5.8. Unresolved.
- n3's note on the Epic ISM overview says CPD "reduces draw calls further"; I did not verify this, so I treat it as n3's report only.

## Not found
- Any 5.8 source on runtime Static Mesh batching with CPD (searched: Epic auto-instancing, CPD, and ISM pages; forum threads).
- Whether ProceduralMeshComponent can ever be grouped (no note covers it).
- Whether `UStaticMesh::BuildFromMeshDescriptions` works in a packaged Shipping build, and with what settings (no note searched for it).
- The CSV Profiler default category list, and whether draw calls are on by default. The current dev.epicgames.com CSV page returned only "Table of Contents"; the 4.27 CSV page returned 403 (n1).
- The name of the CSV draw-call row in our reply log.

## Unsure (my own conclusions, not stated by any source)
- Runtime spawning probably does not change the batching rules, but this is inference from the documented conditions.
- Measuring is the only reliable check: `LogDynamicInstancingStats`, `stat DrawCount` (on 5.8 once shipped), or `profilegpu` on a packaged 5.8 build.
