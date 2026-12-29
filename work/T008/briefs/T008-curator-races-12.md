piece: races
The hole in the back of the hand is a torn thumb, and the cause is found. This is a short job.

**What the Producer measured** at 5:05 PM Eastern on December 25, by comparing the source body (`work/T007/assets/body_m/body.glb`) with the built bodies:
- The source hand is whole. Every hand triangle is still there in the Human, the Dwarf and the Elf, so nothing on the hand was deleted. The guess about thigh joints was wrong.
- About 120 to 130 points on each hand, all round the thumb, were moved out of place, by up to 4 to 5 cm. It is so in all three bodies.
- The step that does it is `shirt_clearance` in `work/T008/assets/races/build_races.py` (line 791). It pulls every skin point that is "outside the shirt" to 1 cm under it. Its box reaches from the shirt's hem to its collar, 3 cm wider all round, and it never asks which part of the body a point belongs to. The thumbs hang inside that box, so they get pulled toward the shirt.

**What to do:**
1. In `shirt_clearance`, leave out every point whose strongest joint is a lower arm or a hand (9, 10, 13, 14). Those parts are never under this shirt: its sleeves end below the elbow. If the skin just inside the cuff then shows through the sleeve, leave out only the hands (10, 14) and the points of the lower arm that are below the cuff.
2. Build the Human, the Dwarf and the Elf again. The Yeti does not go through this step and stays as it is. Keep the file names.
3. Look once at one hand and one cuff of each: `work/T008/assets/races/hands_12.png`, with `--closeup 0.19,0.84,0.12,0.10` for the Human's hand and the same place scaled for the others. The thumb should be whole. Look at the Elf's hip in the same sheet. In `elf_11.png` the Producer and the research team saw no skin through the trousers there; if you see a flap, say where.

Do not count open edges, and do not change anything else.

The research team's answer is in `work/T008/fact_finding/curator-races-11.1-research.md`. It could not run a script, and its likely cause (`remove_covered_body`) is not the one.

End with `STATUS: built` and the list of files that changed, because the Software Engineer brings them into the game after you.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
