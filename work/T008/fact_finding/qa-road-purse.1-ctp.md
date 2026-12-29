Run folder: C:/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_11-18-PM_ET
Who picking: ok 6 turns 20895 tokens $0.0024
When picking: ok 6 turns 21029 tokens $0.0024
What picking: ok 6 turns 21007 tokens $0.0024
How picking: ok 6 turns 21103 tokens $0.0024
Where picking: ok 7 turns 43320 tokens $0.0042
Why picking: ok 8 turns 44904 tokens $0.0045
Who answer 3: ok 6 turns 47007 tokens $0.0055
Where answer 1: ok 8 turns 72288 tokens $0.0062
What answer 3: ok 7 turns 51620 tokens $0.0067
Who answer 2: ok 6 turns 77696 tokens $0.0087
Where answer 2: ok 7 turns 76884 tokens $0.0075
Why answer 1: ok 10 turns 132998 tokens $0.0114
Who answer 1: ok 7 turns 82762 tokens $0.0099
Why answer 3: ok 9 turns 108653 tokens $0.0089
When answer 3: ok 11 turns 117333 tokens $0.0088
How answer 3: ok 11 turns 124526 tokens $0.0081
What answer 1: ok 11 turns 160687 tokens $0.0084
How answer 1: ok 8 turns 135849 tokens $0.0125
Where answer 3: ok 16 turns 240108 tokens $0.0137
Why answer 2: ok 14 turns 242805 tokens $0.0136
How answer 2: ok 17 turns 287183 tokens $0.0172
When answer 1: ok 22 turns 345836 tokens $0.0174
When answer 2: ok 24 turns 517124 tokens $0.0229
What answer 2: ok 20 turns 505021 tokens $0.0237
Manager: ok 78 turns 1376043 tokens $0.1130

# Critical Thinking Pipeline report: ore-lift wraiths, the purse detour, and the e09 search chance

**The brief:** Is it intended that a new warrior can't beat the ore-lift wraiths, with the long detour as the only way to the barracks purse? And is a 6% search chance meant to keep the secret route (e09) nearly closed? The lead wants a working full demo, and the answer feeds the next brief for the Systems Designer.

**Short answer:** Nothing I could find says the wraith block or the 6% chance is intended. Both are unset. The 6% is a placeholder in code, marked "TBD in balancing". One scripted run suggests a new warrior with starting gold loses to the wraiths on the direct road. The detour does reach the purse. The secret route is unlikely to be found per press, not proven closed. Nobody has reached the descent, so whether a new warrior can finish the demo is unknown.

## The answers

All 18 answers were read in full. Each one answers its own question, so no answer was sent back with askagain. No answer says its question does not apply. Eight answers ask the closing question, and those are reported under their own heading below.

The QA report is at /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/qa_report_qa-road-purse.md. What 3 looked in the run folder, where the file does not exist, and so said the report was missing.

**Who 1 (Who is this harmful to?)** The main harm falls on new players who don't know the detour exists. It says the brief overstates the secret route: "The brief says the new warrior is blocked from the secret route. The report does not show that." It also names the purse bug as harm to the economy for everyone, and warns that a Systems Designer who reads one run as settled would be acting on weak evidence. It says "The material supports harm to new players, but in a narrower way than the brief says."

**Who 2 (Who makes decisions about this?)** The answer splits the decision. The Systems Designer proposes numbers. The human developer approves rule changes. It quotes the GDD review gate: "A human coordinator directs the project and approves changes to scope, game rules, architecture, art direction, budget, and release readiness." It says "Nothing I read says the Systems Designer alone decides the 6% chance or the wraiths." It also has two errors. It says a warrior with no bonuses would get "well above 6%", which is wrong for the QA's stats (WIS 9, INT 9 give 6%), and it admits it did not check the stats. It also misquotes the QA reply, which says "The GDD leaves the search formula to be decided", not "is still to be decided in the GDD".

**Who 3 (Who is most directly affected?)** The most affected party is "the new player at the start of the demo", whose character Ada meets the wraiths. The Systems Designer is second. It says "The question's wording that the secret route is 'closed' goes beyond what the evidence shows." It also says the QA's own wording, "The direct road to the purse is closed to a new warrior. The detour is open.", fits the evidence.

**What 1 (What is most/least important?)** It ranks the purse respawn first, the wraith block second and the 6% last. Its reason for putting the purse first: "Whatever the cause, any balance decision made before this is fixed will be made on a gold supply that has no limit." It has one factual error. It says the warrior started "with a 12 hp start that dropped to 3 in a cave crawler fight". Ada started with 16 hp. 12 was her hp in room 9,5, before that fight. It also says "So the result is strong evidence that the direct road is hard for a new warrior, but it does not show the fight is impossible with good play."

**What 2 (What would be a counter-argument?)** It argues that both the wraith block and the 6% could be deliberate gates. Its opening line: "The wraith block and the 6% search chance could both be deliberate gates. The material doesn't show either is a defect." It lists routes the test never tried: fleeing, negotiating, magic, and a thief's Unlock spell. It concludes "The wraith counter holds up well." It judges the 6% counter "weaker", because the 6% rests on a placeholder. Its arithmetic for the 6% is correct for these stats. It quotes "hidden features stay concealed until found" as GDD wording, and I could not confirm that wording in the GDD lines I read.

**What 3 (What is getting in the way of our action?)** It says "Most of what is in the way is decisions and ownership, not code." It lists four blockers: design decisions nobody has made, test limits, stop limits and missing routing, and bugs with no owner. It did not read the GDD, the source, or the full QA report. It also draws on two other runs' replies (sw-back-after-death-2 and sw-walk-faults-2) about a Back button and toll price. Those are outside this brief, and I did not open them. It concludes: "So the secret route is unproven, not confirmed closed."

**Where 1 (Where do we go for help with this?)** It names three places: the Producer, who routes the report and confirms its path; the named roles, each for its part (Systems Designer for the wraiths and the 6%, World Designer for whether the detour is meant to make the wraiths optional, Software Engineer for the purse bug, Systems Analyst for the economy); and the human coordinator for rule changes. It quotes the QA request: "Producer, please send the report to the Systems Designer, World Designer, Software Engineer and Systems Analyst". It notes that "I cannot tell whether the Producer has sent the report on. The reply only requests it."

**Where 2 (Where are the areas for improvement?)** It names four gaps. It confirms the purse fault in the code: "The store never records it." It contrasts this with the secret door, which the store does save. It says "The search formula is unset (GDD and code, confirmed)." It did not trace the full load path. It also gives the proposal comment as the source of the 6%.

**Where 3 (Where can we get more information?)** It sets out the sources for each gap: a seeded or forced search in the test script; the floor1_map_16.json file for what lies behind e13 and e16; a fair wraith fight from the barracks side; and rules.md, which the code cites but which was not supplied. It corrects the QA's search arithmetic: "The expected number of tries at 6% is 1/0.06 ≈ 17." It also raises that the F key path lacks the +5 gods bonus that trap searches get. It says "I could not find a source for two of the gaps."

**When 1 (When is this acceptable or unacceptable?)** Its short answer: "Short answer: The material doesn't settle it." It says the current state is acceptable "only if the designers want the direct road to be a hard choice for a new character, with the long detour as a real alternative." It lists what would settle it: a fair fight from a clean start, with the shield, from both sides, and with retreat, plus a decision on whether the direct road is meant to be early content.

**When 2 (When would this cause a problem?)** It says "Short version: the 6% chance does not block the purse or the descent." It becomes a blocker only if the hidden cache (loot_cache_1) is needed, which nobody has checked. Its strongest point is about discoverability: "A 6% chance per press with no hint is a discoverability problem, and it is more serious than the odds themselves." It correctly says the 16% figure for 30 misses is right and the "about 11" figure is wrong.

**When 3 (When will we know we've succeeded?)** It finds one success test in the GDD: "The GDD defines the win: 'Reach and use the descent beyond the first dungeon floor, guarded by the faction's boss; this ends the demo' (GDD line 44)." It sets four checkpoints for the road-and-purse path and notes that only the last, reaching the descent and seeing the YOU WIN page, is a GDD-defined success. No run has reached that page.

**Why 1 (Why have we allowed this to happen?)** It finds no record of a decision to lock a new warrior out or to set the search at 6%. Its view: "the code filled the gap with a provisional number that nobody approved." It says "The 6% comes from a proposal in code." It did not check git history. Its citation of DDRules.h:253 for the formula is one I did not check.

**Why 2 (Why is this a problem/challenge?)** Its core claim: "The material shows that a new warrior cannot beat the wraiths on the direct road with what the starting gold buys." It judges this as "a challenge to the demo's goal, backed by one run and a known script fault." It also notes the GDD mentions a healer who "heals anyone" for gold. If that healer exists, a warrior could heal past the four-potion cap, and QA never tested it. I did not check the GDD for the healer.

**Why 3 (Why is this the best/worst scenario?)** Its verdict: "This is not the worst scenario, and I can't yet call it the best." It calls closure "a blocker-level risk, not yet a confirmed worst case". It says the purse bug could matter more than the report says, through gear. It concludes "The two should not be ranked against each other until the descent question is answered."

**How 1 (How do we see this in the future?)** It treats the problems as unsettled, not failed, until the Systems Designer sets a target. It says "Thirty searches can't show that", and a useful test would log every roll and run enough of them to check the 6%. It warns that the purse respawn will distort future test runs unless each run starts from a clean save. It says "So the result is one seeded run (seed 7004), with no fair fight from the barracks side." It also corrects the QA's search count: "Both figures should be stated correctly in later briefs."

**How 2 (How do we know the truth about this?)** Its headline is "We don't know whether the wraith block is intended." It separates what is run, read and inferred. It argues the lift looks like an early area, citing the quest route and DDSeer.cpp:517. It says "This suggests the lift is supposed to be reachable early. It does not say the two wraiths are meant to be beatable at level 1." It says the "29 damage dealt" in run 1 is unexplained in the report.

**How 3 (How does this harm us/others?)** It concludes: "The material supports a clear harm: a new player can't progress along the direct road, and the secret route is practically closed." It says the purse respawn makes the economy wrong for everyone. It repeats the QA's "about 11 searches on average" without correcting it, and quotes the QA's "in practice the route is close to hidden for good." The correct mean is about 17 presses. Eleven to twelve is the median.

### Answers that ask the closing question

For each answer below, the question it asks is quoted in its own words. The question it answered and what the agent was unsure of come after.

1. **Who 1** ("Who is this harmful to?"): "If I'm missing something, is there another agent who might see something I don't? I believe the question applies." It was unsure whether the detour is intended and safe for new players, whether better gear or a fair fight could beat the wraiths, and whether the secret route is reachable for a standard warrior. This is a self-check. It does not say the question does not apply.
2. **Who 2** ("Who makes decisions about this?"): "If I'm missing something, is there another agent who might see something I don't?" It was unsure whether the Systems Designer decides alone, who set the 6%, and whether balance values count as "Routine work" under an approved task.
3. **Who 3** ("Who is most directly affected?"): "If I'm missing something, is there another agent who might see something I don't?" It was unsure whether the wraith block and the 6% are intended, and how a fair fight from the barracks side goes.
4. **Where 2** ("Where are the areas for improvement?"): "If I'm missing something, is there another agent who might see something I don't?" It was unsure whether the wraiths are meant to be beatable, and it did not fully trace the purse load path.
5. **When 1** ("When is this acceptable/unacceptable?"): "If I'm missing something, is there another agent who might see something I don't? In particular, the Systems Designer may know whether the wraiths were placed as an early gate on purpose, and the Systems Analyst may know how the search chance is meant to work." It was unsure whether the wraiths were meant as an early gate, whether better play beats them, and whether the 6% is part of the same problem.
6. **When 2** ("When would this cause a problem?"): "If I'm missing something, is there another agent who might see something I don't?" It was unsure what loot_cache_1 holds and whether the boss needs it, whether the smelter hall is on the purse road, whether any other caller of the magic find exists, whether searching costs time, and whether the search formula will be the final word.
7. **Why 3** ("Why is this the best/worst scenario?"): "If I'm missing something, is there another agent who might see something I don't?" It was unsure whether the descent is reachable without the wraiths or e09, whether gear bought with the purse gold changes the wraith fight, and whether the toll hall is the boss's post.
8. **How 2** ("How do we know the truth about this?"): "If I'm missing something, is there another agent who might see something I don't?" It was unsure whether the wraith block is intended, whether a warrior can beat the wraiths at all, what the 29 damage figure means, and whether the 6% was meant to keep e09 closed.

No other answer asks the closing question. What 1, What 2, What 3, Where 1, Where 3, When 3, Why 1, Why 2, How 1 and How 3 do not.

## The answers together

**How far my checks reach.** I read the QA report and reply in full. I checked the search formula, the 6% path, the purse spawn, the points, and these GDD lines: 282, 289–294 and 371–377. I checked the magic route by search of the code. I did not check the other GDD quotes in the answers, rules.json, spells.json, monsters.json, items.json, shop_stock.json, the map files, DDSeer.cpp, the QA script, the screenshots or the logs.

**Known, and where it comes from:**
- The 6% comes from a formula. The secret-door roll uses difficulty 1, a constant commented "PROPOSAL: no rules.md value yet (TBD in balancing)" (DDGameStore_World.cpp:1158–1159). With WIS 9 and INT 9, each modifier is −1, so the result is 6%. This holds only if the warrior's class search bonus is 0. QA assumed that, and I did not confirm it in rules.json. The QA labelled the 6% as static, so the game never displayed it.
- The F key reaches that roll (DDSearch.cpp:106, from DDDemoCharacter.cpp:482). That roll has no gods bonus. The +5 "searching" gods bonus applies only to trap searches (DDGameStore_World.cpp:1209–1222). The GDD says the gods' favour can change "success rates on checks such as haggling, negotiation, and searching" (lines 374–375). So whether secret doors should take the gods' bonus is an open design question, and a favoured character finds traps at 11% but secret doors at 6%.
- The magic route has no code caller. The GDD says secret doors "must first be found by searching or with magic" (lines 292–294), and the map lists e09 as "search" and "magic". A search of the source found only two calls to FindSecretDoor: "search" (DDSearch.cpp:70) and "load" (DDDemoDirector.cpp:605). No call uses "magic". The check covered only that function name. The agents say warriors cannot learn Unlock, but I did not open spells.json. So for a warrior, the search is the only route to e09 that the code implements. That makes the 6% the whole gate.
- The purse respawns on every dungeon load. It is spawned at DDDemoDirector.cpp:441 with no taken check. bPurseTaken is set at :1249 and is not saved or loaded anywhere in the source I searched. The QA's gold change, 11 to 111, is consistent with this.
- The GDD leaves the search formula "to be developed" (lines 289–290). The code has a formula, so the design text and the code do not conflict. They simply do not match in depth.
- The QA run, as reported: Ada started with 16 hp, 20 gold, one potion, a knife and a plank shield. Run 1 killed the first wraith and was killed by the second, after all four potions were used. Run 2 took the detour (through toll_hall and e12 to the barracks), never met the wraiths, and gained the purse's 100 gold. Bandits did not attack and no toll was charged. Thirty F presses at e09 found nothing. The shop had 3 potions, no restock, and refused a fourth buy. The run did not reach e13, e16, the boss or the descent. Run 2 entered the lift side at 3 hp without drinking, so it is not a fair second fight. Two things are unexplained: the drop from 16 to 12 hp before the cave crawler fight, and the "29 damage dealt" total. Player damage adds the STR modifier and class bonus, which the report does not record, so 29 damage over six hits is possible.

**Likely, but not established:**
- The wraith block was not designed on purpose. QA and How 2 call it a design finding, and the lift looks like an early area (How 2, from unverified source lines).
- The 6% is a placeholder that reached the build without a decision. The code comment says so.
- A careful warrior could beat the wraiths with shield, fleeing, healing bought in town, or a better weapon. Nobody has tried it.
- The 6% is too low for a full demo, if e13 or e16 hold something the win needs.

**Nobody could find out from these files or this run:**
- Whether the designers meant the wraith block or the 6% as gates. No document says.
- Whether a new warrior can reach the descent or the YOU WIN page at all. Nobody has got there.
- What e13, e16 and loot_cache_1 hold, and whether the win needs any of them.
- Whether a fair fight from full hp, with flee and healing, wins.
- Whether the detour is the only route to the purse. Nobody tested a third route.
- Who set the numbers, and whether they were approved. Git history was blocked, and the agents could not check it either.
- What rules.md says. The code cites it, and it was not supplied.
- Whether one press is one roll or costs time. The rules list a 3-second search time, and nobody traced it.
- Whether the two later runs (sw-back-after-death-2 and sw-walk-faults-2), still marked "running" when the QA reply was written, changed anything.

**Where the answers disagree:**
- **Is the wraith block intended?** What 2 says both could be deliberate gates. How 2 reads the lift as an early area and so probably not meant as a hard block. Why 2 and Who 3 treat it as a problem against the lead's goal. When 1 says it is acceptable only if the designers confirm it. What 1 calls it a choice about difficulty and order.
- **Is e09 closed?** The brief says "closed". Who 1, Who 3, What 3 and When 2 say it is unproven. How 3 says "practically closed". The QA itself says "NOT SHOWN". The odds are that 30 misses happen about 16% of the time, so "closed" overstates it. "Unlikely per press" is accurate.
- **How serious is the 6%?** What 1 ranks it last. When 2 says it does not block the purse or the descent, but calls its discoverability a serious problem. Where 3 says it matters depending on what e13 and e16 hold.
- **Who decides?** Who 2 says the human developer approves rule changes. Where 1 says the Producer routes the questions and the human coordinator decides. How 2 and Where 3 say the Systems Designer owns the proposal. No answer names one decider.
- **Is the purse bug a benefit?** What 1 and Why 3 say it must be fixed before balance work. How 3 suggests it could rescue players stuck on the detour. Everyone agrees it is a defect.
- **Is a wraith fight winnable?** Why 2 says not with starting gold. What 1 says a careful player might win. Who 3 says the fair fight is untested. The evidence supports only "not with this script".

**Patterns the agents missed by answering alone:**
- With no code caller for the magic find, the 6% is a warrior's only route into e09. What 2 and When 2 raised the magic route, but nobody linked it to this.
- The purse gives gold, but the shop caps potions at 3. Gold therefore cannot buy more potions. It could buy gear, or healing from a healer if one exists. QA never tested either, and the wraith result could change if they work.
- The "about 11 searches" figure is wrong as a mean. The mean is about 17. The median is about 11 to 12. When 2, Where 3 and How 1 correct it. How 3 repeats it, and the QA report carries it.
- The brief's "closed" framing is not supported. Several answers caught this, but the brief has not been corrected.
- Nobody tested whether a third route reaches the barracks or the purse. Who 1 and How 3 note that a new player might not find the detour at all.
- The QA could not start other agents, so no reviewer has seen this evidence yet. The output path was chosen by the QA and needs the Producer's confirmation.

**What the next brief for the Systems Designer should ask:**
1. Ask the human developer, not only the Systems Designer, whether the wraith block and the search difficulty are intended. Both numbers are unset.
2. Decide whether the gods' favour should apply to secret-door searches. The code and the GDD disagree.
3. Decide whether warriors should be able to open e09 by magic. If so, the magic path is unbuilt.
4. Fix the purse respawn before any balance test.
5. Correct the QA's search figures (mean about 17) and the brief's "closed" wording.
6. Run new tests: a fair fight from full hp with drinking and fleeing; a healing purchase in town, if the healer exists; a logged search run across seeds; one run through e09 past the search; and one run to the descent and the YOU WIN page.

## Points

All six files are correct as far as I could check: each picked question rose by exactly one point, every new value matches its question file and CTPquestions.md, and no file's lowest score reached 2, so nothing moved to CTPquestions.md. I could not check the totals before this run, because git history was blocked in this session.

## Conclusion

The brief's two questions have no answer in the material, and the honest answer is "not decided". Nothing the agents read says the ore-lift wraiths are meant to block a new warrior, or that the 6% search chance is meant to keep e09 shut. The one run that tested the direct road is unfair, because the script did not drink or flee and entered the lift side at 3 hp. Another path, the detour, did reach the purse, and the purse bug means its 100 gold can be collected again. The 6% is a placeholder, and its chance is 6% per press with no hint. Searching is the only route the code implements for a warrior, so the 6% is the whole gate. Whether a new warrior can finish the demo, through the descent and the boss, is still unknown, because nobody has reached it. The next steps are for the developer to decide what is intended, a fair re-test, and a fix for the purse.

## Afterword

/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_11-18-PM_ET/Who/1_who_is_this_harmful_to.md
/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_11-18-PM_ET/Who/2_who_makes_decisions_about_this.md
/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_11-18-PM_ET/Who/3_who_is_most_directly_affected.md
/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_11-18-PM_ET/What/1_what_is_most_least_important.md
/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_11-18-PM_ET/What/2_what_would_be_a_counter_argument.md
/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_11-18-PM_ET/What/3_what_is_getting_in_the_way_of_our_action.md
/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_11-18-PM_ET/Where/1_where_do_we_go_for_help_with_this.md
/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_11-18-PM_ET/Where/2_where_are_the_areas_for_improvement.md
/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_11-18-PM_ET/Where/3_where_can_we_get_more_information.md
/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_11-18-PM_ET/When/1_when_is_this_acceptable_unacceptable.md
/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_11-18-PM_ET/When/2_when_would_this_cause_a_problem.md
/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_11-18-PM_ET/When/3_when_will_we_know_we_ve_succeeded.md
/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_11-18-PM_ET/Why/1_why_have_we_allowed_this_to_happen.md
/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_11-18-PM_ET/Why/2_why_is_this_a_problem_challenge.md
/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_11-18-PM_ET/Why/3_why_is_this_the_best_worst_scenario.md
/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_11-18-PM_ET/How/1_how_do_we_see_this_in_the_future.md
/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_11-18-PM_ET/How/2_how_do_we_know_the_truth_about_this.md
/mnt/c/src/Rep-One/fact_finders/critical_thinking_pipeline/runs/2026-12-26_11-18-PM_ET/How/3_how_does_this_harm_us_others.md
