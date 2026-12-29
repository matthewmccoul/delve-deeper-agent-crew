# One room drawn against the whole floor drawn (the Producer, December 28, 2026, 12:21 AM Eastern)

The lead asked for it: "try a short test in the first room of the dungeon not drawing any other room, and see if it drops dramatically. If not, smaller cuts to draw certainly wont".

EXECUTED, one session, editor's version of the game (`-game`), 1920 x 1200, no frame limit, entry hall, hero standing still, doors shut, no monsters. 5,815 parts and lights outside the room were hidden and shown again, in turns, twice at each quality. 9 seconds a reading.

| | Medium, whole floor | Medium, one room | Epic, whole floor | Epic, one room |
|---|---|---|---|---|
| GPU ms a frame | 2.00 | 2.00 | 3.11 | 2.97 |
| Frames a second | 140 | 141 | 143 | 143 |
| Draw calls | 1,624 | 189 | 1,651 | 216 |
| of those, hidden checks | 1,400 | 28 | 1,430 | 27 |
| Render thread ms | 4.94 | 4.51 | 5.22 | 4.86 |
| Game thread ms | 7.12 | 7.11 | 7.00 | 6.99 |

It does not drop. The frame waits for the game thread, which is the same in both. Not tested: a view with an open door or down a long corridor, a packaged game, monsters. Raw files: `C:/src/a8_package/room1/`.
