piece: races
The hips are right now. The light specks on the shirts have a cause the Producer has measured, and it is not the paint.

**The shirt is split along its seams.** In `look/human_look.glb` the shirt (`human_cloth_worn`) has 1,900 open edges when only points at the very same place are joined, 1,277 when points within 1 mm are joined, and 301 within 4 mm. So most of its seams stand open by 1 to 4 mm. The skin under it is lit and shows through as thin orange lines and pale dots. The likely reason: where a seam has two copies of a point, each copy was pushed outward along its own normal, and the two went different ways. Check whether that is so, or whether the source came like that.

`python3 -I work/T008/assets/races/measure_cracks.py <file.glb>` prints the count (the last six lines are the shirt).

What to do, for the Human and the Dwarf, and for the Elf's coat if it has the same fault:
1. Close the seams: copies of one source point move together, by the average of their directions. If the source itself is open there, bring copies within 4 mm to the same place, and leave the collar, the cuffs and the hem open.
2. Under the shirt, hide the skin as you did at the hips, keeping the neck, the forearms and the hands.
3. Measure again, and make the same sheet and the two chest close-ups once. The Dwarf's was framed on the beard; aim it lower.

Keep the file names, because an engineer is putting these figures into the game. Do not make new clothes. Write your register rows to `work/T008/register/T008-curator-races-8.md` only if something in them changed.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
