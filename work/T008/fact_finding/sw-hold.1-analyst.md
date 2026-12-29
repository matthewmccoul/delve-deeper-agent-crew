# Analyst reply: the talk gate against flee-rules section 1

version: v1 (2026-12-27) · task: T008-inquiry-systems-sw-hold-1 · piece: fights · author: development-systems-analyst
inputs read: the inquiry brief; the sw-hold reply (`agent_design/tests/logs/T008-sw-hold__20261227T073844Z.json`, the ISSUES part only); `work/T008/design/flee-rules.md`; `work/T008/design/talk-rules.md` and `talk-rules_v3.md` (the fight and hostile lines); `DDTalker.cpp` 180–200 and 428–483; `DDSceneCreature.h` (lines 48 and 97); `DDSceneCreature.cpp` 261–266 and 566–629; `DDDemoCharacter.cpp` (InFight and its fail-safe); `work/T008/fact_finding/sw-talk-in.1-analyst.md`; `work/T008/software_report_sw-talk-in-3.md`; the GDD (Encounter Choices).
evidence: STATIC (I read the code and the rule files). No game was run. No helpers were sent and no web searches made, because the records answered the question.

## Summary
No document settles this, and the lead has not ruled on it. Flee-rules section 1 (written Dec 27) says talking works during a fight. Its own Open note (line 59) then hands talk back to "the existing talk rules", and those allow only a gift at hostile, and only before the first blow. The code is stricter than both: `IsHunting()` is true from Notice onward, which starts 0.6 s before any blow, so talk is shut even in the window the talk rules leave open. The real cost is a rule that can never happen. Flee-rules end rule 1 says a fight ends when creatures are "calmed by talk", but with today's gate that cannot occur. Opening the gate would not fix it alone either, because nothing sends a chasing creature home when a talk succeeds. The best question is whether a fight should be a place where you can still negotiate. Answering it is the Systems Designer's job for the team, and the Software Engineer then changes `DDTalker.cpp`.

## What I noticed
- **What the GDD says (STATIC, GDD Encounter Choices):** "Choose to fight, flee, or negotiate with encountered creatures," and hostile means "attacks on sight". It does not say whether you can negotiate after a fight has started. So the GDD does not decide this, and the team does (temp note lead-team-decides).
- **What the talk rules say (STATIC, talk-rules.md line 12 and §3, line 43):** "Hostile: attacks on sight. Only gifts (before the first blow) work." They do not cover asking for peace, asking for loot or trading with a group already in a fight.
- **What flee-rules says (STATIC):** section 1, line 19 lets the hero talk while a fight is on. End rule 1 (line 23) lists "calmed by talk" as a way a fight ends. The Open note on line 59 defers to "talk-rules_v3.md", which is an out-of-date pointer: talk-rules.md is now version 4. I read this as the designer meaning "talk works, under the talk rules", not as overruling "before the first blow". That reading is inferred.
- **What the code does (STATIC):**
  - `DDTalker.cpp:192` hides the talk prompt whenever the creature `IsHunting()`.
  - `DDTalker.cpp:437` refuses with "It is already coming for you."
  - `IsHunting()` (`DDSceneCreature.h:48`) covers Notice, Chase, WindUp and Strike. Notice is the 0.6 s pause (`NoticeSec`, line 97) that comes before any blow.
  - Line 446 already blocks a gift once the creature `WasStruck()`. That check is the coded form of "before the first blow", so lines 192 and 437 are a second, wider lock on top of it.
- **Flee-rules uses the same test (STATIC):** `InFight()` (`DDDemoCharacter.cpp:457`) is "any creature IsHunting". So whenever a fight is on, talk is shut, every time. Because sw-hold has now frozen WASD during a fight, the hero's only ways out are to kill, to flee (and take the free attacks) or to wait 15 s for the fail-safe.
- **Opening the gate is not enough (STATIC, inferred effect):** when a hostile creature is stopped by talk (`bTalkStopped`, or a stage of 1 or more), it only stops attacking if it is still wandering (`DDSceneCreature.cpp:566–601`). A creature already in Chase never goes back to that check. If the gate opened, a successful peace ask would raise the group's score while the creature kept chasing. End rule 1 also needs a `SendHome()` or `StopForTalk()` when a talk succeeds.
- **Where the gate came from:** sw-talk-in kept it on purpose as a rough stand-in for "before the first blow". The analyst then called it "close enough for now" (`fact_finding/sw-talk-in.1-analyst.md:14`). That was a fair call before hold-position existed. Freezing WASD changed what the gate means.
- **Two jobs are open on this area now:** sw-flee and sw-monster-talk were both running at 2:46 AM (`work/T008/live/`). sw-monster-talk's live stream contains the "already coming for you" line. Two engineers may be editing `DDTalker.cpp` at the same time (inferred risk).

## Patterns
This is the second time a shortcut that was "close enough" changed meaning when the piece next to it was built. The gate was fine while the hero could walk away. It became a trap when walking was frozen. (Inferred.) The same shape shows in `software_report_sw-talk-in-3.md:52`: its test passed, but it could not tell the new stop rule apart from the old score rule. Rules written in different files point at each other ("see talk rules") without anyone checking that the code can actually reach the clause in question.

## Questions I asked
- *What would change if this changed?* Allowing talk mid-fight makes negotiation a real choice under pressure, which is closer to "fight, flee, or negotiate". It also needs a way out of Chase that does not exist yet.
- *Who benefits from the gate?* Only the code's simplicity. Since hold-position, the player gets nothing from it.
- *What is the evidence for the rule?* There is a written rule for gifts only. For asking peace, loot or trade mid-fight, nothing is written anywhere. That is a gap, not a conflict.

## Questions for the developer
None are needed. The lead gave this kind of call to the team (lead-team-decides). If the team decides that peace can be asked mid-fight, that is a new rule and goes in a team decisions file.

## Proposals
**PROPOSAL A (my lean):**
- Remove the `IsHunting()` gate at lines 192 and 437, and keep the gift-after-blow check at 446.
- The other choices follow their stage rules in TalkCan. At hostile, that already leaves only Give a gift.
- When a peace ask succeeds against a creature in the fight, or a liked gift stops it, call `SendHome()` or `StopForTalk()` so end rule 1 really fires.
- Owners: the Systems Designer writes one line into flee-rules section 1 or into talk-rules, then the Software Engineer makes the change.

**PROPOSAL B (smallest change):**
- Narrow the gate to `WasStruck()`, so talk is open during Notice and before the first blow.
- Strike "talking" from flee-rules section 1 and "calmed by talk" from end rule 1.

**PROPOSAL C:**
- Keep the code as it is, and change flee-rules so it says plainly that a fight shuts talk.

None of the three changes constraints or authority.

STATUS: done
OUTPUTS: none
ISSUES:
- Systems Designer: decide the talk-in-a-fight rule (A, B or C), and fix the stale "talk-rules_v3.md" pointer in flee-rules.md line 59. Owner: Producer, to route.
- Software Engineer: change `DDTalker.cpp:192` and `:437` to match, plus the hand-off out of Chase on a successful talk. Owner: Producer, to route.
- Producer: sw-monster-talk and sw-flee were both running at 2:46 AM. Check whether sw-monster-talk is editing `DDTalker.cpp` before giving this change to another engineer, so two runs don't edit the same lines at once.
