I've read enough to answer. Writing it up now.

version: 1 | task: T008 | piece: sw-talk-in | author role: development-systems-analyst (inquiry helper run, nothing written to files)
inputs read: `work/T008/briefs/T008-inquiry-systems-sw-talk-in-2-1.md`; `work/T008/briefs/T008-sw-talk-in-2.md`; `work/T008/software_report_sw-talk-in-2.md` (this is the engineer's full reply; the JSON log is one very long line, so I searched it for the question line only); `work/T008/fact_finding/sw-talk-in.1-analyst.md`; `work/T008/design/talk-rules.md` v4, lines 1–70; `work/T008/design/screens.md`, lines 78–89; `work/T008/packets/crew-decisions.md`, line 15; `DDSceneCreature.cpp`, lines 555–614; `DDTalk.cpp`, lines 84–85 and 279–282; GDD (Encounter Choices, Assessment Consequences).
evidence: STATIC (I read the code and the design files). I built nothing and ran nothing.

## Summary
The written "stop for this encounter" rule is already mostly in this build, but not as its own flag. The score goes up straight away, and the creature checks it live on every tick, every time it decides whether to attack. A liked gift at the normal starting score (10 → 25) moves the group to threatening, and from that moment `DDSceneCreature.cpp` stops attacking on sight. It stays stopped until the score falls again, which is longer than "this encounter". The real hole is somewhere else. The gift is still the first item in the pack, so a liked gift only happens by luck, and the golem, which only likes gold, can never be given gold. Hostile creatures should keep attacking on sight with the box open. The GDD and the talk rules both say so, and "talk only before it notices you" is the race those rules describe. The one-line answer for the next brief: don't build a stop flag yet; fix the gift picker; test once that a monster doesn't notice the hero after a liked gift; and send the out-of-date screen-spec line to the UI/UX designer.

## What I noticed
- **The sight check reads the live score (seen).** `DDSceneCreature.cpp` lines 589–596: when `TalkStage(active character, MonsterIdName) >= 1`, `bAggressive` is false and there is no sight roll. `TalkStage` is `BandOf(TalkScore(...))` (`DDTalk.cpp` line 281). It is worked out fresh each time, with no waiting for the daily update. `GroupOf` maps cave_crawler, golem and wraith to `mon_1/2/3` (line 84). The creature's `MonsterIdName` is a model id such as `mon_3` (line 40). So the score the gift raised is very likely the same one the creature reads. I have not confirmed this with a run: the engineer's report §5 lists "monster attacking on sight after a talk" as NOT RUN.
- **What that does to talk-rules §3 line 43 (inferred).** "A liked gift at or above the bar stops that creature for this encounter." A liked gift gives +15. From any score of 5–19 that reaches 20 or more (threatening), and the day cap of 39 allows it. So the creature stops, through the change of stage. Two places differ from the written rule:
  1. **The edge case.** If the score is 0–4, a liked gift ends at 15–19, still hostile, and the creature keeps attacking. That breaks line 43. It only happens after the group's score has fallen below 5, for example from nightly judging. I didn't check how often that happens.
  2. **It lasts longer than the rule says.** The stop lasts as long as the stage does, not just "this encounter". That is kinder to the player than the rule, and it matches line 13 ("Threatening and up: asking for peace…"). I'd call it acceptable rough work under the gdd-first note, but the Systems Designer should know about it.
- **"Before the first blow" is built a little stricter, as "before it notices" (seen).** `GetPrompt` hides the box once the creature is hunting (first analyst report, and engineer report §2.1). A creature that notices you without hitting you also ends the talk. That's close enough for rough work.
- **What works.** The engineer kept to "build once, run once". They checked each rule line against what they built, and they asked instead of quietly adding a shared-file change. The test shows the box opening at stage 0, and the log line `score 10 -> 25, xp 10, gift_liked` matches talk-rules §3 and §7 exactly.

## Patterns
- **The stale design line is the same story as the first inquiry, one step on (inferred).** `screens.md` line 85 ("A hostile creature group that attacks on sight has no talk box") came before both talk-rules v4 and crew-decisions line 15. Nobody owns keeping the two files in step, so every engineer who touches the talk box will hit this line again until the UI/UX designer changes it.
- **The engineer reads each rule as something they must add, not something they should check already happens (inferred).** They grepped for "stop/calm/pacif/halt", found nothing, and decided the rule wasn't built. They didn't follow the stage change through to the sight check. That is a sensible habit, and it does guard against leaving out a rule. But here it would have led to a new flag on a shared file, mostly repeating behaviour that already happens.

## Questions I asked
- *What is the real need?* The creature has to stop attacking after a liked gift. It mostly does already, so the need behind it is that a liked gift has to be possible. The gift picker blocks that, not the stop rule.
- *What would happen if we did nothing about the stop flag?* A creature at 0–4 keeps attacking after a liked gift. That's rare and has a known cause. Its cost is small next to the cost of the gift picker.
- *Who does this affect?* The UI/UX designer (line 85, plus greying out refused choices, engineer report ISSUE 6), the Narrative Designer (the line for a gift thrown down at hostile, `talk.log.attacks`), and QA (the sight check after a gift).

## What I looked into
Code and design files only. The question is about our own files, so I didn't search the web. I didn't read the whole JSON log of the run. I relied on the engineer's report file, which holds the same reply and the same FACT-FINDERS line.

## Questions for the developer
- talk-rules v4 is still PROPOSAL, and so is crew-decisions line 15 (it's a crew decision, not your ruling). Do you accept that hostile monsters attack on sight but can be given a gift before they notice you? Should a liked gift calm them until their standing falls again (what the build does now), or only for this encounter (what the rule says)?

## Proposals
- **PROPOSAL A (recommended), the next sw-talk-in brief.** No change to rules or authority.
  1. Don't add a stop flag now. The live stage check already makes the creature stop after a liked gift from a score of 5–19.
  2. Replace `FirstPackItem` with: the first pack item the group likes; if there isn't one, gold equal to the stage's bar (5 at hostile) when the hero has it. Without this, the golem can't be pleased, and other gifts often end up as trifles or disliked items.
  3. In the same single run, after the liked gift, stand in the monster's sight for a few seconds and check that there is no notice, using the `T007 sight` debug line (`DDSceneCreature.cpp` line 560). Take a picture with the creature in it, at the right size.
- **Alternative B.** Build the per-encounter `TalkCalmed` flag the engineer proposed (`DDTalk.cpp` plus `DDSceneCreature.cpp`). It covers the 0–4 case and follows the rule's "this encounter" wording exactly. It touches a shared file, and most of what it does already happens.
- **Alternative C.** Change line 43 to "a liked gift at hostile always lifts the score to at least 20". That makes the stage-based stop complete with no flag at all. It changes a rule, so the Systems Designer proposes it and the user decides.
- **For the UI/UX designer.** Change `screens.md` line 85 to: a hostile group that hasn't noticed the hero shows the box. Peace, dungeon, buy and loot are greyed out with `talk.no.hostile`, and only "Give a gift" can be chosen. When it notices you, the box closes with `talk.log.attacks`.

STATUS: done
OUTPUTS: none
ISSUES:
- Software Engineer (next sw-talk-in brief, Producer to route): replace the gift picker (a liked item first, otherwise gold at the bar), and check in the same run that a monster doesn't notice the hero after a liked gift. No stop flag unless the Systems Designer or the user wants the 0–4 case covered.
- Systems Designer (Producer to route): decide whether a liked gift at hostile should calm the group for the encounter (rule line 43) or for as long as its stage lasts (what the build does). Optional rule change: Alternative C.
- UI/UX Designer (Producer to route): `screens.md` line 85 still contradicts talk-rules v4 lines 12, 43 and 57 and crew-decisions line 15. Change it to the gift-only box with greyed-out choices.
- QA: the sight check after a gift is untested (engineer report §5).
- User decision (Producer to ask): talk-rules v4 and crew-decisions line 15 are not approved by the user.
