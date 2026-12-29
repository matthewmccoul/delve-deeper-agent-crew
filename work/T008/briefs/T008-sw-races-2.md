piece: races
Read `work/T008/software_report_sw-races.md` first: it says what is there and what is next. The first engineer ran out of working room, so the piece is now three small jobs. Do only this one.

**Job 1 of 3: the bodies come into the project.** The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`, data in `Plugins/DelveDeeperContent/Content/Data/`. Start changing files within your first few steps.

`Tests/t008_races_import.py` is written and has never run. Run it in Unreal with `orchestration/unreal_test.sh t008_races_import.py`, and mend it until the Dwarf, the Elf and the Yeti are all in under `/Game/T008/<race>/`. The Elf's coat is being changed now (`curator-races-9`), so running the script again has to bring in newer files over the old ones. Change no code. Say in your report the exact names of the bodies, the parts and the clothes that came in, because the next job needs them.

Report: `work/T008/software_report_sw-races-2.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
