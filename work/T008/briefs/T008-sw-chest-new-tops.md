piece: chests
The Asset Curator finished a third set of chest models at 3:49 PM Eastern on December 25. The names, sizes and shapes are the same as before. Only the surfaces changed: the dust on the lid is thin and even, the goblet on the right of the gold is dull, and one gem is teal. They are in `work/T008/assets/chests/` (`chest_base_PLACEHOLDER.glb`, `chest_lid_PLACEHOLDER.glb`, `chest_hoard_PLACEHOLDER.glb`), with a picture in `chests.png`.

The engineer before you brought in the second set. Read `work/T008/software_report_sw-chest-looks.md` first, and bring the new ones in the same way, over the second set. If the file times show that the new ones are already in, skip that. The material `gem_blue` keeps its name.

Then run `Tests/t008_chest_look.py` once and look at its two pictures: the chest shut, and open. Copy them to `work/T008/assets/chests/in_game_shut.png` and `in_game_open.png` for the Style Guide Agent, who looks next. In the picture of 4:18 PM the open chest looks empty, although the hero had just got 2 gold and a potion from it. Read in `DDChest.cpp` when the heap of gold (the hoard model) is shown and when it goes away. A player should see the heap when the lid goes up, for a second or two at least, before the chest is empty. If they don't, make it so, and take the open picture while the heap shows. Say too whether the opening sound and the small flash are called when the lid opens; the log is enough.

Report: `work/T008/software_report_sw-chest-new-tops.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
