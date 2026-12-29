piece: search-and-traps

The thief half of the trap test never ran: `part_thief()` in `Tests/t008_disarm_test.py` (project `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`) does not call `m.go_down()`, so the thief stays in town. Add it and run the test once. Report what the thief steps show (find and disarm). Read first: `work/T008/software_report_sw-trap-looks.md`, and `work/T008/fact_finding/sw-trap-looks.1-analyst.md` if it is there. Fix only what the run shows is wrong in traps.

The Analyst found the dart trap's 45 failed searches were a setup fault: it had already gone off, so it could not be found. Before each find step, require the target trap to be armed (not sprung, not disarmed), report NOT RUN with the reason if it is not, and start each class's part in a fresh place.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
