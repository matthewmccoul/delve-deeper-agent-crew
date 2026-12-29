piece: reach

**What the lead wants:** you can press E on a thing when you are close to the thing itself, however big it is, and not to a point in its middle.

The lead's words, exactly:

> we're encountering objects all wrong. you have to be the same distance from a lamp post's middle as you do from a 10-foot radius giant slime's middle - rendering one impossible to interact with

> frankyl i dont open doors by their hinges

> i like the box. dont use the center, use the box

The Producer put it to him like this: "Close enough: within 9 feet of the nearest side of the box. Looking at it: your dot is on the box, with the 11 degrees of forgiveness kept for small things. [...] Torches can keep their shorter reach". He answered:

> Build it now

> and test it. alarm when you're done

From the Producer, and not from the lead: your part is the change in the game. The box is the smallest one the whole thing fits in, which Unreal already gives. The code is in `/mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/`. What I found by reading it, so you needn't look for it:

- `DDDemoCharacter.cpp`, `UpdateFocusLook` (line 983), picks what E is about. It measures the reach flat along the ground from the hero to the thing's anchor (`GetActorLocation`), and the height limit of 250 from there too. The dot is judged against one aim point, and a big thing's size counts only up to 50 cm (`dd.Look.MaxRadius`).
- `DDDemoInteractable.cpp`: `DDLookAimOf` already works out a box, and `DDTargetInSight` asks whether something stands between the eye and the thing. A big solid thing must not hide itself there.
- A person's or a creature's talker (`DDTalker`) is a small separate actor hung on the figure, so its own box may not be the person's box. The figure's box is the one that counts.
- `DDDoors.cpp` line 17 and `DDTraps.cpp` lines 55 and 691 have a 280 reach of their own.
- The reach stays 280, and 170 for torch holders (`FocusReach`). A torch still gives way to anything else, and walls still block.

The old look rule behind `dd.Look.Legacy 1` can stay as it is. The coders write the code. The dragon isn't made yet and is not part of this job. Report: `work/T011/software_report_sw-reach.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. When in doubt, lean on the fact-finders.
