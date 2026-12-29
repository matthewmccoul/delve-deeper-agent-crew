piece: fights

In a fight with a big creature the hero's focus drops while the creature swings, and the prompts to negotiate go with it. "Fight / Flee / Negotiate" is one of the GDD's player actions, so they should stay. Read `work/T008/fact_finding/sw-fight-view-4.1-analyst.md` first: it has the cause it thinks likely, and its Proposal 1 is this job.

**The edit**, in `UpdateFocusLook` (`DDDemoCharacter.cpp`), where the present focus is tested against its keep-limit. The present focus skips that narrow test while all of these hold: a fight is on; its attach parent is a living `ADDSceneCreature` that is fighting the hero; it is within reach and height as now; the line to it is clear as now. Two limits from the Producer:
- It must still be in front of the hero: use a wide limit, 35 degrees from the view line, so that a hero who turns away lets go of it.
- Anything else the hero looks at straight on still wins, as now: another creature, a door, a chest.
Change nothing else about the look rule, the tilt, the frame or the words.

**One build, one run.** Fight the ore golem to its end (a teleport beside it is fine, say so). Log for each swing: the angle to the aim point, whether the focus held, and whether the creature was alive. Count only swings with a living creature, and give the total. Then, with a creature alive and the fight on, turn the hero 90 degrees away and show in the log that the focus lets go, and turn back and show that it returns. One picture of the golem in the middle of its swing, with the prompts. If the angles show that the aim was never past the limit, say so: then the cause is another one (a limb in the way, or the height rule), and name it from the log.

Ten lines at most: `work/T008/software_report_sw-fight-view-5.md` in the crew folder, `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/`.

sw-package-assets-1 has other files open in the same tree: save whole edits at once, and if a build fails in a file that is not yours, wait a few minutes and build again. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. `unreal_test.sh` waits its own turn. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
