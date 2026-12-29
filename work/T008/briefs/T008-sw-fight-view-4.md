piece: fights

Two small edits, both worked out in `work/T008/fact_finding/sw-fight-view-3.1-analyst.md`: read it first. A creature is never the hero's focus; the talker attached to it is. So the creature-only frame cut has never run, and a crawler at arm's length can lose its focus, its prompts and its frame in the middle of a fight.

1. **The frame.** `DDDemoHUD.cpp`, about line 810, after `Outlined = DDSightTargetOf(Focus)`: when the focus's attach parent is an `ADDSceneCreature`, `Outlined` is that creature (the report's Proposal 1). Check that `PosedBodyBox` and the creature-only cut then run for it, and that town people, doors, plates and chests stay as they are.
2. **The aim.** `ADDTalker::GetOwnAimPoint`, `DDTalker.cpp` about 299 to 312: a talker on a creature aims at the middle of its `PosedBodyBox()`, the same middle the tilt at the start of a fight uses (Proposal 2). Town people keep their own.

Change nothing about the look angles, the tilt or the words.

One build, one run: begin a fight with a cave crawler at arm's length, wait for the tilt, and take a picture. It should show the frame round the crawler and the fight's prompts. Then the same with the ore golem. Read from the log or the HUD that the focus is held in both. A teleport beside the creature is fine, say so. Look at both pictures. Ten lines at most: `work/T008/software_report_sw-fight-view-4.md` in the crew folder, `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/`.

sw-package-assets-1 has other files open in the same tree: save whole edits at once, and if a build fails in a file that is not yours, wait a few minutes and build again. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. `unreal_test.sh` waits its own turn. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
