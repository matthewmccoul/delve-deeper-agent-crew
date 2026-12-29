piece: fights

Polish, three small mends in one build. The causes are in `work/T008/fact_finding/sw-fight-view-1.1-analyst.md`: read it first.
1. The yellow frame round a creature is far larger than the creature. It takes the mesh's `Bounds`. Frame every creature from its posed bones, the way talkers are framed already (`DDTalkerBodyBox` in `DDDemoHUD.cpp`), and cut the frame to the part of the screen that the HUD leaves free.
2. "miss" on the golem is hard to read: the text stands inside its body, in its own colour. Put the word just in front of the struck creature, on the hero's side, with a dark edge round the letters, and let it keep its full strength for the first half of its 1.2 seconds.
3. The tilt at the start of a fight aims too low for a tall creature. Aim at the middle of its body. A golem at arm's length is taller than the view and can't fit: that is accepted. The camera does not pull back, and it stays the player's after the one tilt.

One run: a crawler and a golem, with a picture of each while a word shows, each under its own file name. Ten lines: `work/T008/software_report_sw-fight-view-2.md`.

Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Other engineers have files open in the same tree: save whole edits at once, and check that your files were in the build that you test. `unreal_test.sh` waits its own turn. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
