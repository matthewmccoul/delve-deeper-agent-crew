Run folder: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-25_08-00-AM_ET
Who picking: ok 5 turns 18060 tokens $0.0012
What picking: ok 6 turns 18546 tokens $0.0014
Why picking: ok 6 turns 19021 tokens $0.0015
Where picking: ok 6 turns 19072 tokens $0.0016
When picking: ok 6 turns 19269 tokens $0.0016
How picking: ok 6 turns 19562 tokens $0.0017
Why answer 3: ok 5 turns 31939 tokens $0.0045
When answer 2: ok 5 turns 33582 tokens $0.0028
Why answer 1: ok 5 turns 26811 tokens $0.0037
Where answer 1: ok 6 turns 27029 tokens $0.0038
Who answer 1: ok 7 turns 38674 tokens $0.0038
What answer 1: ok 6 turns 27117 tokens $0.0038

What answer 3: ok 6 turns 47297 tokens $0.0051
Where answer 3: ok 6 turns 37896 tokens $0.0041
How answer 1: ok 7 turns 45285 tokens $0.0046
Why answer 2: ok 6 turns 50274 tokens $0.0056
When answer 1: ok 5 turns 28191 tokens $0.0043
When answer 3: ok 6 turns 39693 tokens $0.0046
Who answer 2: ok 7 turns 51031 tokens $0.0043
Who answer 3: ok 7 turns 95968 tokens $0.0075
How answer 3: ok 9 turns 63743 tokens $0.0057
What answer 2: ok 8 turns 59757 tokens $0.0061
How answer 2: ok 12 turns 106730 tokens $0.0089
Manager: ok 93 turns 819678 tokens $0.1173

# Critical Thinking Pipeline report: the yeti fur fault

**Scope.** I re-read all 18 answers in full. I also read the reply files for both yeti runs, looked at the rendered picture, and checked `build_races.py`, `compose_look.py` and `DDMenuCreate.cpp` against what the answers say. I did not open the brief file, the register, the GDD, `DDViewArms.cpp` or the `.mhclo` licence file. Where an answer relies on those, I report it as the answer states it.

**Completeness.** All 18 answers exist and each answers its own question. No answer was sent back with askagain.

## The answers

### Who

- **Who 1, "Who will be the key people in this?"** Names roles, not people. It puts the yeti fault with the development-asset-curator, who wrote `build_races.py`. It puts look approval with the human coordinator and the next brief with the Producer. Its one named person is the author of clothes_1, credited under CC-BY. Key line: "Nobody is blamed by name." It did not open the code, the register or the `.mhclo` file. It ends: "What nobody could find out from these sources: who the human coordinator is, who the Producer is, and whether anyone has checked the licence on clothes_1."
- **Who 2, "Who would be the best person to consult?"** Recommends a technical artist, with the asset curator alongside. Key lines: "The best person is a technical artist with Unreal material and rendering experience, and the asset curator who wrote the fur build should be consulted alongside them." and "The material doesn't name a technical artist anywhere, so that part is my inference." It suggests the bare chest may partly come from the cut under the strap: "The torso may be bare partly because of the 5 cm cut-back near the diagonal strap, which the brief asked for only "where cloth covers the body."" It names the user for art direction, which is an inference; the brief says "user or reviewers". It asks the "missing something" question (see below).
- **Who 3, "Who is most directly affected?"** The curator and the human coordinator are affected now. Players are not. Key line: "Players are not directly hit by this fault in the current build. They could only be affected later, if a yeti ships." It supports this with the demo menu: "Only Human is open in the demo; the other races are shown greyed out." and "No player can pick a yeti in this build."

### What

- **What 1, "What is another alternative?"** Gives two alternatives. One is the mismatch between the viewer's colours for the face and belt and the script's values. The other is a design change: remove the long coat and cut fur under cloth. It lists general fur methods (layered shells, fur cards, sculpted geometry), marked as general knowledge. Key line: "The material points to one alternative to the three faults, and it also gives a second alternative to the fur-shell approach. I don't know which of the two the team's build actually has." It asks the "missing something" question.
- **What 2, "What is most/least important?"** Ranks the alpha mask first, the geometry offset second and shading last. Key line: "The material and the reply point to the alpha mask as the most likely cause, with the geometry offset second and shading least likely." It says: "I have not run the build or the viewer, so this ranking comes from reading the code and the reply." Several of its code citations and values do not match the current build (see below). It asks the "missing something" question.
- **What 3, "What is getting in the way of our action?"** Names four blockers: one render that was never saved, a viewer that is not the game, material values that do not match the script, and a brief that mixes a planned cut with the suspected fault. Key lines: "The short version is that nobody has yet tested which of the three faults (shading, alpha-mask, geometry-offset) causes the yeti problem." and "I could not view the image either. I only have the text, so I cannot confirm any of the visual claims."

### Where

- **Where 1, "Where do we go for help with this?"** Lists the owners from the brief and the reply: the development-asset-curator for the fur mask, offset and materials; the user or reviewers for art direction; and whoever reads the clothes_1 licence. Key line: "The material names places to go for the fix, but none of it names a source for the fur-shell method." It quotes the brief: "Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping."
- **Where 2, "Where are there similar concepts or situations?"** Gives three: the yeti's own first attempt, an offset-logging habit in `DDViewArms.cpp`, and general fur-shell practice. Key line: "The yeti's own earlier attempt (T008 curator-races-2). This is the closest match." The `DDViewArms.cpp` analogy is weak, since it concerns a torch and blade mesh, not fur. I did not re-open that file. It asks the "missing something" question.
- **Where 3, "Where are the areas for improvement?"** Names the yeti as unacceptable, the self-check as weaker than the brief asked, the elf ears as unverified, and the issue list as noisy. Key lines: "The yeti is still not acceptable." and "The brief only asked for fur to be removed where cloth covers the body. The yeti has no coat, so the bare torso breaks the brief." It asks the "missing something" question.

### When

- **When 1, "When has this played a part in our history?"** Gives an Eastern-time timeline. The first build ran 6:51 to 7:51 AM. The review and revision brief fell in the gap. The revision ran 7:52 to 7:59 AM and still showed the yeti as broken. Key line: "The yeti's fur problem appears in the record twice, once before the revision and once after it." I checked the timestamps against both reply files and they agree.
- **When 2, "When will we know we've succeeded?"** Finds that the brief sets only a visual test. Key line: "The material does not define success in measurable terms." It quotes the brief's test: "Then one picture of the four side by side, all at the same scale on one floor line… Look at it yourself, and if one still looks broken, say so plainly." It asks the "missing something" question.
- **When 3, "When should we ask for help with this?"** Says help should have been asked during the work, not after the build. Key line: "The brief asks for help at the point of uncertainty, not at the end." It says: "I have not seen the PNG or run the code." It calls the licence check "a must-ask, not a revision note". It treats the second run's probe script as a workaround for a denied call. It asks the "missing something" question.

### Why

- **Why 1, "Why is there a need for this today?"** Yes, there is a need. The Producer sent the yeti back, the first build already reported the same problem, and the second is still broken. Key line: "Yes, there is a need." It finds no deadline: "The material does not show why it must happen today rather than later."
- **Why 2, "Why is this a problem/challenge?"** Says the diagnosis is hard. It ranks the alpha mask strongest and shading weakest. Key line: "Yes, the diagnosis is hard, and the material doesn't settle it." It quotes the fur texture's description as "one off-white, slightly grey colour with soft shading; no bands or spots." The current docstring reads "Shell layer: off-white, slightly grey, soft shading." The phrase "no bands or spots" comes from the brief. It asks the "missing something" question.
- **Why 3, "Why is it relevant to me/others?"** Says the yeti matters because it is a playable race, its build has not passed review, and its licence is unchecked. Key line: "So the yeti is relevant to the curator and the team because it is a selectable race that the player will see, the current version is unfinished, and its licensing has not yet been checked." The demo menu code contradicts the "selectable" part (see below). It asks a version of the "missing something" question.

### How

- **How 1, "How is this similar to the standard fur-shell method for a stylised furred humanoid?"** Says the yeti fur is a mask and an offset, not separate strands, but it did not confirm the build's method. Key lines: "The yeti problem is similar to a shell-fur build in one way: the fur is made from a mask and an offset, not from separate strands." and "I did not read `build_races.py`, which is in the work folder I was not sent to."
- **How 2, "How do we know the truth about this?"** Cannot choose among the three. It treats the alpha mask and the clearance cut as the main suspects, with shading smaller. Key lines: "Short version: I can't pick one of the three from the material alone." and "I looked at it at the small size it is saved at." Its description of the picture matches what I saw. Two of its claims do not match the current code (see below): "Bare skin on the torso comes at least partly from the 5 cm clearance cut and the 2 cm torso offset." and its description of "one shell with random per-pixel holes".
- **How 3, "How does this harm us/others?"** Separates what the material says from the framing. It corrects the premise that both race attempts failed. Key lines: "The races attempts did not both fail. The first (curator-races, 7:51 AM) was marked STATUS: built." and "Right now, players are not harmed by this." It finds the real harms are delay, an unfinished race set and licence risk. Cost: "The two runs cost about $0.12 and $0.14 (list price)."

## The answers together

### Where the agents agree

- Every answer that addresses the yeti treats it as still broken: the fur has holes and patches, and the chest looks bare.
- Nobody has tested which of shading, alpha mask or geometry offset is the cause. The reply's fix, "fix the fur mask and the offset near the torso", is a guess, and the answers say so.
- What 2 and Who 2 both say to check the viewer first. What 2: "Before testing any of the three faults, confirm the viewer is rendering the new `yeti_look.glb` and not a stale copy." Who 2: "a look at shading and material settings in the viewer could come before any change to the mask or offset."
- No evidence can be re-checked. The build output and the picture exist only as console output, and nothing was saved.
- The answers agree on the next steps: one-at-a-time tests, a saved log and picture, a read of the clothes_1 licence, and a human decision on the look.

### What the agents missed (my findings, checked against the files)

1. **The base coat.** The current `build_races.py` gives the whole yeti body an opaque off-white base coat with no holes (`split_yeti_body`, line 639, `alpha_mode="OPAQUE"`). The fur shells sit on top of it. The hole texture's docstring says a hole "shows the layer below, which is fur and never skin." So under the current script the chest and shins should be off-white, not skin-coloured. The picture I viewed shows peach skin across the chest and shins, and peach showing through the fur on the boots. No answer mentions the base coat. Three explanations are possible, and each needs checking: the picture came from an older script; the viewer is not drawing the base coat; or the base coat is missing from `yeti_look.glb`, which `compose_look.py` builds from `body.glb`. None is confirmed. This check comes first, because if the base coat is not showing, none of the three suspects is the whole story.

2. **Wrong offsets and shell count.** What 2, How 2, Why 2 and When 3 cite `body_fur_offset` (2 cm on the torso, 5 cm on arms and shins). That function is defined but never called. The yeti build calls `yeti_fur_thickness` instead: 3.5 cm on the torso and 7 cm on the heavy parts. The yeti build has four fur shells, not one. Their holes are 25%, 40%, 55% and 70% of texels, so they are 75%, 60%, 45% and 30% opaque. The "about 30%" figure is the default of `add_fur`, not the yeti setting. The register's "70%-opaque strand mask", as quoted by When 3, matches that default. I did not open the register myself.

3. **Stale line numbers.** `build_races.py` changed between my reads. `fur_texture` was at line 272 in my first read and at 276 in a later search. The answers' citations (276, 279, 294–296, 547–554, 564–567 and 651) do not match the current file. In the current file, `fur_texture` is at 276–282, `base_coat_texture` at 289–295, `keep_clear_of` at 589–596, `body_fur_offset` at 606–609, `yeti_fur_thickness` at 612–615, `split_yeti_body` at 618–645, and the yeti shells at 787–790. What 2 cites lines 294–296 as the fur's MASK setting. In the current file those lines are the base coat, which is OPAQUE. I cannot tell whether the file changed during the run or whether the agents read different copies. Anyone acting on these citations needs the current file.

4. **The yeti is disabled in the demo.** Why 3 says the yeti is "a selectable race that the player will see" and that "a broken yeti model appears in the demo's core flow". `DDMenuCreate.cpp` lines 391–402 say otherwise. The comment reads "// Only Human is open in the demo; the other races are shown greyed out.". The Yeti button is `Never()` with an empty `OnPress`, and the label reads "Elf, Dwarf and Yeti: Not finished yet". Why 3 is right about the planned game, since the design document lists Yeti as a race, but wrong about the demo as it stands. Who 3, Where 1, Where 2 and How 3 have this right. What 1 says it found no yeti code in the source. That is true for code, but the label is in the source.

### Where the answers disagree

- **Shading.** What 2 ranks shading least likely, and Why 2 agrees. How 2 calls the per-texel noise "a second, smaller source of the mottled look." What 3 calls the viewer colour mismatch "the clearest sign of a shading or material fault." When 3 says: "It is unexplained, so I can't drop shading yet." Given the base-coat finding, the viewer mismatch is the first thing to test.
- **Is the bare chest intended?** Who 2 and What 3 say the cut under the strap may be what the brief asked for. Where 3 says the bare torso breaks the brief. Both can be partly right. The brief asks for fur to come off where cloth covers the body, so a narrow cut under the strap fits. Bare skin across the chest does not. From the picture I cannot tell how much of the chest is under cloth.
- **Did the race attempts fail?** The pick note for How 3 says both attempts had failed. How 3 corrects this. The first build's status was "built", although its own report said the yeti was "not yet as a yeti". Only the second build was marked needs-revision.
- **Who saw the picture?** How 2 looked at it. What 3 and When 3 did not. The reply says it looked at the picture from the viewer's front camera. My own view matches How 2: white fur with grey speckles on the arms and shoulders; bare peach skin across the chest with a brown diagonal strap; dark trousers with a jagged lower edge; peach showing through the fur on the shins and boots; a dark bare face; white fur on the head. My rough reading is that the yeti is a little taller than 2.2 m against 1.75 m would give. I did not measure this.
- **Who is the right expert?** Who 2 wants a technical artist. None of the crew roles in the material is one, as What 1 and Where 1 also found.
- **Fur method.** No answer can cite the material for a standard method. What 1, Where 2, How 1 and How 2 describe layered shells with alpha masks that thin outward. That is general knowledge, not from the material. The build already does this, with four shells whose holes rise from 25% to 70%. The answers only called it "probable" because they did not read the script.
- **Licence.** Most answers say the clothes_1 licence line must be read first. The first build's reply says the clothes and beard `.mhclo` files "are not in this crew folder", so the check may be blocked as well as open. The second reply says the CC-BY record is in the T007 register.
- **Permission denials.** The second run had two denied Bash calls. One surveyed the T008 folder. The other wrote a probe script to `/tmp` and ran it with `python3 -I`. When 3 calls the probe a workaround, and How 3 reports both. The first build also had one denied call, which read temporary notes. No answer mentions it.

### Questions the answers ask of other agents

No answer says its question does not apply. Who 3, How 3 and Why 3 argue that the premise of their question is weaker than framed. Those are partial corrections, not "doesn't apply" claims.

Nine answers ask: "If I'm missing something, is there another agent who might see something I don't?" For each one, the question it answers and what the agent was unsure of:

1. **Who 2** (Who would be the best person to consult?). Unsure: whether shading, alpha mask or offset is at fault; what fur method the build uses; whether the bare chest is intended. Question: "If I'm missing something, is there another agent who might see something I don't?"
2. **What 1** (What is another alternative?). Unsure: whether the three-way framing leaves out a real option; which fur method the build uses; whether shading is also at fault. Question: the same.
3. **What 2** (What is most/least important?). Unsure: whether its ranking holds without a run. It relies on `body_fur_offset` and the 30% figure, which the yeti build does not use. Question: the same.
4. **Where 2** (Where are there similar concepts or situations?). Unsure: the fur-shell method; whether the `DDViewArms.cpp` analogy holds, which I think is weak; whether the closest match is really the yeti's own first attempt. Question: the same.
5. **Where 3** (Where are the areas for improvement?). Unsure: whether the bare torso is intended; whether its areas stop at the yeti. Question: the same.
6. **When 2** (When will we know we've succeeded?). Unsure: whether the material has any measurable success test (it does not); whether the viewer matches the game. Question: the same.
7. **When 3** (When should we ask for help with this?). Unsure: which of the three causes it is; whether shading can be dropped; whether the probe-script workaround was acceptable. Question: the same.
8. **Why 2** (Why is this a problem/challenge?). Unsure: which of the three causes is correct. It misquoted the fur texture's docstring. Question: the same.
9. **Why 3** (Why is it relevant to me/others?). Question in its own words: "If I am missing something about why it matters beyond these points, is there another agent who might see something I don't?" Unsure: whether a 2.2 m yeti with a bare dark face is the right art direction. It also called the yeti selectable and visible to players, which the demo code contradicts.

The points that most need a second reader are the base coat (item 1 under "What the agents missed"), the offset function (item 2), and the selectability claim (item 4).

## Points

All 18 picks are correct. Each picked question went up by exactly one. The "to" values match the Manager files, unpicked questions are unchanged, and the lowest-score claims match the pre-run numbers. No agent file reached a lowest score of 2 (post-run lows: Who 0, What 1, Where 1, When 0, Why 0, How 1), so nothing was archived. CTPquestions.md matches points.md's "after" list.

Two notes that are not count errors:

- The CTPquestions.md header says "every point ever scored". Its numbers fit only points archived from finished cycles. Under the "every point ever scored" reading, six questions would show totals below their current-cycle scores (What strengths 3 vs 4, What most/least 3 vs 5, Where problem 3 vs 4, Where more info 3 vs 4, Where areas 4 vs 5, How harm 2 vs 3). I recommend changing the header to "Critical thinking questions: points archived from finished cycles." I have not changed it.
- usage.txt lists 17 answer lines and omits Where answer 2, which exists with content. This is a logging gap, not a missing answer.

## Conclusion

The 18 answers are complete and on-question, so none was sent back. They agree that the yeti is still broken and that nobody has tested whether shading, the alpha mask or the offset is the cause. They share a blind spot: most describe the fur as one shell with about 30% holes, a 2 cm torso offset and a 5 cm cut. The current `build_races.py` instead uses four shells with 25–70% holes, 3.5–7 cm offsets, and an opaque off-white base coat under all of them, and no answer mentions that base coat. The render shows peach skin where the current script says off-white should be. So the first test is whether the picture came from the current script, whether the viewer draws the base coat, and whether the base coat is in `yeti_look.glb`. Two further corrections apply. The yeti is disabled in the demo menu, which contradicts Why 3. And a narrow cut under the strap fits the brief, but a bare chest does not. The points are correct, and I recommend a wording fix to the CTPquestions.md header. Nine answers ask for another reader, and those requests should be taken up, above all on the base coat, the offset function and the selectability claim.

## Afterword

The 18 answer files, as given (three per agent):

Who:
- /mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-25_08-00-AM_ET/Who/1_who_will_be_the_key_people_in_this.md
- /mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-25_08-00-AM_ET/Who/2_who_would_be_the_best_person_to_consult.md
- /mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-25_08-00-AM_ET/Who/3_who_is_most_directly_affected.md

What:
- /mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-25_08-00-AM_ET/What/1_what_is_another_alternative.md
- /mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-25_08-00-AM_ET/What/2_what_is_most_least_important.md
- /mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-25_08-00-AM_ET/What/3_what_is_getting_in_the_way_of_our_action.md

Where:
- /mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-25_08-00-AM_ET/Where/1_where_do_we_go_for_help_with_this.md
- /mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-25_08-00-AM_ET/Where/2_where_are_there_similar_concepts_situations.md
- /mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-25_08-00-AM_ET/Where/3_where_are_the_areas_for_improvement.md

When:
- /mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-25_08-00-AM_ET/When/1_when_has_this_played_a_part_in_our_history.md
- /mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-25_08-00-AM_ET/When/2_when_will_we_know_we_ve_succeeded.md
- /mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-25_08-00-AM_ET/When/3_when_should_we_ask_for_help_with_this.md

Why:
- /mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-25_08-00-AM_ET/Why/1_why_is_there_a_need_for_this_today.md
- /mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-25_08-00-AM_ET/Why/2_why_is_this_a_problem_challenge.md
- /mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-25_08-00-AM_ET/Why/3_why_is_it_relevant_to_me_others.md

How:
- /mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-25_08-00-AM_ET/How/1_how_is_this_similar_to.md
- /mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-25_08-00-AM_ET/How/2_how_do_we_know_the_truth_about_this.md
- /mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-25_08-00-AM_ET/How/3_how_does_this_harm_us_others.md
