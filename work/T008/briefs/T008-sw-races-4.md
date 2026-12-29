piece: races
Read `work/T008/software_report_sw-races.md` first: it says what is there and what is next. The first engineer ran out of working room, so the piece is now three small jobs. Do only this one.

**Job 3 of 3: the race shows in the game.** The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`, data in `Plugins/DelveDeeperContent/Content/Data/`. Start changing files within your first few steps.

Read also `work/T008/software_report_sw-races-3.md`.

0. The Human, the Dwarf and the Elf were built again after the bodies came in, because their thumbs were torn (`curator-races-12`). The import script skips parts that are already in, so make sure that these bodies are really replaced. The Elf was changed too: no coat, a shirt, trousers and boots (`curator-races-10` and `curator-races-11`). Run `Tests/t008_races_import.py` again first, so that the newest Elf is in, and check that `looks.json` names the parts it has now.
1. The hero's own arms fit the race: skin, or fur for the Yeti.
2. The height of the eyes fits the race. The research team was asked whether our own files give a height: `work/T008/fact_finding/sw-races.1-research.md`. Where nothing is written, measure the height of the body that is in the game, put the eyes at the same share of it as the Human's, and mark it PROPOSAL.
3. Take one picture of all four standing side by side in the dungeon by torchlight: `work/T008/assets/races/in_game_four.png`. The Style Guide Agent judges the races from that one.

It builds, EXIT=0. Report: `work/T008/software_report_sw-races-4.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
