# Report: how the game should choose what the hero is looking at

## The answers

All 18 answers are complete and each one answers the question it was given, so I sent none back. No answer said its question does not apply. Two answers ask the cross-agent question; they are covered under "Questions for the other agents" below.

### Who

- **Who have you also heard discuss this?** The answer lists who appears in the material. The Systems Analyst is the only crew member on record questioning the design: "I now think that was the wrong call, and I'm taking it back." The rest are outside sources (Nightshift, Tethered, Epic's docs and forums, Meta's VR gaze specs). "Nobody else on the crew is recorded as having discussed it."
- **Who makes decisions about this?** The lead chooses between Proposal A and Alternative B, the Producer relays it, and the Software Engineer builds it. The answer flags a conflict: the Analyst says Proposal A "doesn't change any constraint or anyone's authority," yet his own ISSUES line gives the A/B choice to the lead. Nobody is named to set the sweep width or answer the "developer" questions. "I do not know whether the lead has already chosen A or B."
- **Who is most directly affected?** "The player is most directly affected," in two groups: people in narrow spaces near doors, and people aiming at small or collision-less things. Its main evidence is the code, which ignores pitch and ranks anything outside the cone by distance alone. Testers and the engineer are secondary. It could not check the FocusReach() value.

### What

- **What is another perspective?** It proposes a hybrid: "Keep a short forgiving sweep, rank candidates by angle to the dot instead of distance in reach, reject anything a line from the eye shows is blocked, and drop the fallback." It argues the Analyst's "wrong call" is not shown. The reports show that the cone plus the nearest-anyway fallback causes the behaviour, not that the cone is wrong.
- **What would be a counter-argument?** It accepts the diagnosis but not the framing. "The word "most" appears in no source" for the claim that one line is what most first-person games use. The second try is weak: "the sweep can pick up something beside the dot, which is the exact fault the Analyst condemns." And "Proposal A deletes game rules," against the lead's "never leave out a game rule."
- **What is getting in the way of our action?** Five blockers: the A/B decision is open and the deletions touch the lead's rule; the collision-less kinds need more than "one base-class change"; the "first hit" behaviour is unclear, since Epic's page says both "the first Object that the trace hits" and "returns all Objects"; the tolerance must be found by play; and the tests were written for the old rule. "The main obstacle is a decision and a rule, not code." It also says "What is not in the way: The line-of-sight part is already built," which I return to below.

### Where

- **Where will this idea take us?** The focus would follow the dot and be cheaper per frame. But the change reaches walls, doors, sight slabs, floor plates, the 250 cm height gate, and the fallback. It raises a point no other answer makes: "Stability: nothing in Proposal A adds hysteresis. Focus will switch the moment the line crosses an edge, so the prompt and outline may flicker."
- **Where in the world would this be a problem?** It names the failure places: "Walls, if the sweep queries only the new channel"; doorways and corners; flat things on floors; hidden stand-ins; sweep radii past about 40 cm; and looking steeply up or down. Its required check is "a line-of-sight test on whatever the sweep returns, using both Visibility and the Interact channel."
- **Where are the areas for improvement?** "Proposal A is the right direction, but it has five gaps and one number that nobody has checked." The gaps: the sweep width is unsourced and ambiguous (diameter or radius); walls must block the new channel; hidden stand-ins keep their box; three rules are dropped without replacement (torch holder, DDSightPiece exception, 250 cm height gate); and "usable" and sweep ordering are undefined. It says to "Add the sweep only if the line misses a real target."

### When

- **When is the best time to take action?** "The best time to act is after the lead chooses between Proposal A and Alternative B, and before any further patch touches the cone." It proposes this order: freeze cone patches, add the channel and boxes, ship the line with no sweep, play it, add a sweep only if needed, and delete the cone and rules last. It misquotes the Producer as listing "seven kinds" "and the rest." The Producer names five.
- **When is this acceptable/unacceptable?** "Unacceptable: E acts on something the player cannot see as the target." A candidate should win only if it lies inside the sweep, and there should be no prompt otherwise. It gives sweep angles at 280 cm and 100 cm. It flags two unknowns: whether E commits at once or on confirm, and whether Break or Pick can be undone.
- **When would this cause a problem?** It lists seven problems. The sharpest: "A dead body or a disarmed trap can sit in front of a usable door," so the line stops on the body and the door is never focusable. It also says the sight check "becomes free" only if walls respond to the new channel: "If a new channel's default response is Ignore on most meshes, objects behind walls become focusable."

### Why

- **Why should people know about this?** The Analyst withdrew his morning advice, and the Producer must relay that. "Nobody should read a passing test as proof that the new rule works." It names who needs to hear: the lead, the Producer, the engineer, and the owner of the outline tests.
- **Why are people influenced by this?** "The dot suggests one rule and the code follows another." Players get wrong prompts, and testers "learned to aim around it." It admits the only direct evidence is the lead's single session.
- **Why have we allowed this to happen?** Five reasons: each task built on the picker as fixed ground; "The tests checked the symptoms, so they passed"; the questions were framed inside the existing design; the Analyst shared the blind spot; and "The standing direction rewards adding rules." It labels the last one as inferred from wording.

### How

- **How does this benefit us/others?** The benefit is real for players (prompts follow the dot, and the fallback's wrong prompts go) and for the team (one rule instead of stacked patches, and less collision work over time). "Nobody has playtested it." It also judges the "most games use it" claim half-supported.
- **How does this disrupt things?** Ten points. The most useful: the Analyst names six collision-less kinds, not seven, and "the seventh is named in neither file." "A single line stops at nothing unless it is told to." "Prompt-less objects in front would now block what is behind them." And "The aim window shrinks a lot, which reverses the lead's complaint."
- **How will we approach this safely?** Make the change in gates. "Build the new picker beside the old one," behind a flag so a revert is one switch. Cap the sweep radius as a tunable value. Prove every kind is still focusable before deleting anything. Delete the torch rule last, after testing the case it handles. Test with normal aim and with gamepad.

### Questions for the other agents

Two answers ask: "If I'm missing something, is there another agent who might see something I don't?"

- **What is getting in the way of our action?** (What 3.) It was unsure whether the subclasses (torch holder, trap, body, chest) have room for box sizes and whether the "one base-class change" claim holds; whether the project defines an "Interact" channel; how the engine reports several hits on one actor; whether the outline tests will fail for reasons that are not bugs; and whether removing the torch rule and fallback needs the lead's sign-off.
- **Why are people influenced by this?** (Why 2.) It was unsure whether ordinary players see wrong prompts often or only in corridors; what the sw-outline reports and the sword's aiming code say (the Analyst cites them; nobody read them); and whether players prefer the cone's forgiveness, since the sources have no data.

When 1 said it did not think its question was misplaced, so it did not ask.

## The answers together

**The code bears out the shared cause.** I checked the cited lines. In DDDemoCharacter.cpp, line 628 uses yaw only, 627 sets the cone, 659 tests it, 642 holds the 2D reach, the 250 cm height gate and the prompt filter, 648 runs one sight trace per candidate, and 672 is the nearest-wins fallback. In DDDemoInteractable.cpp, the aim point is 25 cm above the root (53), the sight test uses ECC_Visibility (62), the marker maps only to its door (18–28), the DDSightPiece exception is at 72–85, Pawn is ignored at 119, and HideStandIn turns off the mesh's collision at 235–240. The one slip is How 2's claim that line 119 and HideStandIn "turn off collision on the mesh in two places." Line 119 only ignores the Pawn channel.

**The pattern no single answer saw.** Each answer found a different way the first thing the line hits could be the wrong thing: walls or floors that don't respond to the new channel; a door's surface before its marker; a slab in front of a carving; a body or trap in front of a usable door, if it has no prompt (the material doesn't say whether it does); a hidden stand-in whose box survives HideStandIn, if the box is a separate component; and a torch holder in front of something the torch rule currently lets win. The current code handles each with a specific rule: DDSightTargetOf, the DDSightPiece tag, the torch rule, the prompt filter, and the 25 cm aim point. Proposal A removes those rules and offers no blocker filter in their place. My synthesis, which no single answer states: the fix is not "one line" but "one line plus a rule for what counts as a blocker." The research's own pattern (gather candidates, line-check each, reject the blocked ones) is closer to today's code than the Analyst admits. The real difference is the ranking.

**The shared gap: nobody read the files that decide it.** No one read the project's collision channel settings, the subclasses, FocusReach, HandleInteract, Tests/dd_outline.py, the sword's aiming code, or the sw-outline reports. Several of the Analyst's strongest claims rest on them: "the sword already aims this way" (the main consistency argument, which What 1, How 1, How 2, Where 1, When 2 and Why 1 each say they could not check); "the sight check becomes free" (depends on the channel); "one base-class change plus sizes" (depends on the subclasses); and "the tests passed while the rule stayed" (depends on the test file).

**Where the answers disagree.**
- *Too loose or too tight?* The lead says targeting is too loose. How 2 says the new window would be about 4° to 6° in total, against 70° today, which "reverses the lead's complaint." The research says pixel-perfect aim fails on small items, worse on gamepad. What 1 wants a forgiving window. The Analyst wants a line with a thin sweep as a second try. Nobody has measured either.
- *Is the cone the fault, or the fallback?* The Analyst says keeping the cone was "the wrong call." What 1 says the reports don't show that: a cone without the fallback, or a ranked sweep, might keep the forgiveness the cone was for. Why 1 presents the reversal as settled.
- *Who may approve the deletions?* The Analyst says the change "doesn't change any constraint or anyone's authority." What 3 and How 2 say the lead must approve the removals, and Where 1 says they need the lead's sign-off. Who 2 notes nobody is named to judge it. Several answers (What 2, Where 1, Where 3, When 3, How 2, How 3) say the proposal conflicts with "never leave out a game rule" as written. Why 3 adds that the standing direction favours keeping rules and adding fixes, so the lead's direction and the recommended fix pull against each other.
- *Is the sight check "not in the way"?* What 3 says the line-of-sight part "carries over" and is "already built." Where 1, How 2, When 3 and How 3 say it depends on walls responding to the new channel, which nobody checked. What 3 does not defend its claim against its own point that the Interact channel's settings were not read. This claim most needs defending.
- *How many kinds lack collision?* The Analyst says "about seven" and names six. The Producer names five. Only How 2 caught this. When 1 invents "and the rest." Where 3 and When 3 repeat "seven" as if it were a list. The box work may be off by one kind.
- *Does the 43 cm radius bug matter?* Where 2 and When 3 say it does not affect a 10–15 cm sweep. They give a reason (the threshold) and a caveat (status unknown, possibly mannequin-specific). That claim is defended.

**Points the answers agree on.**
- A sweep returns the first blocker, not the candidate nearest the dot. The research says so, and What 2, Where 1, Where 3, When 3 and How 2 repeat it. The fix the research gives is ranking by angle, which the Analyst's plan omits.
- The 10–15 cm width is unsourced and ambiguous (diameter or radius). The research says so.
- The 250 cm height gate is in the code but not in the Analyst's list of what carries over. A 3D line also changes the meaning of the 2D reach (Where 1, How 2, When 3, Where 3).
- One benefit is agreed: one trace per frame replaces a sight trace per candidate at line 648 (Where 1, How 2, When 2, Why 1).
- Only When 2 noticed that nobody checked whether E commits at once or on confirm, which decides whether a wrong pick can be undone.

**Errors to correct in the answers.** These don't change a conclusion, but a reader checking sources would be misled.
- What 1 swaps the research files. It credits the sphere gather and "Do not copy these values" to Research 1, and the Lyra merge and Epic "first Object" wording to Research 2. The files say the reverse. The sphere passage and "Do not copy these values" are in looking-2-research.md. The Lyra merge and the Epic wording conflict are in looking-1-research.md.
- Who 1 attributes "no source tests" to "the second research set." That line is in looking-1-research.md.
- Where 2 says the height filter "stays in the proposal." Proposal A does not mention it, and Where 1, How 2, When 3 and Where 3 say so.
- When 1 misquotes the Producer, as noted above.
- How 2's line 119 point, noted above. What 3 also names "door markers" for line 119, but Setup applies it to every interactable.

## Points

All correct. Each of the 18 picked questions rose by exactly one point, the six question files, picks.json and points.md agree, and no file's lowest score reached 2, so CTPquestions.md should be unchanged and matches points.md. The earlier CTPquestions.md figures could not be checked, because git history was blocked by an approval prompt.

## Conclusion

The answers agree on the cause, and the code bears it out: the view ignores pitch, the cone is checked first, and anything outside it is ranked by distance alone, so E takes whatever is nearest. They agree that one trace from the camera through the dot is the right base, and that the Analyst was right to take back his cone advice. But Proposal A as written has an unresolved core. Its rule, "the first thing hit is the interactable," can go wrong in at least six ways that the current code guards with specific exemptions Proposal A deletes. The channel settings, the subclasses, the tests and the sword claim were read by nobody, and several of the Analyst's strongest points depend on them. The deletions touch a rule the lead said not to break, so the lead must approve them. I recommend that the lead not choose A or B until someone reads the channel settings, the subclasses, the outline tests and the sword code, and writes a blocker rule. The sweep width should be set by play, not now.

## Afterword

- Who: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_01-01-AM_ET_2/Who/1_who_have_you_also_heard_discuss_this.md
- Who: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_01-01-AM_ET_2/Who/2_who_makes_decisions_about_this.md
- Who: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_01-01-AM_ET_2/Who/3_who_is_most_directly_affected.md
- What: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_01-01-AM_ET_2/What/1_what_is_another_perspective.md
- What: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_01-01-AM_ET_2/What/2_what_would_be_a_counter_argument.md
- What: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_01-01-AM_ET_2/What/3_what_is_getting_in_the_way_of_our_action.md
- Where: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_01-01-AM_ET_2/Where/1_where_will_this_idea_take_us.md
- Where: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_01-01-AM_ET_2/Where/2_where_in_the_world_would_this_be_a_problem.md
- Where: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_01-01-AM_ET_2/Where/3_where_are_the_areas_for_improvement.md
- When: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_01-01-AM_ET_2/When/1_when_is_the_best_time_to_take_action.md
- When: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_01-01-AM_ET_2/When/2_when_is_this_acceptable_unacceptable.md
- When: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_01-01-AM_ET_2/When/3_when_would_this_cause_a_problem.md
- Why: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_01-01-AM_ET_2/Why/1_why_should_people_know_about_this.md
- Why: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_01-01-AM_ET_2/Why/2_why_are_people_influenced_by_this.md
- Why: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_01-01-AM_ET_2/Why/3_why_have_we_allowed_this_to_happen.md
- How: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_01-01-AM_ET_2/How/1_how_does_this_benefit_us_others.md
- How: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_01-01-AM_ET_2/How/2_how_does_this_disrupt_things.md
- How: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_01-01-AM_ET_2/How/3_how_will_we_approach_this_safely.md
