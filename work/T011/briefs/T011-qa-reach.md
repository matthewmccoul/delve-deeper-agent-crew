piece: reach

**What the lead wants:** you can press E on a thing when you are close to the thing itself, however big it is, and not to a point in its middle.

The lead's words, exactly:

> we're encountering objects all wrong. you have to be the same distance from a lamp post's middle as you do from a 10-foot radius giant slime's middle - rendering one impossible to interact with

> frankyl i dont open doors by their hinges

> i like the box. dont use the center, use the box

The Producer put it to him like this: "Close enough: within 9 feet of the nearest side of the box. Looking at it: your dot is on the box, with the 11 degrees of forgiveness kept for small things. [...] Torches can keep their shorter reach". He answered:

> Build it now

> and test it. alarm when you're done

From the Producer, and not from the lead: your part is the look at it in the game, once it is built. The project is `C:\src\a7_submission\DelveDeeperTest`, and the engineer's report is `work/T011/software_report_sw-reach.md`. The question is what a player would ask: can you walk up to a person, a town door, a chest and a torch and press E as before, and can you do it with something very big, looking at its upper part and not only its middle? Nothing in this copy of the game is that big yet, so the test may make one thing big for itself while it runs, a person for example, and leave the game's files alone. The ready-made walk-up test does one thing at a time, so for this job your test writer may write one script that goes round them all in one run, with the moves in `Tests/dd_moves.py`. In the same run, one look the Systems Analyst asked for: with a small thing standing in front of or beside the big one and the dot on the small one, does E still mean the small one? A picture of each is for looking at once. Write to `work/T011/reviews/qa-reach.md` and end your reply with one line: `REVIEW: approve` or `REVIEW: reject - <why>`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. When in doubt, lean on the fact-finders.
