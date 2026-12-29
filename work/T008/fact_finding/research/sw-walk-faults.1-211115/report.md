# Report: how the hero's room/spot id is kept current on a room change (fault 5, mine death recorded as adventurers_hall)

## Answer

Nothing in the game source updates the hero's stored spot id when the hero moves within the mine. The stored `SpotId` is set once at character creation to `adventurers_hall`, and it changes only through `UDDGameStore::MoveCharacter`. Both callers pass the old spot id through unchanged. So the death record copies a value that was never updated. Separately, `DDSceneLayout` does not know a room id at a door crossing, and the doorway trigger does not write the spot. The game can already turn a hero's position into a room id at runtime (ambush code), so a fix could read that and write it through `MoveCharacter`. The design check on that is still open.

## Findings (from the source, checked by me)

- Death record copies the character's stored spot: `DDGameStore_World.cpp:125` (`Body->SpotId = Character->SpotId`); log line `:133` writes `death ... spot=%s`.
- Stored spot set at creation: `DDGameStore_Play.cpp:19` and `:208` (`adventurers_hall`).
- Only writer: `UDDGameStore::MoveCharacter`, `DDGameStore_Play.cpp:260` and `:265` (`Character->SpotId = SpotId`). Searched the whole source; no other assignment of the hero's spot on a move.
- Callers pass the old spot through: `DDSceneCarry.cpp:45` (`Hero.SpotId`, `Destination`, `Hero.Position`) and `DDDemoGameMode.cpp:401` (`Hero.SpotId`, pawn position). Neither reads a room id from the world.
- Doorway trigger: `DDSceneDoorway.cpp:35-36` (pawn overlap on, generate overlap events) and `:43` (begin-overlap bound). `OnTriggerBegin` (`:46-91`) fires for the player pawn, stashes the dungeon or town state, sets a pending spawn, fades, and opens the other level. It does not call `MoveCharacter` and does not set `SpotId`. So the doorway is a town-to-mine level switch, not a room-to-room hook.
- `DDSceneLayout.h:12-21` (`FDDFigureSpot`) and `:42` (`FigureSpots`) map figure spot ids to placements. No room id there. `DDSceneLayout.cpp` door and doorway code (`:446-470`, `:693-696`) places geometry and does not touch spot ids.
- Runtime room lookup exists: `DDAmbush.cpp:183` and `:254` (`HostOf.FindRef(Director->NodeIdAt(...))`). Per n4, `HostOf` is built at `DDAmbush.cpp:69` and `NodeIdAt` is at `DDDemoDirector.cpp:679`; I did not re-open those two.
- Brief: `work/T008/briefs/T008-sw-walk-faults.md` line 8 lists the fault: "A death in the mine was recorded with `spot=adventurers_hall`."
- The walk job's reply, `T008-sw-walk-faults__20261227T020352Z.json`, contains the text "fault 5" and "spot" (grep only). Per n4 it says fault 5 is found, not fixed. I did not read the reply text in full.

## Web notes (n1 to n3)

- All four team notes are present (n1 to n4). None is missing.
- n1: Epic replication docs (UE 5.9): RepNotify fires on change; overlap text not verified. Not about room ids.
- n2: forum threads, mostly 2014 UE4-era or undated. Overlap can misfire on very large volumes; actors starting inside a volume get no BeginOverlap; teleports may skip overlaps. Not official; no 5.8 source.
- n3: Epic Level Streaming Volumes docs (UE 5.9): switch by viewpoint, 2.0 s unload hysteresis. Not relevant to character identity.
- No web source describes this room-tracking design. Epic docs read are all labelled 5.9, not 5.8.

## Where the notes disagreed

- n4 said no door-crossing hook was found and the doorway code was not read. My read of `DDSceneDoorway.cpp` shows an overlap hook, but it does not set the spot. This corrects n4's "not read" gap.
- n1 and n2 both say the Epic collision overlap page had no usable text. They agree.
- n2 suggests resolving the current zone from the set of overlapping zones; n3 suggests polling a point-in-volume test each tick. These are design options, not facts. Neither is supported by a source for this game.

## Not found

- Any code path that writes the hero's `SpotId` on a room change inside the mine.
- Any room id stored on the character or in `DDSceneLayout`.
- Any design text (GDD) on room ids or spot ids on a door crossing. n4 reports this; I did not open the GDD.
- Whether the mine-entry chain reaches `DDSceneCarry.cpp:45`. I did not trace from the doorway to that call.

## Unsure (my own conclusions, no source states them)

- The death fault is most likely that `SpotId` is set at town arrival and never updated inside the mine.
- Whether "spot" and "room" mean the same thing in the design is not settled by these files.
- Whether a `NodeIdAt` result maps to a room in the death-record sense is unconfirmed.
- Whether UE 5.8 overlap behaviour matches the 2014 and UE 4-era forum reports is unknown.
