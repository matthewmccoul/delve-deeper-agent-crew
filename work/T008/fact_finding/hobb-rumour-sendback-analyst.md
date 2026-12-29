The send-back worked as it should: two reviews caught real faults in a build that had passed its own test. One fault can be mended by the crew now. The other waits on one yes/no from the lead. My tools are read-only, so I couldn't write `work/T008/fact_finding/hobb-rumour-sendback-analyst.md`. The answers are below for whoever saves them.

---

version: 1 · task: T008 (piece: hobb-rumour) · author: development-systems-analyst · inputs read: the inquiry brief; `sys_analyst_failure_Qs.md`; `work/T008/reviews/narrative-designer-rumour.md`; `work/T008/reviews/systems-designer-rumour.md`; `work/T008/software_report_sw-hobb-rumor-2.md`; `work/T008/briefs/T008-sw-hobb-rumor-2.md`; `work/T008/fact_finding/sw-hobb-rumor-2.2-ctp.md` (searched); `work/T008/analysis/systems_06.md` lines 83-92; `failure_report_04.md`, `failures.md` and `failures.jsonl` (searched) · evidence: STATIC

## Summary
The test passed and both reviews still rejected the work, because the test and the reviews asked different questions. The test checked that a rumour gets said with its blanks filled. The Narrative Designer checked how it reads. The Systems Designer checked whether the rule holds up when the player asks again. The brief itself set up the wording fault: it told the engineer to reuse the seer's distance words and its "hint kind" names. The engineer did that, and flagged the wording himself (report lines 36-38, 60). The best question this raised: **why do the reading check and the rule check happen after the build, when both were knowable before it?**

## What do you think the problem with the content was?
There are two separate problems, and they have different owners.

- **Wording (Narrative Designer).** The text was put together from parts written for other uses:
  - "Word is {what} lies…" can be misread as "the word is 'the ore lift'".
  - The seer's distance words read badly after a comma ("…south, far.").
  - Two lines state a place as fact, which breaks Hobb's rule that rumours are hearsay.
  - The nouns sound like a game readout ("a hidden thing").
  - Cause (observed): the brief said "Reuse the seer's way of filling {direction} and {distance}… take the subject from the seer's hint kind". So the engineer, not a writer, ended up writing `what_nouns`.
- **Rule (Systems Designer).** Rumours are free, unlimited, and re-rolled on every ask (`DDSeer.cpp:657-658`). So a friendly player can ask several times and take the most common direction: right 75% of the time from 1 ask, 92% from 3, 96% from 5 (the Systems Designer's simulation, SIMULATED). That makes the friendly/allied split pointless. It also makes Hobb better than the seer, which is the GDD's paid, once-a-day service.
  - This is a gap in the design, not a coding error: the GDD says nothing about how often a player can ask.
  - The CTP had already flagged it before the review: "The decisive unknown is whether asks can repeat" (ctp line 93).

## What does the failure analyst's log tell you?
Almost nothing, and that gap is itself a finding.

- `failures.md` and `failures.jsonl` have no entry for Hobb or rumours.
- `failure_report_04.md` only records that the 22:04 sw-hobb-rumor run was cut off mid-test, along with its whole batch. That was an outside stop, not a fault in the piece.
- `systems_06.md:84` records what that stop cost: the next run found test rows it couldn't vouch for.
- My guess at why the log is empty (inferred): a reviewer's reject is not logged as a failure. Also, the engineer's brief is headed `piece: day`, not `piece: hobb-rumour`, so its records don't follow the piece.

## Are there reasons for failure/leverage points for change that we aren't exploring?
- **The brief's acceptance line is the main lever.** "Accept when the day-play test shows… a useful rumour with its blanks filled" checks that the mechanism runs. It doesn't check what the player reads, or what the player can get out of the rule.
- `systems_06.md:166` already proposed that tests log the text the player actually sees (Proposal I). Here, that would have put "Word is the ore lift lies to the south, far." into the results, where anyone would have caught it.
- **Order of work is the second lever.** Text built at runtime from shared parts should get its wording from the Narrative Designer before the build, not after.
- **The third lever is acting on the CTP's open question before building.** The CTP named the repeat-ask unknown and work went ahead anyway.

## Are there settings/methods that we aren't exploring?
- **Fill-every-combination check.** The Narrative Designer filled all 36 combinations offline in python3. That cheap step could be standard for any runtime-built sentence, done by the engineer or by the test.
- **A seeded daily roll.** The Systems Designer's R1 is a seed choice, hash(CharacterId, Day), with no new save field. Deterministic seeds already came up as a cross-cutting issue: the seer's test seeds "vary nothing" (`systems_06.md:90`). Both could be fixed by one store-level change, queued behind the other store edits.

## Do you believe our efforts are in the right place to solve this problem?
Mostly yes. Two specialist reviews cost little and found real faults, which is what the gate is for. The Narrative Designer even handed over finished wording. The misplaced effort is upstream: the engineer was asked to fill blanks with words nobody owned. The risk now is spending on more build-and-review rounds over the wording while R1 waits on the lead. They are separate decisions and shouldn't be held together.

## What are some Critical Thinking questions we should be asking ourselves?
- *What would be a counter-argument?* Maybe unlimited free rumours are fine and the blur should go. The Systems Designer offers this as the other option. It is a legitimate choice for the lead, not a defect to fix by default.
- *Who benefits?* Hobb is the lead's "first npc, and i want to honor him" (`t008-hobb.md`). Is the rumour there to be useful, or to give him personality? The answer decides whether R1 or wording polish matters more.
- *When will we know we've succeeded?* The CTP's When 3 separates the acceptance test (met) from the GDD goal of "more accurate the more he likes you" (untested in play).
- *Why was this not caught before the build?* The design questions existed in the CTP. Nobody waited on them.

## Which is the best use of dev time and tokens?
- **Wording: solve it now.** It is a data-only change. The proposal is finished and inside the crew's authority. The engineer only has to point the fill at new keys so the seer's own lines don't change.
- **R1 (one rumour a day): temporary solution.** Ship as it is (free, unlimited). Note it in the piece's row in `unfinished.md` as "smaller than the GDD would want, repeat asks beat the blur". Put the one question to the lead. If the lead approves, it is a small build.
- **Don't** hold the piece back as unbuilt on R1's account. It already works in small, and the faults are known and written down.

## How would you proceed?
1. Send one short Software Engineer job: add the Narrative Designer's noun, distance and line keys, read them in the rumour fill, and update the `rumour useful filled` test row. Name the piece `hobb-rumour` in the brief. In the acceptance line, require the test to print the line Hobb actually says.
2. Producer asks the lead, in their words, the Systems Designer's three questions: R1 or unlimited, bodies in Hobb's rumours or not, coin as a condition or not.
3. If R1 is approved, build it together with the store-seeded roll the seer test also needs, as one change in the store queue.
4. Smaller items for the Narrative Designer and Systems Designer, none urgent:
   - Whether neutral gets useful rumours.
   - Whether the old `rumours_by_stage` block is still used.
   - The "chosen at random" versus turn-cursor mismatch.

## Questions for the developer
- Rumours: one per hero per day (R1), or free and unlimited? If unlimited, should the blur be dropped?
- Should Hobb name bodies, or should that stay the seer's paid service?

## Proposals
- **PROPOSAL A (process):** when a brief asks for text built at runtime, the Narrative Designer writes the wording before the build. Alternative: keep the current order, but require the fill-every-combination printout in the engineer's report.
- **PROPOSAL B (process):** acceptance lines for things the player sees (text, demeanor) require the test to log the output the player sees. This is Proposal I from `systems_06.md`.
- **PROPOSAL C (process):** a reviewer's reject becomes an entry in the failure log, under the brief's `piece:` name. That brief's header should match the piece (`day` versus `hobb-rumour`).
- None of these changes constraints or authority. R1 is a rule change, so it is the lead's decision.

STATUS: done
OUTPUTS: none (couldn't write `work/T008/fact_finding/hobb-rumour-sendback-analyst.md`; the content above is meant for that file)
ISSUES:
- **Producer:** save this reply to `work/T008/fact_finding/hobb-rumour-sendback-analyst.md`.
- **Producer:** route the wording build to the Software Engineer.
- **Producer:** put R1 and the body question to the lead.
- **Producer:** fix the brief's `piece: day` header to `piece: hobb-rumour`.
- **Producer:** decide whether reviewer rejects go into the failure log.
- **Narrative Designer and Systems Designer:** neutral useful tier, the `rumours_by_stage` block, and the turn-cursor versus "chosen at random" mismatch.
