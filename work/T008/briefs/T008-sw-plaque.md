piece: hud

Two faults on the screen, seen in qa-run-a2's pictures (`Saved/Screenshots/T008/qa_a2_golem_trade.png`, `qa_a2_float_hit.png`):

1. The box at the top with a creature's name and condition said "Cave crawler, Bruised" while the hero stood in front of an ore golem in another room. It shows the creature the hero faces or fights now, and goes away when there is none.
2. "X: Flee" is half hidden behind the message box. Put it where nothing covers it.

3. Look, and mend only if it is still wrong: the talk box says "Cave crawler" and "Ore golem", not mon_1 and mon_2 (D-A2-1); "hit" and "miss" both show over the creature, inside the view, at fighting range (D-A2-2; done-list row 15). sw-talk-names built both. `work/T008/qa_report_qa-run-a2.md` has the old pictures; `Tests/t008_qa_run_a2_test.py` gets a hero to a crawler. Take the picture of each word within half a second of its log line.

One build, one short run, one picture with a golem after a crawler was hurt. The debug notes box stays as it is: it is the lead's. Report in ten lines: `work/T008/software_report_sw-plaque.md`. Other engineers have files open in the same tree: save whole edits at once, and check that your files were in the build that you test.

Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
