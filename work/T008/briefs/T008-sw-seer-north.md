piece: seer
**This job was begun on December 25 and stopped partway at 6:58 PM Eastern, for want of tokens and not for any fault. Its files are on the disk. Before you start, read what the last engineer was doing: `work/T008/packets/stopped_jobs_dec25.md`, under `sw-seer-north`, and the report that this brief names, if it is there.** `NewCharacter` now also wants a race. `dd_moves.call` adds "human" for the older tests.
A short job. The seer's directions do not agree with the player's map. The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, the code `Source/DelveDeeperTest/DDSeer.cpp`.

- The map is drawn north up (`DDMinimap.cpp`, lines 661 and 684). From the mine mouth to the storeroom is -1400 in X and +3200 in Y, and on the map it is 2 cells left and 4 cells down (`dungeon_layout.json`, `floor1_map_16.json`). So on the map **east is +X and south is +Y**. Check that with one more room, the boss room.
- `DDSeer.cpp`, line 315, counts +X as north and +Y as east. Turn it to the map's way, so that "south" from the seer is down on the map.
- The distances stay as they are, measured from the mine mouth.
- **How often each kind comes up** (the Producer's decision, marked PROPOSAL, for the Systems Designer to review): the seer first picks the kind, with an equal chance for each kind that has something to tell, and then one thing of that kind. Now monsters crowd out the rest.

The Development Systems Analyst's answer is `work/T008/fact_finding/sw-seer-more.1-analyst.md`. In `Tests/t008_seer_test.py`, check one hint's direction against the map's cells. Set the dice far apart between readings (seeds 1000 apart, not 1), because seeds that are close together give rolls that are close together.

It builds, EXIT=0, and the seer's test runs once. Report: `work/T008/software_report_sw-seer-north.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
