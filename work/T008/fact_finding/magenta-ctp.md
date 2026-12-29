# Report: why the hero is magenta on the Delve Deeper character creation page

All times are US Eastern. All 18 answers are present, were read in full, and address their questions, so none was sent back with askagain. No file was changed.

## The answers

**Who**

- **Who 1, best person to consult.** Names roles, not people. It would consult, in order: the engineer who mends the page; the engineer who made the 5:00 to 5:30 AM change (probably the same person, which it says is unproven); the research team, but only with a narrow question; someone who knows Unreal's render path; and the owner of sw-preview-4. Key passage: "The material names no people, only roles, so I can't name a person." It does not know who the other engineer editing DDCreatePreview.cpp is.
- **Who 2, who makes decisions.** Finds no recorded decision on the bigger question. Key passage: "nobody is recorded as deciding the bigger question, whether a render target drawn through a Slate brush is the right way to show the hero." The Producer sets the next run's plan, the engineer picks between patches, and "The picture decides, but no one is named as the judge."
- **Who 3, most directly affected.** Ranks the packaged game's release first, then the engineer who mends the page, then the lead and Producer, then the Asset Curator only if the asset is at fault. Key passage: "The fault sits on one page, so the people it touches most directly are the ones who work on that page and the ones waiting on its release." It cites the skin texture as averaging "218 172 139," which is disputed below.

**What**

- **What 1, most and least important.** Most important: "is the target green at the moment the page shows magenta?" Next: whether the figure has colours of its own, the skin-tone swatch control ("This is the cleanest control in the material, and it costs one run."), and whether a render target is the right design at all. Least important: the backdrop colour and the pixel count, which is "probably a crop of the figure."
- **What 2, counter-argument.** Argues there may be one fault, not two. Says the "no colours of its own" claim is contradicted by the clothes reading, "E gray clothes 0.24 on all." Says "the loss is in the page" was never measured in one run. Says the frame-1 reading "was taken before the lighting and post-processing changes." The timeline does not support that last point (see gaps).
- **What 3, another alternative.** Sets out the current three-step method and lists alternatives: copy the target into a UTexture2D; no capture, with the hero placed in the world (the SpawnTownCopy test already tries this); a pre-rendered image; layered 2D parts; a separate preview world (unverified). Key passage: "The cost is that the hero is no longer a fixed picture on the page, so the page would have to be a view into the world."

**Where**

- **Where 1, help.** The engine source has not been read. Public forums do not match the symptom, and Epic's tracker returned 403. Key passage, quoting the research note: "nobody found this. No file or page I read says it." Ranks the engine source first, then someone who knows the engine, then the team's own same-moment reading.
- **Where 2, similar situations.** Says the best comparison is inside the project: "The same menu page already shows a second render target, and that one keeps its green." Concludes "The page's drawing path is probably not the cause." It raises the idea that the tan squares on the page are the test square, which would make the comparison work, but the code and timing do not support that (see gaps).
- **Where 3, more information.** Four sources, led by a reading of the picture at the magenta moment, which the existing probe may already provide. Key passage: "This is the test that splits the two suspected faults." It also says "Turning off fog, sky, atmosphere, bloom and post-processing changed the picture to magenta," which overstates a timing match.

**When**

- **When 1, history.** Gives the timeline in Eastern time: 4:54 AM dim and purple-blue in the packaged game; 5:00 to 5:30 AM haze removed; 5:27 AM first magenta test; 6:01 AM probe reads green 0.53 at the head; 6:11 and 6:32 AM still magenta. Key passage: "The magenta is stable from 5:27 to 6:32." It proposes, and flags as unproven: "The 4:54 purple-blue may already have been this same fault."
- **When 2, change.** Key passage: "The material gives no date or estimate for a fix." Timing depends on whether sw-preview-4 names the cause, and the fallbacks go in the same job. "the change is not 'done' until the picture is looked at."
- **When 3, success.** Lists six checks that must pass together, ending with a person looking at the picture. Key passage: "So a single picture does not settle anything." Two gaps: "The fallback can hide the fault," and the packaged game is not tested.

**Why**

- **Why 1, why so long.** Key passage: "The material does not say why the bug itself has lasted. It does show why the search has stalled." Gives four reasons: one guess per run judged by a picture; readings taken at the wrong moment; two faults treated as one, with no control; and the search never reached the engine's draw path.
- **Why 2, best or worst scenario.** Key passage: "It is not the worst design in general." Says the chain of steps is long and the team has no colour check where the player sees the picture. Concludes: "I would call it a poor choice for a page that must show true colour, until a same-moment colour check exists."
- **Why 3, allowed to happen.** Key passage: "Nobody decided to allow this." Says the magenta began with the haze fix, which is timing and not proof. Says each run was one guess judged by a screenshot. Key passage: "The process did not require a before-and-after check for that change." Proposes process changes, including the stop rule.

**How**

- **How 1, benefit.** Gains: a live, turnable preview; one source for the look; isolation from the level; a true-colour hero for players. Costs: a long chain with silent links, capture settings that leak, harder testing, and conflicting tint evidence. Key passage: "So the fault lies in the last link, where the target becomes a brush." It also says "The approach benefits the team and the players where it matters: a live, turnable, true-colour hero."
- **How 2, similar to Slate's render-target drawing.** Key passage: "Short version: the Slate code I read does not produce this pattern." The grayscale path applies only to TC_Alpha textures and makes the colour channels equal. No write mask in the Slate renderer's private folder drops green alone. Key passage: "the fault is local to the picture, not to the page." The question's premise is not supported. The question calls it "the known fault that the brief points to," and the pick reason says "The brief asks for this comparison." The brief names no known Slate fault. The answer partly corrects itself, calling the similarity only "the same kind of place to look." It answers its question, so it was not sent back.
- **How 3, the truth.** Sorts claims into seen, interpreted, contradicted and believed. Key passage: "The probe was not shown to run at the same moment the page was magenta, and the report does not say it was." It notes: "Those pictures come from the editor, not the packaged game."

## Questions that ask for another agent's eye

No answer says its question does not apply. Eight answers ask whether another agent might see what they miss. For each, the question answered, what the agent was unsure of, and the question in its own words:

- **Who 3, "Who is most directly affected?"** Unsure who the players are and whether the in-game hero is affected at all. Its ranking is its own judgement. "If I'm missing something, is there another agent who might see something I don't?"
- **What 1, "What is most/least important?"** Unsure whether the page or the target is at fault, since no one has read the target at the magenta moment. Also unsure whether the research finding of "no public answer" holds. "If I'm missing something, is there another agent who might see something I don't?"
- **What 2, "What would be a counter-argument?"** Unsure whether the page or the picture carries the fault, and whether the black backdrop and the magenta body share one cause. "If I'm missing something, is there another agent who might see something I don't?"
- **Where 2, "Where are there similar concepts or situations?"** Unsure whether this is a known Unreal pattern, and whether the engine's capture code changes green. "If I'm missing something, is there another agent who might see something I don't?"
- **When 2, "When can we expect this to change?"** Unsure of any date. It did not find the sw-preview-3 result or the Asset Curator's timing. "If I'm missing something, is there another agent who might see something I don't?"
- **Why 3, "Why have we allowed this to happen?"** Unsure whether green is lost in the render target after frame 1 or only in the brush, whether 91,184 pixels is a crop of the figure, and whether the swizzle and premultiplied-alpha explanations hold. It did not read the engine source. "If I'm missing something, is there another agent who might see something I don't?"
- **How 1, "How does this benefit us/others?"** Unsure whether SetResourceObject has a known channel or alpha issue, what the town-copy test shows, and whether the magenta is one fault or two. "If I'm missing something, is there another agent who might see something I don't?"
- **How 3, "How do we know the truth about this?"** Unsure whether the 0.2158 and 1.000 readings conflict, whether the body keeps its imported material, whether the hair and skin tests ran (both NOT RUN), and whether the packaged game shows magenta. "If I'm missing something, is there another agent who might see something I don't?"

## The answers together

**What I checked myself.** I read all 18 answers in full. In the Slate source, the grayscale path in SlateRHIRenderingPolicy.cpp (lines 1234 to 1237) applies only when CompressionSettings is TC_Alpha, as How 2 says, and the pixel shader's grayscale branch makes channels equal rather than zeroing green. In DDCreatePreview.cpp (read only), the code has SCS_FinalColorLDR (line 115), a 64 by 64 SquareTarget cleared to 218/172/139 and marked as a sw-preview-4 test aid (lines 155 to 158), probe readings at 1, 5 and 10 seconds (line 186), and the normal-camera copy SpawnTownCopy (line 225, defined at line 458). I opened sw_yeti.png. It is an editor view: the outliner reads "TownLevel (Play In Editor)", the figure is magenta with shading on a black backdrop, and the amber text, the row of five skin squares and the brown panels keep their colour. I did not measure pixel values. I did not read the sw-preview reports, logs, the sw-preview-4 brief, or the research files, so claims that rest on them are as the answers give them.

**Where the answers agree.** Nobody has read the hero's green at the moment the page is magenta. The normal-camera copy is in the plan, but no result is recorded, and several answers call it the cheapest decisive test. Each run so far tested one guess and was judged by a screenshot. The agreed plan is the stop rule (no fourth diagnostic run; both fallbacks in one job), though When 3 and Why 3 warn that the fallback could hide the fault.

**Gaps no single answer caught.**

1. **The green reading and the magenta may be different material states.** The only green-present reading was taken on frame 1. Why 3 says the material was "probably still a default grey," and the record gives a base colour of 0.2158 at that point. A grey figure has green in it. The magenta pictures come later. Nobody has recorded the material's green value at the magenta moment. A green value of zero would give exactly this look: red and blue kept, shading kept, green gone. That would make the fault a material problem, not a page problem. Several answers raise a material fault (How 1, What 2, How 3), but none proposes reading the material's green value at that moment.
2. **The lighting change does not separate the two states.** What 2 says the frame-1 reading came "before the lighting and post-processing changes." When 1's timeline puts the 6:01 AM probe after the 5:00 to 5:30 AM changes and after the 5:27 AM magenta test. So the difference is the moment or the material state, not the haze.
3. **The 91,184-pixel count may be the whole preview panel.** 278 × 328 = 91,184 exactly. On the screen I was shown, the preview panel measures about 278 by 330. If the image is at native size, the count covers the whole panel, black backdrop included. Then "green is 0 at every pixel" partly counts black pixels, which have no green anyway. What 1 says the count is "probably a crop of the figure," and this suggests otherwise. Check the file's pixel size and count only figure pixels.
4. **The tan squares may not be the test square.** Where 2 raises the idea that the tan squares are the SquareTarget, which would make the comparison a render target drawn through Slate. The code marks that square as a sw-preview-4 test aid, and the 6:32 picture predates the sw-preview-4 brief (6:57 AM). The squares in the 6:32 picture are probably the row of five skin tones. No answer says which code draws that row, so the claim that the page keeps its green rests on a row not yet traced.
5. **The skin target colour is not fixed.** Who 3 says the skin texture averages "218 172 139," which is also the colour of the test square. Why 3 and When 3 give the skin colour as "0.74 0.52 0.38," which is a different colour. Check where 218 172 139 comes from and confirm it was not copied from the test square.
6. **The packaged game has no magenta reading.** The magenta pictures are from the editor. The packaged game's 4:54 AM reading was purple-blue. "The packaged game waits on it" holds, but the record does not show the packaged game is magenta.
7. **The haze may be the wrong trigger.** Where 3 says the haze removal "changed the picture to magenta." When 1 and Why 3 treat it as timing. When 1's proposal that the 4:54 AM purple-blue was already this fault would mean the haze only exposed the fault. Turning the fog back on one step at a time, as When 1 proposes, would tell these apart.
8. **The design question has no owner, and one test answers both questions.** Who 2 finds no decision on whether a render target is the right approach. What 3's "no capture" alternative is the same as the SpawnTownCopy test. A normal-camera result would answer the bug and the design question together.

**Where the answers disagree.**

- **Where the fault sits.** How 1 says "the fault lies in the last link, where the target becomes a brush," which rests on the frame-1 reading. How 2 says "the fault is local to the picture, not to the page." Where 2 says the page's drawing path is "probably not the cause." What 2 and How 3 say it is unproven either way.
- **The tint.** What 1 and Why 3 say 0.2158 is the stronger evidence and that 1.000 is a normal multiplier. How 3 calls it unresolved. What 2 and How 1 still read 1.000 as possibly meaning the tint is not applied.
- **Whether the haze caused it.** Where 3 says yes. What 2, When 1 and Why 3 treat it as timing only.
- **The pixel count.** What 1 says it is a crop of the figure. Why 3 says the analyst could not tell. My check suggests it is the whole panel.
- **The skin colour.** Gap 5 above.

**Points.** All right. Each picked question went up by exactly one, every "now" value matches its CTP*Q.md file, the master list matches CTPquestions.md, and no agent's lowest score reached 2, so nothing was added to CTPquestions.md.

## Conclusion

The fault is not yet located, and the answers agree on the reason. Nobody has read the hero's green at the moment the page is magenta. The only green-present reading was taken on frame 1, when the figure read as the default grey, so "the loss is on the page" is an inference drawn from a different moment and possibly a different material state, not a measured result. The cheapest next steps, in order, are: a same-tick reading of the target's green, the material's own green value, and the page at the magenta moment; the normal-camera copy of the body, which is in the plan but has no recorded result; a known-colour square through the same brush; and a recount of the 91,184 pixels, which may include the black backdrop. The render-target design question is separate from the bug and has no named owner, and the normal-camera result would bear on both. Two answers contain claims the team should correct before relying on them: What 2's statement that the frame-1 reading came before the lighting changes, which the timeline contradicts, and Where 3's statement that the haze removal changed the picture to magenta, which is a timing match, not proof of cause. How 2's premise that the brief names a known Slate fault is not in the brief.

## Afterword

The full answers, exactly as given:

- C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_07-06-AM_ET/Who/1_who_would_be_the_best_person_to_consult.md
- C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_07-06-AM_ET/Who/2_who_makes_decisions_about_this.md
- C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_07-06-AM_ET/Who/3_who_is_most_directly_affected.md
- C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_07-06-AM_ET/What/1_what_is_most_least_important.md
- C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_07-06-AM_ET/What/2_what_would_be_a_counter_argument.md
- C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_07-06-AM_ET/What/3_what_is_another_alternative.md
- C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_07-06-AM_ET/Where/1_where_do_we_go_for_help_with_this.md
- C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_07-06-AM_ET/Where/2_where_are_there_similar_concepts_situations.md
- C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_07-06-AM_ET/Where/3_where_can_we_get_more_information.md
- C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_07-06-AM_ET/When/1_when_has_this_played_a_part_in_our_history.md
- C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_07-06-AM_ET/When/2_when_can_we_expect_this_to_change.md
- C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_07-06-AM_ET/When/3_when_will_we_know_we_ve_succeeded.md
- C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_07-06-AM_ET/Why/1_why_has_it_been_this_way_for_so_long.md
- C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_07-06-AM_ET/Why/2_why_is_this_the_best_worst_scenario.md
- C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_07-06-AM_ET/Why/3_why_have_we_allowed_this_to_happen.md
- C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_07-06-AM_ET/How/1_how_does_this_benefit_us_others.md
- C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_07-06-AM_ET/How/2_how_is_this_similar_to.md
- C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-27_07-06-AM_ET/How/3_how_do_we_know_the_truth_about_this.md


