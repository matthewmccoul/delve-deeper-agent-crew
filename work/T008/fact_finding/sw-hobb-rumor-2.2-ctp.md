Run folder: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_09-43-PM_ET
Who picking: ok 5 turns 20672 tokens $0.0016
When picking: ok 6 turns 21003 tokens $0.0017
What picking: ok 6 turns 21475 tokens $0.0019
Where picking: ok 8 turns 39145 tokens $0.0032
Why picking: ok 8 turns 39595 tokens $0.0032
How picking: ok 7 turns 39235 tokens $0.0032
Who answer 1: ok 7 turns 55575 tokens $0.0044
When answer 1: ok 11 turns 96294 tokens $0.0066
Why answer 1: ok 8 turns 72490 tokens $0.0065
Who answer 3: ok 9 turns 78563 tokens $0.0070
When answer 3: ok 8 turns 65722 tokens $0.0059
How answer 1: ok 10 turns 71556 tokens $0.0053
Why answer 3: ok 8 turns 68667 tokens $0.0064
Where answer 2: ok 9 turns 63985 tokens $0.0056
Who answer 2: ok 9 turns 66342 tokens $0.0061
Why answer 2: ok 12 turns 107334 tokens $0.0068
Where answer 3: ok 11 turns 104512 tokens $0.0098
How answer 3: ok 9 turns 67879 tokens $0.0067
Where answer 1: ok 12 turns 121240 tokens $0.0084
What answer 2: ok 10 turns 116904 tokens $0.0084
What answer 3: ok 12 turns 124874 tokens $0.0095
What answer 1: ok 13 turns 154854 tokens $0.0092
How answer 2: ok 18 turns 264429 tokens $0.0129
When answer 2: ok 16 turns 227793 tokens $0.0120
Manager: ok 71 turns 725041 tokens $0.0784

# Critical Thinking Pipeline report: Delve Deeper Hobb rumour split (run 2026-12-26_09-43-PM_ET)

## The answers

**Completeness.** All 18 answers exist, each answers the question it picked, and usage.txt reports every run "ok". No answer met the threshold for sending back, so no `askagain` was issued.

**Who**
- **Who 1, "Who deserves recognition for this?"** (picked as the only question at the lowest score, 1). It names no one, only roles. It credits the sw-hobb-rumor-2 builder for the code but not for the split as a design decision, because "Nobody has approved the blur or the split." Key passage: "The material names people only by role and task ID, not by name." It could not name who wrote the seer's 25% blur. It asks the group question (see below).
- **Who 2, "Who makes decisions about this?"** It names three deciders: the Systems Designer (the split), the Producer (kind-first selection, per a code tag I confirmed at `DDSeer.cpp:741`), and a human coordinator (final approval under the GDD's review gate). Key passage: "A human coordinator directs the project and approves changes to scope, game rules, architecture, art direction, budget, and release readiness." It also notes the seer file header still says "PROPOSAL, STATIC only: not compiled, not run", which I confirmed at `DDSeer.cpp:2`. That header is stale.
- **Who 3, "Who is most directly affected?"** The adventurer. Key passage: "The adventurer the player controls is the one most directly affected." A friendly player can be sent one step wrong with no way to tell.

**What**
- **What 1, "What is another perspective?"** Three alternatives: the rule treats truth as a reward for liking; the hearsay framing may make the blur redundant; the in-play difference may be too small to notice. Key passage: "The rule as written treats truth as a reward for liking." It cites `hobb_lines.json` for the beggar link, but the code says that file is no longer read. It also lists "that Hobb is the beggar" under Known, which is stronger than the evidence.
- **What 2, "What are the strengths/weaknesses?"** Its headline strength is wrong (see below). Key passage: "A blur cannot be beaten by asking again." Its weakness is also stated well: "The 25% blur is a guess."
- **What 3, "What would be a counter-argument?"** It argues the blur adds an error the GDD never asked for, and that the band edge makes a step where the GDD says "the more… the more". Key passage: "The blur matches the GDD's direction of change but not its wording." It asks the group question.

**Where**
- **Where 1, "Where will this idea take us?"** Key passage: "Repeated asking may beat the blur." It found no cap in the code it read.
- **Where 2, "Where would we see this in the real world?"** Key passage: "The material gives the rule and the numbers, but nothing in it cites a real-world source." It draws on general knowledge (NATO/Admiralty source grading, Granovetter 1973, Levine and colleagues on kind lies, Allport and Postman 1947). It says these are unverified.
- **Where 3, "Where can we get more information?"** Key passage: "The short answer is that the blur split has no approved source yet." It names the Systems Designer and the seer review. It overstates one point: "the seer review holds the only approved 25%", though it did not open that file.

**When**
- **When 1, "When can we expect this to change?"** Key passage: "The material gives no date for this change." It ties the change to the Systems Designer's confirmation and possibly a Producer milestone, and notes the allied path is unrun. It asks the group question.
- **When 2, "When would this cause a problem?"** The strongest timing analysis. Key passage: "The rumour text is not stored. It is built at the moment of each ask." It finds that bodies in Lying, Waiting or Retrieving can be named, that the blur re-rolls each ask, that the line cursor can repeat or skip when the pool changes size, that the allied branch falls back to the subject's own line, and that `GRumourTurn` is "Kept in memory for this session."
- **When 3, "When will we know we've succeeded?"** Key passage: "The word "more" implies a gradient." It proposes a test at fixed scores (60, 70, 79, 80, 100) counting how often the direction is off: about 25% for friendly, 0% for allied. It separates the acceptance test (met) from the GDD goal (untested).

**Why**
- **Why 1, "Why are people influenced by this?"** Thin, but it answers with its limits. Key passage: "The material does not say why people would be influenced by rumour accuracy." It names the nearest GDD line (standing reflecting "how others regard the adventurer") and says the influence is in-game consequence, not persuasion.
- **Why 2, "Why is this the best/worst scenario?"** Key passage: "Nothing in the material shows the split is the best option." Conclusion: "The split is a guess that is consistent with the GDD's direction." It argues the bigger gap is band gating (hostile, threatening and neutral never hear a useful rumour), not the 25%.
- **Why 3, "Why is it relevant to me/others?"** It gives each role a task. Key passage: "The question is relevant because the friendly/allied split and the rumour sentence are both proposals that three roles have to act on." It alone raises routing "the two minimap footprint overlap warnings" to the minimap owner. The overlap warning exists in code (`DDMinimap.cpp:304`), but I did not check whether it fires.

**How**
- **How 1, "How will we approach this safely?"** It relies on band gating, the small direction-only blur, and fail-closed filling. Key passage: "I do not have enough evidence to say the approach is unsafe, only that the safety depends on decisions not yet made." It recommends five steps.
- **How 2, "How do we know the truth about this?"** It separates the known (GDD rule, code) from the unknown (whether the split was ever designed). Key passage: "We know the rule and the code. We do not know that the split was ever designed or confirmed." It correctly flags "chosen at random" against the turn cursor.
- **How 3, "How does this harm us/others?"** Harm falls on the friendly player. Key passage: "The harm is real but small, and it falls on the player." Bottom line: "The bigger risk is that a guessed split ships as a rule."

**Questions the agents asked the group.** Three answers ask the group question. None says its question does not apply.
1. **Who 1** (who deserves recognition): it was unsure who wrote the seer's 25% and whether that value was a decision or a placeholder. Its question: "If I'm missing something, is there another agent who might see something I don't?"
2. **What 3** (counter-argument): it was unsure whether Hobb is the beggar ("I could not confirm") and whether a beggar should be wrong at friendly at all. Its question: "If I'm missing something, is there another agent who might see something I don't?"
3. **When 1** (when the change comes): it was unsure of any date, when the Systems Designer will act, and whether a Producer milestone exists. Its question: "If I'm missing something, is there another agent who might see something I don't?"

## The answers together

**What I checked against the code and GDD in this review**
- **Distance is not blurred.** `DDSeer.cpp:690` builds distance from `WalkSteps(Thing.Position)` with no blur term. The blur moves only the direction (`DDSeer.cpp:685–686`). How 2, When 3 and Why 3 had not read this far, and this now settles it.
- **Each ask re-rolls the blur.** `FillRumour` seeds a fresh stream each call (`DDSeer.cpp:658`). `HobbRumour` rebuilds the pool and refills every useful line on every ask (`DDWatchers.cpp:1246–1258`).
- **The subject is random, the line order is a rotation.** The kind is chosen with equal weight, then the thing (`DDSeer.cpp:664, 673`). Which line is said follows a turn cursor (`DDWatchers.cpp:1213–1215, 1265–1267`), while the GDD says "chosen at random". What 1 and What 2 are right about the subject; When 2, What 3, How 2 and Who 3 are right about the order. Both hold at different levels.
- **"Standing cannot be a useful line" is not enforced.** The comment at `DDSeer.cpp:641` says standing "cannot fill these blanks", but the function returns true for any useful line once a placed thing exists (`DDSeer.cpp:696–697`), whether or not the line has blanks. Whether any useful line lacks blanks depends on the data, which I did not check.
- **Hobb is not named as the beggar in code or the GDD.** The GDD says "beggar" (line 352) and never "Hobb" or "Teague". The source never contains "beggar". The watcher is id `hobb` (`DDWatchers.cpp:418, 1312`), and its lines are read from the `hobb_teague` key in `watcher_lines.json` (`DDWatchers.cpp:194`). `DDWatchers.cpp:183–184` says `hobb_lines.json` "is no longer read", so What 1's citation of it is stale. The beggar link lives in team design files I did not open.
- **No cap visible in the talk path I read.** `DDTalker.cpp:219–229` calls `HobbStep` on every `hobb_rumour` ask with no limit. `DDTalk.cpp` has no rumour, Hobb or daily term. I did not read `DDTalker.cpp` above line 205, so a cap there is not ruled out. This is the most important open point, because the blur only matters if the player cannot simply ask again.
- **Free or not is a gap, not a conflict.** The GDD does not price rumours. It says the beggar "Asks for coin and can be asked for rumors", and the seer entry says "For gold". So What 3's "real GDD conflict" overstates it. The code path I read takes no coin.
- **Stale rumours are partly answered.** Per When 2, the pool is rebuilt from `DDSeer::Pool` on each ask, so a thing found between asks should drop out of the next answer. A rumour already heard is never refreshed.
- **Saves.** `GRumourTurn` is static and in memory (`DDWatchers.cpp:1175`), so the rotation resets on load. Nobody checked the save row in the test report.

**Where the answers agree.** The GDD gives direction only, with no numbers. The 25% is the seer's constant copied across ("Blur: one reading in four moves the direction by one compass step", `DDSeer.cpp:27–28`). Friendly blurred and allied exact is marked PROPOSAL (`DDWatchers.cpp:1168–1169`), and the Systems Designer is the named confirmer. The allied path has not been run in the editor, which about ten answers mention. The only rumour test run is the friendly day-play line.

**Corrections the answers need**
- **What 2** says "A blur cannot be beaten by asking again." That is wrong. Each ask re-rolls the blur and picks a new subject, so a player can average direction across asks for any subject that recurs. What 2's point about varied subjects is right only in form. Where 1, How 3, When 2 and Why 2 match the code better.
- **What 2** says "standing cannot be a useful line" (see above).
- **What 1** lists "that Hobb is the beggar" as known. It is a team mapping, not in the GDD or code, and it cites a file the code no longer reads.
- **What 3** calls the free-rumour point a GDD conflict. It is a gap.
- **Where 3** says "the seer review holds the only approved 25%". It did not open that file.
- **Where 1 and Why 2** say a friendly player sees the true direction about 75% of the time, or is "about 75% exact" over many asks. That holds only per useful ask and only if the subject recurs. Friendly asks alternate between vague and useful lines, so not every ask is useful.

**Patterns no single agent saw**
1. **The decisive unknown is whether asks can repeat.** If asks are unlimited and rumours are free (the GDD is silent on both), a friendly player can keep asking until the direction is right, and the blur costs time, not information. How 3 said the blur "probably" undone; no other answer followed the chain through.
2. **"More helpful" is mostly band gating, not the blur.** Hostile, threatening and neutral never hear a useful line (`DDWatchers.cpp:1228–1244`). Why 2 saw this; the others focus on the 25%.
3. **Bodies link to rumours.** When 2 alone connects rumours to bodies in Lying, Waiting and Retrieving. The brief's history shows a body state already broke this job (sys-day-look was rejected for a dead body left in Retrieving). That was a different path, but it shows the timing risk is real.
4. **The allied branch has two unverified behaviours.** The exact line has not been run, and when the pool is empty the subject's own line is said instead (`DDTalker.cpp:223–227`). Only When 2 found the fallback.
5. **Smaller items.** The minimap warning routing (Why 3) is outside the rumour work and unverified. The stale seer header (Who 2) is a real, checkable fact.

Where the answers rank effects differently, the differences are about emphasis, not contradiction. How and When focus on the blur, Why 2 on gating, and What 2 on the coarse steps.

## Points

All correct: the picks in picks.json match the marks in points.md, the after-run scores match the six Manager files and CTPquestions.md, Who and Why reset (lowest reached 2), and What, Where, When and How stay put (lowest 0). CTPquestions.md totals were checked for internal consistency only, because no pre-run copy exists.

## Conclusion

The GDD gives a direction and no numbers: the beggar's rumours become more accurate and more helpful as the beggar likes the adventurer. The build meets that with two rules. Friendly rumours are blurred, and allied rumours are exact. The blur is the seer's 25% chance of moving the direction one of eight compass steps. The code confirms that distance is never blurred and that each ask re-rolls the blur, so What 2's claim that asking again cannot beat the blur is wrong. Whether that matters depends on whether the player can ask again, and nobody has read the rule that would settle it; the code I read shows no cap. The split is a proposal until the Systems Designer confirms it, and under the GDD's review gate a human coordinator must approve any change to game rules. Still unverified: that Hobb is the beggar (it appears only in team design files, not the GDD or code), the allied path in the editor, whether rumours are free, and whether repeated asks are capped. The next steps are to confirm the cap and the price, confirm the Hobb mapping, run the allied path, and correct What 1 and What 2 before the next brief.

## Afterword

- `/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_09-43-PM_ET/Who/1_who_deserves_recognition_for_this.md`
- `/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_09-43-PM_ET/Who/2_who_makes_decisions_about_this.md`
- `/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_09-43-PM_ET/Who/3_who_is_most_directly_affected.md`
- `/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_09-43-PM_ET/What/1_what_is_another_perspective.md`
- `/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_09-43-PM_ET/What/2_what_are_the_strengths_weaknesses.md`
- `/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_09-43-PM_ET/What/3_what_would_be_a_counter_argument.md`
- `/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_09-43-PM_ET/Where/1_where_will_this_idea_take_us.md`
- `/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_09-43-PM_ET/Where/2_where_would_we_see_this_in_the_real_world.md`
- `/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_09-43-PM_ET/Where/3_where_can_we_get_more_information.md`
- `/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_09-43-PM_ET/When/1_when_can_we_expect_this_to_change.md`
- `/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_09-43-PM_ET/When/2_when_would_this_cause_a_problem.md`
- `/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_09-43-PM_ET/When/3_when_will_we_know_we_ve_succeeded.md`
- `/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_09-43-PM_ET/Why/1_why_are_people_influenced_by_this.md`
- `/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_09-43-PM_ET/Why/2_why_is_this_the_best_worst_scenario.md`
- `/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_09-43-PM_ET/Why/3_why_is_it_relevant_to_me_others.md`
- `/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_09-43-PM_ET/How/1_how_will_we_approach_this_safely.md`
- `/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_09-43-PM_ET/How/2_how_do_we_know_the_truth_about_this.md`
- `/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_09-43-PM_ET/How/3_how_does_this_harm_us_others.md`
