piece: fights

# Systems Analyst - why `dungeon_layout.json` has no door piece for e29 or c_5_3 (or e26 and c_3_0), and whether a wanderi

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

Systems Analyst - why `dungeon_layout.json` has no door piece for e29 or c_5_3 (or e26 and c_3_0), and whether a wandering golem drops focus on a teleported hero; both are needed before the next fight gate.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-fight-view-6 ended at Dec 27, 10:36 AM.

## From the Producer

The fight itself is settled: in the first of the two runs the focus held on 30 of 30 swings, and no more runs are planned for it. In the second the golem was only wandering, and no fight had begun, so a teleported hero who does not face it has no focus. Say so if the code disagrees, in one line.

**What matters is the way through the floor.** Lead's words on what a real check is: "Is there a clear path to the end room?" is. Read `Plugins/DelveDeeperContent/Content/Data/dungeon_layout.json` and the code that builds the floor from it, and work out, with a small script if it helps:
1. From the stairs down, which rooms can a player reach on foot, counting every kind of door as passable? Is the ore golem's room one of them, and the boss's room with the descent? Name any room that cannot be reached.
2. What are the edges with no door piece (e29, e26) and the connectors with no piece (c_5_3, c_3_0): open ways, solid walls, or a mistake? Say how the code builds such an edge, and what the player would meet there.
3. If something is really shut that should not be, give the smallest edit.
The 1/8 height of the walls is for testing only: a wall is a wall. No editor run is needed.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-fight-view-6.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fight-view-6__20261227T151448Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (fights)

- Dec 27, 7:20 AM, sw-float-1: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-float-1__20261227T115603Z.json
- Dec 27, 7:40 AM, sw-fight-view-1: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fight-view-1__20261227T122123Z.json
- Dec 27, 7:43 AM, inquiry-systems-sw-fight-view-1-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-fight-view-1-1__20261227T124038Z.json
- Dec 27, 9:26 AM, sw-fight-view-2: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fight-view-2__20261227T140202Z.json
- Dec 27, 9:30 AM, inquiry-systems-sw-fight-view-2-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-fight-view-2-1__20261227T142718Z.json
- Dec 27, 9:41 AM, sw-fight-view-3: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fight-view-3__20261227T143033Z.json
- Dec 27, 9:44 AM, inquiry-systems-sw-fight-view-3-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-fight-view-3-1__20261227T144155Z.json
- Dec 27, 9:51 AM, sw-fight-view-4: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fight-view-4__20261227T144428Z.json
- Dec 27, 9:55 AM, inquiry-systems-sw-fight-view-4-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-fight-view-4-1__20261227T145214Z.json
- Dec 27, 10:14 AM, sw-fight-view-5: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fight-view-5__20261227T145611Z.json
- Dec 27, 10:36 AM, sw-fight-view-6: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-fight-view-6__20261227T151448Z.json
- Dec 27, 10:16 AM, inquiry-systems-sw-fight-view-5-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-fight-view-5-1__20261227T151449Z.json
