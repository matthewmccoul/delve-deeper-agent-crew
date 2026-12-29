# research - UE 5.8: do runtime-spawned Static meshes that share one material with per-instance custom primitive data batc

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

research - UE 5.8: do runtime-spawned Static meshes that share one material with per-instance custom primitive data batch into fewer draw calls, and what does the CSV profiler's default set record for draw calls, so a missing row can be told apart from zero?

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-fixed-walls ended at Dec 27, 6:59 PM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-fixed-walls.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fixed-walls__20261227T230116Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (fixed-walls)

- Dec 27, 6:59 PM, sw-fixed-walls: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fixed-walls__20261227T230116Z.json

## Added by the Producer (not the engineer's words)

The engineer's picture of the obstacle was incomplete. Read in `DDFloorMapActor.cpp` (`RegisterThemedSurfaces`, `ApplySurfaceLook`), not measured: what a player sees is not the tinted cube, which is hidden, but a pattern laid over it. The patterns already share two plain materials (M_WallStone, M_FloorStone). Each pattern is its own `UProceduralMeshComponent` with its own mesh. The next round (brief `work/T008/briefs/T008-sw-fixed-walls-2.md`, running now) gives matching pieces one shared `UStaticMesh`, made while the game runs.

So the question that matters most is: in UE 5.8, (a) do components that share one runtime-built UStaticMesh and one material get grouped into fewer draw calls (automatic instancing), and does Static or Movable change that; (b) can procedural mesh components ever be grouped; (c) does `UStaticMesh::BuildFromMeshDescriptions` work in a packaged Shipping game, and with what settings; (d) which CSV profiler rows give draw calls and primitives. Put no project name or detail in an outside search.


Read every note in /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-fixed-walls.1-190025/ (n1.md to n4.md), and name any that is missing. Open the source yourself where two notes disagree or where a finding decides the answer. Throw out what no source carries. Write the report, at most 700 words: the answer first, then the findings with their sources, where the notes disagreed, and what nobody could find. This replaces the 350-word limit in your own note.


Your team's notes, and no other team's:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-fixed-walls.1-190025/n1.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-fixed-walls.1-190025/n2.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-fixed-walls.1-190025/n3.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-fixed-walls.1-190025/n4.md
