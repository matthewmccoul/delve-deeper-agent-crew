# Where the processor's time goes in each frame (Producer, December 27, 2026, 7:08 PM Eastern)

The lead's words: "the processor is not the bottleneck. its a 14th gen i9. maybe something being sent to it is the problem, but be specific"

Measured with Unreal's own profiler: one perf-view run, old walls, Epic, no frame limit, hero standing still, no monsters, the editor's version of the game and not the packaged one. 803 frames over 7 settled seconds, 8.7 ms each. Files: `C:\src\a8_package\trace\20261227-190616` (`run.utrace`, `gt.csv`).

| Work on the game thread | ms per frame |
|---|---|
| `ADDFloorDoor::Tick`, 82 doors | 2.44 |
| Drawing the HUD | 1.10 |
| Waiting for physics to end | 1.00 |
| `ADDFloorMapActor::Tick`, flicker of the floor's torch flames | 0.35 |
| `ADDDemoCharacter::Tick` | 0.27 |
| `ADDTorchHolder::Tick`, 95 holders | 0.11 |
| `ADDDemoInteractable::Tick`, 89 things | 0.05 |

- One door takes about 0.030 ms; one interactable takes about 0.0006 ms.
- Read in `ddfloor_doors.cpp`: a shut door still runs its whole tick on every frame. It calls `PawnInDoorway()`, which searches the world for pawns, although it is already shut, and sets the hinge's rotation again.
- Not known: which line of the door's tick costs the most. The profiler names the door's tick as a whole; the object search inside it that has a name of its own is only a small part (about 0.1 ms for all doors).
- PROPOSAL: a door ticks only while it moves, shakes or is waiting to close.
- Correction, 8:20 PM Eastern: the run was drawn at 1280 x 800 and not at 1080p. The milliseconds on the game thread still stand. At full size the graphics card has more than twice the pixels to draw and may be the slower part.
