piece: fights

One small mend in `DDDemoHUD.cpp` (the frame cut, about lines 834 to 877), from `work/T008/fact_finding/sw-fight-view-2.1-analyst.md`: read it first. sw-fight-view-2 cut every target's frame to the part of the screen the HUD leaves free. That is right for creatures only. A trap plate near the hero's feet can lose its frame altogether, and the GDD asks for visible trap indicators. A tall door up close loses its top edge.

1. The cut is for creatures only. Doors, plates, chests, talkers and everything else get the frame they had before sw-fight-view-2.
2. A targeted creature always keeps a frame. Take out the rule that hides it when the cut covers more than 80% of the free height: a creature that fills the view gets the frame cut to the free space, as in `Saved/Screenshots/T008/t008_fight_view2_002_sw_fv2_golem_word.png`, which is good enough.

Change nothing else about the frame, the words or the tilt.

One build, one run: a picture of a noticed trap plate near the hero's feet, one of a door up close, and one of a creature at arm's length, each with its frame. Look at them. `Tests/dd_moves.py` can reach all three; a teleport is fine, say so. Ten lines at most: `work/T008/software_report_sw-fight-view-3.md` in the crew folder, `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/`.

Other engineers have files open in the same tree: save whole edits at once, and if a build fails in a file that is not yours, wait a few minutes and build again. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. `unreal_test.sh` waits its own turn. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
