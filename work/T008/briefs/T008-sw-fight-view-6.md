piece: fights

The second run of sw-fight-view-5's test, with a living hero. The Producer approves it. Read `work/T008/software_report_sw-fight-view-5.md` first. The code of the mend stays as it is unless this run shows a fault in it.

1. **Mend the script** (`Tests/t008_sw_fight_view5_test.py`). No walk to the golem: go down, then teleport beside it at once, and say so. Start from full HP and top the hero up before the HP can reach 0, not after: a dead hero cannot be healed back. Log the hero's HP and whether the hero is down on each swing. **If the hero is down, stop the script at that swing and say so.** Before the first swing, check that the golem has the focus and that the angle line is in the log; if not, stop there and say so.
2. **The run.** As in the last brief: the angle at each swing, whether the focus held, and whether the golem was alive; count only swings with both of them alive, and give the total. With the fight on, turn 90 degrees away (the focus lets go), then back (it returns). One picture of the golem in the middle of its swing, with the prompts.
3. **The way to the golem**, in the same run, with one read and no walking: ask the navigation for a path from the stairs to the ore golem's room (`NavigationSystemV1`, find path to location synchronously), or, if the game has no navigation mesh, follow the rooms and doors in the floor's layout data. Say whether a player can get there on foot, and what stands on the way: a locked or stuck door, a creature, a gap. The test's hero gave up twice about 1572 cm from the golem and nobody knows why.

Ten lines at most: `work/T008/software_report_sw-fight-view-6.md` in the crew folder, `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/`.

sw-package-assets-1 may have other files open in the same tree. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. `unreal_test.sh` waits its own turn. A script fault may be mended and run once more; after that, stop and report. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
