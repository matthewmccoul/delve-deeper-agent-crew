piece: look

The sight check fails for things set into or against something solid: five times so far. Fix it once, in the shared aim code (`DDLookAimOf` / `DDTargetInSight`), and not one thing at a time. Read `work/T008/fact_finding/qa-look.1-analyst.md` first: it recommends Proposal B, moving the aim point (a near-zero collision box counts as no box; a class can give its own aim point), and warns against tagging a wall as part of a thing. Log the aim point and what the line hits for one torch holder before you choose.

First look at what `sw-look-2` already did (`work/T008/software_report_sw-look-2.md`, or its reply in `agent_design/tests/logs/`). If all of this is done, say so and stop without a build. Otherwise finish it: torch holders, the storeroom door e08, trap wall pieces and the Mysterious Figure behind his drain can all be focused, and nothing is seen through a wall. Aim the shared stands in `Tests/dd_moves.py` and `Tests/dd_outline.py` at `GetLookAimPoint`, so old tests do not fail falsely. One build, one run.

Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Rough is fine; the rule must work. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
