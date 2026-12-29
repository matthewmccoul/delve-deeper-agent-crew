piece: races
Two last faults on the Human and the Dwarf, and both have a likely cause now. A small job in `work/T008/assets/races/build_races.py`. The Elf and the Yeti are finished: leave them alone.

You asked about the hip skin (curator-races-6.1). The answer is in `work/T008/fact_finding/curator-races-6.1-research.md`.

1. **The hip skin.** `remove_covered_body` hides skin by its distance from the cloth, and leaves anything near a hem. The pieces at the hips are too far out, or too near the trouser top, so they stay. These two wear a shirt, trousers and boots, so nothing under the waist ever shows. For the Human and the Dwarf, hide every skin vertex that is lower than `TROUSER_TOP * S[1] + 0.08` and does not belong to the kept joints (neck, head, forearms, hands), with no distance test at all. Above that line, keep the rule you have.
2. **The bright specks.** They run along the seams, in lines. That is what it looks like when the light color around the edges of a cloth picture leaks in at a seam. Taking out single bright pixels cannot cure it. Instead, spread each patch's own edge color outward by 8 to 16 pixels over the empty part of the picture, for the shirt and for the trousers. The parts of the picture in use can be found from the triangles' texture coordinates.

This is the Producer's reading of the pictures and the code, not a certainty. If the cause turns out to be another one, say which.

Build the two looks again, and make one sheet, `four_races_7.png`, and one torchlight close-up of each of the two at the hips and at the chest. Look at them. Report: `work/T008/register/T008-curator-races-7.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
