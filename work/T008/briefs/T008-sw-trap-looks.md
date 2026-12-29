piece: search-and-traps
**This job was begun on December 25 and stopped partway at 6:58 PM Eastern, for want of tokens and not for any fault. Its files are on the disk. Before you start, read what the last engineer was doing: `work/T008/packets/stopped_jobs_dec25.md`, under `sw-trap-looks`, and the report that this brief names, if it is there.** `NewCharacter` now also wants a race. `dd_moves.call` adds "human" for the older tests.
Put the new trap models and the traps' own words into the game. The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`; the traps are in `DDTraps.cpp`.

1. The models are in `work/T008/assets/traps/`. A found trap shows its own model in place of the plain box: the pit, the darts with their wall piece, the gust with its slot. The wall piece goes on the wall nearest the plate, facing it, at about 120 cm. A pit that has gone off shows the broken one.
2. The words are in `work/T008/design/trap_lines.json`. Put them in `words.json`. When a trap goes off or a try at disarming fails, say the line of its own kind (`trap_sprung_<type>`, `disarm_failed_<type>`, by the trap's `Type`), and the gust's as today. They are said in `SpringTrap` and `TryDisarmTrap` in `DDGameStore_World.cpp`.
3. Only the gust puts out the torch. See that the pit and the darts don't.
4. A trap that one hero has noticed stays noticed when another game is started or loaded in the same level: `bNoticed` lives in the plate and is never cleared. Clear it when the game changes.
   About the models: they are in metres, as the pipeline wants; the pit is two files, `trap_pit_closed` and `trap_pit_open`; a wall piece is held by the middle of its back.
   The broken pit has a shaft that hangs below its rim. The dungeon floor is solid and will cover it, so the hole may show plain floor. If it does, lay a black, unlit square just above the floor inside the rim; that reads as a deep hole by torchlight. Do not cut the floor.
   The same goes for a trap that has gone off: in one test a new thief's game began with the darts already sprung while the pit was fresh. A new game starts with every trap set.
   How the pit behaves (the Producer's choice, a proposal): one roll to resist, as now. A hero who resists catches the edge: no fall, no harm. A hero who does not is hurt, and the view drops 60 cm and comes back up over about a second, so the fall is felt. Move the camera and not the body, because the floor is solid.
5. Run `Tests/t008_disarm_test.py` once and look at its pictures.

How finding works was changed today: `work/T008/design/trap-finding.md`. Write your report to `work/T008/software_report_sw-trap-looks.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
