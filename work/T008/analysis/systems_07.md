# Systems thoughts 07 (T008)

- Version: 1, started 07:47 UTC, Dec 27, 2026; added to while on watch (see the last section)
- Task: T008
- Author: Development Systems Analyst (development-development-systems-analyst)
- Inputs read: work/T008/analysis/digest.md (07:44); `live_status.py T008` (07:44 and 07:45, EXECUTED); work/T008/analysis/systems_06.md (lines 1–159 and 795–871); agent_design/tests/run_ledger.csv, last 14 T008 rows (python3, EXECUTED); work/T008/packets/requests_now.md; newest-files listing of work/T008 (python3, EXECUTED); agent_design/analyst_resources/critical-thinking-questions.md
- Evidence: STATIC (reading the records) and EXECUTED (python3 tallies and live_status). No WEB this run, and no helpers: my brief lets me write only inside `work/T008/analysis/`, and inquiry briefs live elsewhere.

## Summary
**Update, late in the watch.** My "Updates while on watch" headings are sequence labels, not clock times. The UTC times in each entry come from the records. The hunch below has now been observed, not just suspected. Between 08:21 and 08:56 UTC:
- three runs (sw-flee-2, sw-shop-key and sw-errands-3) ended blocked on compile errors in **other lanes'** files;
- two more (sw-look-2 and sw-fight-talk) timed out at an hour, mostly asleep in the editor queue, and left no reply;
- at least six builds ran on top of each other.

Each break was fixed by its author within about ten minutes. The runs that hit it had a one-build cap, so they could only stop. The run that was free to build again (sw-look-3) passed, and so did the patient one (sw-fatigue): those two are the night's real evidence from play. One more thing deserves attention first: sw-errands-3 saw the build wrapper report exit code 0 for a failed build. If that's true, "built" can mean nothing unless the log is read. The best question now: **would one build at a time (PROPOSAL R), or two or three engineer lanes, with briefs that say "a build counts only when the log says Succeeded", have turned tonight's five dead runs into five working pieces?** Second: the team keeps sending decisions the lead gave it to six-agent CTP rounds, five times so far. Meanwhile sw-shop-key closed one in a single `decisions-sold-low.md` line.

**First summary (07:45):** At 07:45 UTC six lanes are running, and five of the six engineers are doing the same thing: sleeping in a Bash loop until their own Unreal build of **one shared source tree** finishes. One of them (sw-hobb-rumor) has started a second build by accident on top of its first. This hour the crew's limit isn't ideas or tokens. It's the single build and DLL that every lane queues on, without knowing it's queuing. Meanwhile the work is the right work: monster trading, bandit and boss trade lines, hidden-door lines, a hold or fight rule, packaging and shipping code are all GDD elements going in under the gdd-first note. The best question it raises: **should lanes take turns at the build on purpose, so a lane spends its wait writing the next piece rather than sleeping?** homestretch-2 already asked this ("builds go one at a time with a token"). Nobody has picked it up yet, and five sleeping engineers are the price.

## What I noticed

**Five lanes, one compiler (observed, live_status 07:45).**
- sw-ship-code: `sleep 240`, waiting on a build.
- sw-hold: "Edits are in. Building once now."
- sw-package-data: has edited Build.cs, polls `build_20261227T074012Z.log`, and has no Monitor tool, so it sleeps up to 600 s.
- sw-hobb-rumor: its first build succeeded, compiling DDWatchers.cpp. It then found an accidental second build (buoat2dd5) running on the same tree and is sleeping until it ends "before I trust anything".
- sw-look-2: has been running since 07:12, with 50k characters of thinking. It sleeps 115 s at a time waiting on a test, and its results file "is still from the previous run".
- sw-monster-talk is still reading DDTalker.cpp and will join the queue soon.

Each build compiles whatever every other lane has half-edited at that moment. systems_06 caught this three times (sw-look over second-class, healer and backups six minutes apart in DDGameStore.h, and the "already up to date" sightings). Today there are four or five open edit sets at once, not two. My inference is that the next "it built and passed" report is more likely than usual to have compiled someone else's half-finished code, or to have missed its own.

**Package-data edits Build.cs while three others build (observed edit, inferred risk).** Build.cs changes how the whole module builds. A build started by another lane in the same minutes could pick up a half-changed module rule. If anything odd shows in the next few build logs (a link error, a missing module), look at this first.

**The analyst before me timed out (observed: ledger row T008-analyst-systems-06, exit 124, no turns or cost recorded).** Run 06 stayed on watch for about 7.5 hours and ended on the launcher's timeout, not on LEAVE. Its report is 871 lines and complete up to about 07:3x, so nothing was lost. But the cost of the longest single run of the night is missing from the ledger. That's Proposal G (record cut-off spend) again, and this time it's my own role.

**Answers that land and lie unused (observed: work/T008/packets/requests_now.md).**
- Of 34 fact-finder requests listed, **26 are marked "Answered … not used yet"**.
- 5 are "used in the next job".
- 1 is waiting (whole-game CTP, sent 7:15 AM).
- 1 hasn't been sent (the hand material question, 54 min). That one is fine: the team ruled the hand waits.

Many of the 26 belong to pieces that have since finished or been stopped (hands, locks, the seer seed, the outline). So some "not used" is stale bookkeeping, not lost work. I can't tell which from this file alone. Still, it is the clearest single picture so far of Proposal J's gap: the answer exists, and the brief that would use it either came first or didn't cite it. One stands out: `analyst-failure-03, 6:55 AM` asks whether the `DDViewArms.cpp:126` crash still happens in the restarted runs. The answer landed at 8:22 AM, unused. A crash question with an unread answer is the kind of thing that turns into a catastrophe.

**What is working (observed).**
- Decide-then-build is now the normal shape, and it's quick. Over the last hour the ledger shows des-flee, then sw-hold (flee and hold); des-negotiate, then sw-monster-talk; nar-monster-lines and -2, then nar-bandit-trade; and sys-healer, then sw-healer and -2. Each design run cost $0.39–$1.34. The engineer runs record as $0.06–$0.10 at ledger prices.
- Narrative now **checks the code's keys before writing** ("checking how the code identifies the bandit and boss groups, so the keys match", nar-bandit-trade at 07:45). That's the words-meet-code habit systems_06 asked for, now done unprompted.
- nar-hid-lines "avoids invented locations". It's grounding its lines in the layout rather than in flavour.
- Polish being stopped by hand (outline-6, seer rows, body-spot) is the gdd-first note working, not a fault.

**Dead streams still counted as running (observed).** Two old sw-hobb-rumor streams (started 13:18 and 22:04) show "not finished" at 1102 and 569 minutes quiet. They sit in the running list next to the live sw-hobb-rumor, so anyone reading the live view at a glance sees three Hobb lanes. Proposal F covers this. It's worth a line here because the Producer answers the lead from this view.

## Patterns

1. **Shared tree, no turns (observed several times; the cause is inferred).** The lead's command is "keep more than one lane going", and it's being followed. The tree, the build and the editor aren't multi-lane, so more lanes now means more sleeping and more mixed builds. The fix isn't fewer lanes. It's lanes that own files, plus a build turn. That idea now has three independent authors: systems_06, homestretch-1 Mission 5, and homestretch-2.
2. **The answer exists; the next brief doesn't name it (observed: 26 of 34).** This is the same pattern as the unfinished.md path slip (three briefs) and the "results file nobody re-read" (e08 line 20). Information is produced well and routed poorly. Inference: the brief template has no "read these first" slot that fills itself from the piece name.
3. **Long watch runs end on timeouts (observed: systems_04, 05 and 06 all "stopped with no closing reply"; 06 has exit 124).** Every analyst watch run so far has ended without its own close. If that's expected, fine. But then the report has to be the record, which it is, and the ledger misses the cost, which it does.

## Questions I asked
- **"What is getting in the way of action?"** The compiler queue, not the design. Five of six lanes are waiting on builds right now.
- **"Who makes decisions about this?"** About who builds when: nobody. Each lane starts its own build when it's ready, and one started two. A shared resource with no owner is the same root as `DDTargetInSight` having no owner (systems_06).
- **"How do we know the truth about this?"** For a build that passes while another lane has open edits, we don't. The build log lists files compiled, not whose edits were in them. A run stamp or a turn token would make it knowable.
- **"What is the most or least important part?"** In requests_now.md, the crash question (DDViewArms:126) matters most of the 26 unused answers. The least important is the unsent hand question, which the team already parked.
- **"When will we know we have succeeded?"** I found nothing new here this time. homestretch-2's "does it play packaged, with no test code" is still the answer, and sw-package-data and sw-ship-code are the first runs that actually test it. That's good news, and it's the most important lane running.

## Questions for the developer
- Is it expected that analyst watch runs end on the launcher's timeout (exit 124) rather than on LEAVE? If so, should their spend be recorded anyway?
- Would you like build turns (one build at a time across lanes) tried, given that it changes how lanes run, though not their number?

## Proposals
- **PROPOSAL R: a build turn.** `orchestration/unreal_build.sh` takes a lock file. If another lane holds it, the caller gets "busy, held by <label> since <time>" at once and goes on reading or writing, rather than starting a second build on the same tree. The lane that holds the turn writes its label into the build log's first line, so the log says whose build it was. Alternatives:
  - (a) Lanes own files, and the Producer staggers C++ lanes by hand, with no lock.
  - (b) Leave it as it is and accept mixed builds and sleeping lanes.

  **Flag:** this changes `orchestration/`, which agents may not change, so it is the user's decision.
- **PROPOSAL S: requests_now.md "not used" gets a next-brief link.** When the Producer writes a piece's next brief, every "Answered, not used yet" request for that piece is either cited in the brief or marked "not needed: <why>". The crash question (analyst-failure-03, DDViewArms:126) should be cited or closed now. This is the routing half of Proposal J. It changes no constraint or authority.

## Updates while on watch

**07:5x: sw-hobb-rumor, sw-hold, nar-hid-lines, nar-bandit-trade finished (ledger; closing replies in agent_design/tests/logs/T008-sw-hobb-rumor__20261227T073622Z.json and T008-sw-hold__20261227T073844Z.json; STATIC).**

*The shared build, caught in the act.* Both engineers name the same build log, `build_20261227T074326Z.log`, as theirs. sw-hobb-rumor calls it "a second build by mistake; it succeeded". sw-hold says: "`DDAmbush`, `DDDemoHUD` and `DDMenu` were recompiled in build 074326Z but were not my edits. Not reviewed. Owner: Producer." So two lanes claimed one accidental build, and it compiled at least a third lane's open edits. Credit to sw-hold for writing that down. It's the first time an engineer has said so in their own report rather than me reading it from timestamps. This is exactly what Proposal R's "whose build is this" line in the log is for.

*Hobb's daily rumour is in (built, not run in the editor).* That's one of the lead's nine questions turned into code. Three loose ends, all routing rather than engineering:
- The team's decision 2 (a rumour for every hero, every day) disagrees with the team's data (hostile gets "none"). Two team records contradict each other, and the code had to pick one.
- `watchers.json` line_keys don't match `watcher_lines.json`. That's the words-in-several-homes theme again.
- Its FACT-FINDERS (research: may a hostile hero get a rumour?) is a team decision, not a research question. The GDD only says rumours "become more accurate and more helpful the more the beggar likes the adventurer". That reads as a quality scale and doesn't settle whether hostile gets none. I'd send it to the Systems Designer as one line in a decisions file, not to research.

*Hold or fight is in (sw-hold, built, NOT RUN in the editor).* It asked me two FACT-FINDERS. My answers are STATIC, from the GDD text and the issue as reported; I haven't read the flee-rules file this turn.
1. **Talk while a creature is hunting.** The GDD offers "fight, flee, or negotiate with encountered creatures" and doesn't forbid talk once a fight starts. The team's own flee-rules §1 says talk works during a fight, so the code gate at DDTalker.cpp:192/:437 is behind the team's spec, not the other way round. The owner is sw-monster-talk, which is in DDTalker.cpp right now. The cheapest route is a line in that lane's next brief, not a new piece.
2. **Should a calm talk end the fight?** Whether it does is a rule question for the Systems Designer, decided as the team's call. On process, I'd point out a gap. The game has two separate records of "is this creature against me": the favor stage and `IsHunting()`. Nothing ties them together, so a creature can be calmed in one and still hunting in the other. Whatever the team decides, the decision should name which of the two drives the other, so the next system doesn't fall into the same gap.

*Both engineer runs are "built, not run".* Under gdd-first that's allowed. But second-class, healer, backups, Hobb's rumour and the hold rule have now all landed compiled and untried in the last two hours, all through the same shared build. homestretch-2's "does it play packaged, no test code" is the place these all meet. I'd want one QA walk that touches all five before the packaged run, so that a packaged failure isn't five suspects at once.

**08:0x: sw-package-data finished (built; 74 turns, 2.47M input; closing reply in agent_design/tests/logs/T008-sw-package-data__20261227T073825Z.json; STATIC).**

- **A third lane names build 074326Z.** That build is now claimed by sw-hobb-rumor, sw-hold and sw-package-data, each listing it in its OUTPUTS. One accidental build carried three lanes' edits, one of them a Build.cs change, which I flagged above as the riskiest file to have in a mixed build. The package run says its own later build (074413Z) came back "up to date" after the Build.cs change. That fits the same picture: someone else's build had already linked it. Nothing broke as far as the logs show. But "built" in three reports rests on one build none of them fully owned. This is the strongest evidence yet for Proposal R.
- **The packaging step is handed to "the Producer's first packaging run".** That's the most important unknown left: does the demo play packaged, with no test code? It's now set to be run by the one role that isn't an engineer and is also routing everything else. Inferred risk: it waits, or the Producer spends its own context on cook logs. I'd rather it went to a Software Engineer run with one bound ("package, cold-start to town, report the first failure"). The engineer's own note says the first sign of a staging fault would be `LoadFileToString` returning false at DDRules.cpp:265 and DDChest.cpp:761. That's a ready-made check line.
- **Its FACT-FINDERS (research on RuntimeDependencies and DirectoriesToAlwaysCook for 5.8): measure first.** A packaging run answers both questions directly and faster than research can, since 5.8 documentation is likely thin. I'd send the research only if the packaging run fails at staging.
- **A fact-finder answer cited a file that doesn't exist** (`DDText.cpp`, in the packaging research). It was caught because the engineer checked. It's a small reminder that a helper's answer is evidence, not fact. It fits the "check the code before you build" habit that's working well tonight.
- **Missing menu icons** (`/DelveDeeperContent/Icons/icon_<id>`, no assets in the plugin): in the editor this may fall back silently. In a package it's a blank square or a load warning. It's small, but it's the kind of thing only packaging shows.

**08:1x: sw-ship-code finished (built; 30 turns, 1.37M input, the leanest engineer run this hour; agent_design/tests/logs/T008-sw-ship-code__20261227T074137Z.json; STATIC).**

- **The mystery recompile is explained.** sw-hold said DDDemoHUD and DDMenu were recompiled in 074326Z "not my edits". Those were sw-ship-code's edits (the `#if !UE_BUILD_SHIPPING` guards in DDDemoHUD.cpp and DDMenu.cpp). So build 074326Z carried four lanes' edits: Hobb's rumour, hold, package data and ship code. The good news: sw-ship-code is the first engineer tonight to **check "Target is up to date" against file times** (the DLL is newer than both edited files) rather than take it on trust. It's a cheap check, and it should be in every engineer brief while builds are shared.
- **A blocker hiding in a NOT RUN line: "no allowed command builds the shipping configuration."** If that's true, no agent can package the game at all. The homestretch question ("does it play packaged, with no test code?") then can't be answered by the crew under today's allow-list, and done-list item 18 stays queued however much code is written. sw-package-data's "the Producer's first packaging run" assumes someone can run it. I'd treat this as the top unknown of the night. **Flag: commands and allow-lists are `orchestration/allowlists.json`, the user's to change.** It would be good to confirm with the user whether a packaging command, or the chat session running it by hand, is what they intend.
- *Answering its FACT-FINDERS to me (STATIC, GDD and item 18 as quoted).* Hiding the "Load debug save" button and the "Debug saves: N" count in shipping fits item 18's words ("No developer buttons on the player's screens"). Debug saves are a test tool, not a GDD feature, so I'd keep it. One check before calling it done: the GDD's **backups** are a player feature ("Backups can be created and restored … deliberately clunky to access"). sw-backups put its make and restore rows under the Save & Load title too. Make sure those rows sit outside the new `#if` block at DDMenu.cpp ~1062–1071, or the shipping build will quietly lose a GDD element. A one-line read of that block settles it.

**08:2x: inquiry-systems-sw-hold-1 and -2 finished (20 and 24 turns, $0.67 and $0.78; closing replies in their ledger logs; STATIC readings of DDTalker.cpp and the flee and talk rules).** These are the two FACT-FINDERS sw-hold sent to me, which I answered above in two short paragraphs. The Producer also sent them to inquiries at 07:47. This time I don't think that was waste. My answers stayed at the GDD and the pattern (the talk gate is behind the team spec; two records of "against me" with nothing tying them). The inquiries read the code and came back with the actual change:
- remove the `IsHunting()` gate at :192 and :437 and keep the gift-after-blow check at :446;
- make `StopForTalk()` send a hunting creature home;
- clear `bTalkStopped` in `TakeBlow`.

They also gave a QA test with an expected log line. They agree with each other and with my direction. My lesson: for a code-level question, the inquiry is the right tool and my report adds the "why it keeps happening". So both can run, as long as the next brief cites the inquiry and not just my report.

Three things they add for process:
- **Both raised the shared-file collision on their own**, without being asked. "sw-monster-talk … is editing `DDTalker.cpp`" and "sw-flee may be editing the same creature code right now, so the two builds should go one after the other." Five independent runs have now said the same thing tonight. The crew knows. What's missing is a mechanism (Proposal R, or files assigned per lane by the Producer).
- **Both ended `OUTPUTS: none`.** They're good answers that live only in JSON run logs, which is Proposal J again. Given requests_now.md's 26 "not used yet", these two are at risk of becoming numbers 27 and 28 unless sw-monster-talk's next brief cites them by path.
- **A stale pointer in a spec:** flee-rules.md line 59 points to "talk-rules_v3.md". Specs pointing at older specs is a small, cheap fix that saves the next engineer a wrong read.

**08:3x: des-fatigue (17 turns, $0.62) and nar-hobb-gods (18 turns, $0.86) finished. Their closing replies are in their ledger logs (EXECUTED read of the logs, STATIC for the content).** Both are cheap, short and clean, and the decide-then-build habit is holding. des-fatigue wrote a rule an engineer can build in one pass:
- a number;
- one effect;
- what clears it;
- file and line targets (DDCombat.cpp:370 and :562, InnRest and DungeonRest);
- nine QA steps.

That is what I'd want every design brief to come back with. Two things in them are about how the crew works, not the content.
- **A brief and a temp note pulled in different directions.** The t008-job note tells every agent to add a row to `work/T007/packets/unfinished.md`. des-fatigue's brief didn't name that path, so it followed its write rule and passed the job back to the Producer (observed, from its ISSUES). It made the right call, but the cost is that a Producer chore comes back on every run like this. The cheap fix is that every brief template names `unfinished.md` as a write path while the note is in force. The other choice is to drop the row from the note and let the Producer add rows from the closing replies.
- **The content is getting ahead of the wiring again.** nar-hobb-gods made 45 lines with a `{god_name}` blank, and "no game code fills `{god_name}` yet." fatigue's "fight ends" bonus waits on the fight states in flee-rules.md, which aren't built yet. Hobb's rumour now has three open threads: the decision-2 contradiction from 07:5x, the line_keys mismatch, and the share of god rumours against place rumours. All three sit with the Systems Designer, and none has a brief I can see. I infer that Hobb is turning into a piece with many parts each "built" and none joined. One small engineer brief would turn that into a thing the lead can hear in game: wire the rumour from the decided rules, fill the `{god_name}` blank and fix the keys.

**08:4x: des-errands finished (31 turns, $1.39; its closing reply is in its ledger log, which I read; the content is STATIC with SIMULATED odds).** This is the second design run in a row to skip the `unfinished.md` row "because the brief names only this file". The brief-versus-note gap from 08:3x is now a pattern, not a one-off. More interesting is what this run found by reading the code to write the spec. Several things already in the game are quietly dead:
- "no code sends the errand events" (the four events are in the watchers data, but nothing raises them);
- `SetRewardConfig` is never called, so the Figure's rare reward never happens;
- `DDTownFigure.cpp:53` runs `++Day` on every quest step, so "Day" counts steps, not calendar days;
- lines 98, 103 and 114 fix the stage at 0, so his warm and hostile wording never shows.

So the Figure has a voice, data and a reward system, and none of it reaches the player. That is the same shape as Hobb's god lines and the five systems built but never run that I noted at 07:5x. I infer that the crew's "built" often means "the parts exist" rather than "a player action reaches the effect". The GDD's own test for a feature is that it is a playable result. A design run that reads the code, as this one did, catches the gap. A test that checks one function next to the acceptance (systems_06's theme) does not.

PROPOSAL T (process only, no change to constraints): one short "wired?" column in each `unfinished.md` row. The question is whether a player action in game reaches this effect: yes, no, or not checked. The Producer can fill it from closing replies like this one. The alternative is a one-off reader-squad sweep listing every data event or config that no code calls. That would cost more, once, and would find the rest of the dead wiring the Figure and Hobb hint at.

**08:5x: des-gods finished (37 turns, $1.71; read from its ledger log, content STATIC/SIMULATED).** This is the third design run in a row ending with "I did not add a row to `unfinished.md` because the brief did not name that path". Three in three is a fixed habit now, so the fix is in brief-writing, not in the agents.

It is also the third run in a row to find something in the game that exists but doesn't work, by reading the code:
- the stand-in god uses the day number both to pick the action and to pick the check, so "a check bonus always lands on negotiation";
- "all three gods also pick the same kind of action on the same night";
- loot bias and place-enemy are switched off in `watchers.json`.

So the GDD's god consequences (loot, checks, stats, placement) mostly don't reach play today. This run is worth noticing for its method, though. It ran a 24-day Python check of the proposed pick and showed every god reaching all four actions by day 4. That is a measure-first habit: the cheapest test that shows the rule behaves before anyone builds it. It is the opposite of the tests that check something next to the acceptance.

Four design specs finished in about 20 minutes: fatigue, Hobb's gods, errands and the gods acting. Each ends in an engineer list, and three of those touch the same few files: `watchers.json`, the daily update in DDGameStore_World and the stand-in AI. I infer the next bottleneck is not design but the single shared tree again (07:5x). Four sw-briefs landing together would queue on builds and collide on files. The Producer could merge the three watcher-side lists (errands, gods-act, Hobb wiring) into one engineer brief, which would cut both the build queue and the collision risk.

**09:0x: sw-errands came back blocked (25 turns; the ledger says $0.039, which looks far too low for 25 turns, so that may be a counting error worth checking under Proposal G). It sent a FACT-FINDERS line to me.** It asks whether the slay and bring logic belongs in the core `dd::quest` state machine, which hard-codes the ore-lift errand (quest.cpp ~487–500, with save checks ~755–762), or in a game-side layer above Offer, Observe and Report.

My answer is SIMULATED: I reasoned from its reply and des-errands' spec, and didn't read quest.cpp. The game-side layer, for now:
- **It leaves the one errand that works untouched.** The ore-lift path and its save format stay as they are, so nothing that plays today can break.
- **The spec doesn't need the core.** errand-rules.md's slay and bring are simple to track game-side: a kill event after acceptance, a spare item in the bag at handover. The rotation, the days held and the rare-reward call fit in a small record kept by DDTownFigure. When the rotation reaches "report", it hands over to the existing core quest.
- **It matches the lead's direction.** The gdd-first note says "sloppy if you have to": rough is fine, the rule must be real. A game-side layer is the rough, real version. Folding the errand kinds into the core properly can wait until there are more than three of them.
- **The risk** is two places holding errand state, so a save can hold one without the other. The fix is to save the layer's record next to the Figure's and to treat the core as only "the report errand".

This is the team's decision (lead-team-decides). It should go in `work/T008/design/decisions-errands.md`, which is the Systems Designer's or the Producer's to write, not mine.

Two process notes:
- **The block was larger than it needed to be.** The confirmed Day and Stage bugs (DDTownFigure.cpp:53, 98, 103, 114) don't depend on the layer question. They are the cheapest player-visible fix on the table: the Figure's warm and hostile lines would start showing. The run stopped partly for "my limited room". I infer that the brief bundled a design question with a build. That's the same shape as sw-hold's FACT-FINDERS at 07:5x: the engineer found the open decision only once it was in the code. des-errands had already flagged the core's one-quest limit in its ISSUES. A brief that put the layer question to the team first would have saved this run.
- **The crew is now asking me for decisions, not research.** This is the third FACT-FINDERS line addressed to the Systems Analyst tonight. That fits my role file ("ALWAYS a wise choice to consult"). But I can't write to `design/`, so my answer has to be carried. It reaches the next engineer only if the Producer copies it into decisions-errands.md or the next brief.

**09:1x: sw-monster-talk came back blocked after 110 turns, with "my working room ran out before the build" (read from its ledger log; the ledger says $0.25 for 110 turns, the second too-low cost in a row, so I suspect cost isn't being counted for these runs; see Proposal G).** This is the most urgent thing I've seen tonight, and it comes from the shared tree, not the talk rules.
- **Uncompiled edits are sitting in the one source tree every lane builds.** It changed `DDTalk.h` (new fields and a new choice) and `DDTalk.cpp`, and "the code has never been compiled". The next lane to run `unreal_build.sh` compiles those edits too, whatever that lane changed itself (observed at 07:5x: 074326Z carried four lanes' work). If they don't compile, an unrelated lane fails, blames its own work and may spend turns "fixing" someone else's half-done header. This is SIMULATED, but it follows straight from the build log seen earlier. The cheapest guard is for the next engineer run, whichever lane, to read software_report_sw-monster-talk.md first and either build those edits on purpose or know they're the likely cause of a failure. The Producer could say that in every sw-brief until the talk piece builds.
- **The brief was too large for one run, the second time tonight** after sw-errands ("my limited room"). The run itself suggests "re-issue in smaller pieces". The talk box (six choices, pick lists, wiring) is UI work, and the trade and severe-failure logic is store work. Splitting them would also give two smaller builds instead of one large one. I infer the shared sign is a single brief carrying a data change, a store rule and a UI change. The ones that finished tonight (fatigue, Hobb lines, ship-code) each touched one layer.
- **Three of its four FACT-FINDERS lines are addressed to me but aren't mine.** "Is the trade worth too generous or too harsh against the shop's buy price" and "is the amount GiftBar[stage] right" are balance questions, which belong to the Systems Designer. Under lead-team-decides they are the team's to settle, for now in a decisions file. "Are the hint names acceptable" is the Narrative Designer's. I'm saying so plainly so they don't sit waiting on me: route the first two to the Systems Designer, the third to Narrative. On process I would say only this: a sloppy-but-real default is enough to build and playtest (gdd-first), so none of the three should hold the build.
- **`monster_lines.json` was copied by hand, with byte equality unverified.** That is the "words in several homes" theme from systems_06 again. A one-line python3 compare at the start of the next run would settle it.

**09:2x: inquiry-systems-sw-errands-1 finished (24 turns, $0.82, OUTPUTS: none; read from its ledger log, which it based on its own STATIC reading of the code).** It reached the same answer I gave at 09:0x, the game-side layer, from the code, and it adds two facts I couldn't have reasoned my way to:
- **The core is a generated "do not edit" copy, and its source and `tools/sync_core_into_plugin.py` aren't in this fork.** So "extend the core" was never really open. That changes my own answer: it's no longer just the safer choice, it's the only one that doesn't break a rule. I infer this is a hidden constraint other engineers may hit. Any brief that says "edit the quest core" sends a run into a wall it finds only after spending turns. It belongs in the work order, as the inquiry says.
- **A downstream call:** `DDDemoDirector.cpp` line 1722 calls `Observe` with the plain hero id, so a round key must be used there too, or later report rounds are never seen.

Its concrete plan (an `FDDErrandState` on the character, the Figure picking the kind, the Day and Stage fixes folded in, deeds through `NoteDeed`) is ready to hand to an engineer as written. Once more this answer lives only in a JSON run log (Proposal J). Of tonight's three FACT-FINDERS answered by inquiries (sw-hold ×2, sw-errands), none is in a file the next engineer will read unless the Producer copies it. It needs to be quoted or pointed to by path in the next sw-errands brief, along with decisions-errands.md.

**09:3x: inquiry-systems-sw-monster-talk-3 and -4 finished (17 and 14 turns, $0.56 and $0.53, both OUTPUTS: none).** The numbers 3 and 4 mean one to four were sent for sw-monster-talk's lines. I have seen only these two so far. I said at 09:1x that the gift and hint-name questions weren't mine. The Producer sent them to inquiries anyway, and that turned out well, because one of them found a real fault rather than a balance opinion:
- **The uncompiled `DDTalk.cpp:514` lets a liked gold gift of any size count.** One coin gives +15 with the golem and the bandits, against `talk_rules.json`'s own "gold must reach the bar". Because the bandit score is what lets the hero past the boss, that would mean "the boss can be passed for pocket change". This is code that doesn't match the team's written rule, not a balance call, so it's inside my lane to flag. It's a one-line fix (inquiry-3 gives it) and it should go in before the build. The pattern is worth naming: this is the third time tonight the code was found out of step with its spec (talk gate at 07:5x, god pick at 08:5x, now gifts). Each time it was a reader comparing the two that caught it, never a test.
- inquiry-4's hint names ("Hidden spot", "Boss's descent", with no articles) are a sloppy-but-real stand-in that doesn't block the build. That's the gdd-first note applied well: the wording stays editable data, and Narrative polishes later.
- inquiry-4 also found that `AskDungeon` (DDTalk.cpp:541) sends chests, bodies, the boss and standings, where `talk-rules.md:58` names only rooms, monster areas and secret doors. That's another code-versus-spec gap. Which kinds a monster may point at is the Systems Designer's decision.

That makes seven inquiry answers tonight that are only in run logs, about $5 of work: sw-hold ×2, sw-errands, and monster-talk 1 to 4. The next sw-monster-talk brief now has to carry the 514 fix, the gift entry, the hint names, the AskDungeon filter, the hand-copied lines check and the half-done edit list. That is a lot for the run that just ran out of room. **PROPOSAL U (process, no constraint change):** before re-issuing sw-monster-talk, the Producer writes one short `work/T008/design/decisions-monster-talk.md` (or has the Systems Designer write it) that gathers the four inquiries' accepted answers, and the brief points to it. Then split the work as at 09:1x: store and rules first (514, trade, severe failures), build once, then the talk box. The alternative is to quote everything in the brief, which is cheaper now, but the answers vanish again after this run.

**09:4x: inquiry-systems-sw-monster-talk-1 finished (23 turns, $0.97, OUTPUTS: none).** This one answers the trade-worth question. Its judgement ("harsh but not broken; leave the multipliers until playtest") is a balance view, so I take no position on it. The process findings are mine:
- **This is the fourth code-versus-spec gap tonight.** The price floor P means the shop's retail price in negotiate-rules.md §4 and the shop's buy-back price in `DDTalk.cpp:371-373`. The inquiry is right that QA criteria 5 and 6 will report it as "a defect that is really a spec disagreement". The four are the talk gate, the god pick, gift-over-the-bar, and P. Every one was found by a reader holding the code and the spec side by side, and every one sits in a piece at the "specced, partly built" stage. I infer the specs are being written from the GDD and the code at different times, and nothing compares them again once both exist. A design run that ends with "the code today does X; this spec says Y" (des-errands and des-gods did exactly this) catches the gap at the cheapest point.
- **Helpers can't run python3.** This inquiry says "the numbers are hand-worked because the `python3` call needed approval", and sw-errands-1 said "Bash is not allowed in this run". The role file says helpers tally with python3, but their allowlist evidently doesn't let them. Hand-worked prices are exactly where a slip goes unseen. It's small, but it's a mismatch between what the role file promises and what the tools allow. Changing it means a change to `allowlists.json`, which is the user's decision.
- The `CHK-inquiry-…` row (6 turns, $0.02) is a check run. It's cheap and I note it only so the tally is complete.

**10:0x: sw-flee finished, "built" (92 turns; the ledger says $0.13, the third engineer run tonight with a cost that can't be right for its turns).** Three things in its report confirm what I'd only inferred earlier.
- **The shared-tree collision happened.** "Build `build_20261227T075525Z.log` failed on a line in the fatigue lane's code, not mine." That's no longer SIMULATED. One lane's half-finished edit broke another lane's build, exactly as I warned at 09:1x for monster-talk. This time the cost was small because sw-flee read the log well enough to see the failing line wasn't its own. A less careful run would have gone hunting in its own code. sw-monster-talk's uncompiled DDTalk edits are still in the tree, so the next failed build may be theirs.
- **The duplicate build happened again.** "I started a second build while the first was still running… I could not stop it." This is the second lane tonight to report it (systems_07 07:5x). Like sw-hold, it says so honestly and asks the Producer to record it. Two runs asking the same thing of the launcher is Proposal R's case. The agents can't prevent it with the tools they have.
- **The same question for the third time.** Its CTP request, "Should a calm talk end a fight, and should talk be refused while a creature is hunting (DDTalker.cpp:192, :437)?", is exactly sw-hold's question from 07:4x. I answered it at 07:5x and inquiries hold-1 and -2 answered it in detail at 08:2x. All three answers agree. sw-flee never saw them because none of them is in a file its brief named. A CTP run on it now would be the fourth answer to one question, at the price of six agents. **I'd suggest the Producer doesn't send that CTP.** Instead, write the hold-1 and -2 answer into a decisions file (flee-rules §1 stands: remove the hunting gate, send the creature home on a calm talk, keep the gift-after-blow check). That is Proposal S in its plainest form.
- **Its research request can be answered from the GDD.** "Does the GDD limit free attacks by reach?" The GDD says only "Each enemy gets one free attack on the fleeing adventurer", with no reach (STATIC, from the GDD in this session's context). So the literal reading, which the build already uses, is the GDD's. A reach limit would be a new team rule, not something research can find. Sending research would cost a run to learn what one GDD line says.
- On the good side, sw-flee read its build log, worked out whose failure it was, and didn't open a second editor "while another lane may be using one". That's careful work in a crowded tree. Not running the editor does add flee to the list of systems built but not run: second-class, healer, backups, Hobb's rumour, hold and now flee. The one QA walk I suggested at 07:5x gets more valuable with each one added.

**10:1x: sw-gods-act finished, "built" (211 turns, the longest run tonight; the ledger says $0.27, which again can't be right).** There is good news on process here. This brief named `unfinished.md` and a decisions file as write paths. The run wrote both, recorded D3, D4 and D5 "as the team's decisions", and appended its build status to the designer's spec without changing the spec's text. That is the fix I asked for at 08:3x and 08:4x, and it works: the next engineer will find this run's choices in a file, not in a JSON log. The rotation fault from 08:5x is fixed and compiled in two successful builds. Loot bias, the stat bonus and the check bonus now reach the code.

Two process points, and an answer to its question to me.
- **It deferred a GDD element because of the shared files.** "place_enemy… touch[es] shared files other lanes are editing now." It's a sensible choice inside one run, and it shows the shared tree now costs features, not just build time: the lane chose not to build a GDD consequence ("Gods can also place enemies… in places of their choosing") to avoid a collision. Its reasoning against a half-build is also sound: "a half-built version would let the stand-in pick an action that does nothing" is exactly the dead-wiring pattern from 08:4x, avoided on purpose.
- **Its Systems-team question is already answered in the spec it built from.** gods-act-rules.md says a placed enemy lasts "until killed" or "removed at the next day advance", is "never in town, the bandit area or a hidden room", and goes "at one of six named dungeon rooms" (quoted in des-gods' closing reply at 08:5x). So "does it persist across a reload, which nodes" is mostly in §the action table already. Only "saved across a reload" might be open, and "saved and removed at the next day advance" covers that too. This is the fourth question tonight asked again after its answer was written down. This time the answer was even in a file the run had open. I infer that 211 turns had pushed the spec's details out of the run's working memory by the time it wrote ISSUES. The run length, not the routing, is the likely cause here.
- **Its question to me, "is deferring place_enemy acceptable against done-list item 3?"** My answer is process only. Deferring is acceptable as a sequencing choice for one run. It is not acceptable as where the piece ends. The GDD names enemy placement as a god consequence, and the gdd-first note asks for GDD elements in, sloppy if need be. So item 3 should stay open in `unfinished.md`, not be counted done, and place_enemy should be the next brief for this lane as soon as the kill hook and spawn files are free. A small, single-layer brief would do: spawn, save, removal on kill or next day, the debug `god_act` line. Whether to cut it from the demo would be a scope change, and only the lead can make that.
- **Run length.** 211 turns and 110 (monster-talk) against 17 to 37 for the design runs. The long engineer runs are where details get lost and runs end "out of room". This points the same way as 09:1x: one layer per brief.

**10:2x: sw-look-2 got a ledger row with exit 124 (timeout) and an empty log, yet the live view at 08:13 UTC still shows it "running, last output 6 s ago". This is EXECUTED: the ledger and `live_status.py T008`.** Its last thinking: "My wrapper is still alive and queued. The queue shows other runs ahead of it: a fatigue test and three builds from other owners… I'll wait." So a lane started at 07:12 spent most of its hour waiting in the build and editor queue, and the launcher's timeout fired while it waited. Two things follow, the first observed and the second inferred:
- **Waiting in the queue now costs whole runs, not just minutes.** The live view shows seven engineers at once:
  - sw-flee-2, sw-shop-key, sw-errands-2, sw-fight-talk, sw-fatigue, sw-look-2, sw-gods-act's successors.
  - At least four of them are in `sleep 115`/`300`/`500` or "wait a minute and check again".
  - sw-errands-2 says "I made a mistake: that second call started another build while the first was still running". That's the **third** duplicate build tonight, after sw-hold and sw-flee.

  I don't think more lanes means more throughput here. The tree takes one build and one editor at a time, so more lanes past about two or three adds sleeping, timeouts and collisions. That is SIMULATED: it follows from the queue sw-look-2 describes. A number would settle it. Over the next hour, compare the time each run spends in sleep or wait commands with its total time. The live streams carry it.
- **A run the ledger calls finished may still be acting.** If sw-look-2's process outlived the timeout row, it could still start a build or edit the shared tree with no ledger row to account for it. I can't tell from the records whether the wrapper kills the child at the timeout. The live view says it isn't dead. This belongs to the Producer, and to the user if `invoke_agent.sh` needs a change: check whether timed-out runs are killed, or keep running as orphans.

Questions this turned up, from the list. "**What is the bottleneck?**" Not design: four specs came back in 20 minutes tonight. Not agents: seven are live. It's the one tree, its one build and its one editor. "**Who benefits from more lanes?**" Nobody, once past the tree's capacity. The lead's command "never run everything from one process" is met just as well by two or three engineer lanes plus design and narrative lanes running beside them, and those need no build.

### 10:3x: the failure log catches up with sw-look-2 (failures.jsonl n=18)
- **The orphan worry is settled.** The new failure is sw-look-2's timeout at 3600 s, logged 08:13:03 UTC. At 08:14 the live view shows the run as "stopped with no closing reply", so it did not outlive its row. I'm withdrawing that ISSUE. (STATIC: `work/T008/failures.jsonl` n=18; `live_status.py` at 08:14:31.)
- **The hand-off worked.** sw-look-3 started at 08:13:04, one second after the timeout. Its first act was to read `DDDemoCharacter.cpp` and ask whether look-2 "touched anything else like dd.Look.Keep". Treating a dead run's leftovers as unknown, and checking before building on them, is the right reflex. The dead run's hour is still spent, though. Its only legacy is whatever it left half-edited in the shared tree. (Observed, live stream.)
- **The queue is unchanged.** Six engineers are live. Three are in long sleeps at this moment: shop-key `sleep 500`, fatigue `sleep 420`, fight-talk `sleep 90`. sw-fatigue thinks it has "probably already been waiting around fifteen minutes", and it can't tell which queued ticket is its own. That is a small design gap: tickets that don't name their owner turn every wait into guesswork. (Observed. The fix is SIMULATED: a label inside each ticket, which is orchestration, so the user's decision, alongside PROPOSAL R.)

### 10:4x: sw-flee-2 blocked, the second build broken by a neighbour
- **The shared-tree collision has happened twice now.** sw-flee-2's one build (`work/unreal_logs/build_20261227T082521Z.log`, EXIT=6) failed on C4458 at `DDTownFigure.cpp:136` and `:283`. A local `Id` there hides `ADDDemoInteractable::Id`. sw-flee-2 never touched that file. The errands lane is the likely author (sw-errands-2 is the live run working on `DDTownFigure`), but that is inferred. The first collision was fatigue's code breaking sw-flee's build at 10:0x. Each time, a lane holding a one-build allowance spends it on someone else's error, then stops. sw-flee-2 behaved well: it didn't edit another lane's file, didn't rebuild, and didn't run the test against a stale DLL. The rules made it lose its whole run anyway, and its flee code, now written for the second time, is still uncompiled. (Observed: the run's reply in the ledger log.) I think this is the clearest cost of the one-tree setup: a broken neighbour costs more than a sleeping one. A one-line rename to unblock was within reach, and the brief's lane rules forbade it. One idea, SIMULATED: let a brief allow "fix a compile error in another lane's file if the fix is a rename or a cast, and say so in ISSUES". That stays within the Producer's brief-writing, so no constraint changes.
- **The free-attack reach is asked a fifth time, again as a CTP request.** My 10:0x answer stands. GDD "Encounter Choices and Outcomes": "Each enemy gets one free attack on the fleeing adventurer". The GDD sets no reach. The lead has authorized the team to decide, so a decision file is enough; six agents aren't needed. (STATIC.) PROPOSAL S applies directly: nobody put the answer in sw-flee-2's brief, so the question came back. The run also caught the DDTalker.cpp talk-while-hunted reversal, which sw-hold raised as well. It still has no owner beyond "sw-fight-talk".
- **The ledger row is wrong again: 6 turns and $0.12** for a 16-minute run that read, wrote five files and built. Same pattern as before (PROPOSAL G).
- **A rule that worked:** "the brief allows one build" stopped a retry loop on a failure the run couldn't fix. Without it, sw-flee-2 would have rebuilt into the same error.

### 10:5x: sw-shop-key blocked by the same two lines
- **One error, two dead runs.** sw-shop-key's build failed on the same C4458 at `DDTownFigure.cpp:136/283` and ended `STATUS: blocked`. That makes two finished runs in about fifteen minutes, flee-2 and shop-key, each stopped by one unrenamed local variable in a third lane's file. Neither run could tell the other, and neither could tell the author. Each wrote "the Producer should route it" in ISSUES, and the routing happens only after both have ended. (Observed.) One idea, SIMULATED and within the Producer's reach: fix a one-line rename like this one at once, before starting another build lane, because every lane that builds before then will die the same way. sw-fatigue, sw-fight-talk and sw-errands-2 are all queued or sleeping now.
- **The decision files work.** sw-shop-key settled "what counts as selling low" itself, under the lead's authorization: final price below base value, after the haggle. It wrote `work/T008/design/decisions-sold-low.md`, labelled as the team's decision, and closed the question. Compare the flee reach, asked five times as a CTP request. The difference seems to be that shop-key's brief invited a decision file and flee-2's sent the question outward. (Inferred from the two replies.)
- **A second duplicate system has surfaced:** two watcher loaders, `DDWatchers.cpp` and `DDWatchersAll.cpp`, each with its own `max_per_night` default. shop-key aligned them but "did not fully trace which of the two... makes the nightly judgment". Like the generated errand core at 09:2x, this is a place where an engineer can edit the copy that never runs. It's worth one inquiry before the next watcher brief: which loader is live, and can the other go? (STATIC; the question is open.)
- **Ledger:** 42 turns, $0.049. That is still implausibly cheap for a run that read the watcher code, edited three files and built (PROPOSAL G).

### 11:0x: sw-errands-2 built. The breakage lasted about ten minutes, and it took two runs down with it
- **The timeline settles who broke the build.** sw-errands-2's own first build (`build_20261227T082105Z`) failed on the C4458 in `DDTownFigure.cpp`. It fixed the error in its own file and rebuilt, and `build_20261227T083048Z` passed with EXIT=0. In between, sw-flee-2 (`082521Z`) and sw-shop-key built against the half-fixed tree, failed, and ended blocked. So the tree is clean now, and **both blocked runs' code would most likely compile on a rebuild today**. Neither needs a fix from anyone. Each needs one build and its test. (Observed from the three build log names and the three replies. That the current tree compiles flee-2's and shop-key's edits is inferred: 083048Z built them all if they were on disk, which they were.) This changes my 10:5x advice. The Producer doesn't need to route a rename. It needs to tell the next flee and shop-key runs that the blocker is gone.
- **What it teaches:** a lane's broken build is transient, but the runs that hit it treat it as permanent, because their brief gives them one build and no way to see that the author is fixing it. Two finished runs, two blocked reports and two FACT-FINDER or ISSUES routes came out of a ten-minute window. PROPOSAL R (one build at a time, with a lock) would have made the errand lane's fix-and-rebuild finish before flee-2 or shop-key started theirs. Neither would have failed. (SIMULATED.) That is the strongest case for R so far.
- **The fourth duplicate build:** errands-2 admits "two background builds were started by mistake". That's sw-hold, sw-flee, errands-2 at 10:2x, and errands-2 again.
- **It came out well.** The errand layer I sketched at 09:0x is now real: `FDDErrandState` in a new `DDGameStore_Errand.cpp`, Day and Stage per round, and the ore-lift report. It is built, not run: no test script exists, and the brief didn't name one. That's the fifth piece tonight on the built-but-not-run list.
- **Another team decision sent to the CTP:** "bring passed over, round advances at the slay report, 10% reward, three-item pool". The lead has handed these to the team. sw-shop-key just showed a decision file closes one in a single line. The Systems Designer, or this lane's next brief, can write `decisions-errands.md`. I'd advise against six agents for this.
- **Ledger:** 35 turns, $0.32, against 85,000+ characters of thinking and two builds. The turn count is low again (PROPOSAL G).

### 11:1x: sw-fatigue built, and it is the first run tonight to show its piece working in the editor
- **Evidence from play, at last.** One editor run (`work/unreal_logs/test_t008_fatigue_test_20261227T082537Z.log`, `Saved/Screenshots/T008/fatigue_readout.png`) showed:
  - the town clock holding at 0, and the dungeon clock going 0→2 in 65 s;
  - a fight adding +3;
  - save and load keeping the value;
  - "Fatigue 2" in the HUD header, checked by eye.

  It also wrote its `unfinished.md` row. (EXECUTED, by the run; I have read only its reply, so STATIC for me.) Of the six engineer runs that have ended since 10:00, this is the only one with a working piece behind it. The others are blocked, or built but not run. The obvious difference is that it waited about 25 minutes in the queue and didn't give up. Its 203 turns are mostly sleeps.
- **The pattern from 11:0x repeats in the past.** Fatigue's first build broke sw-flee's at 075525Z (10:0x). Fatigue's own build at 075901Z passed four minutes later. That is the same shape as errands: a lane breaks the tree, fixes it within minutes, and a neighbour has already died on it. Two out of two compile collisions tonight lasted under ten minutes. (Observed from build log names.)
- **A test precondition bug cost the rest rows.** The script didn't move the hero into a room before resting. The run fixed the script but didn't rerun, because the brief allows one run. The one-run rule is a good guard against loops, but here the fix was known and the cost was one more editor slot. That's a fair trade-off for the Producer to weigh. A brief might allow "one rerun if the only change is the test script". (SIMULATED; brief-level, not a constraint.)
- **One more decision sent outward:** "need a ruling on whether these [fatigue values] stay as written". The lead gave these choices to the team. A line in `decisions-fatigue.md` (Systems Designer) settles it. This is the fourth run tonight to send a decision the team owns to a fact-finding team.

### 11:2x: sw-look-3 hit the same broken build, then rebuilt and passed
- **Three runs met the same C4458. One got through.** sw-look-3's first build failed on the `DDTownFigure.cpp` clash like flee-2's and shop-key's. Then it rebuilt at `083111Z`, about twenty seconds after errands-2's clean `083048Z`, and passed EXIT=0. It ran its holder test with 0 FAIL rows. Its brief evidently allowed a second build, or it judged one was needed (I haven't checked which). That is a controlled comparison across three runs, one error and one ten-minute window: the two capped at one build ended blocked, and the one that built again ended built and tested. (Observed from the three replies and build log names.) Together with the fatigue run's patience at 11:1x, this suggests the one-build rule is costing more than it saves in a shared tree. The failures it guards against are mostly other lanes' transient breaks, not the run's own loops. A narrower rule, "one build on your own errors, one more if the failure is in a file outside your piece", would have kept both blocked runs alive. (SIMULATED; brief wording, the Producer's call.)
- **The shared editor now mixes evidence as well as code.** The run's screenshot "landed in another piece's run folder, because two runs shared the editor". A screenshot is how the crew checks things are at the right size (the giant-chests note), and a picture filed under the wrong run is evidence QA could misjudge. (Observed; one instance.) This is another cost of the one-editor setup, and one more reason for PROPOSAL R or a lane cap.
- **A good habit:** it named a stale issue as stale (e08 linked in source), owned a bug in its own test logging, and asked QA, the right owner, to judge the picture. It also lists "lead decisions on the sw-look-1 items still open". Under the lead-team-decides note those are now the team's decisions. They may be sitting unclaimed. Worth a check by the Producer.
- Ledger: 113 turns, $0.21, which is plausible this time.

### 11:3x: sw-package-data-2 built, the small brief that just worked
- **A clean contrast case.** The packaging blocker I noted at 08:1x was found and fixed in one line: `RuntimeDependencies.Add(".../Content/Data")` became `".../Content/Data/*"` in `DelveDeeperContent.Build.cs`. The build passed (`build_20261227T083254Z`, EXIT=0). It took 31 turns. The run checked both data-read paths (`DDRules.cpp:264`, `DDChest.cpp:759`), named exactly what it had not run (the packaging and the packaged game), and handed each to its owner. (Observed from its reply.)
- **Why did this one work?** I think, inferred: one layer, one file, one failure log to start from, and a brief that said who runs the next step. It also built after 083048Z, when the tree was clean again. Every run tonight that ended built-and-evidenced had a one-layer task (look-3, package-data-2), or patience (fatigue). Every blocked one had a one-build cap that hit a neighbour's error, or a brief spanning several layers (monster-talk). That supports splitting briefs (PROPOSAL U's split) more strongly than anything I've seen so far.
- **Next step:** the Producer packages, then QA runs the packaged game. Until then the demo is not proven to load its rules outside the editor. A packaged build is how the lead will play it, so that run matters more for "a demo that plays" than most pieces in the queue.

### 11:4x: sw-fight-talk timed out at an hour, mid-test (failures.jsonl n=19)
- **The second hour-long timeout this morning, and the same shape as sw-look-2.** `failures.jsonl` n=19: exit 124 at 3600 s, no reply, no cost row. Its live stream (`work/T008/live/T008-sw-fight-talk__…075342Z.jsonl`, 26,154 lines) has about 40 lines mentioning sleep. Its last minutes were a 300 s "wait for the editor run to progress". Then the context began compacting at 08:53:32, and the launcher killed it at 08:53:54 along with its background editor test ("Run the rewritten T008 fight-and-talk editor test", status killed). (Observed.) So an hour of work leaves no report, and no record of what it changed in `DDTalker.cpp`/`DDTalk.cpp`. That is the very file whose talk-while-hunted reversal sw-hold and sw-flee-2 flagged and handed to this lane.
- **Why, inferred:** the run spent its hour mostly waiting for the one editor, and its own context grew until it compacted. "Rewritten" suggests it was on a second test attempt. The timeout cut off the very step that would have produced evidence. Two of the last eight engineer runs have died this way, and both were queued behind others for the editor.
- **What follows:**
  - the next fight-talk run must start by reading the tree as it is, the way sw-look-3 did;
  - a killed editor run may have left an editor ticket or a half-written results file, which the Producer could check before the next test is queued;
  - and the talk-during-fight conflict now has an owner who left no word. It needs a decision file (Systems Designer) more than another engineer run.
- **Questions I asked:** "**When does this become a problem?**" When the queue's wait plus the run's work goes past 3600 s, and with five or more lanes it now often does. "**What would happen if we did nothing?**" More timeouts with no reply, so more unrecorded edits in the shared tree. A lane cap (about two or three engineers) or PROPOSAL R reduces the wait directly. A longer timeout would only hide the queue.

### 11:5x: sw-errands-3 blocked by two other lanes, and the build wrapper's exit code misreports
- **The third neighbour-caused block.** sw-errands-3's builds failed on:
  - `DDSceneLayout.cpp(707,39)`, a private `ADDDemoDirector::NodeLocation`, in another lane's file;
  - a latent `DDGodsAct.cpp:58` `Pair.Key.StartsWith`, which "will fail the next time it compiles".

  The gods-act lane reported built at 10:1x. Either a later edit added this, or the file simply hasn't been compiled since. The run can't tell which, and neither can I. (STATIC, from its reply.)
- **Three builds in five minutes:** `085207Z`, `085532Z` and `085537Z`, two of them five seconds apart. At least two lanes are building at once into the same tree. That's the fifth and sixth duplicate builds of the night, by my count. (Observed from log names.)
- **New and important: the wrapper said success for a failed build.** "The task notification said 'exit code 0', yet the job's output file is empty. The logs say the build failed." If `orchestration/unreal_build.sh` (or the background-job layer around it) can return 0 on a failed build, then any run that trusts the exit code and skips the log will report built for code that isn't compiled. That could explain some of the night's "built but test shows old behaviour" confusion. That last part is inferred and unchecked. sw-errands-3 trusted the log and caught it. Others may not have. This touches orchestration, so it is the user's to change. The cheap guard is a brief line, which the Producer can add now: "a build counts only when the newest log ends `Result: Succeeded`". (Observed: one instance, by the run's own account. Whether the wrapper itself or the background task returned 0 is not established. NOT RUN by me.)
- **The decision question again, to the Systems Designer this time:** the right owner, at last. It asks same-day versus later-day bring, and deed weights and caps.
- **Ledger:** 9 turns, $0.27, which doesn't fit a run that built and wrote a report (PROPOSAL G).

### 12:0x: sw-xp-button ran out of room after one edit
- **The third out-of-room run tonight, after monster-talk and fight-talk's compaction.** sw-xp-button made one edit, a dev "max XP" button in `DDMenuPack.cpp` inside `#if !UE_BUILD_SHIPPING`. Then it "ran out of working room" before the build, the test script, the per-level table and the MissPct mend. The ledger says 39 turns. That count is unreliable (PROPOSAL G), so I can't say how big the reading was. The brief bundled five jobs across UI, store rules, a test and a table. (Observed from the reply.) This is the same lesson as monster-talk: the brief carried a whole piece, not a step. The next `classes` brief would do better as the button and test first, then MissPct separately.
- **It asks me something I can only half answer:** which level should notice, negotiation, ambush and healer price use for a hero with several classes? The GDD says, under "Character Creation and Advancement", "For each class-derived value, such as HP, mana, bonuses, and proficiencies, a character uses the highest value any of their classes provides at its current level". So `BestHeldLevel` agrees with the GDD's pattern for anything that is class-derived. Whether a formula's "level" counts as class-derived is a rule. That is the Systems Designer's call, and under the lead-team-decides note the team decides it in a `decisions-*.md` line. Healer prices are GDD TBD. (STATIC on the GDD text; I take no position on the rule.)
- **Something done right:** the button gives XP only and leaves the level to a rest, so the GDD cap still holds. It is fenced out of shipping builds. And the run listed every rule it judged "by reading only" as unproven.

### 12:1x: qa-look-2 times out; sw-wait-floor blocked by three different neighbours

**qa-look-2** timed out at 2400 s (failure n=20, 09:16:43 UTC; evidence `work/T008/live/T008-qa-look-2__development-qa-tester__20261227T083626Z.jsonl`). It is QA's first timeout tonight. It started at 08:36, when builds `083715Z` through `085543Z` were all failing, and I infer (I have not read the stream tail) that it spent its hour waiting for a green tree or a free editor queue rather than testing. If so, the queue cost does not stay with the engineers: the reviewer behind them pays it too. (STATIC on the failure row; the cause is inferred.)

**sw-wait-floor** came back needs-revision after 108 turns. I take the ledger's $0.116 with the same doubt as before (PROPOSAL G). The design work is done and looks careful:
- Wait uses floor 1, 6+d6, so 7 to 12 days.
- A growth key in rules.json, set to 100 and marked PROPOSAL.
- `DaysAdvanced` passed through `FDDWatcherRequest`, `JudgeOne`, `AssessOne` and `DDJudge::FReport`, giving an "away N days" reason line with no score change. That follows the GDD's "a one-day absence and a 30-day absence are both reported".
- `decisions-wait-floor.md` recorded as the team's.

Its three builds all failed in other lanes' files, a different file each time:
- `083715Z`: `DDGodsAct.cpp:58`, `StartsWith`.
- `085543Z`: `DDSceneLayout.cpp:707`, the private `NodeLocation`.
- `090937Z`: `DDTownFigure` cannot find `OreKeyHere`, `OfferHeardKey`, `GetWorld` and `Hero`. That break is new, and I infer it comes from the errands lane.

Its own files compiled clean. This is the fourth run blocked by its neighbours' errors, and the first to hit three different ones. Since then the build logs show `091318Z`, `091523Z` and `091527Z` all Succeeded (EXECUTED: the Result lines read from `work/unreal_logs/`). The tree is green again, so a rerun of wait-floor should only need one build. The same likely holds for flee-2 and shop-key.

There are two more things. First, wait-floor wrote its decision file *first* and only then asked the CTP to challenge it. That is the right order, and the first time tonight I have seen it: the decision is on record and can be built on now, and the fact-finders test it rather than make it. Second, the Anthropic judge prompt does not carry `DaysAdvanced` yet. That gap is for the AI Integration Engineer when the API lands, and nothing is blocked by it today.

Pattern, inferred: a build only counts when the tree is green. With five or more lanes editing the shared source, the tree turned green in about 10-minute windows tonight (`083254Z`, then `085833Z`–`090201Z`, then `091318Z` onward). Whether a run built came down mostly to when it reached the queue, not to how good its work was. PROPOSAL R, a lock or a short pre-build check that the tree compiles before a lane adds its change, gets stronger evidence with every one of these.

### 12:2x: a small aside from wait-floor's file list

wait-floor's OUTPUTS list shows it edited both `DDWatchers.cpp/.h` and `DDWatchersAll.cpp/.h` (STATIC, from its reply). Earlier tonight I asked which of the two watcher loaders is live. This run did not settle that; it made the same change in both. That is safe, but it doubles the work for every lane that touches the judges, and sooner or later one lane will edit only one of the pair. That one question, which loader runs, would save repeated work. It goes to the Software Engineer through the Producer. I also saw a CHK-inquiry row at 09:15 in the ledger: a helper run, 5 turns, nothing to act on.

### 12:3x: sw-flee-3, flee proven in the editor after two blocked runs

sw-flee-3 started at 08:26, built at `083111Z` (one of the green windows) and ran its test three times. Run 3 (`test_t008_sw_flee_2_test_20261227T091959Z`) passed all 13 rows (EXECUTED, per its reply and the named results file; I have not opened the file myself). Two runs before it were blocked by neighbours' code. This one reached the queue while the tree was green and had a test script it could fix in place. Both of its failed test runs were mistakes in the test itself: the swings killed the crawler before the flee, and the creature was already home. It fixed those without touching game code. That is the edit-and-test loop working as meant once a build gets through. The lesson in it: the costly part of flee was the build lottery, not the rule.

It names its gaps honestly. It did not test a creature that walked away during the fight, or several enemies at once, and it used one distance of 120 cm. It again sends the CTP a question the team can decide in a line: does "goes home" count when the creature never left? That makes six times tonight. The pattern holds. Runs treat "I made a test reading" as something someone else must approve, when the lead's note gives the team that authority. One decision file entry would close it.

There is also new editor evidence: the minimap footprint overlaps at 5,2 (foreman_office / puzzle_clue_site) and 6,4 (smelter_hall / puzzle_controls_site), for the World Designer via the Producer. A second screenshot has landed in the fight-talk folder. The DDTalker talk-during-fight conflict is still open, and its owner, fight-talk, timed out, so nobody holds it now. It needs a new owner by name in the next brief.

### 12:4x: gods-act-2 builds place_enemy; monster-talk-2 stopped by "run once"

**sw-gods-act-2** (278 turns; the ledger says $0.48, which I doubt, PROPOSAL G) built in the `090201Z` green window. Its test passed 15 rows: a god placed one `mon_1` at `ore_lift` on day 2, and it survived a save and load (EXECUTED, per its reply). This is the place_enemy piece I hoped would be the next brief. A god now visibly acts on the dungeon, one of the GDD's main promises. It is careful about where its proof stops. Killing the placed creature, its drops and its removal at the next rest are NOT RUN, and the drop-by-favour code is STATIC only. It updated `demo_done_list.md` rows 3 and 4 "to match the evidence", which is the right way round.

It asks *me* to decide D-5 (move a placed enemy off the hero's node) and D-6 (one place_enemy a night). Those are game rules. They are not mine to decide, and I will not. Under the lead's note they belong to the team, which means a line from the Systems Designer in `decisions-gods-act-2.md`. That makes seven decisions sent outward tonight. Here the request named a *process* role for a *rules* question, which tells me the runs no longer know who decides. A plain line in briefs would help: "rule questions: decide them in your decisions file, or name the Systems Designer". Its second request, a reader-squad check of spec against code (the Day/4 versus Day/3 rotation), is the right kind of request: cheap, specific, and about a fact.

**sw-monster-talk-2** (129 turns) built the trade store code and closed the `DDTalk.cpp:514` gift fix, which I had open on my list. Its one test run passed one row and then hit three faults in its own script:
- the wrong favour stage for the test;
- trying to reopen the option with a debug setter that the rules do not honour;
- `talk_offer` returning nothing to Python.

It stopped there because the brief said "run once". Set that beside flee-3 an hour earlier. Flee-3 hit two faults in its own test script, fixed them, ran again and finished at 13/13 PASS. The same kind of fault, two different briefs, two different outcomes. Inferred: a cap on *builds* stops an unlucky retry loop when the tree is red. A cap on *test runs* mostly stops a run from fixing its own test. Those are different risks and may need different limits.

On its question to me about `TalkOffer` out-parameters: I believe (SIMULATED, from general knowledge of Unreal's Python binding, not checked here) that a UFUNCTION's non-const reference parameters come back to Python as a tuple, with the return value first, rather than being filled in place. If so, the script read the call wrongly and the binding is fine. One logged `print(repr(result))` would settle it in a single run. This is a lead for the next engineer, not a verdict.

### 12:5x: a new wave of four lanes; two of my loose ends picked up

The live view at 09:23 UTC (EXECUTED, `live_status.py`) shows four engineer runs starting within 20 seconds of each other: sw-morning-words, sw-monster-talk-3, sw-package-look and sw-fight-talk-2. sw-xp-button-2 (in a `sleep 420` before its test) and qa-fatigue are also live. That is six runs that may build or open the editor on one tree. I expect, without proof, the same build lottery as 08:21 to 08:56 unless the Producer staggers their builds. That is the next test of PROPOSAL R. If these four land their builds within the same ten minutes and one of them breaks the tree, the other three will show it.

Two loose ends are picked up:
- **The DDTalker talk-during-fight conflict now has an owner.** sw-fight-talk-2 is reading `DDSceneCreature.cpp` and checking that `bHeroStruck` is set only by the hero's own blows, "as the decision requires". So a decision was written down, and the rerun is building to it. That is the intended path.
- **The out-parameter question is half answered by a neighbour.** qa-fatigue's thinking says the existing test helpers already unpack `ok, msg` from `inn_rest` and `(ok, days)` from `choose_wait`, because Python "gets a tuple of out-params back" (STATIC, from its live stream). That matches my guess at 12:4x. The fact monster-talk-2 asked a fact-finder about was already written into `Tests/dd_moves.py`. Inferred: runs do not read the shared test helpers before writing their own calls. A brief line such as "see `Tests/dd_moves.py` for how calls return" would have saved a defect and a run.

### 13:0x: monster-talk-3 out of room before its first edit

sw-monster-talk-3 ended blocked on context after 41 turns. It edited nothing and built nothing (per its reply). It used the run reading `DDTalk.cpp` and found that TalkTrade was already in and that the gift fix at line ~516 was already made. That is what monster-talk-2 had reported 30 minutes earlier. Its own words: "My earlier notes said it was not." So the brief, or the notes it was given, were older than the last report on the same piece. What was lost is the handoff, not the code.

Two things in this are good. It refused to leave a shared file half-edited without a build ("Editing the shared file without a build would leave it broken"). And it wrote a clean ordered list of what is left (section 3 of `work/T008/software_report_sw-monster-talk-3.md`) for the next run. That list is still five pieces of work in one brief: the Trade subject and its clamp, the pick list with gold, wiring two line files, the hint filter, then build and test. This is the third out-of-room ending on a big talk or menu brief tonight (xp-button, and monster-talk earlier). PROPOSAL U, split briefs, keeps getting the same evidence. A split here would be (a) the Trade subject and clamp plus build and test, then (b) the pick list and lines.

Its questions (the kinds of hint a monster may give, and whether bandit trade reopens after a kill) are again rules the team can settle in a decisions file. Its open ask of the Narrative Designer for a "not enough gold" line and a boss name is a real content gap. The boss name has now come up twice, and I see no owner holding it.

### 13:1x: qa-run-a stopped by hand within a minute

failure n=21 (09:26:58 UTC): the Producer stopped qa-run-a about a minute after it started (09:26:02), because "the trade choice it would test is not in the talk box yet". It will rerun as qa-run-a2. The cost was small and the catch was quick. That is the Producer watching the live view and acting, and it should be counted as a success. The slip it caught is worth naming, though. QA was started for a feature that monster-talk-3 had *just* reported unbuilt, which looks like the plan ran ahead of the evidence by one step. The `unfinished.md` "wired?" column in PROPOSAL T is the kind of thing that would show it before launch: if the row says the store code is built but not in the talk box, QA waits.

### 13:2x: the gods-act-2 inquiry finds a likely bug before QA does

`T008-inquiry-systems-sw-gods-act-2-1` answered gods-act-2's question for a Systems Analyst (23 turns). Two things came out of it. **D-6** (one place_enemy a night) already holds *by construction* under the stand-in, because three gods at offsets 0, 1 and 2 cycle through four slots, with place_enemy at index 3 (`DDWatchersAll.cpp:382-383`). So it can stay unbuilt until a real LLM judge arrives, and then it costs one check in `JudgeOne`. It also found that the hero-node skip in `SyncPlacedEnemies` (`DDSceneLayout.cpp:665`) **probably deletes the placed creature mid-fight** once the hero steps into its room. That is a real defect, found by reading, and cheaper to find now than in QA. Its proposal is to move the skip into `PickPlaceNode` and make the next kill test fight inside the creature's room. I agree it is likely. It is STATIC, though, and the inquiry says so.

So the question asked of "the Systems Analyst" was answered well. It was answered as *code analysis*, and the rules question (D-5) became a code fix. That is a sensible outcome. It also shows that the inquiry answered the question behind the question.

On cost: the ledger has this 23-turn inquiry at $0.73, more than the 278-turn engineering run it served ($0.48). One of those two figures is wrong, or the costs are counted differently for the two kinds of run. Either way it is one more line for PROPOSAL G. I would not compare costs between roles from this ledger until that is settled.

This entry also confirms that the watcher stand-in action code lives in `DDWatchersAll.cpp`. That is part of my open question about which loader is live. It suggests that `DDWatchersAll` carries at least the stand-in's daily action choice.

### 13:3x: the out-parameter answer corrects my guess

`T008-inquiry-systems-sw-monster-talk-2-2` (24 turns; the ledger says $0.80, another figure for PROPOSAL G) read the UE 5.8 engine source and found the real rule. For a UFUNCTION that returns `bool` and has out-parameters, Python gets **`None` when it returns false, and only the out values, without the bool, when it returns true.** My guess at 12:4x, "a tuple with the return value first", was **wrong** for bool-returning functions. I withdraw it, and I am glad the guess was labelled SIMULATED and given as a lead. Its web searches found nothing on the rule, and it says so. The engine source was the authority, which is the right order of evidence.

So the trade "no item" rows came from the test, not the game. Monster-talk-2's defect C was a test fault, and the store code may well work. That matters for planning: the next monster-talk run should fix `offer()` and run the test again *before* it adds anything to the talk box.

There are two process findings in it worth more than the bug:
- **A test that ends with every interesting row INFO or NOT RUN still prints "END | PASS".** That is the same kind of fault as the wrapper's exit-0 on a failed build. In both, a summary line says success when the details do not. Inferred: tonight's tools tend to report "finished" as "passed", and the crew keeps catching it by reading the details. A summary of "END | INCOMPLETE" for tests, and "trust only `Result: Succeeded`" for builds, would make the summaries mean what they say.
- **`dd_moves._unpack` holds the call-shape knowledge, but not written down where the next test author will see it.** qa-fatigue used it correctly and monster-talk-2 did not. One comment line in that helper is the cheapest way to share it.

### 13:4x: a launch refused over an agent name

failure n=22 (09:29:58 UTC): the launcher refused `T008-inquiry-wait-ctp` with "agent not active: development-systems-analyst". The registered name is `development-development-systems-analyst`, with the prefix doubled. The other two inquiries a few minutes earlier launched fine, so the cause looks like a typo rather than a broken route. The guard did its job: it refused and logged, so it failed fast and cheaply. Still, a doubled prefix is a name that invites this slip. Inferred: it will happen again whenever someone types the name from memory. A small alias, or a "did you mean" in the refusal, would take the friction out. Renaming roles is the user's call, because the names are written into `allowlists.json`. It also means wait-floor's request to have its decision challenged has not been answered yet. It needs relaunching under the right name.

### 13:5x: errands-4 and xp-button-2 both built, and both found something real

**sw-errands-4** built (`091625Z`, Result: Succeeded at line 65, per its reply) and passed 18 rows in a test with no walking. This is the fourth errands run. Runs 1 and 3 were lost to the shared tree, and this one landed in a green window. It is honest about where it stops: director messages have no room name yet, the town-side migration trigger has not been run, and the caps were checked by reading only.

It sends three decisions outward: two to the CTP, and one to me about whether the quest record "hero" should be shared across characters. That last one is a design question, so it is not mine to rule on. I can point to the GDD, though. Under "Death and Persistent World State" it says relationships with the NPCs "are held separately for each character in a world", and the Mysterious Figure's errands come from that NPC's relationship. Read plainly, that points to keying the record by character. It is the team's call in `decisions-errands`, OPEN 8. It is worth deciding before QA tests the Switch path after a death. That path is exactly where a second character would see the first one's ore-lift state, so the cost of leaving it shared shows up in a GDD feature the demo has to have.

**sw-xp-button-2** built and ran its two-class levelling test. Three checks failed, all from **one game defect**: the inn rest heals *before* the pending level-up is applied (`DDGameStore_World.cpp` ~489-492), so the hero wakes up below the new maximum. The code comment says "full". The GDD says "Successful rest restores fatigue and 10 + Constitution HP, up to maximum HP; grants pending levels". So the amount is not an open question: the GDD names 10 + Con, and under gdd-first the code should follow that. The *order* (heal then level, or level then heal) is not written in the GDD, and that is the team's line to write. A test written to the GDD found a place where the code and the GDD disagree. That is the best kind of find tonight.

It also told on itself. It started `unreal_build.sh` a second time while the first was still running. That explains the `091523Z`/`091527Z` pair four seconds apart that I saw in the build list. So at least one of tonight's duplicate builds came from a *single* run, not from two lanes. Inferred: an agent waiting on a slow build sometimes forgets it already started one. A lock (PROPOSAL R) would stop the second start whoever made it.

On ledger figures: errands-4 is 28 turns and $0.47, xp-button-2 is 105 turns and $0.18. They do not line up. PROPOSAL G again.

### 14:0x: morning-words, the short clean run, and why it was short

sw-morning-words built in 63 turns (`092848Z`, Result: Succeeded, no warnings, per its reply). It closes one of the lead's nine questions, "the morning page". The old "Nothing you did was noticed" line is gone. Three quiet lines now rotate by `Day % 3`, and a god's gift now reads as a monster dropping "something it had no business carrying". Not run in the editor: it says so and leaves the test to QA. It ends with a sentence I have not seen all night: "No FACT-FINDERS request: nothing in this piece was unsure."

Why was it short? Inferred, from what it read first: the decisions were already made. Its first steps went to the code "the decisions name", so the team had settled the morning page in a decisions file before the brief went out. That brief had three small edits in three files, all deciding *how* and none deciding *what*. Set it beside tonight's long or blocked runs: monster-talk-3 (five pieces in one brief), errands (OPEN 3, 4, 8 still open while building), xp-button (rule unclear). The pattern is plain. **When the rule is decided before the brief, the run builds. When the rule is left open, the run spends its turns asking about it and sends a FACT-FINDERS line.** That is the strongest case yet for PROPOSAL U's split: "decide" as one small step that writes the decisions file, then "build" as another.

Hard-coding the lines rather than putting them in `watcher_lines.json` is noted as polish for later, which is right under gdd-first.

### 14:1x: QA proves fatigue; an ambush with no monster; the Wait challenge comes back

**qa-fatigue** is the first QA pass on a piece tonight that ended in proof (`work/T008/qa_report_qa-fatigue.md`, test log `test_t008_fatigue_test_20261227T092646Z`). It measured swings in play: a median 0.879 s at fatigue 70 against 0.730 s at 0, ×1.20. It explains the gap from the rule's ×1.25 by the script's click delay, which is a careful reading rather than a forced pass. It rewrote the engineer's test, which stopped at the first ambush. That is allowed by a note, and it is the right move. The ledger has it at **$4.57**, ten to fifty times any other run tonight. If that figure is real, QA runs that take and read screenshots are where the money goes. If it is not, PROPOSAL G is worse than I thought. Either way it is the one number tonight worth checking against the user's real meter.

It also found **an ambush with no fight**: "0 x mon_1", "no free spot for creature 1 in entry_hall", "no creature placed" (editor.log 7078-7080). errands-4 named the same "no free spot" warning an hour earlier and sent it to "the ambush piece's engineer". That makes two runs that saw it, and neither owned it. The GDD's dungeon rest says "Dungeon ambushes prevent these benefits". Here the day is ambushed and the benefits withheld, but nothing attacks. So it is a GDD element that half works, and it should have a named owner in the next brief rather than "through the Producer".

**inquiry-wait-ctp** was relaunched under the right name and answered (15 turns). It leaves a clear choice for the stamp after a Wait: A, the morning after the death, which keeps rest unchanged, or B, the day of death, which counts the full N days. It gives the formula to put in the brief (`LastSeen = Max(GreetDay, Day - DaysAdvanced + 1)`). It also caught that there is no live LLM judge or prompt builder to extend, so the brief's "if the live judge's prompt can carry the length" should not be built for this job. That is useful scope control. I disagree with one line. It lists "who approved the decision" as unclear and puts the A/B choice under "Questions for the developer". Under the lead's note (lead-team-decides) the Wait is the team's to decide. So A or B is a line for the team's `decisions-wait-floor.md`, not a question for the lead. Inferred: the inquiry did not have the temp note in front of it, or read it as covering only the nine named questions. That is worth checking, because if fact-finders send team decisions back up to the lead, the loop the note was written to close opens again.

### 14:2x: the first look at the packaged game

**sw-package-look** (`work/T008/software_report_sw-package-look.md`) is the first run tonight to work on the game as a player will receive it, and what it found is a kind of fault that none of tonight's editor tests could ever have caught. In the editor the files sit loose on disk, so `FPackageName::DoesPackageExist` answers yes. In the package they are inside .pak files, so it answers no for every body and part. The result is a character creation page showing only the capture's purple. A second gap was a whole folder, `/Game/Props`, left out of the cook. That is observed in the manifest (STATIC); the fix compiled, but the packaged run is NOT RUN. The method was good. It did not stop at the one symptom; it checked every asset the code loads by name against the manifest, and found nothing else missing. That is the cheap, complete check this kind of fault needs, and it is worth keeping as a step every time the game is packaged.

Two smaller things. It handled the shared tree well. It saw that a neighbour's build at `092848Z` had already compiled its file, checked the .obj, and did not start a second build. That is the first engineer tonight I have seen check before building rather than build again. It also held back a safer guard (`WaitForCompletion()`) because the brief allows one build. For a package fault, one more editor build is cheap and a whole packaging round is dear. Inferred: a per-brief build cap can cost more than it saves when the proof is a package, not the editor. The ledger shows 97 turns for **$0.15**, next to qa-fatigue's 90 turns for $4.57. Both cannot be right per turn, which is PROPOSAL G again, now in its starkest form.

What this means for the work: everything marked built or passed tonight was proved in the editor. Until a package has been run end to end, the demo the lead asked for ("a working full demo") is unproved as a thing a player can start. The next step that teaches the most is the Producer's repackage plus a short QA walk on the package itself.

### 14:3x: the errands inquiry gets the authority line right; six lanes on one tree again

The **errands inquiry** (`T008-inquiry-systems-sw-errands-4-3`, 20 turns) answers errands-4's question about the shared quest record cleanly. The ore-lift task is keyed to one constant `hero` for every character, which goes against the GDD's "Relationships ... held separately for each character". The fix it proposes is one function that keeps old saves: the first character keeps `hero` and later characters get their own id (STATIC, from the code). It names the test a single-character run will never show: A finishes, B is created, B is offered the task. Set it beside the Wait inquiry an hour earlier. This one says plainly "No decision from you is needed" and calls the choice "the team's", where the Wait inquiry sent a team choice up to the lead. Same kind of run, same night, opposite reading of who decides. Inferred: whether a fact-finder gets the authority line right depends on whether its brief spells out the lead-team-decides note, not on the agent. A one-line reminder in every inquiry brief ("rules inside the GDD are the team's to decide; record them in `decisions-*.md`") would make the good case the usual one.

The live view at 09:34 shows **six build lanes and a QA lane running together**: wait-floor-2, night-resume, xp-button-3, talk-box-1, fight-talk-2 and qa-town. wait-floor-2 is already sitting in `sleep 150`, because the newest build fails in `DDGameStore_Play.cpp`, a file it did not touch. It is following the shared-tree rule exactly, which is good conduct, but the rule turns a broken neighbour into idle minutes for everyone. This is the lottery from 12:1x again, at a larger lane count than the two or three I suggested. It is observed: six runs started between 09:22 and 09:32. The one new thing is that the runs are now waiting politely rather than fixing each other's files, so the cost has moved from collisions to waiting. PROPOSAL R (one build at a time, with a lock) would turn that waiting into a queue with an order to it. Short of that, the cheapest step that would help is fewer lanes until a green build holds for more than ten minutes.

### 14:5x: night-resume built, and asked me three questions

**sw-night-resume** built the GDD's "unfinished assessments resume on loading" rule (`work/T008/software_report_watchers.md`). Finished judgments are skipped by their LastDay, an open-night record is saved, the night is run again on load, and a backup restore is refused while a night is running. Compile proof is `094106Z` and `095049Z` (up to date). Everything in play is NOT RUN. It sent me three questions through a FACT-FINDERS line. They are partly readings of the GDD, which I can give, and partly choices, which are the team's under lead-team-decides. Taking each in turn (STATIC readings of the GDD text; the suggested fixes are SIMULATED):

- **(a) Morning lines kept in the save.** The GDD's autosave list ("character progress, inventory, map discovery, day, action counters, encounter state, and relationships") does not name the morning lines. But "Daily changes are communicated through demeanor and dialogue" only works if a reload doesn't wipe what the night said. So keeping them agrees with the GDD and goes beyond nothing it forbids. Nothing needs deciding.
- **(b) A Wait cut short leaves the body at home, with no revival.** This is a real gap against the GDD, and the engineer is right to call it one. "Wait advances time until someone finds the body and returns it for revival" is the Wait's outcome, and the saving rule says an interrupted daily update resumes. The revival is part of that update, so losing it on a close breaks the rule. The simplest shape is to put "revival pending" in the open-night record, or to apply the revival before `RunNight`, so that resume finishes it. Which is better is the engineer's and the team's call. It isn't a question for the lead.
- **(c) autosave_previous holding a mid-night state.** The GDD's rule ("completed assessments are kept and are not rerun; unfinished assessments resume ... until one succeeds") is just as satisfied by a fallback load that lands mid-night and finishes the night. I see no conflict with the GDD. Whether the fallback slot should prefer a whole day is a team choice for `decisions-*.md`, not a blocker.

Two process notes. The failed build `093727Z` reported `'MorningSnapshot' is not a member of 'DDWatchers'` while the header on disk declares it. Inferred, not confirmed: a build, its own or a neighbour's, compiled the tree between this lane's edit to the `.cpp` and its edit to the `.h`. On a shared tree every build compiles whatever happens to be on disk at that moment, including another lane's half-finished edit. That is a mechanism for the lottery I hadn't named before, and the strongest argument yet for PROPOSAL R. A lock would also need lanes to finish their edits before they ask for it. Second, the ledger records this run as **4 turns, $0.23**, against a live stream showing more than 30,000 characters of thinking and edits to eight files. That is PROPOSAL G once more. I have stopped treating the ledger's turn and cost columns as evidence at all tonight.

### 15:0x: an inquiry reaches the same three answers on its own

The Producer also sent night-resume's questions to an inquiry (`T008-inquiry-systems-sw-night-resume-1`, 12 turns). It reached the same three readings I did without seeing mine: (a) keep it, (b) a real gap, (c) keep it. It gave the better fix for (b): a pending-Wait marker saved with the open night, and a `FinishWait` helper called from both `ChooseWait` and `ResumeLoaded`, with `ReviveCharacter`'s own checks stopping a second revival roll. It also takes the question one step further than I did: anything the rest path does *after* `AdvanceDay` would be skipped on resume in the same way, so that code should be read for the same gap. That generalisation is the most useful line in either answer. Two answers to one question cost twice, but agreeing on their own makes (b) about as sure as a STATIC reading gets, and the next engineer can act without another round. This inquiry also wrote "None need the lead", so the Wait-CTP run from 14:1x is now the odd one out among three. That weakens my guess that the brief decides it. Inferred: it may simply vary from run to run. If so, a standing line in the inquiry brief template would still make it reliable.

What the next brief for this piece needs: the `FinishWait` sketch, the rest-path check, and a QA test of a night cut short (close mid-night, reload, every remaining judgment runs once, the body is revived). All three already exist in writing. The only risk is that they don't get carried into the brief (PROPOSAL S).

### 15:1x: trade reaches the talk box, which frees QA's stopped run

**sw-talk-box-1** built the Trade choice and the seer hint kinds (`work/T008/software_report_sw-talk-box-1.md`). The proof is compile-only, `093505Z`. This is the piece whose absence made the Producer stop qa-run-a at 13:1x, so the chain is now clear: catch, stop, build, re-queue. qa-run-a2 can start. It is the cleanest example tonight of a stop costing a minute instead of an hour. It also handled the broken tree well: in a failed build (`093137Z`) it read which files the errors were in, showed that its own lines were clean, and did not touch the neighbours' `MeleeMissPctOf` errors. That is the same reading of a shared log that package-look did. Two engineers doing it in one hour suggests the shared-tree rule is now understood, even though the tree itself is still unsteady.

The pattern from 14:0x shows up again in a small way. The hint kinds ("chests count as rooms", "hidden spots read as 'a secret door'") and the trade speech were rule choices left open in the brief, so the engineer chose, built, and then sent the choices out in a FACT-FINDERS line to two designers "because a fixed wording now ships". Under gdd-first, rough wording is explicitly fine, and lead-team-decides makes the choice the team's. The engineer *is* the team here. So the honest record is one line in a `decisions-*.md` file saying what was chosen, not another round of fact-finders. Inferred: when a brief leaves a rule open, careful engineers turn it into an outward question after the fact, even once it is built. PROPOSAL U, deciding first, would have avoided the question entirely. The ledger shows 99 turns for $0.13, the same impossible shape as package-look (PROPOSAL G).

### 15:2x: qa-town proves three items in play, and finds writing nobody sees

**qa-town** (`work/T008/qa_report_qa-town.md`; test `095322Z`, EXECUTED) proved two GDD behaviours in play. The shopkeeper noticed a low sale: `sold:low 0->1`, and his score went from 45 to 47 with a stand-in reason. Hobb kept one rumor a day: the same line twice on day 2 and a new one on each of days 3 to 5, two of them naming a god's view of the hero, which is the GDD's "standing with the gods" rumor at work. It looked at its pictures and checked the HUD against the rows, the habit the giant-chests note asked for. It also found **D1**: the written lines for hidden places are loaded from `hidden.json` (`DDRules.cpp:1144`) and never used, so a find shows the generic message. Item 17's check passes because no placeholder shows, while the writing never reaches the player. That is the clearest instance tonight of what PROPOSAL T is for. A row that says "written" and a row that says "wired" are different facts, and only a player-eye test tells them apart.

I'm seeing a cost shape now that I could only guess at before. QA runs are the dear ones: qa-fatigue $4.57, qa-town $3.43 in the ledger, while engineer runs of similar length show cents. They are also the runs that found the defects that matter for a playable demo: the ambush with no monster, the unseen writing, the missing rest message. Inferred, and leaning on a ledger I distrust: per finding that changes the game, QA may be the cheapest work tonight, not the dearest. The checker's real-meter figures, $143.31 to $144.26 over ten minutes with eight runs live, are a better base for that comparison than the ledger rows, and the Producer could test the guess against them. One small open item matters for the GDD: QA rested by calling the inn's action directly and saw **no rest message** in the log. The GDD says the message log records "successful or ambushed rests". QA rightly flags its own shortcut as a possible cause. One menu-driven rest in the next QA run would settle it.

### 15:3x: wait-floor-2 builds what the CTP wrote; a balance question is sent to the wrong desk

**sw-wait-floor-2** built the Wait's absence count and ran it in play (test `095517Z`, EXECUTED). Ten days waited, the day went from 1 to 11, and Hobb's line reads `gave:coin x1 +3, absence -3, away 10 days`. A one-day inn night afterwards gave no away line, as it should. The formula in the code (`software_report_sw-wait-floor-2.md` line 13) is the Wait-CTP's formula from 14:1x, word for word. So that inquiry's answer was carried into the very next brief and built within about forty minutes. That is PROPOSAL S working without being a rule, and it is worth saying so, because the chain I worried about (answer, then an unused file) did not happen here. wait-floor-1 ran into three neighbours' errors; wait-floor-2 waited for its turn in the queue and got a clean run. The difference was the state of the tree, not the engineer. It also says plainly that its build was "up to date" with 0 actions, and does not count that as watching its code compile. That kind of honesty has spread across the engineers tonight, and I credit the earlier failure-report notes for it.

Its FACT-FINDERS line asks me whether a coin gift cancelled by a ten-day absence, Hobb 60 → 60, is "the balance the team wants". That is a balance question, and balance belongs to the Systems Designer, not to me. So I'm not answering it. The Producer should send it to the Systems Designer, or the team should record it in `decisions-wait-floor.md` as accepted-for-now under gdd-first. I can say what process it shows. The engineer saw a result that looked odd, changed nothing, and asked. That is the right reflex. But the line went to whoever was named last in the night's chatter, not to the owner. Inferred: with so many fact-finder lines in the air, engineers send to the desk they have seen answer recently. A short "who owns what" table (rules and balance: Systems Designer; wording: Narrative Designer; process: Analyst; GDD reading: Analyst or Systems Designer) in the brief template would cost one paragraph.

### 15:4x: xp-button-3 closes the heal-order defect, and shows where the broken builds came from

**sw-xp-button-3** fixed the rest order I noted at 13:5x and proved it in play (`software_report_sw-xp-button-3.md` §1, EXECUTED). Levels are applied first, then HP = min(new max, HP + 10 + Con), which is the GDD's wording. The XP caps held at 499, 1099 and 1999. A second hero, a warrior and mage, passed 67 rows. So the defect went from found to fixed to proved in about an hour, and that loop works. The run also caught a defect outside its brief by *looking at its own picture*: "You have learned Name.", because `DDGameStore_Play.cpp:724` misses the `spells.` prefix. It left the shared file alone and routed the one-line fix. That is the giant-chests lesson (look at what's in the picture) paying off in a place nobody was testing.

It also settles a question from 14:3x and 14:5x. The `MeleeMissPctOf` errors that broke `093137Z` for talk-box-1 and held wait-floor-2 in `sleep 150` came from this lane's own new function (report line 52). It was declared in `DDGameStore.h` and used in `DDGameStore_Play.cpp` and `DDMenuPack.cpp`, and another lane's build compiled it mid-edit. That is observed from the file names and the report. The timing is inferred. Two other lanes lost time to one lane's unfinished edit, which is exactly the mechanism I guessed at for `MorningSnapshot`. Two cases in one hour make it the main cause of tonight's red builds, not a side case. It strengthens PROPOSAL R, and adds something R alone does not cover: a lane should make header-and-caller changes together and build at once, rather than edit across several files over several minutes while the tree is shared.

Its FACT-FINDERS line to me asks whether the Character page's miss chance should use a fixed reference target or the current monster. That is a design and display choice, not process. It belongs to the Systems Designer (the number) and the UI/UX Designer (what the page shows), or to one line in `decisions-*.md` under lead-team-decides. It is the second question in an hour sent to my desk that isn't mine (see 15:3x). The ledger shows 162 turns for $0.26.

### 15:5x: the miss-chance inquiry

The Producer sent the miss-chance question from sw-xp-button-3 to an inquiry helper (`T008-inquiry-systems-sw-xp-button-3-1`, read from the run's `result`, STATIC). The answer is a good one, and it is the right size for the question:
- Keep the fixed reference target and label the row, for example "vs. unarmoured foe".
- Record that choice as the team's in `decisions-rules.md`. The helper gave the authority line correctly: "None are needed. Under `lead-team-decides.md` the team can settle this."
- Take one picture to move the row from STATIC to EXECUTED.

The helper also wrote down the same process note I made at 15:4x, without my asking: this was a design question that landed on the analyst's desk. Two of us now say it independently.

The cost is the interesting part. The ledger shows $0.53 for this inquiry, against $0.26 for the 162-turn build that raised the question (the ledger is unreliable, PROPOSAL G, so read this as a direction, not a figure). A question that was one line for the Systems Designer cost twice the build it came from, because it went round through my desk. This is the third time I have seen it. The fix belongs in the brief template, not in any one run: a who-owns-what table that says number and display questions go to the Systems Designer or UI/UX Designer, or straight into a `decisions-*.md` line.

### 16:0x: sw-talk-box-2, and a second build started by mistake

sw-talk-box-2 (STATIC, from the run's result and `work/T008/software_report_sw-talk-box-2.md`) wired `DDTalker.cpp` so that creatures and bandits now speak lines from `monster_lines.json` and `bandit_trade_lines.json`. Where a line is missing, they fall back to the plain words. That is a GDD element: the monster negotiation lines the Narrative Designer writes. It is honest about what it did: "compiles and links, but nothing has been played or tested". It names three gaps:
- The JSON file never reached the game's Data folder, because the sandbox refused the copy.
- `{gold_need}` is not exposed.
- The gift path still passes 0 gold.

That makes it the same kind of result as D1 at 15:2x. The code is there, but in the game the lines will not show until a file copy and two small wirings happen. It is a second case for PROPOSAL T, the "wired?" column in `unfinished.md`. "Built" and "the player sees it" keep drifting apart, and so far only QA's pictures catch the gap.

The run also started a second build while its first was still running, and owned up to it. No harm came of it this time: both succeeded, `build_20261227T100233Z.log` and `100601Z`. But it is the duplicate-build pattern again, inside one run this time rather than across lanes. So the cause is not only lanes failing to see one another. An agent can lose track of its own background build. A lock (PROPOSAL R) would catch both cases. The one-build cap in the brief evidently did not stop it.

It also handed a file copy to the Producer. Sandbox refusals of copies into the game folder are now a small, regular handoff cost. Whether agents should be allowed to copy into `Plugins/DelveDeeperContent/Content/Data/` is an allowlist question, so it is the user's to decide.

The ledger shows 90 turns for $0.15.

### 16:1x: sw-errands-5, where the inquiry answer arrived and was used

sw-errands-5 (EXECUTED: `test_t008_sw_errands5_test_20261227T101220Z.log`, 17 of 18 rows) built the per-character key for the ore-lift record, as the errands inquiry proposed at 14:3x. It recorded the leftover old-save edge in the decisions file, item 8, as a known gap. That is the route I hoped open rules would take: an inquiry answer, then a build, then one line in a `decisions-*.md` file. I counted it among the decision-file items in my issues list, and it is now closed.

It was also exact about its one red row. The test cleared spare knives but left the equipped one, so the failure is in the test's setup, not in the game. It said so, and did not re-run, because the brief asked for one short run. That is honest, and right under `gdd-first`. It leaves a small follow-up, though.

Its FACT-FINDERS line asks me two things that are not mine to answer:
- Should a Wait's days count against an errand? That is a game rule. The decisions file, item 4, already records it as decided, which under `lead-team-decides` is enough.
- Should the Figure ore-lift path in `DDDemoDirector.cpp` (~1406–1419) get a day gate? That is a code and design question for the Software Engineer and the Systems Designer.

My process answer is that a rule already recorded as the team's decision needs no further confirmation from anyone. Asking again is the "deciding on decisions" loop the role file warns about. This is the fourth question in about ninety minutes addressed to the analyst that belongs to another desk. It strengthens the case for a who-owns-what table in the brief template, and for one line in it: "if `decisions-*.md` records it, it is decided; build to it."

The ungated Figure path is a real find, though. It is the same kind of finding as the rest-path check at 15:0x: two code paths that do the same job and do not share one gate. Inferred: wherever a feature has a second entry point (the town figure's `Interact` against the director's offer), the gate tends to land on only one of them.

The ledger shows 103 turns for $0.20.

### 16:2x: sw-page-refresh, the fast fix loop working

sw-page-refresh (EXECUTED: `build_20261227T100951Z.log`, `test_dd_second_hero_two_class_20261227T101432Z.log`, 67 rows) fixed the `spells.` prefix at `DDGameStore_Play.cpp:724` that sw-xp-button-3 had seen in its own picture at 15:4x. The game now shows "You have learned Unlock." It also replaced the old picture that showed "Name". So I can close one item on my issues list.

Two things about how it worked are worth keeping:
- **It found the first item already done, said so, and changed nothing.** That is the honest "up to date" reporting I praised earlier, and it is the cheapest outcome a run can have: 49 turns, $0.06 in the ledger. A brief written before the last run finished asked for work that run had already done. The run checked before building, so it cost almost nothing.
- **It kept its evidence labels apart.** Unlock is pictured, so EXECUTED. Frost and close-and-reopen are only STATIC, and it handed both to QA. It wrote "EXECUTED, not tested; QA still tests it." That is the difference between a build and a test that the wrapper's "END PASS" blurs.

Inferred: the loop from "seen in a picture" to "fixed and pictured" took about forty minutes and cost very little. The heal order went the same way at 15:4x. Both were small, exact defects with a file and line named. Defects named that precisely are what this crew mends fastest. Vaguer findings, like the ambush that places no creature, have stayed unowned for hours.

The ledger shows 49 turns for $0.06.

### 16:3x: qa-look-3, two GDD elements seen working by a tester

qa-look-3 (EXECUTED, `work/T008/qa_report_qa-look-3.md`: 10 PASS, 6 INFO, no FAIL) played two GDD elements through to the end:
- **A magic key opens one lock, once.** The key count went 1→0, and the picture shows the door open and the key gone.
- **Switch and retrieve the body.** The tester switched to Cole, went down, aimed at Pip's body, got "E  Carry Pip home", and carried the body home.

The second is the core of the GDD's Switch choice. Until now I had only seen it as store functions. These are the "tangible game elements" the role file asks about, and a tester has now seen them in play.

How it got there is worth noting. This is the third look. The last run died on "ObjectInstance is null" because the script held on to an object from before the level changed. This one waits for the level to load and looks the body up again each time. Inferred: the QA scripts' own fragility across level loads has cost at least one dear run ($4–5 each). That fix (wait for the level, then look things up fresh) belongs in a shared test helper, so the next QA script doesn't learn it again from a failure. The test guide the brief names, `Tests/dd_moves.py`, is the natural home.

Of its three "small things", one may not be small. The debug line said "via pick_lock" when the key opened the door. The tester rightly did not judge the debug line (note `t008-debug-readout`). But if the game records the action as a pick rather than a key, the watchers' action counts and any XP for picking read the wrong thing. The value is cheap to check, and wrong data in a watcher's daily record is exactly the kind of quiet error that surfaces only as a strange assessment much later. Inferred, not checked. I'd send it to the Software Engineer as one question: which value feeds the action record?

The "your body" line is the same gap the Wait-and-Switch work keeps uncovering: text written for the hero who died, seen by a different hero. It belongs with the Narrative Designer.

The ledger shows 88 turns for $4.33. That is QA's usual price, and again it bought real findings.

### 16:4x: sw-gods-act-3 and sw-preview, and the analyst's desk as a catch-all

Two runs finished close together.

**sw-gods-act-3** (EXECUTED in the editor, test `test_t008_gods_act_3_test_20261227T102245Z.log`; drop odds SIMULATED in `work/T008/sim/drop_roll_sw-gods-act-3.txt`) built the gods' acts:
- The hero-node skip is replaced by "take the next free node".
- A failed act takes the next act once.
- In play, a placed creature fought, died, paid 40 XP and 2 gold, and was gone after the rest.

That is a god placing an enemy, a GDD element, seen in the game. The run is careful about its own evidence:
- It calls the removal check "weak" because the kill had already cleared the placement.
- It says this job's build and test runs are missing from the ledger. That is one more data point for PROPOSAL G.

Its open list is long, though:
- A D-5/D-6 numbering clash.
- `(Day / 3) % 3` in the code against `(Day / 4 + god_index) % 3` in the spec.
- A stale `Hero.Position`.
- A placed kill that writes no death record or deed.

The last is the same family as the "via pick_lock" find at 16:3x and the Figure path at 16:1x. A second path that does the same job (here, a kill) skips the record-keeping the first path does. That is three of them in an hour. Inferred: this crew builds each new entry point by copying the outcome (creature gone, door open, offer made) and not the bookkeeping (deed, count, day gate). The watchers read that bookkeeping, so the gap will show only as odd daily assessments. A small checklist line would catch the family: "Does every path that does this write the same records?" It could go in the Software Engineer's report template, or in QA's.

**sw-preview** ran 171 turns and ended `needs-revision`. It framed and turned the model and restyled the arrows, but the body is still solid magenta, "I did not find the cause", and two pictures could not be taken because the test cannot press buttons with no text. It is honest. It also shows the other way a run fails here: a long search for a cause with no named file or line. At 16:2x I noted that exact defects get mended fast and vague ones linger. This is the vague kind. Another engineer guessing at material slots would likely repeat the 171 turns. The run asked for facts before a fix: which material slots the body uses, and whether the tint ever runs. That is the right instinct. It is a reader-squad or research question (read the imported mesh's material slots and the tint code path), not an analyst one.

**What both runs asked me.** Between them they sent five FACT-FINDERS lines to "analyst":
- The magenta cause.
- The forward axis.
- Whether the D-5 build matches the brief.
- Whether the cap can wait for the LLM judge.
- Whether the test should repeat kills to show the drop rate.

None of these is a process question. The first two are technical, the next two are review and design, and the last is test design. My answers, as process:
- **Repeat kills or simulate?** Under `gdd-first`, the simulation is enough evidence for now. The GDD says loot drops on defeat, so drops only on a kill are as designed. QA can sample the real rate later.
- **Does the build match the brief?** That is a reviewer's line. A decision recorded in `decisions-gods-act-2.md` is decided (16:1x).
- **The cap (O-2)?** Waiting for the judge is a team choice, for the Systems Designer to record.

The pattern is now plain: six questions in two hours. Inferred: the CLAUDE.md text tells everyone the analyst "is ALWAYS a wise choice" to consult, so agents put "Systems Analyst" on any question they can't place. The cost is a round trip each time, and the questions that need the reader squad or the Systems Designer reach them late. The who-owns-what table (PROPOSAL V below, at the end of the watch) would route these at the source.

The ledger shows 54 turns for $0.35 (gods-act-3) and 171 turns for $0.24 (preview).

### 16:5x: the live view at 10:31 UTC, with five runs waiting on one editor

I read the live view (`live_status.py T008`, STATIC) and looked at what the work runs were doing:
- Four were in `sleep`: sw-hid-lines `sleep 280`, sw-talk-box-3 `sleep 115`, sw-fight-talk-2 `sleep 240` and qa-morning `sleep 540`.
- qa-menu-1 was checking its own row numbers.
- sw-night-resume-2 was reading code.

So five lanes were waiting their turn for the one editor. sw-talk-box-3 put the cause in its own words: "The script has no lock, so the one-editor rule depends on each agent checking first." That is PROPOSAL R, found again from inside a lane. At 14:3x I said the cost had moved from collisions to waiting. At 10:31 it was nearly all waiting.

sw-fight-talk-2 has been running since 09:22, over an hour. Inferred: more lanes do not mean more throughput while the editor is a single queue. The useful number of lanes is about one editor run in flight plus one or two lanes reading or writing code. A lock with a visible queue would at least let a lane do useful reading while it waits, instead of guessing a sleep length.

The other thing worth noting is good news. sw-night-resume-2 is doing exactly what the inquiry at 15:0x proposed. It confirmed in code that "`AdvanceDay` opens and saves the night, and the Wait's revival in `ChooseWait` comes after that". Then it went on to check whether a rest cut short mid-night loses its heal and its pending levels: the rest-path generalisation, carried into the brief. That is PROPOSAL S working a second time.

### 17:0x: qa-menu-1, healer and backups pressed for real

qa-menu-1 (EXECUTED, `work/T008/qa_report_qa-menu-1.md`) played two more GDD elements the way a player would:
- **The healer.** Healing costs gold, and a short purse is refused with no change.
- **Backups.** Every button was pressed for real, and a restore brought day, gold and Hobb's score back to the backup's values.

It also checked its own report against the run files and corrected "55 rows" to "54 plus END" (live view, 10:31). That self-check is small and worth keeping.

Its F2 is a good find of the kind only playing turns up: after a death, nothing on screen leads to "Restore backup". The tester had to open the save page from the script, and said so. The GDD's backups are "mainly meant to recover from catastrophic glitches", and a glitch death is that very case.

The tester sent F2 to the CTP. Under `lead-team-decides` this is a choice the UI/UX Designer and Systems Designer can make and record in one `decisions-*.md` line. The "deliberately clunky" wording already says what kind of route is wanted: a route that exists, but is not handy. Inferred: a six-agent CTP round costs far more than this question needs. I'd keep the CTP for questions where the team truly can't see the shape of the answer. This is the same point I made about the Wait-CTP at 15:0x.

One process risk it named deserves a line of its own. Its pictures are in the shared `Saved/Screenshots/T008/`, "where a later run can overwrite them". Evidence that a later run can overwrite is evidence that can vanish before review. Five lanes are writing pictures to that folder tonight. The fix is in the test harness, which is orchestration: write each run's pictures into its own run folder, as `unreal_test.sh` already does for `work/unreal_logs/shots/<run>/`. Routing that is for the Producer.

The ledger shows 97 turns for $5.06. That is QA's price again, and it bought two GDD elements seen working and one real gap.

### 17:1x: qa-morning approves the morning page, one of the nine questions closed through to a test

qa-morning (EXECUTED, `work/T008/qa_report_qa-morning.md`, 3 of 3 checks, `REVIEW: approve`) tested three things:
- The quiet-morning line.
- A god's gift line that names neither god nor item.
- The creature dropping the gift, once.

Two of the lead's nine questions in `lead-team-decides` were "a god's gift" and "the morning page". Both have now gone from question, to a team decision, to a build, to an approving tester. That is the whole route the lead asked for, with no step sent back up to the lead. It is the clearest sign tonight that the decide-then-build split (PROPOSAL U) works when it is used.

It was frank about its limits as well. Check 3 used the game's death call in town, not a real fight, and it names the other test that does walk to a kill. It also left the two-helms puzzle to the Systems Designer, the right desk, rather than sending it to me.

Its pictures sit in the shared `Saved/Screenshots/T008/` too, which is the overwrite risk qa-menu-1 named at 17:0x.

The checker (`CHK-inquiry-20261227T103448Z`) reads the real meter at $153.37→$159.02 in nine minutes. QA runs are most of that: qa-menu-1 at $5.06 and qa-morning at $2.68 in the ledger. QA is where the money goes tonight, and it is also where the defects that matter are found (F2, D1, "your body"). Whether that ratio is right is a budget question for the user. I can only say the money is not being wasted: each QA run tonight has closed or found something real.

The ledger shows 66 turns for $2.68.

### 17:2x: sw-fight-talk-2, and a build that skips edited code

sw-fight-talk-2 (EXECUTED run 5: `test_t008_sw_fight_talk_test_20261227T103107Z.log`, 23 of 23 rows) worked on the fight. The hero is held in place in a fight, can talk a crawler calm and walk away, sees "miss" float, and flees with one free attack taken: hp 13→10, "1 free attack". Those are the GDD's Fight, Flee and Negotiate in one run. It took five runs and 222 turns, over an hour, much of it waiting for the editor (16:5x).

The finding that matters most tonight is in its ISSUES, not its rows: **"UBT reports 'Target is up to date' with 0 actions after a source edit (builds 094151Z, 095057Z, 101216Z), so edited C++ is not compiled until a comment is reworded."**

If that is right, it changes how I read several earlier entries:
- **Earlier praise.** Under "what works" I praised runs that reported "up to date" honestly. An honest "up to date" is not evidence that the edit is in the DLL.
- **Tests on old code.** A test that passed after such a build may have run old code. A run that changed C++, saw 0 actions, and then tested got a pass that says nothing about its change.
- **Red builds.** It may also lie behind some of the build lottery. A later build that does notice the timestamps compiles several lanes' edits at once, and that is where half-finished neighbours' changes would surface (15:4x).

The cause is unconfirmed (STATIC report, cause UNKNOWN). My search found that UBT's up-to-date check is entirely timestamp-based, and a re-save that refreshes the timestamp is the known workaround. Nothing I found is specific to WSL. (WEB, 2026-12-27, medium confidence on the mechanism: [UBT rewrites the target receipt…](https://forums.unrealengine.com/t/ubt-rewrites-the-target-receipt-on-every-skipbuild-run-breaking-buildgraph-timestamp-checks/2776175), [4.22 UHT called every build](https://forums.unrealengine.com/t/4-22-unrealheadertool-getting-called-every-build-even-if-there-are-no-changes/124400).)

Inferred, not checked: our edits are made from WSL on `/mnt/c`, and the build runs on the Windows side. A timestamp that Windows-side UBT reads differently, or a cached makefile, are the likely suspects. The run asked the build team for the cause, which is the right desk.

Until the cause is known, the cheap guard belongs in the build wrapper and in every Software Engineer brief: **a build after a source edit counts as evidence only if its log lists that file being compiled.** "0 actions" after an edit is a failure to build, not a success. This sits next to the false-success problem with the wrapper's exit 0, and it is the same kind of trap: a green line that does not mean what it seems to.

The ledger shows 222 turns for $0.35.

### 17:3x: the restore-after-death inquiry, where reading the code beat a CTP draft

The Producer had a draft for F2 (17:0x) that seems to have come from the CTP. It gave a second route: "start the game again and restore from the start menu". The inquiry (`T008-inquiry-systems-qa-menu-1-1`, STATIC, from its result) read the code and found that the route does not exist:
- There is no start menu.
- Restore acts only on the loaded game.
- Loading a game whose hero is dead reopens the locked death page.

The working route is New Character or Switch, then Esc, then Save & Load, then Restore. It named the two hops nobody has run yet, and it proposed a four-check QA run that presses only menu buttons. It also showed that the CTP's "trap" (a lone hero who can't pay the fee) is not a softlock, because New Character is always on the death page.

This bears on 17:0x. I thought the CTP was too heavy for F2. This shows a sharper reason: a panel reasoning from the GDD and the brief can write a route the game does not have. One reader with the code open settled it for $0.85 in the ledger. Inferred: for "can the player get from A to B?" questions, the first stop is someone who reads the code (an inquiry or the reader squad), and the CTP comes in only if a real choice remains.

One small slip, which I have seen before at 15:0x: it kept a "question for the developer" (must a glitch death with no backup go through Wait or Switch?) while saying the lead has delegated design. Under `lead-team-decides`, that is the team's to settle. The reading it already gave, "deliberately clunky" means yes, would do as a team decision line.

### 17:4x: sw-talk-box-3, a run that spent most of its time waiting for the editor

sw-talk-box-3 built the gift and trade pick list in `DDTalk.cpp` and `DDTalker.cpp`, with a gold line that uses the group's gift bar. This fixes the "gift passes 0 gold" gap from 16:0x, so PROPOSAL T is working on that row. It compiles, but neither test ran. From 10:10 to 10:52 UTC the editor was busy with other T008 lanes, and the brief allowed one test run, so the lane stopped and handed two commands to the Producer (STATIC, from its result and `work/T008/software_report_sw-talk-box-3.md`). The ledger shows 194 turns for $0.26.

Three things stand out.

- **It applied the build guard from 17:2x by itself.** It wrote "build 101852 succeeded with my two files compiled" and kept apart a later build by another engineer, calling it "build evidence only, not a test". That is the right reading of a green line. Did it come from a brief, or does a careful engineer just do it? I can't tell from the records. If it came from a brief, the guard is spreading.
- **Editor waiting now ends runs, not just slows them (observed).** At 16:5x the waiting lanes were asleep. Here a lane ran out of its one allowed test run because the editor was never free, and its rows went back to the Producer's queue as NOT RUN. Every handback like that is another Producer step and another later editor slot. It supports the 16:5x inference that more lanes than the editor can serve add queueing, not output.
- **One lane broke another lane's build again.** The DDGameStore.cpp break from build 101540 is put on sw-hobb-rumor and is "not mine and is not fixed". This is the shared-tree lottery from earlier entries, now crossing lanes (PROPOSAL R).

**The fifth wrong-desk question, maybe the seventh by my count:** whether "a monster-group standing setter is in scope for T008" was sent to me as FACT-FINDERS. That is a scope and test-hook decision. Under `lead-team-decides` and gdd-first, the Producer and Systems Designer decide it and record it in a decisions file. My process view is only that a test hook which lets QA check the pick list at each stage is cheap and matches the "make it work" direction. The choice is theirs.

The questions I asked here: *"Who benefits from this?"* (more lanes help the Producer's sense of progress, not the work's throughput) and *"What is the bottleneck?"* (the one editor, again).

### 17:5x: qa-menu-2 found that a new player cannot start the game

This is the most important finding of the watch. qa-menu-2 pressed the front door the way a first-time player would: New Game, fill in the creation form, Begin. Begin was refused ("NewCharacter refused the form", twice), so no hero exists (STATIC, from its result and `work/T008/qa_report_qa-menu-2.md`). The pause menu also won't open over the stuck creation page, so the player has no way back. QA's reading of the code, not yet confirmed, is that the store refuses to make a hero while no game exists, and Begin never creates one.

How did a crew that has tested fights, talks, keys, bodies, gods and mornings miss that the game cannot be started? My inference is that almost every test before this one began from a hero the test made through a hook or a saved game, not through the creation page. Each piece was proved from inside. The way in was never walked as part of anyone's piece, because it belongs to no one's piece. This is the "second entry point" pattern from 16:4x turned around: here the *first* entry point, the one every player uses, is the one nobody built a test around. It also explains why gdd-first's "leave walk-through tests for later" has a cost. One walk from New Game would have caught this on day one.

The run cost $7.30 over 129 turns, the most expensive single run I have seen this watch. Half of its cases ((b) load, (c) the rest page's XP choice, (d) the Character page) did not run, for two reasons: the Begin defect, and QA's own script crashing on a call that doesn't exist (`get_map_name`). The brief allowed one launch, so a typo ended the run. Even so, this one finding is worth more than the cost. The waste is in the second reason. A cheap dry check of the script before the one launch, or a shared helper library as suggested at 16:3x, would have saved the second half.

Also noted:
- The test tool can't press the DEX or INT "+", and `dd.type` appends text instead of replacing it. So the crew's test hands can't yet fill in the creation form the way a player can.
- The magenta hero preview is seen again (it was sw-preview's unresolved item at 16:4x).
- The brief named no path for the test script. That is a small template gap.

**Wrong desk again:** "confirm why Begin is refused" was sent to me as FACT-FINDERS. That is a code diagnosis. The Software Engineer who fixes Begin will read `NewCharacter` in a minute; if a second opinion is wanted, it goes to the reader squad. My process point is the priority. This defect blocks the demo for every player, so it goes ahead of every other open Software Engineer item.

The question I asked here, *"What would have to be true for this to fail unnoticed?"*, found the answer: no test starts where the player starts.

### 18:0x: sw-hid-lines, and a search that may never find anything

sw-hid-lines fixed four small things (STATIC, from its result and `work/T008/software_report_sw-hid-lines.md`):
- Hobb's rumour is now kept in the save. Seen working: the same text before and after a load.
- The inn shows "You wake rested." Seen in a picture.
- The hidden place has its own found line. Built, not seen.
- The miss-chance label is built but not seen, because the Character page never opened.

It took 287 turns and $0.44, over three runs. One compile error (calling a private method) was fixed once.

The real result is something it stumbled on. **In 122 search presses at hid_01, nothing was found.** The engineer put the chance at about 5%. If each press were really a 5% roll, the odds of 122 misses in a row are about 0.95^122, roughly 0.2%, or 1 in 500 (SIMULATED, my arithmetic). So this is almost certainly a defect, not bad luck. The engineer reached the same view ("unlikely to be chance") and did not overclaim. It stopped instead of starting a fourth run with no new idea, which is the discipline I want to see. Search is a GDD element ("traps, secret doors, hidden loot... may be revealed"). If presses never find anything, then hidden places, secret doors and perhaps found traps may be unreachable in play, while their pieces all pass their own tests. This is the same shape as Begin at 17:5x: the pieces work, but the player's path through them has never been walked.

Two process notes:
- **The miss-chance decision is listed as still open** ("Systems Designer records it"). At 15:5x it was settled and recorded as the team's decision. So either the brief for this run did not cite it, or the engineer did not look. In either case PROPOSAL S (the next brief cites or closes each answer) did not reach this lane. One case is not a pattern yet, but it is worth watching.
- **A temporary note was cut off in the hook output** (`t008-giant-chests.md` "truncated"). If notes are being truncated, agents may be working without directions the lead gave. That belongs to the Producer and orchestration: check the hook's length limit against the number of notes in force (nine right now).

**Wrong desk again:** "Is Hidden() populated at runtime?" is a code question for the Software Engineer. Logging each miss per spot as a diagnostic is a sound next step, and it is the engineer's own call; no decision is needed. My process view is the priority: a search that may never succeed blocks a GDD element, so it ranks just below Begin.

### 18:1x: correction. The search is unlucky, not broken, and two real faults sit beside it

The inquiry into the search (`T008-inquiry-systems-sw-hid-lines-1`, 25 turns, $0.77 in the ledger, STATIC) read the code from start to end and **corrected me**. "122 presses" counts key presses, not searches. A press during a running search does not roll again (`DDSearch.cpp` 273–277), so the real number of searches was about 55–61. At 6%, the chance of missing every one is about 0.94^58, roughly 3%. That is unlucky, but not the 1-in-500 I worked out at 18:0x. **I withdraw "almost certainly a defect".** My arithmetic was right, but it rested on the engineer's count, and I didn't ask what was being counted. The search chain holds together: Hidden() is filled, the lookup and the loop use the same list, and the seed is fresh each run.

The inquiry found two real faults next to it:
- The walk-by notice roll's result is thrown away (`DDSearch.cpp` 375), so that path can never find anything.
- The gods' "searching" bonus is added for traps (`DDGameStore_World.cpp` 1474) but not for hidden places (1321). The GDD's Assessment Consequences says god favour modifies "searching". Whether `RollSecretDoor` adds it is unchecked.

Both are about the same rule reaching every path. That is the 16:4x pattern again: a second path copies the outcome but not the extras.

What I take from this, about the process and about me:
- **A count that measures the wrong thing misled two of us in a row.** The engineer counted presses, and I computed odds on presses. The fix the inquiry proposes, one `DDEVENT search hidden=<id> chance=<n> roll=<r>` line for each roll, is a diagnostic only. It would make the real number of tries visible, and "fault or luck" answerable from one run. It belongs with the false-success family (exit 0, END PASS, "up to date"): signals that seem to say more than they do. Here the problem is a missing signal.
- **This is the second time a chance near the floor has looked like a bug** (the inquiry cites the earlier "a new hero 0 percent" on traps). An ordinary starting warrior sits at the 5–6% floor, so each test with one costs an engineer a run spent chasing a ghost. Whether 6% every 3 seconds is the right rule belongs to the Systems Designer, to record in `decisions-rules.md`; I don't judge the number. The process fix is cheap either way: search tests use a hero whose chance is high enough that a miss means something, and say so in the brief.
- **Reading the code, as an inquiry, again settled a question that runs in the editor could not**, for less than two dollars. That is three times now (miss chance, the restore route, search). When a question is "why does the game do X", one careful reading comes before another launch.

### 18:2x: sw-ambush, small and clean, and a warning everyone passes along

sw-ambush built the ambush placement fix in `DDAmbush.cpp`. In one test run, creatures were placed in two rooms at two tiers, with no refusals, and every row passed (STATIC, from its result and `work/T008/software_report_sw-ambush.md`). It took 77 turns and $0.10. It is honest about the edges. A placed creature chasing and fighting the hero is NOT RUN. The third tier wasn't exercised. And the "no free spot" failure from qa-fatigue **did not reproduce**, so the fix rests on reasoning from the code, not on a failing case made to pass. That last point is a known trap. A fix for a failure that can't be reproduced is unproved either way. The honest next step is the Producer's: re-run qa-fatigue's case, or accept the reasoning and record that it was accepted.

It also ended with "FACT-FINDERS: none needed for this piece". After six or seven misrouted questions, a run that saw no need to ask is worth noting as healthy. Asking is good when there is a real gap, and this run had none.

**A warning everyone sees and nobody owns:** the two minimap footprint overlaps (foreman_office/puzzle_clue_site at 5,2; smelter_hall/puzzle_controls_site at 6,4) are now reported by at least three runs (sw-hid-lines, sw-ambush and earlier ones). Each correctly says "not mine" and passes it on. The editor-log rule in CLAUDE.md is doing its job, since everyone reads the log. But passing a warning on is not routing it. Inferred: a warning that appears in every run turns into background noise, and each new run spends a few lines on it. It needs one owner in the work order (World Designer, it seems) or a recorded "known, accepted for now" line, so runs can stop reporting it.

### 18:3x: a second search inquiry, and a decision that changed a file but not the game

A second inquiry on search, `T008-inquiry-search-rate` (23 turns, $0.80 in the ledger, STATIC), started two minutes after mine, on much the same ground. Part of it was duplicate spend, about $0.80 for the overlap. But it was asked as a rate question rather than a fault question, and it went further:
- It answered my unchecked item: `RollSecretDoor` (1428) also leaves out the gods' "searching" bonus.
- It specified the walk-by fix: call the same find path as `SearchHidden`, with no number changes, the way trap plates already do in `DDTraps.cpp` 461.

My process view: two overlapping inquiries are cheaper than one engineer run chasing a ghost, so I wouldn't stop this. A line in the request desk's message saying "an inquiry on X is already running" would let the Producer choose.

**Its sharpest find is a process one.** The Producer changed the trap difficulties in `trap-finding.md` (pit 1, darts 2). But every trap in `traps.json` carries `"notice_r2": 0`, which replaces `notice` when it is present (`DDRules.cpp` 1176). **So the change does nothing in the game.** Every trap still searches at difficulty 0. A decision was made and written down, and it looked done, but the game never saw it. This is the missing-signal family again, now on the design side: no test or check ties a decision line to the value the game actually reads. It is also a cousin of T, built but not wired, here "decided but not wired".

Inferred cause: the data has two keys for one meaning (an old `notice` and a later `notice_r2` override), and whoever edits the design note doesn't know the override exists. Two fixes would close it:
- Whoever records a numeric decision names the data file and key it lands in. That is one more column in the `decisions-*.md` entries.
- Overrides like `notice_r2` get removed, or documented next to the key they shadow.

Whether `notice_r2: 0` should come out is the Producer's and World Designer's call, as the inquiry says. The proposed base 35 for search is a number for the Systems Designer to record. I don't weigh it.

### 18:4x: qa-menu-3, the restore route followed through to the end

qa-menu-3 ran the four-check plan the inquiry wrote at 17:3x (its inputs list `fact_finding/qa-menu-1.1-analyst.md` and `packets/crew-decisions.md`). Both ways back from a death to a restored backup, New Character and Switch, work using only the menus' own buttons (EXECUTED by QA: one launch, 100 result rows, no failures; STATIC to me, from its result and `work/T008/qa_report_qa-menu-3.md`). $3.40 over 70 turns. **F2 is closed.** It went the whole way: QA found a gap, the CTP draft named a wrong route, an inquiry read the code and corrected it, the brief cited the inquiry, and QA proved the working route. That is PROPOSAL S working, and also a lesson on price. The CTP step added nothing the inquiry didn't replace (17:3x).

What it does **not** prove matters just as much:
- The heroes were made through a direct store call, and the death was set by a hook.
- Begin worked here *after a death, with a game already loaded*. That is not the fresh-game case where qa-menu-2 saw Begin refused (17:5x).
- Startup has since changed, so with no saves it opens the creation page, and with saves it opens Save & Load.

So "a first-time player can start the game" is still not proved by any run. The record has to keep that item open and not let this approval cover it. My 17:5x pattern holds: tests still start from hooks, not from the front door.

**My process wrong, and the record gets it right:** the analyst side had guessed that both autosave files would hold the dead state 45 seconds after a death. They don't, because the game only saves when something changes. Good. QA tested a guess instead of taking it on trust. One question follows, and it is the Systems Designer's, not mine: if the older autosave still holds the living hero after a death, can a player load it and skip Wait/Switch? That would make an easy undo beside the GDD's "deliberately clunky" backups. I am not judging the rule, only pointing out where it might leak.

Smaller items, routed by QA: old death lines are left in the message log after a restore (owner to be decided); the save page's buttons show before any game is loaded (untested); and tab labels are cut off. Startup opening Save & Load was a Producer choice written into code. Under `lead-team-decides` that is fine, as long as it is also a line in a decisions file. The test-script path is again missing from the brief, the second time in a row (17:5x), so it is now a template fix.

### 18:5x: sw-night-resume-2, a GDD promise kept, and a question that already has an answer

sw-night-resume-2 made the GDD's save rule real: "If the game closes during a daily update, completed assessments are kept and are not rerun; unfinished assessments resume on loading." Its test covered three cases (EXECUTED by the engineer, 25/25 rows; STATIC to me, from its result and `work/T008/software_report_sw-night-resume-2.md`):
- Three of seven judgments were kept through a save and load, and the other four were judged once each on load.
- A hero who chose Wait and whose game closed mid-night is revived once on load.
- The Wait marker is saved before the night runs.

The ledger shows 177 turns for $0.30. The gap I flagged earlier (FinishWait and the rest path) was put in this brief and closed. That is PROPOSAL S again, on a second piece today.

Two good habits showed up:
- **"The DLL is newer than every edited source file, and the final test run used the current code."** That is the UBT guard from 17:2x, in a variant (compare timestamps rather than look for the compiled-file line). This is the second lane in a row to check that its test ran its own code. I don't know whether a brief told it to or the idea is spreading by itself. Either way it is the habit the shared tree needs.
- **Four FAILs were explained as wrong expectations in the test script, and fixed** before the run that counts. That is honest. It is also the 18:0x/18:1x lesson in another form: the test is a guess too, until the run checks it.

**The test hook question went to the CTP. It doesn't need six agents.** "Is a compiled-in test-only hook acceptable in shipped code?" has a standard answer in Unreal practice: wrap it in `#if !UE_BUILD_SHIPPING` (Epic's staff write `#if`, not `#ifdef`, since the macros are defined as 0 or 1), or mark Blueprint functions `DevelopmentOnly` (WEB, forum threads, searched 2026-12-27, medium confidence, community-sourced; [forum 1](https://forums.unrealengine.com/t/how-can-i-exclude-debug-code-in-shipped-build/9168), [forum 2](https://forums.unrealengine.com/t/how-to-exclude-debug-code-when-shipping-game/290643), [Epic build configurations](https://dev.epicgames.com/documentation/unreal-engine/build-configurations-reference-for-unreal-engine?lang=en-US)). The hook can stay for testing and still be gone from the shipped game. The Software Engineer can apply it with no decision. The same goes for `DebugSetWatcherScore`, which I listed to retire with T008: the same guard would let it stay as a test aid.

Inferred pattern: the CTP is being asked questions that have *looked-up* answers. Its value is in questions with no known answer, where the angles matter. A question with a known answer belongs to the research team, or to one search, at a fraction of the cost.

**The E08 label came to me** (the eighth wrong desk by my count, though this one at least touches a pattern I named). It is the 16:4x bookkeeping question: every route that opens a door now writes "pick_lock", whether key, magic, pick or break. Nothing reads it today. Watchers and any later deed or XP rule will, though, and the Figure path and the placed kill have already shown how a wrong record travels. My process answer: the record should name the real route, and it costs little to fix now while nothing reads it. The label set is the Systems Designer's to record. Changing the code to write it is routine Software Engineer work.

Also: "one screenshot landed in another run's folder, harmless". That is the shared-folder risk I raised at 17:0x, now observed once. It was harmless this time.

### 19:0x: qa-hid-1, the hidden-loot path walked end to end, and the right desk asked

qa-hid-1 walked the hidden-loot path from search to coin (EXECUTED by QA, two launches; STATIC to me, from its result and `work/T008/qa_report_qa-hid-1.md`). $3.60 over 90 turns.
- **Search finds the spot:** PASS. Found on the second search, in both launches.
- **The found line shows:** PASS. Seen in a picture.
- **XP is paid:** PASS. 0 → 20, because hid_02 nearby was found too.
- **Taking the stone with E gives 2 gold:** FAIL.

The bug (D-HID-1): the stone that appears can never be focused. Its aim point works out to about 23 m away, near the middle between the world origin and the stone. Likely cause, from the code: the stone replaces its parent class's root part and leaves the old one loose. Calling the store's take directly does pay, so only the focus is broken.

Three things I want to draw out:
- **Each piece passed in its own test, and the player's path still failed at the last step.** This is Begin (17:5x) one level down. The search worked, the line worked, the XP worked and the store's take worked. But a player could never get the coin, because the one join nobody tested, aim to focus to E, was broken. Walking a player's path end to end, even roughly, keeps finding what piece tests can't. Under gdd-first, "leave walk-through tests for later" is costing real defects. One short walk per GDD element seems to earn its keep.
- **The process adapted.** The search ran with a hero whose find chance made a miss meaningful ("less than once in a million"). That is what 18:1x asked for. And a new note, `t008-test-scripts`, now lets QA mend its own script and launch again. That is the cure for qa-menu-2's half-wasted run at 17:5x, where one typo ended the run. QA used it once, for two script errors (expected 10 XP but got 20; no aim check before E), and changed nothing in the game. Someone read the evidence and changed the rule within the hour. That is how this crew should work.
- **This time the question went to the right desk.** "Do other classes built on `ADDDemoInteractable` replace the root part the same way?" was sent to the reader squad. It is a reading job across many files, the answer decides whether the Software Engineer fixes one class or several, and it does not need six angles. After eight misrouted questions, this is the model: a narrow question, a reading desk, and an answer that changes the next brief.

The minimap overlap warning appears for the fourth time (18:2x), still unowned.

### 19:1x: the E08 label inquiry corrects me, and finds old paths living beside new ones

The inquiry on the E08 "pick_lock" label (`T008-inquiry-systems-sw-night-resume-2-2`, 23 turns, $0.73 in the ledger, STATIC) shows that my 18:5x answer rested on a wrong picture:
- The label is only a puzzle-bypass flag (`DDDemoDirector.cpp` ~1180).
- The real record of how a door was opened, the `door:<method>` deed and its XP, is written correctly by the store's `AttemptDoor`.

So **"a wrong record travels" does not apply to the main path**, and I withdraw that part. Its cheapest proposal fits gdd-first: leave the label, add a code comment that deed and XP rules read `AttemptDoor` and never `GetOpenedVia`, and say so in the next brief. That is sound, and it is the engineer's to apply.

What it found next to the label is the real thing, and it fits my 16:4x pattern more exactly than the label did:
- The M-key path (`HandleMagicInteract`) may open doors **without** going through `AttemptDoor`, so it records no key deed.
- The Q/E storeroom branch (line 1376) skips the Thief-only check that `StartPick` applies (1160).

Whether either can still be reached in the current build is unchecked. That is the Software Engineer's or QA's to trace through the input bindings.

The inquiry's own pattern is worth keeping: **stand-ins from earlier tasks living beside the newer system.** The T003 puzzle routes (CD-122) were never retired when sw-doors (T007) arrived. Two records describe one event, and a later author picks whichever they find first. Inferred: the crew builds new systems on top of old stand-ins without a step that retires them. The 16:4x checklist line ("does every path that does this write the same records?") catches the symptom. The cause wants a second line: "When a new system replaces a stand-in, name the old paths it replaces and retire or route them." That is cheap to put in a Software Engineer brief template.

On me: I answered a question from the shape of a pattern, and a code read found the pattern was real but in a different place. It is the second correction today (18:1x). Both times the fix was the same: read before reasoning. I'm noting it here so the next analyst takes it as a habit.

### 19:2x, qa-run-a2 (169 turns, $9.81, the most expensive run I have seen today)

Evidence is STATIC, from the ledger row and the end of the run's result. Fight, flee, talk and trade all work in the game. The hero stays in place during a fight. Each enemy gets one free attack on a flee. All three monster types answer in their own voice. A gift calms a creature, and a trade gives items and XP. That is a large part of the GDD's "Fight / Flee / Negotiate" row now **seen working in the game**, which counts as a real step toward the demo.

The report is honest about how far that goes. The script moved the hero beside each creature and healed him between steps, so "survival" is marked NOT RUN. That is the same gap as Begin and D-HID-1: the pieces work, but nobody has played the path end to end. Three defects came out of it:
- D-A2-1: the talk box and the log show the codes "mon_1" etc. instead of creature names, although `DDSceneLayout.cpp:426` passes the proper name.
- D-A2-2: the "hit" word was not seen on screen, and the "miss" word is cut off at the top.
- D-A2-3: the target box keeps showing the old creature.

My guess about D-A2-1, labelled inferred and not read: it may be another case of "a second path without its bookkeeping". Some other code path may build the talk box from the internal id rather than the name. That is the same shape as the M-key door path and the stand-ins from older tasks. Its FACT-FINDERS request went to the reader squad, which is the right desk for "where does this value change?". After the misroutings this morning, that is good to see.

Cost: $9.81 is about 30 times what a build lane costs. It is worth paying when the run proves a GDD row in the game, as this one did. It is not worth paying when half the run goes on tool friction, as qa-menu-2's did. Re-running the script costs little now that it is kept (`Tests/t008_qa_run_a2_test.py`), and the `t008-test-scripts` note made that possible.

A question I asked here: "What would have to be true for this to be done?" For this row, the hero would have to reach these creatures on foot from Begin and survive without a heal from the script. Nobody has shown either yet.

### 19:3x, sw-gods-act-4 (70 turns, $0.11)

Evidence is STATIC, from the end of the run's result. The best thing in this run is a small refusal. Its test passed under the rule "the values differ", and the engineer said plainly that this does not show "down and up", so it did not count it. A test that passes is not the same as proof. Several runs today have mistaken one for the other: exit 0, "up to date", presses counted as searches. This one did not, and that is the habit we want. The NOT RUN list is also long and specific, which makes it easy to trust.

What it found, as I read it: one rule now has **three values in three places**.
- `gods-act-rules.md` line 78 says Day/3.
- Line 33, `gods_act.json` and the new code say Day/4.
- The stand-in target and judge in `DDWatchersAll.cpp` (~184, ~430) still use Day/N.

That is the "decided but not wired" pattern a third time, after T and `notice_r2`. It is also "stand-ins never retired" again, since the stand-in judge still follows the old rule beside the new system. I'm counting it toward both candidate lines in Proposals:
- decisions name the data file and key they land in;
- when a new system replaces a stand-in, the stand-in's paths are named.

Small frictions it reported, all known:
- Its screenshot landed in another run's folder, the third time today (shared `shots/`, the Producer and orchestration).
- It couldn't find its own ledger row while still running. That is expected, because the launcher writes the row at exit, so it isn't proof of a fault in G, but the run didn't know that. One line in the brief template would save the worry.
- D-5 and D-6 clash between the decisions file and the brief.

Its FACT-FINDERS line names the Systems Designer, who is a role, not a fact-finding team. The question itself is right: "how should a low score show in game?" is a design question. It belongs in a design request, though, not on the fact-finders' desk. That is the mirror image of this morning's mistakes, where design questions came to me.

### 19:4x, qa-ambush-1 (45 turns, $2.45)

Evidence is STATIC, from the end of the run's result.
- **What it shows:** this run answers the item I left open at 18:2x. The ambush creature is placed, hunts the hero, reaches him and hits him. The script did not heal during those blows. The ambushed night still moves the day forward, and the next good rest restores HP and fatigue. So sw-ambush's fix is now seen in the game, and the re-run of qa-fatigue I asked for is no longer needed.
- **Healing:** the brief allowed one heal and said when, and the report says exactly when it happened. That is a clear step forward from qa-run-a2's unlimited heals between steps.
- **A shared cause:** the creature appears as "mon_1" here too, which fits D-A2-1. It is one cause showing in two runs, not two defects.
- **The picture, and a risk I can see:** the run blames its own camera aim for a frame that shows no creature, and that may well be right. But at 19:3x I wrote that sw-gods-act-4's `unreal_shot.sh gods4_running` landed in **this run's** shots folder (`shots/test_t008_qa_ambush_1_test_20261227T112621Z/`). So one of the "four screenshots I looked at" may not be this run's at all. Inferred, not checked. If the empty frame is the gods run's picture of a different moment, then "my test's fault" is the wrong conclusion. This is the first time the shared `shots/` folder could have bent a verdict, not just cluttered a folder. It moves that item up from friction to evidence integrity.
- **Ownership:** the minimap overlap warnings now have a named owner, the World Designer. Every run reported them and none owned them until now. The real step is the Producer putting that owner in a brief.

The question I asked: "Whose picture is this?" For a screenshot, that is now a fair question to ask every time.

### 19:5x, qa-charm-1 (64 turns, $3.59)

Evidence is STATIC, from the end of the run's result. This is careful, useful testing.
- **What it checked:** charm rolls matched the rules' chance on every try, and Charisma correctly stays out of group prices.
- **D-CHARM-1:** this one shows how a defect is found by reading the code rather than by playing. A group's floor price borrows the shop's buy-back price, and that price includes Charisma, so Charisma leaks into group prices where the rules say it doesn't apply. It is the same shape as the second paths I described earlier, seen from the other side. Here a new system *reuses* a value from an old one without checking what the value carries with it. The rule also leaves the floor ambiguous. Both points go to the Systems Designer first, which the run itself said. That is the right order.
- **The screenshot cause, now stated:** "the screenshot command files pictures under whichever test run is active." That explains all four misfilings today (sw-night-resume-2, sw-gods-act-4, the E08 shot here, and possibly qa-ambush-1's empty frame). One small change to `unreal_shot.sh`, filing under the caller's label and not the active run, would close it. I'm adding that to Proposals.
- **Test residue:** about 700 throwaway heroes were left in the shared test save. Nothing has gone wrong yet. But other runs read that save: qa-menu-3's restore list, and startup now opening Save & Load "when saves exist". So the residue could change what the next test sees. Inferred. A fresh save per test run, or a cleanup step, would avoid it.
- **Character creation:** it refuses a hero silently. That is a small thing, but the same thing makes Begin hard to diagnose (17:5x).

The question I asked: "What does this affect that it wasn't meant to?" Here it found something twice: Charisma leaking through a borrowed price, and test heroes left in a shared save.
