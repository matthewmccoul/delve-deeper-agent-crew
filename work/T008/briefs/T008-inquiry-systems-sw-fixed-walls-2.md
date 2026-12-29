piece: fixed-walls

# development-systems-analyst - the draw-call count stayed at 158 after making the shell Static, and the first switch-1 ru

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

development-systems-analyst - the draw-call count stayed at 158 after making the shell Static, and the first switch-1 run gave 1933. Is the 10-second editor-viewport capture the problem, and what should the perf-view run measure instead?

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
- Dec 27, 6:59 PM, sw-fixed-walls-2: running since 6:59 PM. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fixed-walls-2__20261227T235948Z.json

## Added by the Producer (not the engineer's words)

The engineer's picture of the obstacle was incomplete. Read in `DDFloorMapActor.cpp` (`RegisterThemedSurfaces`, `ApplySurfaceLook`), not measured: what a player sees is not the tinted cube, which is hidden, but a pattern laid over it. The patterns already share two plain materials (M_WallStone, M_FloorStone). Each pattern is its own `UProceduralMeshComponent` with its own mesh. The next round (brief `work/T008/briefs/T008-sw-fixed-walls-2.md`, running now) gives matching pieces one shared `UStaticMesh`, made while the game runs.

Take that into account when you judge the 158 and the 1,933. Then say whether the perf view, which stands in the dungeon in a real `-game` session, measures the right thing, and what to read from it. The Producer starts that session, since no wrapper of the crew's does.
