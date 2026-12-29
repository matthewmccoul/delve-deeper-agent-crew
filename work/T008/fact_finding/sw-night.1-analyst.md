**Version:** 1
**Task ID:** T008
**Author role:** development-development-systems-analyst (inquiry helper, piece: watchers)
**Inputs read:** `work/T008/briefs/T008-inquiry-systems-sw-night-1.md`; `work/T008/briefs/T008-sw-night.md`; `work/T008/software_report_sw-night.md`; `work/unreal_logs/shots/test_t008_town_talks_test_20261225T230312Z/editor.log` (lines 2434–2436 and 7382–7395); `work/T008/design/watchers.json`; `work/T008/design/screens.md` (lines 100–152, 424); `work/T008/fact_finding/ui-screens.1-research.md`; `08_Final_GDD_Extracted.txt` (demeanor, HUD, PP-F1, NC-F3); `agent_design/analyst_resources/critical-thinking-questions.md`
**Evidence label:** STATIC (watchers.json, screens.md, GDD, editor.log quoted); EXECUTED (the test run's log lines); SIMULATED (my reasoning about the gate); WEB (the research report's sources, not opened by me except where noted)

## Summary

Under the band gate, a single small deed does not show a line on the town-talks page. Both test nights produced only the fallback "Nothing you did was noticed," because neither the coin to Hobb nor the blow on a bandit moved a watcher across a band edge. With the current points, one deed cannot cross a band on its own, so the done-means "fitting words" cannot be met by these two deeds. The best question is whether the gate or the points should change. The GDD's rule that daily change is shown "through demeanor and dialogue" fits a gate, but the test brief's "fitting words" asks for a line on every night. Those two readings conflict, and the choice is a design decision, not a bug to patch in the morning block.

## What I noticed

- **Night 1, Hobb (EXECUTED).** The judge line in `editor.log` line 2436 reads: "STAND-IN hobb day 2: score 45 -> 49, mood neutral, line '', action none. Reason: gave:coin x1 +3, greeted:hobb x1 +1; move +4." Hobb stays in neutral (40–59), so no band change and no line. The page shows the fallback. This matches the engineer's report.
- **Night 2, bandits (EXECUTED).** `editor.log` line 7395: "STAND-IN bandits day 3: score 30 -> 24, mood cool, line '', action none. Reason: attacked:bandit x1 -6; move -6." The bandits stay in threatening (20–39). Again no band change and no line.
- **The judge never produced a line for a non-band-changing move.** Every judge line has `line ''`. So the stand-in gives text only at a band change, and the morning block has nothing to pick from in the ordinary case. The fallback is therefore the designed path working, not a broken line lookup (STATIC: the `line ''` pattern is in every judge line I read).
- **Distance to the next band (STATIC from watchers.json and SIMULATED arithmetic).** Hobb is at 49, and the nearest edge is 60 (friendly), 11 points away; a single coin is +3 and the cap is 3 per night. Hobb cannot cross in one night at these numbers. The bandits are at 24, four points above the hostile edge at 20. One blow is −6 and the cap is 2 blows per night, so two blows in one night (−12, to 18) would cross into hostile. That is the only path to a band change in the first nights that the test could have produced.
- **Screens and GDD agree on the gate.** `screens.md` line 129: "Show only watchers whose demeanor changed. If nobody changed, the page says so." Line 424: a watcher whose band did not change is not listed, and no stage name or number appears. GDD line 621: daily changes are communicated through demeanor and dialogue. GDD line 796 (PP-F1 ruling): shown through demeanor, dialogue, the beggar and the seer; explicit displays were rejected. So a band gate is the reading closest to the written design.
- **The brief's two readings conflict.** The engineer's note records that the brief's "If nobody changed" was read as the band-gate rule. The done-means asks for "fitting words" after one deed, which only a line on every score move could give. The engineer did not change the gate, which I think was right.
- **The research has no game source for a deed-named line (WEB, partly unopened).** Kotaku on Shining in the Darkness (30 Dec 2017, https://kotaku.com/the-trials-and-tribulations-of-shining-in-the-darkness-1820587230) was opened and supports NPCs reacting to feats and attitudes shifting after major events. Roadwarden's postmortem (https://www.gamedeveloper.com/design/deep-dive-roadwarden) was not opened; the snippet mentions hidden relationship points shown through greetings and "callbacks to small earlier choices." Nemesis was a snippet only. No source found for Mordor: The Depths of Dejenol or Phantasy Star. Evidence gap noted.

## Patterns

- **The fallback is the gate firing, not a defect.** Both nights failed the done-means for the same reason: small deeds, small moves, band edges far away. Inference (SIMULATED): the test was built to confirm a line appears after a deed, and the gate makes that rare in the first days. A second deed in a night, or a larger point value, is what would make the line appear.
- **The engineer's failure is one thing, not many.** The "fitting words" failure and the robbery and ambush gaps come from the same root: the brief's done-means assumes a line per deed, while the design assumes a line per band change. I infer this from the two readings above; it is not stated in any record.
- **Working parts:** the morning block, the judge logging, and the E-key close all executed as designed. The failures are about what the page is asked to do, not how it does it.

## Questions I asked

- *What is the most or least important part?* The band edges are the least examined number in this design. Points and edges decide almost everything the player sees, and no record shows how the edges were chosen. Answer: nothing in the records shows that choice; it is open.
- *Is this a balance question or a brief-design question?* It is a brief-design question first: the done-means asks for a result the design does not promise. Balance enters only if the Producer chooses to keep the gate and change the numbers so a single deed crosses a band. Judgement on the numbers belongs to the Systems Designer.
- *Where would we see this in the real world?* In Shining in the Darkness (WEB, Kotaku): NPCs react to feats, which suggests a line on a deed as well as on a band change. One source, not enough to decide.
- *How do we know the truth about this?* I can say what the records show. I cannot say what the player will feel, nor whether a line on every move would read as too much. That needs a playtest.
- *What does the GDD mean by "understand discoveries and consequences"?* The HUD section asks the player to understand consequences. A page that sometimes shows nothing may fail that, and it is the strongest argument against a pure band gate. This is open.

## What I looked into

- **Research team report (`work/T008/fact_finding/ui-screens.1-research.md`):** the pattern "store a deed as a named fact, then choose a line naming it" is the researcher's inference, not a source claim. I agree it is an inference.
- **Code:** I did not open `DDWatchers.cpp` (NoteMorning) or `watcher_lines.json`. The band-only line selection is therefore taken from the judge log, not the code. Confidence: moderate.
- **Helpers:** I ran none in this reply, to keep the answer within the brief.

## Questions for the developer

- Should a watcher whose score moves but does not change band show a line? The GDD's demeanor rule says no. The test wording says a deed should show fitting words. Which do you want?
- Is a line that names the deed wanted (for example, "You gave Hobb a coin")? The PP-F1 ruling rejected explicit displays, so I cannot decide this from the records.
- Should the bandit deed cap or band edges change so one blow can cross a band? That is a balance question for the Systems Designer, with your approval.

## Proposals

- **PROPOSAL (changes the test's done-means; no change to the game rule): keep the band gate and rewrite the done-means.** Change "fitting words" to: after a deed that crosses a band, the page shows that band's line; after a deed that does not, the page shows the fallback. Test the crossing with two blows on a bandit in one night (cap 2), which the records show is reachable. This is the smallest change and keeps the GDD's demeanor rule. It does not alter the rule itself, so it needs no constraint approval.
- **PROPOSAL (changes the design rule; flag: the user decides):** show a line for any score move, as the engineer's option (b) says. This changes `screens.md` line 129 and line 424, and the GDD's demeanor rule as read. Authority rests with the user.
- **PROPOSAL (balance; flag: Systems Designer decides, user approves):** keep the gate and adjust the points or edges so one deed crosses a band. This is engineer option (c). I do not evaluate the numbers.
- **My lean:** the first proposal, now, so the test measures what the gate promises. Then decide (b) or (c) only after a playtest shows the fallback is too quiet.

STATUS: done
OUTPUTS: none
ISSUES:
- Band-gate decision (options a, b, c above): Producer and Systems Designer; the user decides any rule change.
- Test done-means wording vs. the gate: Producer (brief owner) to choose.
- Robbery hook (`robbed:bandit`), Enter and Esc tests, ambush and Wait pages not built: Software Engineer.
- Hobb's neutral and rumour lines, and whether a deed-named line is wanted: Narrative Designer, after the user answers the question above.
- Code not opened (`DDWatchers.cpp` NoteMorning, `watcher_lines.json`): a reviewer should confirm the band-only selection in code before any change.
- Unopened sources (Roadwarden full text; no source found for Mordor or Phantasy Star): a fact-finder request if the user wants the deed-named line researched further.
