piece: races
The Elf goes without the coat for this rough demo. That ends the hunt for the gaps in the coat. The Producer decided it on December 25; the coat can come back later.

In `work/T008/assets/races/build_races.py`, for the Elf only:
1. Leave out the coat (`clothes_2` as it is now) and every step that belongs to it: closing its seams and elbows, `trim_shirt_under_coat`, the grouped copies in `shirt_clearance`, and the Elf's own rule for the wrist.
2. Take away no skin at the hands and wrists. `remove_covered_body` may only take away skin that lies well inside the shirt or the trousers, or nothing at all for the Elf.
3. Build the shirt the way the Human's is built, with the hem cut at the Elf's own waist, and give the Elf the Human's trousers and boots fitted to the Elf's body. Give the clothes an Elf color from the palette in `work/inputs/style_guide.md`, such as a muted green, so that the Elf does not look like a tall Human. The ears and the narrow build stay.

The Human, the Dwarf and the Yeti stay exactly as they are. Keep the names of the files the import script reads (`Tests/t008_races_import.py` in the project), and say in your reply if a file has gone or come. Keep the old build script as `build_races_with_elf_coat.py`, with a line at its top that says how to bring the coat back.

Look once, from the front, at the elbow and at the wrist: `work/T008/assets/races/elf_10.png`. Do not count open edges. The eye decides. The Development Systems Analyst's answer is in `work/T008/fact_finding/curator-races-9.1-analyst.md`; read its list "To undo for the fallback" first.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
