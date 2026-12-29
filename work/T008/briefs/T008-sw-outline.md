piece: target-outline
What the hero is looking at gets a thin amber outline, 2 pixels wide, and nothing else ever does. It is rule U2 of the style guide (`work/inputs/style_guide.md`), with the Torch amber color given there. It is one piece for everything a hero can use: people, chests, doors, traps that were found, loot on the floor, and monsters in reach. The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`.

The game already knows the target, since it shows the words "E Open the chest" for it: use that and nothing new. When the target changes, the old outline goes away. When a page is open, there is none. Unreal's custom depth with a post-process outline is one common way; choose what is simplest here. The torchlight and the look of everything else must stay as they are.

A test with `Tests/dd_moves.py`: one picture each of a chest, a door and a person as the target, and one with no target. Report: `work/T008/software_report_sw-outline.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
