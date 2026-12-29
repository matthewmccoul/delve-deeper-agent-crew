piece: races
**This job was begun on December 25 and stopped partway at 6:58 PM Eastern, for want of tokens and not for any fault. Its files are on the disk. Before you start, read what the last engineer was doing: `work/T008/packets/stopped_jobs_dec25.md`, under `sw-races-3`, and the report that this brief names, if it is there.** `NewCharacter` now also wants a race. `dd_moves.call` adds "human" for the older tests.
Read `work/T008/software_report_sw-races.md` first: it says what is there and what is next. The first engineer ran out of working room, so the piece is now three small jobs. Do only this one.

**Job 2 of 3: a new hero can be any of the four.** The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`, data in `Plugins/DelveDeeperContent/Content/Data/`. Start changing files within your first few steps.

Read also `work/T008/software_report_sw-races-2.md` for the names of the bodies. `stats.races` in `rules.json` already holds the four races, with the numbers from `work/T008/design/talk_rules.json` lines 211 to 217.

1. `DDRules` reads the race table: the range of the starting numbers and the most each can reach.
2. `looks.json` and the preview use the body of the race that is chosen.
3. On the page for a new hero (`DDMenuCreate.cpp`, near line 391) the Elf, the Dwarf and the Yeti are locked with "Not finished yet". Open them. Picking a race changes the body, the range, and the classes offered, and one plain line says what the race is good at.
4. The race stays with the hero through a save and a load.

Then make one hero of each race, save, load, and check that the race is still there. Take one picture of the page for each race. It builds, EXIT=0. Report: `work/T008/software_report_sw-races-3.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
