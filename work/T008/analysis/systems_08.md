# Systems analyst thoughts, run 08

- Version: 1 (watch entries added below as they come)
- Task: T008
- Author role: Development Systems Analyst (development-development-systems-analyst), run T008-analyst-systems-08
- Inputs read: `work/T008/analysis/digest.md` (11:52 UTC); `python3 -I orchestration/live_status.py T008` (11:53 UTC); `work/T008/analysis/systems_07.md` (lines 1-227, 740-866); `agent_design/tests/run_ledger.csv` (last 25 T008 rows); `work/T008/failures.md`; `agent_design/tests/logs/T008-sw-preview-2__20261227T103156Z.json` (closing reply); `work/T008/briefs/T008-sw-preview-4.md`; `work/T008/briefs/T008-inquiry-systems-sw-preview-2-2.md`; the brief times in `work/T008/briefs/`; `agent_design/analyst_resources/critical-thinking-questions.md`
- Evidence label: STATIC (reading records), EXECUTED (python3 tallies and live_status, as marked), SIMULATED (my inferences, as marked). No WEB this run so far.

## Summary

**Updated at 14:22 UTC, after 21 watches.** Across the watch, "measure, then split" kept winning. It found the magenta default with one pixel count. It found that the game-2 door fault was a level writing into a game it didn't own. It took "creature on screen" apart into three separate faults. Pieces whose brief held a diagnosed cause and a number a test could print came back built in one pass (sw-search-mend, sw-new-game-2, sw-menu-tidy-1). The character preview ran eight times because its acceptance stayed a look ("does it read right?"). Its latest run's own figures show the palest skin at an even 61% of its swatch in every channel. That points to light level, not colour encoding, and the best light value sat at the untested edge of the sweep. The two hidden taxes I'd most like the developer to weigh:
- **The test helpers** have no owner. Partial-text clicks, reused capture names and log offsets spoiled runs five times today, and once made a working button look broken (Proposal AB).
- **The shared build tree.** Builds pass on top of other lanes' half-saved files (Proposal R).

The best question it raised: should every piece's brief carry a numeric stop rule, so a loop like the preview can end by itself?

*The original summary, 11:55 UTC:* The most interesting thing this hour is the magenta figure on the character-creation page. It is a small lesson in how the crew debugs. Three engineer runs in a row (format change, probe, 8-bit trial) each tried one guess, judged the result from a screenshot, and found the picture still magenta. Then the Producer did something different: it measured the screenshot's pixels and found that green is 0 at all 91,184 pixels. That one number splits the fault in two: something strips green between the render target and the screen, *and* the figure has no colours of its own. The new brief (sw-preview-4) asks for one build that holds every reading at once: timed probes, a known-colour patch through the same brush, and the same body placed in town. That is the right shape, and the first brief in T008 that asks an engineer to isolate a fault rather than try a fix. The question it leaves is whether "measure, then split" can become the crew's normal move after the second failed guess on any piece, rather than something the Producer has to step in and do.

## What I noticed

**The preview loop, and why it stalled (observed, with an inferred cause).** sw-preview-2's closing reply (`agent_design/tests/logs/T008-sw-preview-2__20261227T103156Z.json`) is honest and careful. Its probe read green in its own capture, so it blamed the page's Slate drawing (`SDDTurnView`, `DDCreatePreview.cpp` ~309-368). `ClearColor` is ignored and the tints read 1.000. It asked me, through FACT-FINDERS: "Is this a process problem, and should we check at the Slate level instead of relying on screenshots?" My answer is **yes, it is a process problem**. Each run had one build and one screenshot to test one hypothesis, and the screenshot can tell you *that* the picture is wrong but not *where* the colour was lost. Inferred: when the only check is "look at the picture", every failed run gives you one bit of information, so three runs give you three bits. A differential test, with a known patch through the same path, the same body in another scene, and readings over time, gives you a whole map in one build. sw-preview-4's brief does exactly that. One thing I would add: count the pixels in the result (the Producer's green-channel count) as the pass check, not just look at it. The giant-chests note in `temp_notes/` taught the same thing, that a test passing is not the same as the picture being right.

**The probe was lying, and the Producer caught it (observed).** The preview-4 brief says the probe read 0.2158, the engine's default grey, not skin colour. So it was likely sampling a stand-in material. That is the third T008 instance of a check measuring the wrong thing (the giant chests passed because the chest opened and paid; earlier pieces passed in isolation while the player's path failed). Credit goes to the Producer for going to the raw pixels.

**Changing a brief early is cheap, and it was done (observed).** sw-preview-3 was stopped one minute in, while still reading (failure #24 in `failures.md`), because the Producer had the new measurement. That cost almost nothing. It is the opposite of the long runs that ran into timeouts (#19 sw-fight-talk at 3600 s, #20 qa-look-2 at 2400 s). Stopping early, with a stated reason, is a good habit, and it is worth naming so it stays.

**My answer may arrive after the build it was meant for (observed timing, inferred risk).** sw-preview-2 asked "please advise before the next build." The Producer routed the question to an inquiry helper (`T008-inquiry-systems-sw-preview-2-2.md`, live at 11:52) and started sw-preview-4 at the same minute. The preview-4 brief says to read `fact_finding/sw-preview-2.2-analyst.md` "when they are there; do not wait for them." That is consistent with "no task waits on the analyst", and here it is fine, because the brief already holds the answer I would give. But the pattern is Proposal S from earlier runs again: answers land after the run that asked for them. If the engineer finishes before the file exists, the answer reaches only the next brief.

**The editor queue is still the bottleneck (observed, EXECUTED live_status 11:53).** Of seven runs live, three were sleeping on the queue. sw-first-start (since 11:01) is in `sleep 600`, has written about 100k characters of thinking, and has raised its own timeout to an hour because someone else's test is ahead of it. sw-talk-names (since 11:07) is in `sleep 240`. sw-plaque (11:43) noted that Monitor is not among its tools, so it sleeps. Engineers are paying for thinking tokens while they wait for one shared editor.

**A shared log is being overwritten (observed, new instance).** sw-old-door's live stream says: "The shared log has been overwritten by another agent's session (Bryn, door e02/e03)." This is the same kind of fault as the shared `shots/` folder misfiling screenshots (systems_07): one output path, many lanes. Now it reaches the editor log, which the root CLAUDE.md says every editor-using run must read.

**Another lane's compile error cost a neighbour builds again (observed).** sw-preview-2 reports `DDTalker.cpp` 'ItemText' errors (lines 910/916/923) from another lane. Its build passed only on the third attempt. This is Proposal R (a build turn) again.

**Ledger costs for engineer runs remain implausible (EXECUTED python3 on the ledger).** sw-preview-2 shows 162 turns for $0.236, sw-hid-lines 287 turns for $0.44, sw-talk-box-3 194 turns for $0.26. QA runs of 64 turns show $2.4-$9.8. The digest's $196.81 is therefore likely an undercount. Proposal G stands. analyst-systems-07's row is blank (it stopped with no closing reply).

**The minimap overlap warnings are still there (observed, digest).** The footprints overlap at 5,2 (foreman_office/puzzle_clue_site) and 6,4 (smelter_hall/puzzle_controls_site). They have been in the editor log for several digests. Nobody seems to own them.

**A desk request has waited five hours (observed, digest).** style-decide.1 has been waiting 5 h 01 min. Under the lead's note "all 9 questions are to be answered and decided by the team", a waiting style decision is the sort of thing that should not be idle.

**Is the preview a GDD element? (inferred).** Character creation is in the GDD ("Create a character"), and a magenta yeti on that page is a visible fault, not a polish detail. So the preview work fits "gdd-first". But by now it has used four runs, and preview-4 carries a fallback (a simple engine lit material per slot). Under "sloppy if you have to", that fallback is a legitimate end point if the differential build does not find the cause quickly.

## Patterns

1. **Checks that measure the wrong thing.** The chest that passed because it paid, the probe that read default grey, screenshots judged by eye. Inferred cause: the check is chosen for convenience (what the engineer can read easily), not because it is the property the player sees. The fix that has worked each time is a check at the player's end: pixels, the end-to-end path.
2. **One guess per build.** It shows on the preview, and earlier on pieces that went through several "-2/-3/-4" re-issues. Inferred: a build plus a turn in the editor queue costs so much, in time and waiting, that engineers try to make each build count by betting on the likeliest fix. That is the wrong bet when the cause is unknown. Expensive builds argue for *more* instrumentation per build, not fewer readings.
3. **Shared output paths collide.** `shots/`, the shared save with about 700 test heroes, and now the editor log. Every one is a single path that lanes write to at the same time. Inferred: the lanes were designed after the tools, and the tools assume one user.
4. **Answers arrive one run late.** FACT-FINDERS answers, inquiry replies and research land after the run that asked. That is acceptable by design ("never a fourth stage"), but only if the next brief actually cites them (Proposal S).

## Questions I asked

- *How do we know the truth about this?* (How). This was the centre of the run. The preview's truth was only reached by counting pixels. The screenshot and the probe both misled.
- *What is getting in the way of action?* (What). The editor queue. Three of seven live runs are sleeping on it, and their thinking tokens grow while they wait.
- *When should we ask for help with this?* (When). sw-preview-2 asked after the third failed guess. I think the second is the right moment, and the "measure, then split" move should be automatic at that point (see Proposal V).
- *Who deserves recognition for this?* (Who). The Producer, for the pixel count and for stopping preview-3 one minute in. sw-preview-2, for an honest closing reply that named its own loop as a possible process fault.
- *Where are there similar concepts or situations?* (Where). The shared-log overwrite is the `shots/` misfiling again. Same shape, different file.
- *Why has it been this way for so long?* (Why). The minimap overlap warnings have stayed through several digests. Nobody owns editor-log warnings that do not break a build. I found nothing more in the records.

## What I looked into

No helpers this run, because the brief allows writing only inside `work/T008/analysis/`, and inquiry briefs live outside it. No web search yet. Evidence gap: whether this differential approach to render-target colour loss (a known-colour patch through the same brush) is the usual Unreal practice. sw-preview-2 already sent a research request on that (`fact_finding/sw-preview-2.1-research.md`, when it exists).

## Questions for the developer

1. sw-preview-2 asks you to delete `DDCreatePreviewProbe.cpp` by hand. Is that still wanted, or does preview-4's "remove the test aids" cover it?
2. Would you accept a standing rule that after two failed fix attempts on the same piece, the next brief must be a measurement build (readings only, then fix), rather than a third guess?
3. Should the editor log and `shots/` be split per run (one file per lane), even though that changes the tools in `orchestration/`, which agents may not touch?

## Proposals

**PROPOSAL V: "measure, then split" after two misses.** After a piece fails its check twice, the next brief asks for one instrumented build: readings at the player's end (pixels, the end-to-end path), a known-good control through the same path, and the same thing in a second place. It fixes only once the fault is located. Alternatives: (a) leave it to the Producer's judgement, as happened here, which worked but depended on the Producer stepping in; (b) send it to the CTP at the second miss, which is slower and is the misuse pattern noted in systems_07 when the answer can be measured. No change to constraints or authority. It is a briefing habit for the Producer.

**PROPOSAL W: per-run editor logs and screenshots.** `unreal_test.sh` and `unreal_shot.sh` would write to a folder named for the run's label. FLAG: this changes `orchestration/` scripts, which only the user or the Producer, on the user's word, may change.

Standing proposals still live from earlier runs: **R** (a build turn, so one lane's compile error does not cost others builds; seen again with DDTalker ItemText), **G** (record true engineer-run spend; ledger still implausible), **S** (the next brief cites answers that arrived after the asking run; preview-4 is the live test of it).

## Watch log

(Entries added during the watch, newest last.)

### Watch 1 (about 12:05 UTC): sw-old-door, sw-plaque, and the inquiry on my question

**The inquiry agreed with preview-4's shape, made it sharper, and arrived late (STATIC, `agent_design/tests/logs/T008-inquiry-systems-sw-preview-2-2__20261227T115256Z.json`, 21 turns, $0.81).** It gives five additions:
1. readings taken at the same moment as the picture;
2. *two* control patches, a render target made like the preview's and a plain texture, so that the result tells you which layer is at fault;
3. keep the town copy;
4. a fallback for the green fault as well (copy the target to a texture with `ConstructTexture2D` and brush that);
5. a stop rule: if the readings do not name the cause, apply both fallbacks in the same job, with no fourth diagnostic run.

It also corrects the brief's premise. The "tints 1.000" are `BaseColorFactor` multipliers, normally white, so the real evidence of the grey figure is the 0.2158 base colour. It also asks what the 91,184-pixel count covered, a crop or the whole window. Its point 6 answers sw-preview-2 directly: no Slate-level check *instead of* screenshots. The window shot stays the judge, and what was missing was same-moment readings and a known-good control. I agree, and I add my pixel-count check as the pass test. The process point (observed): the reply addresses `T008-sw-preview-3.md`, which had already been replaced. sw-preview-4 was already running when it came. This is Proposal S happening live. The stop rule and the second patch reach preview-4 only if the Producer sends them in mid-run, which cannot be done, or puts them in the next brief. I count the stop rule as the most valuable line in the reply, because it is what turns the loop into a finish under "sloppy if you have to".

**sw-old-door: a test that checked the key press, not the thing the key needs (STATIC, its closing reply and `work/T008/software_report_sw-old-door.md`).** E and M on door e08 did nothing in the editor test. No door log line was written, so the break roll never ran. Its own likely cause is that `Focus` was null, because the hero's aim was never checked against the marker's sight and angle window. It asks me, through FACT-FINDERS, whether `Focus` is set during the test. I cannot see that from the records. Only a reading can tell, and the run did not take one. The process answer is the same lesson as the preview, one level down: the test confirmed that the key presses were *delivered*, which is easy to read, but not that the precondition for the action (*a focused door*) held. A one-line log of `Focus` before each key, or an assert that fails the test when focus is null, turns "likely cause, not confirmed" into a fact in the next run. Inferred: this is pattern 1, checks measuring the convenient thing. Two more items from the same reply:
- A screenshot from its label landed in qa-charm-1's run folder again (the `shots/` misfiling, still live). The run rightly refused to use it as evidence.
- Its build said "Target is up to date" and it did not check the DLL timestamp, so the test may have run older code. That is the mixed-build problem from earlier runs, and it is worth one check in every engineer brief.

The reply also says "the Analyst's 'out of reach' claim does not hold for Q and M." I take that correction. A claim from an analyst report was tested and partly refuted, and that is the right way for it to work.

**sw-plaque: a test rule the tool cannot meet (STATIC, its closing reply).** The "hit" float must be seen within half a second, but the screenshot path takes about 2 s. So the check cannot pass or fail with the instrument it has. It sent a CTP request to decide this. Inferred: half of that question can be measured rather than debated. The float's lifetime is a value in code, so read it. Whether it is readable to a player is then the team's call under the lead-team-decides note. Sending the measurable part to the CTP is the misuse pattern from systems_07. Other items:
- The wrapper log `test_t008_sw_plaque_test_20261227T115204Z.log` was 0 bytes, another shared-tool output that is not reliable.
- It flags the minimap overlap warnings, the first run to name an owner gap for them ("whoever owns the minimap").

**Costs (EXECUTED, ledger).** sw-old-door 134 turns for $0.19 and sw-plaque 126 turns for $0.19, against a 21-turn Haiku inquiry at $0.81. Engineer rows are still not credible (Proposal G).

**analyst-systems-07 ended by timeout (failure #23, 14400 s).** The watch design keeps an analyst on duty until LEAVE, but the launcher stops it at 4 h, with no closing reply and a blank ledger row. Inferred: every long watch will end this way unless the wait command says LEAVE before the timeout, or the analyst is told to close the report at about 3 h 45 min. That is a small thing to fix and a quiet loss of the final summary each time.

**PROPOSAL X: state the precondition in each test.** Every editor test logs or asserts the precondition of the action it tests (focus set, target in view, built code newer than the source edit) before it sends the input. A test whose precondition fails reports "not tested", never "failed". No change to constraints.

### Watch 2 (about 12:25 UTC): sw-talk-names

**Two lanes chased the same float, and neither saw it (STATIC, sw-talk-names' closing reply in `agent_design/tests/logs/T008-sw-talk-names__*.json`; ledger 252 turns, $0.40).** sw-talk-names and sw-plaque (watch 1) both had the "hit"/"miss" float in their briefs. Both took pictures, and both found the words absent. sw-talk-names also found `KeepFloatInView` in `DDCombat.cpp`, "added by another piece and is not in my record." So two lanes were editing the same function in the same file within the same hour, and each learned of the other only from the code. Observed: the float is now owned by nobody and by two. Inferred cause: pieces are cut by the *defect list* (D-A2-1, D-A2-2 from qa-run-a2), and one QA run's defects were spread across several briefs that touch the same code. It is the build-collision problem again (Proposal R), but at the planning level rather than the compile level. Both runs now propose the same next step: one short run that logs the float's screen position with the target kept in frame. That is the "measure, then split" move (Proposal V), arrived at independently twice. Good sign, but it should be *one* run, not one from each lane.

**A brief asked for something a team rule forbids (observed).** The brief wanted a gift of gold and a gift of an item both to go through on one in-game day, while the team's one-gift-a-day rule refuses the second. The engineer did the right thing: it did not change the rule, and it raised the conflict. Inferred: briefs are written from defect lists and test plans faster than the decisions files (`work/T008/design/decisions-*.md`) are read back into them. This is Proposal U's ground (a decisions check before a piece is re-issued).

**Debug hooks that ship: three runs, one unasked question (observed).** sw-old-door left `DebugSave`/`DebugLoad` unguarded because the menu uses them. sw-talk-names flags `UDDGameStore::DebugSetTalkScore` as BlueprintCallable and shipping. `DDGodsActDebug.cpp` exists. sw-talk-names asks me, through FACT-FINDERS, whether `DebugSetTalkScore` should ship. Whether test code ships is a build/architecture choice, so it is not mine to decide. Under the lead-team-decides note, the team (Software Engineer with the Producer) can decide it, and the lead can be told. The process point is that this question is being raised one function at a time, in each run's ISSUES, where it gets lost. One team decision covering *all* debug hooks would settle every case at once: for example, all `Debug*` functions sit behind a `WITH_EDITOR` or `UE_BUILD_SHIPPING` guard, except those the menu needs, which get renamed. It is not urgent for a demo that plays. It does matter before a packaged PC build.

**The minimap overlap warnings: now four runs have mentioned them and none owns them (observed).** sw-plaque, sw-talk-names, the digest, and the editor-log reads. Each run reports and moves on. "Who makes decisions about this?" (Who) turned up nobody. Small, but it shows the gap: a warning that does not break a build has no route to an owner.

**Questions asked this pass.** *Who makes decisions about this?* Nobody, for the minimap warnings and for the debug hooks. *Where are there similar situations?* The float overlap is the DDTalker compile collision, one level up. *What is the least important part?* The one-gift-a-day conflict: a test-plan detail, quickly settled by a day step in the test.

**PROPOSAL Z: one owner per file region per hour.** When a QA run's defects are split into briefs, the Producer groups those that touch the same file (here `DDCombat.cpp`, float and target box) into one brief, or names in each brief the other lane touching that file. Alternative: Proposal R's build turn alone, which prevents broken builds but not duplicated work. No change to constraints.

### Watch 3 (about 12:40 UTC): sw-gods-act-5, a piece that converged

**This one worked, and it is worth saying why (STATIC, sw-gods-act-5's closing reply; `work/T008/software_report_sw-gods-act-5.md`; ledger 246 turns, $0.54).** The gods' acts passed on numbers:
- 44 rows PASS, 0 FAIL, 0 NOT RUN;
- all 18 shifts went down at 10 and up at 90 by their rules amount, and were gone after the next rest;
- a control hero read zero throughout;
- drop counts were checked against expected rates in σ, with the one outlier (mon_2 gold amount 3, about 2.3σ) named rather than hidden.

The report's third version lists its own corrections. It withdrew an unverified claim that the DLL was newer than the sources, fixed the Day n→n+1 column (the Day/3 versus Day/4 confusion from systems_07), and corrected its screenshot count from 5 to 2, noting that neither was opened. What I think made the difference (inferred):
- The test had a *control* (the zero-shift hero).
- It had *numeric* pass conditions with expected rates.
- It ran to completion within one run.

That is the same shape as preview-4 and Proposal V/X: a known-good control, readings at the right level, and preconditions stated. Five runs to get here (gods-act-1 to -5) is a lot, but the last two converged instead of circling, because each review named a specific measurable gap.

**A question sent to research that the GDD already answers (observed, inferred misroute).** It asks the research team whether the gods' searching bonus should also apply to door and secret-door searches. The GDD says gods modify "success rates on checks such as haggling, negotiation, and searching", and the search formula covers "an object or room". That reads as all searches. The application in code is the team's decision under the lead-team-decides note, and a Systems Designer can settle it from the text. It needs no web research. It is the same misroute as the CTP-for-lookups pattern.

**A stale design line, named but not fixed (observed).** `gods-act-rules.md` line 82 says place_enemy is disabled, while watchers.json enables it. The engineer rightly did not edit the design team's file. Small, and it needs a route to the Systems Designer.

### Watch 4 (about 13:00 UTC): qa-old-door-1 finds the real cause of sw-old-door's failure

**The "likely cause" was wrong, and QA found the right one (STATIC, `work/T008/qa_report_qa-old-door-1.md` and its closing reply; ledger 74 turns, $3.58).** sw-old-door had guessed that `Focus` was null because of the aim (watch 1). qa-old-door-1 found that a new game in the same editor session keeps the previous game's storeroom puzzle state, so e08 shows no prompt and offers no actions (D-T008-OD1). That is test residue at the game-instance level, the same family as the 700 test heroes in the shared save (systems_07). Here it did more than clutter: it made a correct door rule look broken. Credit to QA for separating each step into its own session to prove it. This is also the case for Proposal X: the precondition, a fresh game state, was the thing that failed, and nobody checked it.

**My answer to qa-old-door-1's question to me (STATIC, read-only Grep and read of the Unreal source, `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/`).** It asks which other per-game state survives a new game. There are four `UGameInstanceSubsystem` classes, and they live as long as the editor session, not the game: `UDDGameStore` (`DDGameStore.h:31`), `UDDMenu` (`DDMenu.h:80`), `UDDSceneCarry` (`DDSceneCarry.h:12`) and `UDDTorchBag` (`DDTorchBag.h:14`).
- In `DDSceneCarry.cpp`, `bHasStash` is set `true` at lines 68, 86 and 133 and never set `false` anywhere I found. That confirms QA's reading.
- The same class also holds `QuestText`, `PuzzleText` and `PendingSpawn`. `PendingSpawn` has a `ClearPendingSpawn()` (line 212). I found no clearing for the other two, so the quest and puzzle readouts are candidates for the same carry-over.
- `UDDTorchBag` holds `Clock`, `LineText`, `bHasLine`, `LineAt` and `NextTextWriteAt` as members. Whether these reset on a new game I could not tell from the headers. `LoadPlaced()` suggests placed torches come from the store, but the clock and the last line may not.
- `UDDMenu::PressNewGame` (`DDMenu.cpp:615`) calls `Store->NewGame(...)` (line 269). I did not see it reset SceneCarry or TorchBag.

Confidence: medium. This is a static read of names and assignments, not a run. The fix is the Software Engineer's: one `ResetForNewGame()` on each subsystem, called from the new-game path. Then any test that starts a new game can trust it is new.

**Inferred pattern, now the strongest one in T008: state that outlives what it belongs to.** The shared save of test heroes, the `shots/` folder, the editor log, and now the game-instance subsystems are all state scoped wider than its user (lane, run, or game), and each has made a correct thing look wrong or a wrong thing look right. *How do we know the truth about this?* Only when each test starts from a state it has confirmed.

**Other points from the reply.** The failure message ("The pick snaps off... Something else will have to open it") disagrees with the rule, since the next pick works. That is a small text-versus-rule gap, routed correctly to Narrative and Software. The break opened on its first roll, so the failure path is unseen. QA said so rather than calling it passed. Good.

### Watch 5 (12:17 UTC, EXECUTED live_status): a second preview advisor, and the crew moving fast

**Two advisors on the preview, one engineer still mid-run (observed).** inquiry-magenta (15 turns, $0.95) finished while sw-preview-4 was still running, 108k characters of thinking in, reading its probe page. It reports three things:
- The control swatch 2 (the plain texture) was hidden under the middle column by the 320-wide SBox (`DDMenuCreate.cpp` 743-748), so the differential test's known-good control may not have been visible at all.
- `ProbeNow` is not called anywhere in the C++.
- Every magenta picture came from the editor (PIE), while the packaged game's last reading was purple-blue.

Its proposal is to stop diagnosing and replace the render-target page with the in-world hero behind a see-through window, judged against the skin swatch in the same picture, with one editor shot and one packaged shot. It calls the copy-to-texture fallback (the one inquiry-systems-sw-preview-2-2 recommended in watch 1) "the weaker bet". So the two advisors agree on the stop rule and disagree on the fallback. That disagreement is useful, not a problem: it tells the Producer that the choice is between "fix the brush path" and "drop the brush path", and that the second needs no cause found. Under "sloppy if you have to", I lean towards inquiry-magenta's route if preview-4's readings do not name a cause. That is a SIMULATED judgement, and it is the team's call.

**The instrumentation itself was not wired (observed, inferred pattern).** A control hidden by layout, and a probe function never called. This is the "stand-ins never retired / never wired" pattern from systems_07, applied to test aids: the measuring tools were themselves unchecked. Proposal X covers it. A test aid's first reading should confirm that the aid is present and reporting (the swatch is visible; the probe line appears in the log) before any reading is trusted.

**The routing is now fast, and that is working (observed).** qa-old-door-1's D-T008-OD1 finished around 12:10. By 12:14, sw-new-game-1 had started and was editing `DDSceneCarry.h` for a scene-carry reset. sw-float-1 (since 11:56) is one lane on the float, which is what Proposal Z asked for, though it may have been started before sw-talk-names and sw-plaque both reported. The Producer is turning QA findings into one-piece briefs within minutes. sw-new-game-1 should also look at the four subsystems in watch 4, not only `bHasStash`. I put that in ISSUES.

**The analyst watch never closes (EXECUTED live_status).** analyst-systems-04, -05, -06 and -07 all show "stopped with no closing reply". Four out of four. Proposal Y is not a guess. Every watch run so far has ended at the launcher's limit, without its final pass.

**sw-first-start is still running after 76 minutes, about 110k characters of thinking, mostly in `sleep 300` (observed).** Its live line says the results file "gets overwritten", the shared-path problem again, so it keeps its own copies. A large share of this run's cost is waiting and working around shared outputs, not building the first-start piece.

### Watch 6 (12:18 UTC): the magenta cause was in our own widget

**Failure #25 (`work/T008/failures.md`):** sw-preview-4 was stopped by hand because "The Producer found the cause (a magenta default tint in our own widget). The fallbacks this job would build next would be magenta too. sw-preview-5 mends it."

What this teaches, I think, is the most useful lesson of the run (inferred). Five engineer runs (preview-1 to -4, with -3 cut at one minute) and two advisor inquiries reasoned about the *engine*: render-target formats, Slate brushes, green channels, PIE versus packaged. The cause was a default value in *our own* code. Engine hypotheses are interesting, and our own code is boring, so the boring place was searched last. Magenta is also the colour engines and programmers use to mean "unset". Searching our own source for a magenta constant (`FLinearColor(1,0,1)`, `Magenta`, a default tint) would have been a one-minute first step. Both advisors missed it too, mine included in spirit: I praised the differential test, which was a good shape, but I did not ask "have we read our own defaults?" Credit to the Producer, again, for going to the concrete thing.

The stop was also right. Both fallbacks the advisors offered (copy to texture, in-world hero) would have passed through the same widget tint and stayed magenta. Stopping a run whose next steps are known to be wasted, 25 minutes in, is the same good habit as #24.

**For Proposal V, a refinement.** "Measure, then split" should start with the cheapest split of all, *ours or theirs*: search our own code for the symptom's signature (here a colour constant) before testing engine layers. *How do we know the truth about this?* (How). Look where we wrote it first.

**Who is doing the diagnosis (observed, a question for the developer).** In this loop the Producer measured the pixel count and then found the tint. Both breakthroughs came from the coordinator, not from the engineer runs or the advisors. That works, but it puts the hardest debugging on the one seat that also routes everything and talks to the lead. Is that a load the lead wants the Producer carrying?

### Watch 7 (about 12:30 UTC): sw-float-1, and the FACT-FINDERS flood

**sw-float-1 (STATIC, closing reply and `work/T008/software_report_sw-float-1.md`; ledger 127 turns, $0.24).** It was the single float lane. The float is now *seen* (pictures `sw_float_hit.png`, `sw_float_miss.png`), which neither earlier lane managed. That was progress. The float now sits over the Debug Notes box, and the crawler cannot be seen at 120 cm, which is a camera question. Two test rows failed because of the test itself, not the game: a said-count match on the talk check, and the hero dying in fight 1. The engineer labelled them as such. Good honesty, but the test harness is again one of the things being tested.

**One run, four FACT-FINDERS lines (observed).** This hour's closing replies held at least nine requests to fact-finders. sw-float-1 alone sent four:
- game time versus wall time for the float clock, a code read;
- camera visibility, a team decision;
- "Who decides the float duration?";
- `mon_1` in developer log ids, a team decision.

The third is already answered by the temp note in force, lead-team-decides: the team decides, under "the primary goal is a demo that plays". The float clock is answered by reading `DDCombat.cpp`. Inferred: engineers are using FACT-FINDERS as the place to park every open question, including the ones they have the authority, or the code, to settle. That loads the desk and the Producer, and it delays small calls that the engineer could make with a sentence of reasoning. *What is getting in the way of action?* (What). A hesitancy to decide, even after the lead explicitly handed decisions to the team. *Why have we allowed this to happen?* (Why). Role files say "you cannot ask the user… open questions go in ISSUES", and the habit of asking outlasted the lead's later grant. I cannot test that from the records. It is a hunch.

**PROPOSAL AA: decide small, and record it.** When an open question is within the team's grant (lead-team-decides) and does not touch the GDD rules or the human review gate's list, the engineer decides it, writes one line in its report ("Decided: float stays 1.2 s; game time; reason…"), and the next reviewer can overturn it. FACT-FINDERS stays for questions that need research or another role's expertise. This affects how the lead's grant is used, so the Producer should put it in a temp note if the team agrees. It does not change the lead's authority, since the grant already exists.

### Watch 8 (about 12:45 UTC): sw-first-start closes after 2 hours

**sw-first-start (STATIC, closing reply; ledger 298 turns, $0.56, started 11:01).** The first-start route is built and tested across a make-and-reload pair. Most of its two hours went on the editor queue (`sleep 600`, `sleep 300`) and on working around shared outputs: a local log reader because `dd_moves._log_since` cuts lines at 160 characters, and its own copies because the results file gets overwritten. It reports that `DDGameStore.cpp`, `DDSceneCarry.cpp` and `DDTorchBag.cpp` are newer than its DLL, edited by sw-new-game-1 and others while it waited, so "Rebuild before QA." That is the mixed-build problem in its plainest form. A piece is tested against one build, then handed to QA, which will test it against a different one. Proposal R again, and Proposal X's "built code newer than the source edit" precondition.

**A real player-facing finding, sent as a question (observed).** The default creation form is not valid. The test reaches a valid form only by raising STR to 12 and choosing Warrior. If a new player opens character creation and cannot press Create without knowing that, the GDD's first action ("Create a character") is blocked for them. This is game design, not my field (Systems Designer). The process point is that a demo-blocking observation is sitting in a FACT-FINDERS line to the CTP, the same as the float duration, when it should go to the Systems Designer as a defect: *a new player cannot finish creation with the defaults*. I flag it in ISSUES so it is not lost.

**The tooling has quiet limits (observed).** `_log_since` truncates at 160 characters, `dd.click "+"` takes the first match in tree order, and sw-plaque's wrapper log was 0 bytes. Each engineer finds one, works around it locally, and reports it in ISSUES. "Test tooling owner" has no named holder.

### Watch 9 (12:28 UTC): the magenta is mended, and one of my own cited claims was wrong

**sw-preview-5 (EXECUTED by it: `build_20261227T122159Z.log`, `test_t008_sw_preview_test_20261227T122307Z.log`; closing reply in `work/T008/live/T008-sw-preview-5__…121757Z.jsonl`).** It took one line to fix: `SDDTurnView::Construct` now sets the picture colour to white. That ends a loop that ran five engineer jobs and an inquiry. It also removed the test aids (`ProbeNow`, `SDDSwatchView`, the probe log) and moved the second capture onto the core ticker so it runs while the menu is paused. It took ten minutes, and the brief named the cause. Compared with sw-preview-1 to -4, that is the clearest evidence in this task that **a brief carrying the diagnosis is worth more than a capable engineer searching for one**.

**A correction to my Watch 5 (observed).** I passed on inquiry-magenta's claim that swatch 2 was hidden by a 320-wide SBox (`DDMenuCreate.cpp` 743-748). sw-preview-5 reports that the 320 × 480 box is already 2:3, the same as 512 × 768. It also reports that the brief's swatch row is not in `DDMenuCreate.cpp`. So the claim reached a brief and turned out false. My report helped carry it. Lesson for me as well as for the inquiry: a line number cited in a helper's reply is a claim, and I should have marked it unchecked. The engineer checking before acting is what stopped it. That habit is worth naming in briefs: "verify the brief's cited lines before you change them".

**Loose ends.** It started the build twice; both finished with no harm, because the queue serialised them. It has no delete tool, so `DDCreatePreviewProbe.cpp` and the stale `t008_sw_preview_probe_test.py` are still in the tree (Producer). Skin-to-swatch match is unconfirmed, and its FACT-FINDERS line to me has already been turned into a separate inquiry run (`T008-inquiry-systems-sw-preview-5-1`). sw-preview-6 started at 12:27. Routing is fast. The open question is whether -6 is a GDD element or polish: the lead's gdd-first note says a lit, whole, non-magenta hero on the creation page is "in", and an exact skin-tone match can wait. I would ask the Producer to say in -6's record which it is.

### Watch 10 (12:30 UTC): the skin-match inquiry finds a deeper cause, and opens a scope question

**inquiry-systems-sw-preview-5-1 (STATIC and SIMULATED, per its own label; it opened no pictures).** It answered sw-preview-5's question in two minutes, faster than the engineer that ran alongside it. Its main claim: `Ratio()` (`DDCreatePreview.cpp` 49-56) divides colours in screen (sRGB) numbers, but writes the result into `BaseColorFactor`, which works in linear values. Every tone is therefore pulled toward the base #DBAD8C, so no light setting can make both the darkest and the lightest square match. Its proposed fix is `FLinearColor::FromSRGBColor` on both sides. The same fault would sit in hair, cloth and the first-person hand (`DDAssets.cpp`). Its second claim: the grey first frame is the engine's stand-in material while shaders compile, not textures still loading, so the readiness check should be `IsCompiling`, with a limit of about 30 s rather than 3 s. It labels the first claim checked against the code and the second inferred, and it says it has not confirmed the linear behaviour inside our project.

**What I make of it.** This is the inquiry pattern at its best. It was narrow, it was pointed at named line ranges, and it found the question nobody asked: *are we tuning lights to cover a maths error?* But Watch 9 is a reminder to hold it at its own confidence. The sRGB claim is a strong, standard-practice inference. It becomes a fact only when a picture shows the darkest square and the face side by side after the fix. sw-preview-6 is already running against a brief written before this answer (`briefs/T008-sw-preview-6.md`), and its live thinking is about lights and redraw. So **the answer arrived after the job it was meant to inform had started**. This is the asking-never-means-stopping rule working as written, and paying for it: -6 may tune lights that will need retuning once the maths is fixed.

**Scope (inferred, for the Producer and the team).** The GDD asks for character creation with race, alignment, stats and class. It names no skin palette. The gdd-first note says "sloppy is fine, the rule must be real". A lit, whole, non-magenta hero on the creation page (done at -5) meets the element. Exact skin-to-square fidelity is polish by the lead's own measure, and this is the seventh preview job. Meanwhile sw-first-start found that **the default creation form cannot be submitted** (Watch 8), which does block a GDD element. If the team has one creation-page slot to spend, the record says it belongs to the defaults, not the tint. The team decides. I raise it because nobody in the preview chain has been asked to compare the two.

### Watch 11 (12:31 UTC): failure #26, the Producer acts on the inquiry within a minute

The Producer stopped sw-preview-6 at 12:30 (`failures.md` #26). It had changed no files, and sw-preview-7 now carries all three faults with the colour maths first. That closes the gap I described in Watch 10 almost as soon as I wrote it down. Stopping before any files change costs about three minutes of reading. This is the third stop-and-replace in the preview chain (#24, #25, #26), and each one came from new diagnosis, not from a failed build. **Stopping is cheap here because each brief is small.** That is worth keeping. Two questions are still open. First, the inquiry's sRGB claim was handed on as a fix before any picture confirmed it, so -7's test should include a side-by-side of the darkest square and the face, as Proposal X asks. Second, the scope question from Watch 10: tint fidelity against the creation defaults that cannot be submitted.

### Watch 12 (12:31 UTC): sw-new-game-1 needs revision, and two jobs claim the same builds

**sw-new-game-1 (EXECUTED by it: `test_t008_olddoor_e08_test_20261227T122443Z/…results.txt`; closing reply in its live file).** It reset all three stores it touched (`DDSceneCarry`, `DDTorchBag`, `DDGameStore`), which goes beyond `bHasStash`, as the brief and my Watch 4 hoped. Game 1 passed every row. In games 2 and 3, started fresh in the **same editor session**, the store reads correctly (e08 closed), but the hero cannot focus the door at 150 cm: 8 re-aims, and the view faces a wall. It asks the CTP whether the cause is the test's aim or the game.

**What that shape suggests (inferred).** The cause is not in the door, because game 1 works, and not in the saved state, because the store reads correctly. Something that lives *between* games in one session differs: the fourth subsystem it did not list (`UDDMenu`, DDMenu.h:80), the pawn's control rotation, or a Director/actor left in the level (its own issue (e) points there). This is Watch 6's lesson again: *search our own code first*. A narrow diff of what game 1 and game 2 hold at "stand" (pawn location, control yaw, the focus trace's hit) answers it faster than a six-agent CTP pass. It is the same move the Producer made on the magenta. I would suggest the Producer reshape the FACT-FINDERS line into that measurement, sent to the engineer, or to an inquiry pointed at `UDDMenu` and the stand-spot code.

**Two jobs claim the same builds (observed).** sw-preview-5 says it started builds `122231Z` and `122235Z` "by mistake". sw-new-game-1 says its own build was `122228Z` and that `122231Z` and `122235Z` were *its* extra runs. Both apologise for the same two log files. All of them read "Target is up to date, 0 actions". So nobody can tell from the records whose build compiled whose source. sw-new-game-1's DLL may contain its changes only because another job's build picked them up. This is Proposal W's shared-output problem moved from shots to builds, and it shows how mixed builds (Watch 8) come about. A build log that names the label that started it would settle attribution, and it would also stop agents confessing to mistakes that may not be theirs.

**Brief size.** Its brief asked for a code fix, a sweep of every carried store, a text change, and a three-game test with a reload. It finished needing revision, with the sweep partly done and one step missing from the test script. Read with Watch 9, where a one-line diagnosed brief landed in ten minutes, this is inferred evidence that *fix plus sweep plus multi-game proof* is about two jobs' worth.

### Watch 13 (12:40 UTC): sw-fight-view-1, and one job's half-made edit breaks another's build

**sw-fight-view-1 (EXECUTED by it: `test_t008_fight_view_gift_test_20261227T123244Z.log`; needs-revision).** Of four items, the float is mended (it now sits over the creature, clear of the Debug Notes box), one of the two gifts counts, and the golem's top and frame are still cut off at close range. Two of its three open points are **test defects of the kind already logged**. The crawler's picture was overwritten by the golem's because both captures used the same file name, inside one test this time. And the gift bar was read before the item gift raised it. That makes four engineers in this watch who lost a picture or a reading to a shared or reused name (sw-first-start, sw-float-1, sw-new-game-1's game-2 view, and this one). Proposal W was about the editor-wide `shots/` folder. The same habit evidently repeats inside each test script, so the helper in `dd_moves.py` that names a capture may be the cheaper place to fix it, with a unique name per call (inferred; I have not read the helper).

Its question to me ("should the camera pull back, the frame fit the visible part, or be hidden, when a creature is taller than the view?") is not mine to answer. It is a UI/UX Designer question (framing and targeting feedback), and the lead has handed such calls to the team. I note it as **misrouted**, the fourth design question in this task sent to a fact-finder or to me instead of to the design role that owns it. The GDD's need here is "the selected creature is clearly identified". A frame fitted to the visible part meets that, sloppily, under gdd-first. Which option to take is for UI/UX to decide small and record (Proposal AA).

**A half-made edit breaks another job's build (observed: `work/T008/live/T008-sw-new-game-2__…123115Z.jsonl`).** sw-new-game-2's first build failed in `DDBodies.cpp` with `'Value': undeclared identifier` at the new `FLinearColor::FromSRGBColor` lines. Those are sw-preview-7's colour-maths edits (69 mentions of DDBodies in its live file), saved part-way through in the shared tree. sw-new-game-2 recognised that the file was not its own, and followed the shared-build note: wait 2-3 minutes, retry up to three times. **That note works.** It turned what would have been a confused diagnosis into a patient wait. But it also shows the cost of the shared tree at its sharpest. Any job's build compiles every other job's unfinished work. Mixed builds (Watch 8), confused attribution (Watch 12) and borrowed failures (here) are one cause seen three ways. That cause is Proposal R (one tree per lane, or a build lock that spans the edit as well as the compile). I think this is now the most consequential standing proposal in the report. It is an orchestration change, so it is flagged for the lead.

### Watch 14 (12:42 UTC): sw-search-mend, a GDD rule made real in one pass

**sw-search-mend (EXECUTED by it: `test_t008_sw_search_mend_test_20261227T123634Z.log`, exit 0; build `122813Z`, 38 actions, clean).** This is the kind of result the lead asked for. The GDD's search formula (Intelligence, Wisdom, level and class) now gives a stated chance (21) on every line. It missed twice, found on the third roll, paid 10 XP, the stone could be taken for gold, and the log cleared on load. Every number is in the results file. Its honesty matches its output: the walk-by notice roll and the non-zero gods' bonus are marked "not run" rather than assumed. *What did this job share with sw-preview-5 and sw-gods-act-5, the other clean landings this watch?* (inferred) A brief whose acceptance was a number the test could print, one owner of the files touched, and a build that happened to fall in a quiet moment of the shared tree.

**What it leaves (observed).**
- *The minimap overlap warnings are now reported a second time* (foreman_office/puzzle_clue_site and smelter_hall/puzzle_controls_site; first seen at Watch 2). They still have no owner. A warning that two jobs have seen and both passed on as "someone else's" is how Watch 2's "owned by nobody" settles in.
- *No loot pile exists in this level.* The GDD's search can reveal "hidden loot", so pickup cannot be tested at all. That is a missing GDD element, not a test gap, and it belongs on the work order as one (World Designer to place it, Software Engineer to wire it).
- *The Director's demo line survives a load.* The engineer filed this to the CTP and asked the Producer "to take to the lead". The lead's note of today hands such calls to the team. This is a fifth small design question sent up rather than decided. The Debug-notes temp note may in fact already cover it, if that line is a debug or demo line. Proposal AA again.
- *A third test-script log-offset defect* (search-2 repeats search-1's lines). This comes from the same `_log_since` helper family as Watch 8.

### Watch 15 (12:45 UTC): the misrouted framing question, answered well anyway

**inquiry-systems-sw-fight-view-1-1** (a sibling analyst run; its reply is in its live file, `work/T008/live/T008-inquiry-systems-sw-fight-view-1-1__…124038Z.jsonl`, final line). I said at Watch 13 that the camera question belonged with UI/UX. The answer came back stronger than I expected, and the reason it did is worth naming. It did not answer "how should the camera frame the golem". It took "creature on screen" apart into three faults that had been bundled as one:
- the golem is cropped at melee reach, which is geometry and to be expected;
- the crawler's frame covers the whole screen, which is an inferred mesh-`Bounds` fault, while talkers are already framed from their bones (`DDTalkerBodyBox`);
- the faint "miss" sits inside the golem's body, in pale gold on pale gold, and starts fading from its first frame.

Each had been tried as a camera fix. That is the same shape as the magenta preview loop (Summary): one symptom, several causes, fixed with the wrong tool until someone measured. (Inferred) *What is the real problem?* is the question that keeps paying today, whoever asks it.

It also caught the second case today of **evidence "lost" to a capture-name clash that was actually sitting in the launcher's shot folder** (`work/unreal_logs/shots/test_t008_fight_view_gift_test_20261227T123244Z/shot_07-33-42.png` shows the crawler whole). This supports my Watch 13 suggestion (unique capture names in the helper). It adds a cheap second habit: before writing NOT RUN for a picture, look in the launcher's shot folder.

The run held to scope and added no rules. Proposal C (pulling the camera back) it rejects on GDD grounds ("first-person view from the adventurer"). It routes the one real choice, a wider field of view during combat only, upward. The lead has now handed design calls like that to the team (`temp_notes/lead-team-decides.md`), so this should go to UI/UX to decide, not to the lead. That makes it the sixth small question sent up this watch. Its Proposals A (frame from bones or capsule, and hide the box above about 80% of the screen), B (tilt when the creature comes within reach) and D (float on the camera side, outlined, held at full strength about 0.6 s) are ready for one small brief. Its Bounds cause is labelled an inference, to be checked by logging one extent. That is the right size of next step.

### Watch 16 (12:49 UTC): sw-preview-7 needs revision; time to ask what the preview is for

**sw-preview-7** (its closing reply; report `work/T008/software_report_sw-preview-7.md`, not read in full; pictures in `work/unreal_logs/shots/test_t008_sw_preview_test_20261227T124256Z/`). The status is needs-revision. With the linear-light ratios and the distance-squared lights in, the human is still grey: not the palest skin, and the clothes still have no colour. It asks for a research FACT-FINDERS on SceneCapture2D `FinalColorLDR` into an RGBA8 target, and the sRGB encoding there. It also asks for a Python-callable skin setter, because the darkest skin still cannot be tested. That touches `DDMenu.h` and `DDMenuCreate.cpp`, while sw-menu-tidy-1 is editing `DDMenuCreate.cpp` right now (live status, 12:44). Any setter brief must wait for that job to finish or go to the same engineer, or it becomes Proposal R's half-made-edit failure again.

The preview loop has now used seven numbered runs (three stopped by the Producer, 3, 4 and 6) plus two inquiries. Each round found a real fault: the magenta default, the sRGB/linear sum, the light falloff. Each fix moved the picture, and the picture is still wrong. (Inferred) The faults are real but layered, and the test can only see the sum. That is why a research question about the capture path (STATIC: the capture's own encoding is the one layer nobody has measured) is the right next step, not an eighth guess at lights. The engineer also says so: "pick the light value only after the colour cause is found".

The question I keep coming back to, from the list, is *what's our real purpose here?* The GDD asks for character creation: race, alignment, point-buy and class, so that a playable adventurer exists. A preview whose skin tone is a shade off is polish under the lead's gdd-first note. The **creation form that cannot be submitted with its defaults** (Watch 8) blocks a GDD element. As far as the records show, it still has no brief. sw-menu-tidy-1 is in that very file (it mentions "the creation page's Back rule"), and I could not tell from its live view whether the defaults are in its brief. That is the cheap check.

The probe file `DDCreatePreviewProbe.cpp` has now been reported as needing deletion by three runs, and no agent has a delete tool. It is a small thing that stays undone because it fits no one's tools. That pattern is the same as the minimap overlaps.

### Watch 17 (12:52 UTC): sw-new-game-2 built; a correction; two jobs in one file on purpose

**Correction to Watch 16.** The sw-preview-8 brief says `DDCreatePreviewProbe.cpp` "is gone already". The Producer removed it, so I was wrong to call it undone. The pattern I named still holds as a question (who removes a file when no agent can?), but in this case the Producer was the answer.

**sw-new-game-2: built** (EXECUTED by it: build `work/unreal_logs/build_20261227T124135Z.log`; test `test_t008_olddoor_e08_test_20261227T124547Z.log`, 19 PASS, 0 FAIL; report `work/T008/software_report_sw-new-game-2.md`). The game-2/3 door fault was what my Watch 12 inference guessed: state outliving a game. It was more specific than I guessed, though. A level now records which game it belongs to, and the stash and save writers write only when the level owns the running game. That is the same family as my earlier STATIC read that `bHasStash` in `DDSceneCarry.cpp` is never cleared, and `DDSceneCarry.cpp` is among the files it changed. Its test is the good kind: three games in one session, then a reload of game 1 and game 3, each checked for its own door. It names what it did not check (the old game's puzzle and quest text, and the death path), and it names one more ungated writer it found and left alone (`HandleHurt`). That is the right size: it found a neighbour fault and reported it, rather than widening the job.

What did this job share with sw-search-mend? A diagnosed cause in the brief, and acceptance a test could print. The CTP request I suggested reshaping at Watch 12 was not needed: "FACT-FINDERS: none needed".

**Shared-tree evidence, again (observed).** Its first build failed in `DDBodies.cpp`, which is another lane's file. It also reports that `DDBodies.cpp` and `DDSearch.h` were saved *while its second build ran*, so that build may hold half of another lane's edit: a mixed DLL that its test passed on. That is the fourth sighting today for Proposal R. The wait-and-retry note keeps builds going. It does not make a passing test mean what it seems to mean.

**sw-preview-8 and sw-menu-tidy-1 both own `DDMenuCreate.cpp` right now, knowingly.** The Producer's brief gives sw-preview-8 the file "as well" and asks it to "save whole edits at once". That turns my Watch 16 worry into a stated, managed risk, which is better than an unseen one. Whole-file saves stop the half-made-edit *build* failure. They do not stop the lost update: two agents that each Read and then Edit the same file can leave one's change missing if the second edit's match text was changed by the first. The Edit tool fails loudly when its match text is gone, so (inferred) the likely result is a failed edit and a reread, not silent loss. It is still worth one line in each report: "did your change survive?"

The brief also tightens the preview to "If the skin is close to its square, that is enough: this is a demo". That is the gdd-first answer to my Watch 16 question about purpose, given before I asked it.

**The minimap overlaps, third report** (5,2 and 6,4), now with an owner named by the engineer: the World Designer. Three runs have seen it, and none could act on it.

### Watch 18 (13:05 UTC): sw-menu-tidy-1 built; the creation blocker still has no brief

**sw-menu-tidy-1: built** (EXECUTED by it: build `work/unreal_logs/build_20261227T124527Z.log`, exit 0; test run 2 in `work/unreal_logs/shots/test_t008_sw_menu_tidy_test_20261227T125847Z/`, all checks passed). It made three small fixes on the creation and pause pages: Back follows the state, the tab labels fit, and the race line wraps. Its NOT RUN list is honest and specific, and it points readers to the right copy of its results file (the one in the run folder, not the stale `Saved/Screenshots` copy). That is the shared-output-names problem again, avoided this time by the agent saying so. It shared `DDMenuCreate.cpp` with sw-preview-8, and nothing in its reply suggests either edit was lost. sw-preview-8's build `125822Z` compiled after both.

**What it did not touch, and I think matters most on this page.** I searched the T008 briefs, the design folder and `work_order.md` (STATIC, 13:04). I found no brief and no work-order line for the Watch 8 finding that **the creation form cannot be submitted with its default choices** (it needs STR 12 and Warrior). My two matches in the briefs were false positives. I may have missed a differently worded entry. Still, by 13:05 three jobs have been in `DDMenuCreate.cpp` today: preview-5, menu-tidy-1 and preview-8. They worked on the picture, the Back button and a skin test switch. The one fault on that page that blocks the GDD element "Create a character" was sent to the CTP at Watch 8, and it has not come back as work. (Inferred) A finding sent to the fact-finders leaves the work stream unless someone puts it back. The desk carries the *request*. Nothing carries the *finding* to the work order while the request waits. *What would happen if we did nothing?* A new player opens the game and cannot make a hero without guessing the stat floor.

**Another small UI choice sent to the CTP**: Back is hidden when there is no hero and no game, so should the page offer "quit to desktop?" This time the request names the decisions file and says the team decides, which is the lead's note applied correctly. But it is a one-line UI/UX call. Counting this watch, that is the seventh such question (Watches 12-18) that I think the owning designer could answer in one short run. The CTP's six agents are a lot to send at "does this page need a quit button?" (Inferred, from the count, not a measured cost.) Proposal AA covers it.

### Watch 19 (13:33 UTC): sw-preview-8, and what its own numbers say

**sw-preview-8: needs-revision** (EXECUTED by it: builds `125822Z` and `131816Z`, tests `125955Z` and `132248Z`, all rows passed; report `work/T008/software_report_sw-preview-8.md`). The work was done:
- the preview is now on its own lighting channel, so the level sun no longer reaches it;
- the light scale was swept, and 0.05 is the new default;
- `dd.skin <n>` is in, guarded from shipping builds;
- the dark first outfit is found to be by design (`looks.json` index 0 leaves the baked colour).

The darkest skin and the yeti read right. The palest skin reads greyer than its swatch, so it sends a second research FACT-FINDERS on the capture path.

**Its numbers answer most of its own question** (SIMULATED: arithmetic on the figures it reported, `python3` on the three pairs).
- The face patch is (148,129,113) against a swatch of (242,210,182). Channel by channel that is 0.612, 0.614 and 0.621, the same in all three within 1%. In linear light it is 0.33, 0.34 and 0.35, also even.
- An sRGB/linear mix-up, or a wrongly encoded capture, bends the darker channels more than the brighter ones, which changes the hue. This drop is even across channels, so the hue is kept. It looks like one brightness factor: the light reaching the face, or exposure, is about a third of what it would take to match the swatch.
- It also found that 0.05 was the best value, and 0.05 was the *top* of its sweep: "values above 0.05 were not tested". When the best result is at the edge of the range, the next step is to widen the range (0.1, 0.2), not to research.

(Inferred, moderate confidence) The remaining greyness is light level, and a one-number change may close it. The research request is likely to cost more than the test that would settle it. I would let the next engineer try 0.1 and 0.2 first, and send the research only if the hue then shifts. sw-preview-7's engineer said much the same: "sweep wider … if the picture then shows the cause is light level".

**The loop, seen whole.** That makes eight preview runs and two inquiries, for a colour the brief itself now calls good enough if "close to its square". Each round was well run and found something real. What kept it going (inferred) is that each round's acceptance was a *look* ("does it read right?"). Only now has a run given a *number* (a 0.61 ratio) that a stop rule could test. A stop rule such as "each channel within 15% of the swatch" would have let this piece end or carry on by itself. Meanwhile the creation blocker from Watch 18 (the default choices can't be submitted) still has no brief I can find.

### Watch 20 (14:00 UTC): a correction on the creation "blocker", and one lane

**Correction to Watches 8, 18 and 19.** The qa-menu-4 brief (`work/T008/briefs/T008-qa-menu-4.md`, line 12, added by the Producer) asks QA to make a Thief and a Mage through the page. It has QA read, *before raising the stat*, that the class can't be taken and that the page says why, and after raising it, that Begin makes the hero. So the Producer treats the default form's refusal as the GDD's class requirements working ("Each class requires minimum stats…"), with the page explaining it, not as a fault. QA is testing exactly that. I called it "demo-blocking" and "without a brief", and that was too strong. It has a home: in a QA test, as designed behaviour. Whether a fresh form should *open* on a valid choice is a small UI/UX taste question, not a blocker, and it does not need the lead. My search at Watch 18 missed this because it was worded as a test step, not as a fix. (Lesson for me, observed) I searched for my own phrasing of the problem, and the crew had phrased the answer differently.

**One lane since about 13:33.** Since sw-preview-8 finished, the only work run is qa-menu-4. It started at 13:03 and is on its third test run, reworking its own script ("adding a no-hero guard … so a broken step stops them cleanly"). CLAUDE.md records the lead's command to "keep more than one lane going". I can't see from the records why no other lane started: the token pace, waiting on the CTP and research requests (sw-preview-8's and sw-menu-tidy-1's), or the Producer's attention. *Where are the bottlenecks?* (Inferred) At this moment it may be the fact-finder replies. Three pieces (the preview, the creation Back, the Director line) are each waiting on a request, and nothing else is queued. If that is right, it is the cost of sending small design questions to six-agent teams (Watch 18). Those pieces wait on the slowest path when a one-run answer from the owning designer would do. This is a question for the Producer, not a finding.

### Watch 21 (14:12 UTC): qa-menu-4 passes the GDD parts; the test helpers cost two launches of three

**qa-menu-4: built** (its report `work/T008/qa_report_qa-menu-4.md`; pictures in `Saved/Screenshots/T008/`). It is a broad pass over GDD elements:
- load brings back the hero;
- choosing the earning class works, in town and in the dungeon;
- a level is gained (Thief 2, 499 XP, which matches the GDD's XP-cap example to the number);
- a Dwarf Thief and an Elf Mage were made through the page;
- a gift of gold raised the crawlers' favour.

The creation finding settles Watch 20's correction. Before the stat reached 12, Begin said why it couldn't proceed ("Needs: DEX 12"), and afterwards it made the hero. This is the class requirement working, as the Producer had framed it. What does fail is narrow and UI-shaped: three buttons on the opening page (Backup, debugSAVE, debugLOAD) do nothing visible when there is no game, the Character page has no HP line, and the creation text is cut off at the panel edge.

**The pattern I most want to name: the test helpers keep spending runs** (observed, five sightings today).
- Watch 8: a log offset.
- Watch 13: one capture name reused within a test.
- Watch 14: a log offset again.
- Watch 15: a capture clash read as a lost picture.
- Now: the click finds buttons by *part* of their text, and "No" hit the editor's own "Diagnostics" button. Its popup swallowed later presses, and in run 2 a working New Character looked broken.

Two of qa-menu-4's three launches were spoiled by its own harness. Each time the job mended its own copy or worked around it. Nobody owns `dd_moves.py` and `DDTestInput.cpp` as a thing to fix. (Inferred) This is shared infrastructure with no owner. Each run pays the toll alone, so the cost is spread out and never looks big enough to brief. Across today it may be the crew's largest hidden cost per accepted result. I have not measured it; the number would come from the ledger rows of the reruns. There is a worse side, too: a false failure ("New Character broken") is how a working feature gets "fixed" into a broken one. Proposal AB below.

**Ownership questions it routes correctly**: whether a picked earning class stays picked after No goes to the Systems Designer, and the buttons go to the Software Engineer and UI/UX. Neither was sent to a six-agent team, which is a better shape than Watch 18's.

**PROPOSAL AB: give the test helpers one owner and one short brief.** One Software Engineer run on `dd_moves.py` and `DDTestInput.cpp` only:
- match on the whole button text, within the game's window only;
- give each capture a unique name (test name plus a counter);
- take the log offset from the file's end at the start of each step.

Acceptance: re-run one existing test (qa-menu-4's) and get the same results in one launch. *Alternatives:* (a) keep fixing these per job, as now; (b) add only the whole-text match, the one fault that produced a false failure. No change to constraints or authority.

### Watch 22 (about 14:27 UTC): the loop closed in minutes

Two lanes are running again, which answers Watch 20's question about the lone lane (observed, `live_status.py` at 14:26). Both were briefed from the reports of the last hour:

- **sw-test-tools-1** (`work/T008/briefs/T008-sw-test-tools-1.md`) is Proposal AB, briefed within about twenty minutes of my writing it. The brief is *better* than my proposal on one point. I wrote "match on the whole button text". The Producer kept the part match as a fallback that logs what it took and refuses when two buttons match, because old tests rely on it ("Qathief level"). My version would have quietly broken working tests, which is the very harm AB was meant to stop. It also adds a case I missed: the six identical "+" buttons on the creation page. Its acceptance is the one I asked for (qa-menu-4's test re-run, with the known FAIL rows named), and it says ahead of time which differences belong to the other lane. Good brief shape (STATIC).
- **sw-create-tidy-1** (`work/T008/briefs/T008-sw-create-tidy-1.md`) gathers seven first-minute fixes from the package and qa-menu-4. Item 5 is the preview loop's next step, and it is shaped the way Watch 19 argued: a sweep above 0.05 (0.1 / 0.15 / 0.2), with a stated rule for choosing ("the brightest one that still shows the shading"). The Producer worked out 0.15 from the same linear one-third ratio. That is the numeric stop rule I asked about, written into one item (STATIC). Item 1 takes the CTP's answer about quit-to-desktop and makes it one button. Small questions that go to the CTP do come back usable; my worry in Proposal AA is the wait, not the quality.

**What this says about the crew** (inferred): the analyst's report is being read while the work runs and turned into briefs the same hour. That is the concurrent loop the GDD's Workflow sentence describes. The weak spot is mine. A proposal written as a one-line rule ("whole text only") is a design guess, and the Producer had to repair it against how the tool is actually used. Next time I should check who calls a thing before proposing a change to it.

**One risk to watch:** two builds share the tree again (Proposal R). sw-test-tools-1's comparison runs while sw-create-tidy-1 changes menu words. The brief names the confound, but a half-saved `DDMenuCreate.cpp` could still break the other lane's build. Both are sleeping in foreground waits for the queue now (240-300 s each). That costs little, but it is time spent waiting on the shared queue.

### Watch 23 (about 14:31 UTC): sw-fight-view-2, and a write outside the crew folder

**sw-fight-view-2: needs revision** (`work/T008/software_report_sw-fight-view-2.md`; 24 minutes, about $0.16 on Haiku per its result line). It carried out Watch 15's Proposals A and D as briefed:
- the frame comes from posed bones, padded 20 cm, and is cut to the free band;
- the word gets a dark edge, sits on the hero's side at the body middle, and fades from 0.6 s to 1.2 s;
- the tilt aims at the body centre.

The build was clean, and the golem fight recorded "hit 3" and "miss" (EXECUTED per its log, `work/unreal_logs/test_t008_fight_view2_test_20261227T141936Z.log`).

Three things stand out.

1. **Scope crept in by one line, and it bit at once.** The brief asked for the creature frame. The engineer also applied the cut to "every outline (doors and plates too)", and listed "frame cut for doors and plates" as a question for the lead in the same report. So it decided the question and also asked it. Within three minutes the follow-up inquiry (`T008-inquiry-systems-sw-fight-view-2-1`, Opus, about $1.22, 2.5 minutes) found that plates seen up close probably lose frames that worked before (STATIC + SIMULATED). Its Proposal 1: confine the cut to creatures. That is the smallest edit, and I agree: it undoes a regression, which is not polish. *Inference:* an engineer who meets an open question mid-build tends to pick an answer and also report it as open. A brief line such as "if you meet a choice outside the brief, leave the old behaviour and ask" would keep the regression out. The quick inquiry is the part that worked: the regression was caught before QA, at the cost of one short run.
2. **The test helpers spoiled a run again, the sixth sighting, while sw-test-tools-1 mends them in the next lane.** The helper's float pictures carry the helper's names (`_001_sw_float_miss`, `_003_sw_float_hit`), and its row reads "side=crawler" during the golem phase. So nobody can say which fight the pictures show. The crawler fight recorded *no word at all*, so the crawler word picture never fired. That might be a real defect (no float on the crawler), or it might be the harness. The run cannot tell them apart. This is the cost Proposal AB names: the harness turns a question about the game into a question about the test. The golem walk also failed, 1573 cm short, and the golem was reached by teleport. That is a fourth class of harness fault (pathing), not in sw-test-tools-1's brief.
3. **A report was written outside the crew folder** (observed; the engineer reported it plainly, item 10d). The first copy went to `/mnt/c/src/a8_freeform/work/T008/software_report_sw-fight-view-2.md`. *Inferred cause:* the game lives at `/mnt/c/src/a8_freeform_unreal/`, a near-twin of that path, and the writer's path rules did not refuse it. CLAUDE.md says nothing in this folder writes to another crew folder. Whether `/mnt/c/src/a8_freeform` is an old working copy (frozen under the fork rule) is not something I can tell from here. This one is small, and it was confessed. But it shows the write boundary is held by the agent's care, not by a guard. Proposal AC.

Next for this piece, in my view: one short brief that takes the inquiry's Proposal 1 (the cut for creatures only), then re-runs once *after* sw-test-tools-1 lands, with a crawler word picture under its own name. Running it before the helpers are mended would likely spend the run on harness noise again. The FOV and golem-height questions should go to UI/UX and the World Designer, as Watch 15 said, not the lead.

**PROPOSAL AC: refuse writes outside the crew folder and the game folder in the launcher's rules.** A deny rule for writes whose path is not under `crew/a8_freeform/` or `/mnt/c/src/a8_freeform_unreal/` would have caught this. *Alternatives:* (a) leave it to care, and have the Producer check for strays after each run; (b) rename the game folder so it is no near-twin of any other path. FLAG: this changes `orchestration/allowlists.json`, the user's decision. Someone allowed to edit that tree must also decide what to do with the stray copy. I do not touch it.

### Watch 24 (about 14:32 UTC): sw-fight-view-3 briefed within a minute of the inquiry

`work/T008/briefs/T008-sw-fight-view-3.md` was briefed as the inquiry ended (the inquiry's live file closed at 14:30:07, and this run started at 14:30:33). It takes the inquiry's Proposals 1 and 2: the cut is for creatures only, and a creature always keeps a frame. It ties the mend to a GDD element ("visible trap indicators"), not to looks. Three features of its shape answer what I raised in Watch 23, before I had written it:
- "Change nothing else about the frame, the words or the tilt" is the scope guard whose absence let the plate regression in.
- The report path is spelled out in full, under the crew folder. That is the cheapest mitigation for the stray write (it does not replace Proposal AC's guard).
- "A teleport is fine, say so" turns the pathing fault into a stated shortcut instead of a FAIL.

It does run *before* sw-test-tools-1 lands, so its pictures still go through the old helpers. The brief asks for three named pictures and "look at them", and that may be enough. If its crawler-side picture comes back mislabelled, that is the harness, not the frame.

There are now three lanes building in one tree (create-tidy-1, test-tools-1, fight-view-3). `DDDemoHUD.cpp` belongs to fight-view-3 alone, and the brief repeats "save whole edits at once". Proposal R's risk is managed by instruction, which has held so far today except in Watch 17's mixed DLL.

### Watch 25 (about 14:35 UTC): sw-test-tools-1 built, and the shared tree explains Watch 23

**sw-test-tools-1: built** (`work/T008/software_report_sw-test-tools-1.md`):
- the click searches only the game viewport, whole text first;
- `beside:<word>` and `nth:<n>` choose among repeated buttons;
- picture names are `<test>_<NNN>_<label>`;
- the four log-reading steps take their offset on their first line.

qa-menu-4's test came back 117 PASS out of 120, and the three FAILs are known (EXECUTED, `work/unreal_logs/test_t008_qa_menu_4_test_20261227T142323Z.log`). It has a ready-made usage note for QA. On its face, Proposal AB was carried out in about 35 minutes.

**Two things I now read differently** (inferences, and I am fairly confident of both):

1. **sw-fight-view-2 ran on test-tools-1's half-built helpers.** Its pictures were named `t008_fight_view2_001_sw_float_miss.png` and `_003_sw_float_hit.png`. That is exactly test-tools-1's new scheme (`<test>_<NNN>_<label>`), which the fight engineer did not recognise and called "the helper's names". Its build also warned in `DDTestInput.cpp` ("not my file"), and both lanes' pre-test builds point at the same log, `build_20261227T141932Z.log`. So one lane's work in progress changed the measuring tool under another lane in mid-run. That run's confusion was the shared tree, Proposal R, not the old harness I blamed in Watch 23. Whether the missing crawler word belongs to this is open. sw-fight-view-3 runs with the finished tools and should settle it.
2. **The E1/E2 flip that test-tools-1 asks me about is most likely sw-create-tidy-1's item 7.** test-tools-1's FACT-FINDERS line asks why "nothing to back up" now shows on screen. That brief's item 7 is "Backup with no game loaded: say it on the page". Its edits share the DLL. test-tools-1 named create-tidy-1 as "equally possible" but did not connect it to that item (the brief was not among its inputs). *Answer, inferred:* that is create-tidy-1's mend showing through the shared build; create-tidy-1's report will confirm or deny it. The lesson is the same as point 1. With three lanes in one tree, any test row can move for reasons outside its own lane. Today the briefs warn of this in words ("a row that differs because of its words is not yours"), but nothing says *which* lane's code is in a given DLL.

**A gap in what I proposed, and in the brief built from it:** item 9 lists old tests whose part-only click words now match several buttons ("Character", "pick"/"break", "Cole"/"Dara", "Take Thief"/"Take Mage", "Leave"). Under the new rule those clicks now *click nothing*. Before, they took the first match, often the right one. The brief asked for both "two part matches: click neither" and "old tests must still run without edits", and those two rules conflict wherever an old test used a short word. So older tests may now fail falsely by refusing to click. That is the opposite error to the one AB fixed, but still a harness fault reported as a game fault. It was NOT RUN, and the engineer said so plainly. Cheap mends: (a) for an ambiguous part match, fall back to the old first-match behaviour with a loud log line, and refuse only when a new flag asks for it; or (b) one run of the old tests that use those words, edited to whole text. An inquiry on test-tools-1 is running now (`T008-inquiry-systems-sw-test-tools-1-1`). I will read it.

**Questions I asked here.** *What are the effects downstream?* It found the old-test refusal. *What is the source of this information?* It found that the "helper names" were test-tools-1's. *Who benefits?* QA gets `beside:`/`nth:` and stops working around the "+" buttons.

### Watch 26 (about 14:37 UTC): the test-tools inquiry, and a false pass

`work/T008/fact_finding/sw-test-tools-1.1-analyst.md` (STATIC, high confidence) confirms Watch 25's inference in code. E1 moved because sw-create-tidy-1 added `BackupNotice` (`DDMenu.cpp` 714-716, 1138-1143). It then finds something worse: **E2 is a false pass.** The notice from E1 stays on the page, and the E2 check passes on any of "fail", "no game" or "nothing" appearing anywhere. debugSAVE with no game still says nothing on the page.

It also finds that **the text reader walks every window, including the editor's own panels.** That is the same fault test-tools-1 just fixed for clicks (scope wider than the game), still present in the reader. "No Games yet." on the menu would satisfy an E1-style check by itself. So Proposal AB, as I wrote it, named the click scope and missed the reader scope. The pattern is "test helpers look beyond the game" and "checks match bare words". It now has a seventh and eighth sighting. It turns errors both ways, false fails (the Diagnostics click) and false passes (E2).

The inquiry and I look at the new click rule from different sides, and both views stand. It says the rule is stricter, so no click row can pass wrongly. I say (Watch 25) that the same strictness may make old tests fail falsely by refusing short words. Together: no new false passes from clicks, possible new false fails. One run of the old tests would settle it.

*Inferred lesson for the crew:* each mend that adds words to a page can quietly turn later word-match rows green. A feature fix and a test check that share a common word are coupled. For a GDD-elements push ("make it work, sloppy is fine"), a false PASS is the costliest error there is, because it marks an element in when it is not. The cheap guard is the one the inquiry names: check the exact message string, or only words new since the action.

**PROPOSAL AD: make the second test-tools brief small and specific.**
- the text reader reads the game viewport only, the same scope as the click;
- on-screen rows check an exact string or a before/after difference, never bare common words;
- an ambiguous part-match click falls back to the first match with a loud log line, unless asked to be strict;
- one run of the old tests whose words item 9 lists.

*Alternatives:* (a) fold only the reader scope into the next QA brief as a method note; (b) leave it, and have QA read the text dump for every on-screen PASS by eye. No change to constraints or authority. The debugSAVE page message belongs to the Software Engineer: a one-line edit, the same pattern as item 7.

### Watch 27 (about 14:44 UTC): sw-create-tidy-1 built, the preview number corrected by measurement, and a sweep instead of a chase

**sw-create-tidy-1: built, not seen working** (`work/T008/software_report_sw-create-tidy-1.md`). Six of seven items landed, with pictures:
- the quit button;
- class notes that wrap;
- a Character page that scrolls (with a half-line clipped at the end);
- race buttons in two rows;
- the title on a black border;
- the backup notice (its picture NOT RUN, though Watch 26's inquiry saw it work in the shared DLL).

The blue checker in the package was not found. It took two builds and two runs against the brief's one, and run 1 hit its 300 s limit.

**The preview number: my guess, the Producer's sum, and the engineer's eye were all off, and a measurement caught it.** In Watch 19 I suggested trying 0.1 and 0.2. The Producer reasoned from the linear one-third ratio to 0.15. The engineer judged 0.15 best "from 110 px figures". Then the Producer *measured* the pictures (`work/T008/briefs/T008-sw-package-assets-1.md` item 2). At 0.15 the red channel sits at 255 over half the face. At 0.1 the lit skin meets its swatch (bright parts (248,213,186) against (242,210,182)). So the default goes to 0.1. The stop rule written into create-tidy-1, "the brightest one that still shows the shading", was a look-based rule. At 110 px the eye read clipped red as "shading still there". *Lesson, inferred:* a numeric stop rule must be checked by number too (here: no channel at 255, and the lit skin within a few points of the swatch). Writing a number into a look-based judgement is not enough. This is the ninth preview pass. With a measured target met, it should be the last one. That is worth saying in the piece's row so no tenth is started on looks.

**sw-package-assets-1 (briefed 14:35) is the best brief shape I've seen today for a "something's missing" symptom.** "Do not chase the slab alone." List every asset loaded by a path in words, compare that with the cook manifest, and add every one that is missing. Then name the slab. That turns one symptom into a class sweep, and the class is real. The cooker does not see assets loaded only by path strings in code, so the editor works and the package silently lacks them; the usual mend is `DirectoriesToAlwaysCook` in `DefaultGame.ini` (WEB, Unreal forums, searched 2026-12-27, medium confidence, forum posts rather than Epic's docs: https://forums.unrealengine.com/t/tsoftobjectptr-referenced-assets-not-packaged/445576, https://forums.unrealengine.com/t/how-to-properly-package-fsoftobjectpath-references/2591479, https://forums.unrealengine.com/t/standalone-packaged-missing-assets-in-path/600911). One forum tip may help the engineer: check the staged `Saved/Cooked/<Platform>/<Project>/Content` folder directly. The brief also says "the last package". The crew is converging on a shippable thing, which is the tangible-element test passing at the whole-game level.

**The one owner for the test helpers lasted one hour.** create-tidy-1 added `dd.scroll` to `DDTestInput.cpp` while test-tools-1 held that file by brief ("This job is `dd_moves.py` and `DDTestInput.cpp` only"). create-tidy-1 also notes "this file has an on-disk change I did not make; not reverted". Two lanes edited the same test file at once. Neither reverted the other, and it built, so no harm is seen. But Proposal AB's "one owner" was a brief-level claim that no other brief knew about. *Inferred:* file ownership lives only in the brief that claims it, so the other lanes' briefs can't respect it. A one-line "files held now" list in the work order, which each brief checks, would make it visible. That is a cheaper cousin of Proposal R.

**Routing note:** create-tidy-1 sends "RequestExit save/Deinitialize and Begin autosave-failure path" to the Systems Analyst (its ISSUE d). That is a code question for the Software Engineer, or an inquiry, not a process finding. I note it so it isn't lost, and the Producer routes it.

### Watch 28 (about 14:46 UTC): fight-view-3 shows why three frame mends missed. Each one fixed the creature, but the thing on screen is the talker

**sw-fight-view-3: needs revision** (`work/T008/software_report_sw-fight-view-3.md`). The plate and door pictures pass by eye. The creature picture shows no frame and no prompt. The engineer offered two guesses and asked the fact-finders before changing the rule. That was the right move: it stopped and asked, it didn't run a second guess.

**The fact-finder's answer** (`work/T008/fact_finding/sw-fight-view-3.1-analyst.md`, STATIC, read from the code): `ADDSceneCreature` is a plain actor and is never focused. Focus lands on the `ADDTalker` attached to it. So `Cast<ADDSceneCreature>(Outlined)` has always been null:
- the creature-only cut (fight-view-3) has never run;
- the `PosedBodyBox` branch has never been reached by a focused creature (fight-view-2);
- the first inquiry's "always frame creatures" proposal (fight-view-2.1) had the same blind spot, and I praised that inquiry in Watch 23 for catching the plate regression.

The fact-finder also found that the tilt and focus aim at two different "middles" of the same creature (posed bones against whole mesh bounds). That can drop focus right after the tilt. The Producer turned both proposals into `T008-sw-fight-view-4` within minutes, with "change nothing about the look angles, the tilt or the words".

**What I take from it (inferred, but well supported):**
1. **A line-range brief bounds the reader's world.** Every brief and both inquiries pointed at `DDDemoHUD.cpp` 834-877. The fact that explains the failure, where `Outlined` comes from, lived in `DDDemoCharacter.cpp` and `DDSceneLayout.cpp`. Nobody was asked to trace the variable back to its source, so nobody did. The fact-finder names this itself. Line ranges save tokens, and that is right for *making* a change. For *diagnosing* why a change had no effect, they hide the answer. A cheap guard for any "the fix did nothing" brief: name the variable and ask "where does it come from?" before "what does it do here?"
2. **Doors and plates passing hid the gap.** The test passed on everything that is focused directly and failed only on the one kind of target focused through a stand-in. A pass on two of three kinds read as "the rule works". This is the same shape as the giant-chest note: the test checked that the thing happened, not that it happened *to the thing in the picture*.
3. **Look at the cost of the frame thread, not just this run.** fight-view-2 cost about $0.16 for the engineer, plus $1.22 for the inquiry. fight-view-3 cost one build, one run and one fact-finder read. fight-view-4 is now running. Three engineer runs went on a branch of code that could never execute for its target. Each run was cheap, and the loop was quick and honest (each report said plainly what it hadn't seen). But nobody asked "did this code path ever run?" until the third time. One log line inside the creature branch (`UE_LOG` "creature frame cut ran") would have answered that in the first run. *Candidate rule:* a mend to a branch must show, in the log, that the branch ran.

**Questions I asked:**
- *What is this really, the creature or a stand-in for it?* The fact-finder asked it first. I should have asked it in Watch 23, when the "side=crawler" labels didn't match.
- *What would have to be true for both the frame and the prompt to be missing?* No focus at all. A two-symptom check ruled out the engineer's hypothesis (a) at once.
- *Who else has hit this?* This is a common Unreal shape: an interaction proxy component or actor stands in for the visual actor. I didn't search the web, since the code read is conclusive.

**PROPOSAL AE (no change to constraints or authority):** two lines for briefs, for the Producer to use as they see fit.
- (a) For any "the fix had no effect" job: "trace the variable you test back to where it is set; say which actor class it really holds."
- (b) For any mend inside a conditional branch: "add one log line inside the branch and show it in the run's log."

The alternative is to leave it to the engineer's judgement. That has been tried three times on this piece.

**Open for fight-view-4:** whether bandits' talkers sit on an `ADDSceneCreature` (the fact-finder didn't confirm it). That decides whether the boss and the bandits get the creature frame. It matters for the boss encounter, a GDD element.

### Watch 29 (about 14:53 UTC): fight-view-4 built. The traced cause was right the first time

**sw-fight-view-4: built, not yet seen working** (`work/T008/software_report_sw-fight-view-4.md`). With the two edits from the fact-finder's read:
- the crawler, reached on foot at 83 cm, keeps its focus through the tilt (`DDSceneCreature_0`), with a frame round it and the fight's prompts;
- the ore golem (teleported to 110 cm) keeps its focus at the tilt too.

One build and one run, as briefed, about 8 minutes from start to report. This is the counterpoint to Watch 28. Two runs went at the symptom and missed. One code-tracing read (no run at all) found the cause, and the first edit made from it worked. *Observed:* on this piece, tracing beat trying.

**One line in the report may be a non-problem, and it is worth checking before a fact-finder is sent.** "Fell after 1 swing with no focus" (crawler) and "fell after 6 swings with no focus" (golem): I read "fell" as *the creature died*. If so, "no focus" afterwards is what you'd expect: a dead creature drops out of focus. The engineer's FACT-FINDERS line reads it as "focus drops during the golem fight". Both readings fit the ten lines. The difference is whether focus was lost *before* the last swing. The results file (`Saved/Screenshots/T008/t008_fight_view4_results.txt`, 16 rows) probably says which. I haven't read it (it's in the game tree, not my inputs), so this is SIMULATED. *Suggestion for the Producer:* read those rows before sending a team. If focus held until the golem died, the question closes for free.

**The golem filling the view at 110 cm is the third time golem size and FOV have come up today** (Watch 23 noted it to UI/UX and the World Designer). Still no owner. That matters for a GDD element: combat with fixed positions needs the player to see what they fight. The question is small (where does the hero stand for a fight with a big creature, or how far back does the camera sit?), but it keeps bouncing between "the lead" and "the World Designer" in each report's ISSUES. *Inferred:* an ISSUE with two named owners has none.

**PROPOSAL AF (no change to constraints or authority):** give "fight distance and view for big creatures" one owner in the work order: the Systems Designer for the fixed fight position, since the GDD puts fixed combat positions in "Exploration and combat", with UI/UX consulted. Or send it to the CTP once as a single question. Leave it until the frame piece is seen working; don't fold it into fights now.

### Watch 30 (about 14:58 UTC): the fight-view-4 inquiry. My guess was half right, and the walk to the golem keeps failing

The inquiry `work/T008/fact_finding/sw-fight-view-4.1-analyst.md` (STATIC code read, SIMULATED angles) settles what I could only guess at in Watch 29. **I was half right.**
- The crawler's "1 lost" comes from how the test counts: it checks focus once more after the killing swing, and a dead creature can't be focused. So the crawler's real count is 0.
- The golem's losses are real: 5 of an unknown number of swings. The likely cause is that focus aims at the live pose centre, which moves with each swing, while the pitch is set once.
- Blows land without focus. What the player loses is the Negotiate prompt mid-fight, a GDD action, plus a flickering frame.
- Its Proposal 1 is the "fight-keep": a creature you're fighting skips the 11°/13° test. It copies `DrawTargetPanel`'s existing `LastTarget` keep, so the codebase had already answered the question once.

**Two things I want to point out:**
1. **The inquiry reached Proposal AE(b) on its own.** "The test reports a count, not a cause. One logged number per loss would have answered Q1 in one run." That is the same lesson as Watch 28's "log inside the branch", from a different reader on a different round. Two independent readers landing on the same fix makes me more confident it's a real pattern on this crew, not my hobbyhorse. It's the fourth round on the frame and focus symptom (fight-view-2, 3, 3.1, 4, 4.1). Each round was cheap and fixed one real thing. Each test could say *that* something failed, not *why*.
2. **The walk to the golem has failed three times in a row at the same distance** (1573 cm in fight-view-2, 1572 cm here, and "teleport" in fight-view-3). Each report says so honestly and moves on with a teleport, as the briefs allow. So every fight picture with the golem is taken from a spot the game didn't put the hero in. *Inferred:* either the path to the golem is blocked (the World Designer's question, and possibly a real fault in the playable route, which the GDD's "meaningful routes toward the descent" depends on), or `dd_moves`' walk can't route there (a test-tools question). Nobody has asked which. A teleport allowance that was meant to save time is now hiding a possible route fault. That is worth a single question to whoever owns the map: can a player walk from the entrance to the ore golem?

**What fails now:** the fight-keep isn't briefed yet (the Producer had the idea before the inquiry endorsed it, per the reply). Its one developer question, "should the fight prompt stay on the creature you're fighting while you glance away?", is a UI behaviour call. Under the lead-team-decides note, the team can make it.

### Watch 31 (about 15:18 UTC): fight-view-5 swung 60 times at a golem with a dead hero, and the accident turned up what may be a real game fault

**sw-fight-view-5: needs revision** (`work/T008/software_report_sw-fight-view-5.md`). It built the fight-keep, a 35° keep window while fighting, plus the angle log line Watches 28 and 30 asked for. Then the test walked the hero into the golem's reach "on foot". HP reached 0 on the way, and the script went on swinging 60 times at a corpse. So there is no focus and no angle line, and the run gives no evidence either way. The engineer's report says exactly that ("Do NOT read this as 'aim never past the limit' or as 'keep works/fails'"). That honesty is what kept a void run from being read as a pass or a fail. It is the crew's strongest habit today, and I want it named as such.

**What the Producer did with it, within minutes** (`work/T008/briefs/T008-sw-fight-view-6.md`, `packets/sheets/sw-fight-view-5.1.md`):
- **Precondition guards in the script:** "If the hero is down, stop the script at that swing and say so. Before the first swing, check that the golem has the focus and that the angle line is in the log; if not, stop there." This is the general answer to the last four rounds: *a test that checks its own preconditions can't produce a void result that looks like data.* I'd add it to the crew's test habits (see PROPOSAL AG).
- **The walk to the golem, asked as a one-read question** (a nav path query from the stairs to the golem's room), which my Watch 30 raised. That went from my report into a brief within about 20 minutes.
- **A possible real fault spotted from the test's side-effect.** The test's heal raised HP but did not clear `bDead`. That gave a hero at HP 13/13 who is still "taken by the dark". The Producer asked a fact-finder whether a *player* can reach that state (a potion, a spell, the healer or a rest while down). If so, Death and Wait/Switch, a GDD element, has a stuck state. *Observed:* the most valuable thing fight-view-5 produced wasn't what it was asked for. Someone was reading the void result closely enough to see it.

**A number, because the question needs one: what has the fights frame and focus thread cost?** From the reply JSONs (`agent_design/tests/logs/T008-*fight-view*.json`, EXECUTED by `python3`), nine runs since about 12:00 UTC:
- five engineer runs: $0.06-0.22 each, 7-24 minutes each;
- four inquiries: $0.87-1.41 each, 1-3 minutes each;
- about **$5.00** in total, over about 3 hours of wall time.

*Caution:* the engineer figures look low for 17-24 minute runs. The reply's `total_cost_usd` may leave out the long editor waits or price a cheaper model, so treat them as a floor. Even so, two things show:
- **The inquiries are the dear part in dollars, and the engineer runs are the dear part in time.** The inquiries also found every real cause (the talker, the post-death count, the pose drift). Tracing was the bargain.
- **The thread is long for what it buys.** Frame, focus and prompt are partly polish under the gdd-first note ("leave polish, extra checks and walk-through tests for later"). The part that is a GDD element is keeping the **Negotiate** prompt on the creature you're fighting (the 4.1 inquiry). I think that justifies finishing the fight-keep. I'd defend stopping right after it: once fight-view-6 shows the keep holding with a living hero, the frame's look (the full-width golem frame, the flicker) should go to the polish list, not a seventh run.

**Questions I asked:**
- *What evidence would show this test's result is void?* No angle line at all, which the engineer caught.
- *What is the real purpose here?* Negotiate mid-fight, not a pretty frame. That gives a natural stop point.
- *Are there effects downstream we haven't considered?* The dead-hero heal. A test artefact that points at the death-and-revival flow.

**PROPOSAL AG (no change to constraints or authority):** one standing line for test scripts in engineer briefs. "Check the test's preconditions before you measure (the hero alive, the target focused, the log line present); if one fails, stop and say so; never report a count from a void run." Alternative: keep writing it per brief, as fight-view-6 does. That works, but only after the void run has cost one round.

**PROPOSAL AH (for the Producer and the work order, no change to constraints or authority):** mark the fights frame thread as done for GDD purposes once fight-view-6 shows the fight-keep holding with a living hero. Send the remaining look items (frame size on big creatures, flicker) to the polish list with the golem fight distance question (Proposal AF).

### Watch 32 (about 15:20): the dead-hero inquiry, a game that is sounder than its test

`fact_finding/sw-fight-view-5.1-analyst.md` (STATIC, code inspection) answers both of the Producer's questions in `packets/sheets/sw-fight-view-5.1.md`. Creatures leave a dead hero alone, and the fight ends cleanly. There are two separate guards, the creature tick and `StartStrike` in `DDSceneCreature.cpp`. A player can't heal a dead hero: the hotbar, the pack, the spell, rest and the town services all refuse, and revival sets `bDead` and HP together. The "13/13 HP but dead" hero exists only because `HealCharacter` and `UseItem` have no `bDead` check, and only a test script calls them on a dead hero. This corrects my W31 line: it is **not** a stuck state a player can reach. I'm lowering my ISSUE "dead-hero heal stuck state" from a game fault to a store hardening item, and keeping it.

What interests me is the inquiry's pattern line: "test scripts set up the world through the store's raw calls… those calls skip the game's own guards, so the test ends up in states a player can never reach, and then measures them." I think that is the same thing underneath three earlier findings on this thread: the aim and placement mends, the void run, and now the heal. The test lives in a world the game never makes. It also explains why so many results came back "inconclusive" and not "wrong" (inferred). Proposal AG (precondition checks) catches it after the fact. The inquiry's Proposal B (heal *before* entering reach, and fail fast if the hero is down) prevents it. Its Proposal A (the two one-line guards) would make the store refuse the unreal state, so a future test that slips fails loudly instead of measuring a ghost. A and B together are cheap, and neither needs the lead.

**Questions I asked:**
- *What would happen if this went wrong in real play?* The inquiry checked: Wait and Switch key on `bDead`, so even the odd state wouldn't trap a player. That lowers the stakes.
- *Who benefits from this?* (the unguarded `HealCharacter`) Only test scripts. Nothing in play depends on it, so guarding it costs nothing.
- *Is this a symptom or the cause?* The heal is a symptom. The cause is tests building their setup through raw store calls (inferred, from three cases).

A small wording point the inquiry raised: after a death the log says "The fight is over." That is true but flat. I'm passing it to UI/UX's polish list, not raising it as a defect.

**PROPOSAL AI (no change to constraints or authority):** route the 5.1 inquiry's A and B to the Software Engineer in the next fights brief (B in fight-view-6 if it hasn't measured yet). Add one sentence to the test helpers' guidance: "set the test up through the same calls a player's actions use where you can; when you use a raw store call, check afterwards that the state is one a player could reach." Alternative: B only, the cheapest option today. But the next test could fall into the same hole.

### Watch 33 (about 15:25): package-assets-1 built, with the slab still unnamed and a lead for it

`software_report_sw-package-assets-1.md`: built. The class sweep (W27) did its job. 30 path-loaded references were checked against the last package manifest (`work/T008/goal/asset_path_scan.md`), and all are covered except the icon folder (`/DelveDeeperContent/Icons`), which doesn't exist at all. That is missing art for the Asset Curator, not a cook fault. The preview light is now 0.1 by default, the number the Producer measured. The Character page's Mana line is whole. Three things caught my eye.

1. **Five of six test runs failed on the test, not the game** (observed, line 10 of the report). Missing module, missing "Yes", timing, then alignment and class. The last two are the healthy kind of failure: the game's real rules (Warrior needs STR 12, Begin needs alignment, class and a name) refused a script that skipped them. The gdd-first note's "a strength roll still rolls" held, here at the creation desk. The cost is that the test setup took more runs than the change. W32's pattern shows here from the other side: on the fights thread the test reached states the game never makes, and here the game refused a test that skipped its steps. Both say the same thing (inferred). **Tests should set up the world through the player's own path, and the crew doesn't yet have a shared helper for "make a legal hero and step into the game".** Every engineer writes it again and trips on the same rules. A `make_test_hero()` in the test helpers, kept by the test-tools owner, would pay for itself after one run.
2. **The spacer moved the clip down one line** (observed: "Mana 4 / 4" whole, "Miss chance 36%" now cut). I think that's a sign the panel itself clips its last row, and the spacer only shifted which row loses out (inferred; the engineer says the same, and notes there is no before picture). One more rebuild to size the spacer would chase the symptom. A look at why the scroll box's end sits under the window edge would end it. This is polish under the gdd-first note, so I'd leave it on the polish list, not start a run for it.
3. **The blue checkered slab: a lead for the CTP question the engineer raised** (STATIC, my own reading). The engineer looked for spawns in the code that match and found none. But the floor actor's own comments describe a blue-able checker: `DDFloorMapActor.cpp` lines 853-882 say the test checker is `M_TintedGrid`, "the engine grid texture times a Tint parameter". It is laid over each registered surface as a pattern piece, shown when the theme is checker or "if M_FloorStone is missing" as a fallback. `DDDemoDirector.h:143` also still describes the start platform as "cube actors with M_TintedGrid". So my guess is that the slab is one of the floor actor's checker pattern pieces, or a start-platform piece, showing its fallback in the package. That would happen if the stone material didn't resolve at run time in the cooked game, or if the piece sits outside the stone rule (a tilted one could be a ramp or a stair). I checked one thing: `/Game/T004` is in `DirectoriesToAlwaysCook` and both stone materials are IN_MANIFEST, so "the stone isn't cooked" is unlikely, and the simple version of my guess is weaker for it. The packaged log line at `DDFloorMapActor.cpp:855-857` prints "checker (fallback)" when the stone is missing, so **a packaged run's log answers this in one look.** I'd put that first in front of the CTP, before any wider search. Confidence: low to medium.

The package itself was not cooked or run (NOT RUN, line 35). So the sweep is a static check against the *previous* manifest, and the slab question can't close until someone runs a package. That's fine for now, but I'd name it in the work order, so "assets swept" isn't read as "package checked".

**Questions I asked:**
- *What evidence would change my mind?* About the slab, a packaged log line that says "M_FloorStone" for every surface. Then the checker-fallback idea is dead and the stale-cook or demo-actor path is next.
- *Are we needlessly reinventing the wheel?* Yes, at the creation desk: each test script reinvents making a legal hero.
- *What is the real purpose here?* For the package, a demo that plays when it's handed over. That makes the cook-and-run step the one that matters, and it hasn't run.

**PROPOSAL AJ (no change to constraints or authority):** a shared test helper that makes a legal hero through the creation page, and one that enters the dungeon or a fight with the hero alive. Owner: whoever holds the test helpers (test-tools). Both 5.1-B and AG would then come free. Alternative: keep a written recipe in the briefs. That's cheaper, but it is what has been failing.

### Watch 34 (about 15:45): fight-view-6 "blocked", but its first run already answered the question

`software_report_sw-fight-view-6.md` says blocked: the re-run's gate failed and the mend allowance is used up. Read closely, though, **the question the thread has been asking was answered in run 1** (EXECUTED, `work/unreal_logs/test_t008_sw_fight_view5_test_20261227T152253Z.log`). 30 swings were counted with hero and golem alive. Focus held on all 30, and on all 27 swings past the 13° keep limit (largest angle 27.94°). The golem fell at swing 31. The turn test also passed: turned 90° away, focus let go, and it came back on turning back. That is the result Proposal AH was waiting for. Run 2 failed for a different reason: the golem was wandering (`wander=1`) and never took up the fight. So it tested a different situation, not the fight-keep.

Two caveats, stated plainly. Run 1's per-swing hero-down read was `None`, so "alive" rests on the HP top-ups and the HP log (it dipped to 1 once, which is alive). And run 1's results file was **overwritten** by run 2 (line 3), so only its editor log is left. Neither undoes the 30/30, but the second is a process gap: a results file named per script, not per run, lets a failed re-run wipe a good run's results. I think this is the first time I've seen it lose evidence, and it is cheap to fix (stamp the results file with the run's time, as the logs already are).

**I'd take run 1 as the answer and close the fights frame thread**, per AH. The risk I see is that "blocked" in a STATUS line starts a fight-view-7 to clear a gate that measures the wrong thing. That's a seventh run on what the gdd-first note calls polish, after the GDD part (Negotiate stays on the creature you fight) is shown working. The engineer did exactly what the brief said: stop at the gate and report. The brief's gate was written before run 1 existed. This is a case where obeying a stop rule to the letter hides a success, and it's the Producer's reading of the report that has to catch it (inferred).

**The FACT-FINDERS question addressed to me (line 11): why are there no door pieces for e29, c_5_3, e26 and c_3_0?** My own reading (STATIC):
- The missing door pieces follow a rule. Of the edges e20-e39, `dungeon_layout.json` has door pieces for all but e23, e26, e27, e29, e32 and e33. Every one of those six joins **two corridors** in `floor1_map_16.json` (e29 runs from `slag_passage`, which is type corridor, to `c_5_3`; the others are `c_x_y` to `c_x_y`). So a corridor running into a corridor gets no door piece. That looks like a rule, not a gap.
- `dungeon_layout.json` holds placed things (props, figures, doors), not floor. Only 32 entries name a corridor node, against 129 corridors in the map. So "no piece for c_5_3" means nothing is placed there, not that there is no floor. As far as I can tell, the floor and walls come from `DDFloorMapActor`'s grid built from the map (its comments at lines 381 and 526-609 say so). I have not checked that c_5_3's floor actually spawns, so this part is inferred.
- So the layout data doesn't show a broken route. As a candidate for the unexplained 1572 cm walk stop: `dungeon_layout.json` lines 168-183 place a **solid** `ore_pile` (100×100×60) at (5000, 2400) **in `slag_passage`**, which is on the e29 leg. A straight-line walk script could jam on it where a player would step round. Confidence: low. I can't tie 1572 cm to that point without the walk's start. If it holds, the route is fine for a player and only the script is stuck. That would be the W32/W33 pattern again.
- *Does a wandering golem drop focus on a teleported hero?* I can't settle this from the records. But the shape fits the same pattern (inferred): the hero is placed 110 cm away by teleport, the golem never "noticed" it through play, and so it is still wandering, not fighting. A player walks up and is noticed. The test arrives without being seen.

**Questions I asked:**
- *What evidence would show this result is void?* For run 1, a hero who was down. HP stayed above 0, so it stands. For run 2, a golem not in the fight, which is what happened, so run 2 is void for the keep question. It's not a failure of the keep.
- *Is this a symptom or the cause?* "Blocked" is a symptom of a gate written before the evidence came in.
- *What's our real purpose here?* Negotiate in a fight. Shown.

**PROPOSAL AK (no change to constraints or authority):** (a) the Producer reads run 1 as closing the fights frame thread (AH), and does not start a fight-view-7 for the gate. (b) Test results files get a time stamp per run, like the logs, so a re-run can't overwrite them. (c) The golem-route question goes to the World Designer as "check whether the solid ore pile in slag_passage blocks a walk", not as missing doors. Alternatives: (a') one short run that walks up to a noticed golem and counts 10 swings, if the Producer wants it re-shown with the 0.5 s top-up. That is cheap, but it re-proves a result we already have.

### Watch 35 (15:38 by the live view): Homestretch review #2, and a refusal over one word

Failure 27 (`failures.jsonl`, 15:37:35) is a guard refusal: "agent not active: development-systems-analyst". `orchestration/allowlists.json` line 19 has only the doubled name, `development-development-systems-analyst` (STATIC). So the refusal is a one-word slip in the agent name. It's harmless in itself, and the launcher did its job by refusing loudly. It matters because of what it held up. The brief (`briefs/T008-inquiry-systems-homestretch2-1.md`) is **Demo_Homestretch review #2**: "All 21 rows of `demo_done_list.md` … are ticked." The demo is done on its own list, and the lead asked for a second, fresh review "to ensure nothing gets missed". That's the biggest piece of news in this watch, and it came to me through a failure line. The doubled role name has tripped people before (inferred: it's the kind of name that invites dropping half of it). A launcher hint ("did you mean development-development-systems-analyst?") would save the round trip. That is `orchestration/`, so it's the user's decision, and a small one.

I like the brief's design. "Fresh" is defined as "don't tell the squads what review #1 decided … let them find it or fail to", and "cut these another way" than review #1's missions. That's blind re-review, the standard guard against confirmation bias, and the right instinct for a done list that was ticked by the same crew that built the work. The loose ends it lists are good mission seeds, including my W34 route reading.

A small overlap: the Producer also started `T008-inquiry-systems-sw-fight-view-6-1` (running since 15:36) on the door-piece question I answered in W34. That's not waste. It's an independent second read, and it has the code (`DDFloorMapActor`) in view, which I didn't check. Where we agree, the Producer can trust it more. Where we differ, the inquiry has the better footing on the floor builder.

**Questions I asked:**
- *What would happen if this went wrong (a review #2 that only re-reads review #1)?* It would confirm the list and miss the same things. The brief guards against that explicitly. Good.
- *Who else needs to know?* The lead, that the done list is fully ticked. I assume the Producer's status entry says so. I can't see it from here.

### Watch 36 (about 15:40): test-tools-2 built, and the loop from finding to fix closed in under an hour

`software_report_sw-test-tools-2.md`: built (EXECUTED build and menu test, 122 PASS and 1 FAIL, against 117 PASS and 3 FAIL before). What I notice most is speed. The 5.1 inquiry's Proposal A (W32, 15:16) is in this build: `HealCharacter` and `UseItem` refuse a dead hero. New rows X1-X3 prove it: death, then heal returns 0 and the hero is still dead, then bring-home and revive gives 12 HP and alive. That's finding to guard to test in about 25 minutes, and it closes the store gap a test could fall into.

E2 now **fails honestly**. Before, it was the false pass I flagged (the bare-word match found the words somewhere off the page). Now the helpers read only the game viewport and only text that is new since the press, so E2 reports what's true: the game shows no on-screen debugSAVE message. That's the E2 issue I've carried since W2x, settled the right way. The test tells the truth, and whether the game *should* show the message is now a plain product question for the Producer or QA. I'm dropping "E2 false pass" from my ISSUES and leaving "E2: should debugSAVE show a page message?" in its place.

One design choice to watch, not a defect: part-match with two or more buttons now **clicks the first and logs a Warning**, and refuses only when the text says `strict` (line 2, item 3). That leans toward "keep going". It's the sensible default for the gdd-first pace, but it's the same family as the old false pass: a test can click the wrong "first" button and still pass, with the only trace a warning nobody reads (line 8 says the log wasn't checked for it). One cheap guard would be for the results file to count part-match warnings, so a reader sees "3 ambiguous clicks" next to the PASS total. I'm adding it to AG as a sub-item, not as a new proposal.

Line 9 is Proposal R's shared-tree problem again: the shared `Saved/Logs/DelveDeeperTest.log` holds another session's lines after this run ended. The engineer separated them correctly. That's the crew's habit doing the work a separate log per lane would do.

**Question I asked:** *What evidence would change my mind (that the helpers now tell the truth)?* A PASS on a row whose screenshot shows the wrong page. None is reported. QA's next run is the real check.

### Watch 37 (about 15:41): the fight-view-6.1 inquiry agrees with W34, from the code side

`fact_finding/sw-fight-view-6.1-analyst.md` (STATIC) was worked independently of my W34 and comes to the same answers. That makes two separate readings, which is worth more than one longer one.
- **(a) Focus.** Focus comes only from where the camera points: within 11°, kept until 13° (`DDDemoCharacter.cpp` 40-49). Nothing turns the hero toward a creature when a fight starts. So a teleported hero facing away from a wandering golem has no focus. That is exactly why fight-view-6 run 2's gate failed: a test-setup state, not a game fault (the W32-W34 pattern again).
- **(b) The path.** e26 and e29 are open passages by design. `DDSceneLayout.cpp` 837 skips layout doors, and `DDFloorMapActor.cpp` 455-458 gives a plain corridor-to-corridor join an opening and no door model. The inquiry also traced the main route on foot (town entrance through to the descent, all plain doors) and the route to each golem.

It adds one thing I lacked: the *source* line that explains the rule. I had only inferred it from the pattern of missing pieces.

The pattern it names is the useful part. Twice now, `dungeon_layout.json` has been read as a picture of the floor, when it is only a list of things placed on top of it. The floor is `floor1_map_16.json` and the walls the builder makes. I'd call this a sibling of the test-setup pattern: in both, someone checks a stand-in (a store call, a layout file) instead of the thing the player actually meets.

Two gaps it leaves are worth a cheap check. Neither is urgent:
- Does `ReportProblem` write its dropped-edge codes to the editor log? If it doesn't, "0 dropped edges" proves nothing.
- Does any node in the map have no edge at all?

One small script settles both. My candidate for the 1572 cm walk stop (the ore pile in slag_passage) is untouched by this. The inquiry confirms slag_passage → e29 is on the room_4_0 golem route, which makes the ore-pile question to the World Designer (AK c) a little more pointed.

**Question I asked:** *Is this redundant?* Partly. The Producer ran this inquiry while W34 was being written, and they overlap about 80%. The cost was small (one Haiku-sized STATIC run), and the agreement is real evidence. I'd count it as cheap confirmation, not waste. Still, it suggests the Producer doesn't look in `analysis/systems_08.md` before sending an inquiry on the same question.

### Watch 38 (about 15:43): the review #2 mission plan, and about 45 answers nobody carried forward

`homestretch_2/0_analyst_missions.md` (STATIC): 7 missions.
- Missions 1-4 are squads, one for each **moment of play**: town, dungeon objects, an encounter, and the day turning over through to death.
- Mission 5 is research, on paths, pictures and save contents.
- Mission 6 is a squad that sweeps the unused answers.
- Mission 7 is a CTP that sets the order of the work.

Cutting by moment of play, where review #1 cut by evidence source, is the right "cut it another way". The helper also says why: the loose ends sit *between* two owners, and a moment-of-play cut brings each pair together. Each squad is asked "can the player reach it from the screen?", not only "is it in the code?". That's the test-setup lesson from W32-W34 carried into review, and I'm glad it travelled.

**The finding that matters most for process:** the desk holds about 45 answers marked "answered, not used yet", and about half of them concern game rules. Among them:
- talking in a fight;
- one gift a day;
- the toll and purse;
- a failed disarm;
- the same-bandit-once rule;
- STR 12 at first creation.

CLAUDE.md's receipt line ("the answer goes to the next agent who works on your piece") is the mechanism meant to carry them, and it is evidently leaking. *Inferred cause:* the answer comes back after its job has ended, and if no next job for that piece is briefed soon, nothing points at the answer again. The fact-finders are working; the step where their answers come back to the work is the bottleneck. This is the same shape as W37's duplicate inquiry: the records exist, but they aren't looked at when the next brief is written. The helper's process proposal (put the answer's path into the next brief for that piece automatically, or sweep the list regularly) is sound. I'm adding it as **PROPOSAL AL**, and I lean toward the automatic version. The sweep fixes the backlog once; the automatic version stops it building up again.

Two quality notes on the plan:
- Sizes are estimated from line counts, and Mission 3 is about 265 KB against a 300 KB limit. The Producer should measure them before launch, as the helper says.
- Mission 5 q1 still asks whether e26/e29 door pieces exist. 6.1 has answered that (they are open by design), and q1 says "read it first". The researcher may still spend tokens re-tracing, so the question could just be struck.

The warrior-Mend loose end (WIS mod −2 gives 3 mana, and Mend costs 4) is a clean find from data alone. It's a Systems Designer item under lead-team-decides. I'm putting it in ISSUES as theirs, not mine to judge.

**Questions I asked:**
- *Where are the bottlenecks?* Not in finding things out. Answers arrive. It's in getting them back into the next brief.
- *Is there already documentation on this?* Yes: the receipt line in CLAUDE.md. The rule exists; nothing enforces or prompts it.

**PROPOSAL AL: carry an unused answer into the next brief for its piece.** When the desk marks an answer "answered, not used yet" and its asking job has ended:
- the launcher, or the Producer's brief checklist, adds the answer's path as a receipt line to the next brief whose `piece:` matches;
- an answer still unused after N hours goes into the Producer's status entry.

Alternatives:
- (a) a periodic sweep squad, like Mission 6;
- (b) leave it to the Producer's memory, which is what happens now.

FLAG: the automatic version touches `orchestration/` (the desk or the launcher), which is the user's decision. The checklist version doesn't.

**PROPOSAL Y: end the watch before the launcher does.** `analyst_wait.py` returns LEAVE about 10 minutes before the analyst's time limit, so the report gets a closing pass and the ledger gets a row. Alternative: raise the timeout. FLAG: this changes `orchestration/`, the user's decision.
