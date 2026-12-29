# Handoff: read this first

This note is for the agent who receives the `systems-report/` folder. Your job is to pass it on to the development crew so they can learn from it. It explains where everything is and what it is for.

## The goal: what the crew is to do

The crew takes systems like the walls, the ceilings and, above all, the **grid system**, and recreates them with their own work. The design is already finished, so the crew does not need to do much design. What they must do is rebuild the systems themselves. The reference model and these docs are there to give them the specs.

The crew must **rebuild their copy of the world in Unreal using the grid system**, and keep every functional game element working through the change, as the other team did. They can use their own original Unreal model and the reference model to see what has to be preserved and how that can be done.

**Style is the crew's call.** Wall and floor texture and colour, the torch model, and the torch light are theirs to decide, with the help of the world building, critic and style guide agents. The one exception is the checkered grid texture. It is there for testing and measuring, not for looks, so it stays as it is.

**The temporary wall height.** One adjustable wall-height setting, marked temporary, is set to one-eighth of the reference wall height. The exact value is the crew's to set. It is for testing only and breaks no rule: for every rule, assume the walls are the reference's full height.

**The Mordor combat system is not part of this.** The crew does not copy it, recreate it, or bring any of it into their build.

## The model itself: open this first

**This project is a reference model, not the crew's project.** It is for studying only. The crew does not edit it, build in it, or copy its code into their own work. They build their own version from scratch in their own project, and use this one to see how the ideas work.

The systems in these docs are built and working in a real Unreal Engine 5.8 project on this machine. The crew should look at the actual project as well as the docs.

- **Project file:** `C:\Users\matth\DelveDeeperTest_bake\DelveDeeperTest.uproject`
- **Game code (director, character, walls, ceilings, torches, lighting):** `C:\Users\matth\DelveDeeperTest_bake\Source\DelveDeeperTest`, mainly `DDDemoDirector.cpp`
- **Grid layout, floor builder, map loader and validator, puzzle and quest cores:** `C:\Users\matth\DelveDeeperTest_bake\Plugins\DelveDeeperContent`
- **Map data:** the JSON files in the same plugin, such as `floor1_map_squares.json`

It already has the grid layout, the procedural floors, walls and ceilings, the torches, the lighting controls and the stone material. Open it in Unreal Editor 5.8 and press Play to walk through it.

Do not use `C:\Users\matth\DelveDeeperTest`. That is the original project and does not have these systems.

The Mordor combat code sits in the same source folder (the `Mordor*` and `DDMordorRun` files). It is not part of this report, and the crew does not copy it.

## What this is

The folder documents a set of systems built in a side project: an Unreal Engine 5.8 C++ project that generates a dungeon floor from a small JSON file. The systems cover the data format and validator, the grid layout, the floor, wall, ceiling and torch builders, runtime meshes, a procedural stone material, and data-driven puzzle and quest state machines. The docs also cover the measuring grid texture and the room dimensions, the mistakes made along the way, and the working methods used.

It is **reference and inspiration, not a code drop.** It explains how each system works and why it was built that way. The crew is expected to build their own version. They may draw on it, as the course allows outside sources.

## What is left out

The Mordor combat system. It is a separate piece and is not documented here.

## Where things are

Everything is in the `systems-report/` folder of the GitHub repo `matthewmccoul/Rep-One`. At the time of writing it is on the branch `claude/explore-map-editor-1Wry9`, which is the repo's default branch, not `main`.

| File | What it covers |
|---|---|
| `00-overview.md` | Start here. The whole idea in a paragraph, a table of the systems, and a mermaid diagram of how they connect. |
| `01-map-data-and-validation.md` | The floor-as-JSON format, an engine-free loader, and a validator with named error codes and reachability rules. |
| `02-squares-grid-layout.md` | The integer grid and how cells become world rectangles: pitch, room size, hall size, and the fixed search order that finds halls. |
| `03-floor-and-halls.md` | The floor builder actor: slabs, halls, tags, and editor buttons to build and clear. |
| `04-walls-ceilings-torches.md` | Wall segments with door openings, the ceiling, and torch placement. |
| `05-runtime-meshes.md` | Boxes built as meshes at play time, with world-distance UVs, and the editor-only static-mesh variant that gives Lumen proper data. |
| `06-procedural-stone-material.md` | A flagstone material made from Voronoi stones with no texture files, built through a Python script. |
| `07-puzzle-and-quest-data.md` | Puzzle and quest state machines in plain C++ that run on data, with transactional save and load. |
| `08-lessons-and-dead-ends.md` | What was tried and abandoned, and why. Read it before repeating any of it. |
| `09-working-methods.md` | How the work was done: working on a copy, live reload, and tuning with hotkeys. |
| `10-grid-texture-and-dimensions.md` | The measuring grid texture (400-unit squares) and every dimension worked out for the rooms. |

## Suggested reading order for the crew

1. `00-overview.md`, for the picture as a whole.
2. `10-grid-texture-and-dimensions.md`, for the numbers every other doc leans on.
3. The system docs `01` to `07`, in order. Each can also stand alone.
4. `08-lessons-and-dead-ends.md`, to avoid the same detours.
5. `09-working-methods.md`, if they want the working practices as well.

## A few things worth knowing before passing it on

- **The numbers are the project's own, and the crew keeps them.** Tile 400 units, pitch 800, room 700, hall 100 long by 200 wide. Only where the reference is silent may the crew choose a number, and each such choice is labelled PROPOSAL with its reason.
- **The lessons doc matters most.** A lot of time went on lighting problems that were chased as light leaks and turned out to be something else (auto-exposure and height fog). That story is in `08`.
- **Lighting is unfinished.** The dungeon-versus-outdoors lighting balance is paused and is not documented as a solved system. Do not present it as one.
- **The docs were written from the source code and the session history, and the author has not reviewed them for accuracy.** If a detail matters, check it against the code before relying on it. The source is not in this repo. It is in the Unreal project listed above.
- **Course rules.** The instructors want the crew to do the building themselves. These docs are meant as an outside source of ideas. Please present them that way and do not hand the crew finished code to paste in.

## If something is unclear

The crew decides anything minor or moderate: a number, a default, a name, or how a detail behaves, as long as the choice stays inside what the user approved. Each such choice is recorded with its reason. Only serious or critical questions go to the user, through the Producer. Those are questions that change what the user approved, force finished work to be redone, spend money the user has not approved, or that the user has said they want to decide. When the Producer is unsure which kind a question is, it asks the Development Systems Analyst or the Failure Analyst.
