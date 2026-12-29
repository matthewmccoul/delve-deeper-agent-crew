I wrote no files. This is the analysis the brief asked for.

---
version: 1 · task: T008 · piece: fixed-walls · author: development-systems-analyst (inquiry run) · inputs read: `work/T008/briefs/T008-inquiry-systems-sw-fixed-walls-2.md`, `work/T008/briefs/T008-sw-fixed-walls.md`, `work/T008/software_report_sw-fixed-walls.md`, the header row and row 300 of all three CSVs in `Saved/Profiling/CSV/` (`Profile(20261227_184852/185147/185435).csv`), and a search of `DDPerfView.cpp` · evidence: STATIC (I read the CSVs; I didn't run anything), plus WEB.

## Summary
The two captures that read 158 didn't measure the walls at all. In both of them every 3D draw column is 0 (`DrawCall/Basepass`, `Prepass`, `ShadowDepths`, `Lights`, `BeginOcclusionTests`), and all 158 draw calls fall under `DrawCall/SlateUI`, which is the editor's own window chrome. So the shell being Static did not leave the count unchanged: the scene was never drawn in either run. The 1,933 run is the only one in which the scene was drawn (switch 1). It splits as Slate 158, Basepass 106, Prepass 105, Lights 62, ShadowDepths 416 and BeginOcclusionTests 1,039. So in that view the walls' own base-pass draws were already few, and most of the count came from occlusion queries and shadow passes. The better question isn't "did 158 fall?" but "which pass carries the cost, and does the perf view actually show the dungeon?"

## What I noticed
- **158 is editor UI only (observed).** In row 300 of both 185147 and 185435: `RHI/DrawCalls` 158 equals `DrawCall/SlateUI` 158, and every scene draw category is 0. The same holds in row 3 of 185147 (Slate 163). Two runs giving exactly 158 and 1,778 to the digit was already a warning sign: 4,001 pieces changed nothing at all.
- **Why the viewport didn't draw (inferred, not proven).** The 184852 CSV has world-tick and physics columns (`Ticks/DDFloorMapActor`, `Exclusive/GameThread/TickActors`, `Physics`). The 185147 and 185435 CSVs have none. That fits a level viewport that wasn't realtime, or an editor throttled in the background. The engineer's own report says the manual shots showed "editor behind another window". FrameTime 16.67 ms in all three means the frame rate was capped, so the timing columns don't show headroom either.
- **The 1,933 run is the only real sample (observed), but it has no switch-0 run to compare against.** Its 1,039 occlusion queries and 416 shadow-depth draws come from the number of primitives and the lights. Static or Movable mobility doesn't change those directly. `GPUSceneInstanceCount` is 5,645 in all three runs, so all the pieces were in the scene each time.
- **What the Producer added fits this (likely).** Making the hidden cubes Static changes little. The visible pattern pieces are each a `UProceduralMeshComponent` with their own mesh and their own dynamic material. Procedural meshes are likely drawn through the dynamic, uncached path, which doesn't auto-instance (WEB, medium confidence; see below). The shared `UStaticMesh` in sw-fixed-walls-2 is the right lever, but it will only merge draws if the material is also shared. A per-piece dynamic material instance with a per-piece `Color` would still keep the draws apart (STATIC reasoning, medium confidence).

## Patterns
This piece repeats the T008 chest lesson (`temp_notes/t008-giant-chests.md`): the check "passed" without anyone looking at whether the thing was actually in the measurement. The test asserted that a CSV existed and had a number in it. It never asserted that the scene was drawn. (Inference.)

## Questions I asked
- *What evidence would show this is true?* For a draw-call claim, the evidence is the split by pass, not the total. Asking that turned up the Slate-only finding.
- *Is this the real problem, or a symptom?* The "outlier" set aside as unexplained is the one valid sample. The two that agreed are the broken ones.

## What I looked into
- [Epic: Mesh Drawing Pipeline](https://dev.epicgames.com/documentation/en-us/unreal-engine/mesh-drawing-pipeline-in-unreal-engine) (searched 2026-12-27). Dynamic instancing happens per mesh draw command. Draws that need per-command bindings, or take the dynamic path, don't instance. Medium confidence for UE 5.8.
- [Epic: auto-instancing](https://dev.epicgames.com/documentation/unreal-engine/auto-instancing-on-oculus-in-unreal-engine). Uncached draws don't auto-instance. Material parameters alone don't block it from 4.25 on. `r.MeshDrawCommands.LogDynamicInstancingStats 1` prints instancing statistics. Medium confidence.
- [Forum: procedural mesh draw calls](https://forums.unrealengine.com/t/procedural-mesh-component-rendering-performance-concerns/355859/2). In one project, many procedural mesh components meant many draws, and lights and shadows multiplied them. Low to medium confidence; anecdotal.
- No one could tell me whether a dynamic material instance on a Static mesh still merges in UE 5.8. Not found; it can be measured with the stat above.

## Proposals
**PROPOSAL (method; no change to constraints or authority). What the perf-view run should measure.** Yes, the perf view is the right place: a `-game` session draws no editor Slate and keeps a realtime camera. Read it like this:
1. **Check the capture first.** Reject any CSV where `DrawCall/Basepass` is 0 on most rows. Also look at one screenshot to confirm the hero is standing in the chosen room.
2. **Record the split by pass, not only the total.** For each run: `RHI/DrawCalls`, `RHI/PrimitivesDrawn`, `DrawCall/Basepass`, `Prepass`, `ShadowDepths`, `Lights`, `BeginOcclusionTests` and `SlateUI`. Take the median over the sample window, after warm-up, excluding rows with `PSO/PSOMisses` above 0.
3. **Timing:** `GameThreadTime`, `RenderThreadTime`, `RHIThreadTime`, `GPUTime`, `FrameTime`. These are only meaningful in the runs with no frame limit. In the capped runs, report thread times as headroom.
4. **Repeats:** run each of the eight cells at least twice, changing the order, and report the spread. One sample of 65 ms against 7.6 ms is noise.
5. **Optional:** add `r.MeshDrawCommands.LogDynamicInstancingStats 1` once per switch, to see directly whether merging happens.
6. **What to expect:** Basepass and Prepass should fall only after sw-fixed-walls-2 shares the mesh and the material. Occlusion queries and shadow depths may barely move. If they stay at about 1,450 of about 1,930, then grouping the walls was never the main cost, and that belongs in front of the lead before any larger merge is planned.

Alternative: if no `-game` session is allowed, the editor runs can still be saved. Force a realtime viewport and focus the window, then apply the same Basepass-above-0 check. That is weaker evidence.

STATUS: done
OUTPUTS: none
ISSUES:
- Owner: Producer. The editor-viewport captures from sw-fixed-walls (158 / 1,778) are not valid draw-call evidence; don't use them in the eight-way comparison. The 1,933 / 52,068 run is valid but has no switch-0 run to compare against.
- Owner: development-software-engineer (sw-fixed-walls-2). A shared `UStaticMesh` merges draws only if the material is shared too. A per-piece dynamic material instance would still break merging, so keep the tint in custom primitive data. Not measured.
- Owner: Producer / QA Tester. Add the Basepass-above-0 validity check to every perf-view result before reading any number from it.
