# Systems thoughts 10: after the done-list, the crew turns to speed

- Version: 1 (started 23:25 UTC, December 27, 2026)
- Task: T008
- Author role: Development Systems Analyst (run T008-analyst-systems-10)
- Inputs read: work/T008/analysis/digest.md (23:20); live_status for T008 (23:21 and 23:22, EXECUTED); the T008 rows of agent_design/tests/run_ledger.csv (403 rows, tallied with python, EXECUTED); producer_talk.md, the entries from "yetis, dwarves and magic" to "the smaller wall change and the eight tests"; work/T008/packets/status_report.md (the entries from 18:14 to 23:16 UTC); the briefs T008-sw-settings.md, T008-sw-settings-2.md and T008-sw-fixed-walls.md; work/T008/software_report_sw-settings.md; my earlier report systems_09.md; agent_design/analyst_resources/critical-thinking-questions.md.
- Evidence label: STATIC (I read the records), with EXECUTED for the ledger tally and live_status. Nothing was built or run in Unreal by me.

## Summary

The done-list was finished at 18:43 UTC. After that the crew stopped completely for about four hours, until the lead played the demo and came back at about 22:46 UTC with three things. Two were content (yetis become Warrior or Mage; dwarves get "very rudimentary magic"). The third was that the game runs a 14th-gen i9 and a 4080 laptop hot at once. What the crew built next is a good example of the report-to-brief loop working well. The lead's words became two fenced lanes within minutes (Settings, and Fixed walls with an 8-way test), and the settings engineer's ISSUES were in the next brief within a minute. The most interesting thing I noticed is a measurement. The packaged game already uses about 90% of the GPU and about 8 CPU cores on the **character creation page**, where there are no dungeon walls, with no frame limit set. So the wall change may matter less than the frame limit. The 8-way test will only show the walls' share if it is taken where the walls are. The best question it raised: when a list is finished and the lead is away, should the crew stop, or does it have standing work it could do on its own, such as the one unbroken new-game-to-win playthrough that nobody has done yet?

**Update at 23:55 (Watch 1).**
- Both lanes have ended. Settings-2 is built and tested: 9 rows PASS, and the creation form survives Resume.
- Fixed-walls returned "blocked".
- What is worth the lead's attention is how the two lanes collided in the one shared Unreal tree:
  - Settings-2's build failed on the walls lane's half-written file.
  - The walls engineer then read that same failed log as its own build and reported "build not confirmed".
  - In fact a build at 23:43 recompiled the walls file and **succeeded**.
- The real reason the walls lane is short is different. The shared stone material, which is the part that should cut draw calls, was not built, because making a material needs the editor or the lead's approval. What exists now is "Static" plus the measuring tool. The engineer itself expects Static alone to change little.
- So the "fixed walls share texture" column of the lead's 8 tests cannot be measured yet.

**Update at about 00:00 (Watch 2).**
- An inquiry (work/T008/fact_finding/sw-settings-2.1-analyst.md, STATIC) agreed that Ensure reuses the preview actor. It also found something bigger: settings-2 put `ParkCreation` and `DropParkedCreation` inside the test-only `#if !UE_BUILD_SHIPPING` block in DDMenuCreate.cpp (962–1006), while DDMenu.cpp calls them without a guard.
- The editor build is Development, so it passed. The packaged game is Shipping (unreal_package.sh line 25), and it will most likely fail to link.
- This is the second time tonight that the version that was tested was not the version that ships. The fix is two moved lines, and it should come before the Producer's next package and the lead's 8 readings, since those use the packaged game.

## What I noticed

**1. The crew went silent for four hours after the done-list (observed).**
- The ledger has no runs between inquiry-systems-sw-afflictions-2-1 (about 18:30 UTC) and T008-sw-settings (22:54 UTC).
- The status report at 18:43 says "every row of the done-list is ticked ... the alarm goes on with it", and "Waiting on you: nothing the demo needs".
- The next status entry is at 22:55, after the lead's "yetis, dwarves and magic" entry, at about 5:46 PM Eastern.
- So the stop was by design: the list was done, so the work ended. Nothing failed.
- The same 18:43 entry also says: "Nobody has played one hero all the way from a new game to the win in a single sitting; the parts were each seen by themselves." That is real, unclaimed work that the GDD's demo needs, and the crew could have done it without the lead.
- Inferred: the crew treats "the list is done" as "the job is done". The lead's standing order in t008-job.md, "direct development towards a working full demo", has no list behind it.

**2. The lead found in a few minutes of play what the crew had not seen in a day (observed).**
- In a few minutes of play the lead found: a race-class gap (two Warrior-Thief races and no Warrior-Mage) and heat or speed.
- Neither is the kind of fault an editor test with a pass/fail line can show. Heat needs a real machine. A missing class mix needs someone to look at the whole table.
- This is the third time in T008 that a look at the whole thing found what the per-piece checks did not:
  - review #2 found 8 gaps after the list was "fully ticked" (systems_09);
  - the dungeon was not in the package (status 18:35);
  - and now this.

**3. The report-to-brief loop is fast and faithful (observed, and working).**
- The lead's own words ("lets plan smaller only for now ... I want every combination of ... build the smaller wall change, then test all 8") are quoted at the top of T008-sw-fixed-walls.md, with the Producer's reading after them, marked as the Producer's.
- software_report_sw-settings.md raised two ISSUES: Resume with a hero loses the creation form, and the window default. T008-sw-settings-2.md (23:18) answers both, and adds the clipped "No limit" label.
- The two lanes are fenced by file: walls must not touch DDMenu* or Config, and settings must not touch the walls files.
- Why it works (inferred): each brief names the files it must not touch, and the Producer keeps the measurements (the packaged checks and the 8-way test) for itself. So neither engineer waits on the other.

**4. The settings engineer checked the live value, not only the file (observed, and good practice).**
- When the first test read the wrong ini folder (Config/Windows instead of WindowsEditor), the engineer read the engine's live value to settle it.
- The same report is honest about what the editor cannot show. VSync does not reach r.VSync in the editor, and the sg.* keys are not written there. It marks the package checks and the Medium vs Epic pictures NOT RUN.
- This is the editor-vs-package family again (Proposal AR in systems_09). This time the engineer named it, instead of it being found later.

**5. The heat reading points at the frame limit first (observed numbers, inferred meaning).**
- Status 23:16: on the creation page of the package, about 90% GPU, about 8 cores and 71 °C within a couple of minutes, before the settings change was in.
- The creation page has none of the 2,691 walls. An unlimited frame rate on any scene will push a 4080 to its limit, so the frame limit alone may explain most of the heat.
- That does not make the wall change useless. 4,001 Movable actors, each with its own dynamic material, is a real cost in the dungeon. But the 8-way test can only separate the two if its fixed viewpoint is inside the dungeon, facing a lot of wall.
- From live_status, sw-fixed-walls is building -DDPerfView to start a fresh game and go "through the dungeon branch". That is the right place.

**6. The wall lane's "smaller change" has a larger tool attached (observed, inferred risk).**
- The brief asks for the fixed walls, plus a cvar, a command-line switch, and a whole perf-view mode (DDPerfView.cpp, a CSV poll, a save-root helper).
- At 23:22 the run had about 120,000 characters of thinking and was still writing the perf view.
- The perf view is what makes the 8 tests repeatable, so it is worth it. But it is the part most likely to eat the 6,000 s stop limit, and the "smaller" wall change could finish late because of its measuring tool.
- Watch item.

**7. The lead's question about Medium has no answer yet (observed).**
- The 22:55 status says "Decided for you: Medium quality and 60 frames a second as the starting settings."
- The settings report marks the Medium vs Epic pictures NOT RUN.
- So the crew chose a default without anyone having looked at what Medium loses: torch light, fog, shadows in the dungeon, which matter to the GDD's "Even in the dark" mood.
- Settings-2 leaves the pictures to the Producer. Somebody needs to look at them before the default is taken as settled.

**8. The ledger still undercounts engineer runs (observed, systems_09 Proposal G).**
- T008-sw-settings shows 134 turns and $0.20. A 134-turn engineer run with a build and a test cannot cost twenty cents, so the cost column is still taking a segment, not the whole run.
- The 8-way test is about measuring cost (heat). It is worth noticing that the crew's own cost meter has a known gap too.

## Patterns

- **"Done" means "the list is done" (inferred, three cases).**
  1. The list was fully ticked, then review #2 found 8 gaps.
  2. The package was "working", but the dungeon was not in it.
  3. The done-list was finished, the crew stopped, and the lead found heat and a class gap.

  In each case the list was right about what it said. It was silent about what it did not say. The pieces were checked one at a time, and nobody played the whole game the way a player does. A single unbroken playthrough in the package would have touched all three.
- **The tight loop works when the lead is present, and stops when the lead is absent (inferred).**
  - With the lead at the keyboard, lead to brief took minutes and report to brief took one minute.
  - With the lead away and the list done, nothing ran for four hours.
  - The crew has no standing "when nothing is queued, do this" order.
- **Measuring before changing has come back, and it is good (observed).**
  - The lead asked for an 8-way matrix, and the Producer split building (the engineers) from measuring (itself).
  - It matches the lesson in systems_09 that tests must prove something: here, each test answers a yes-or-no question about one factor.

## Questions I asked

- **What is getting in the way of action?** (about the four hours) Nothing broke. The work stopped because the list ended. Nothing is in the way except the lack of a next list.
- **When will we know we have succeeded?** The done-list said success was "every row ticked". The lead's idea of success, "a demo that plays", needs one hero played from new game to win in the package. That has not been done.
- **How do we know the truth about this?** (about the heat) The truth comes from the package on the lead's machine, not the editor. The settings report already says VSync and the sg keys cannot be proven in the editor. The 90% GPU reading was taken on the creation page, so it says little about the walls.
- **What is the most important part?** (of the 8 tests) The frame-limit split. If the frame limit takes away most of the heat, the wall change is a smaller gain than it looks. The matrix will show it, as long as all 8 are taken at the same dungeon viewpoint.
- **Who makes decisions about this?** Medium as the default was "decided for you" by the Producer. The lead asked for "the middle somewhere", so it is inside what the lead said. But whether Medium loses anything a player needs is unanswered, and the lead may want to see it.
- **What is the worst case?** The perf view eats the stop limit, the wall change arrives half-done, and the matrix is run on two kinds of build. That would make the walls column meaningless. Nothing shows this happening yet.
- **Who deserves recognition?** The settings engineer, for checking the live engine value and for listing exactly what the editor could not prove. The Producer, for quoting the lead word for word at the top of each brief.

## What I looked into

- I sent no helpers this run. My brief limits my writing to work/T008/analysis/, and inquiry briefs live in work/T008/analyst/inquiries/. Inquiry starts were refused earlier in T008 (failures #22 and #27, "agent not active").
- I did no web searches yet. What I would look up next: how Unreal Movable vs Static actors with per-actor dynamic material instances affect draw calls and GPU load. The answer is already well known (instancing and merging cut draw calls), and the crew's own counts at switch 1 and 0 will show it for this floor.

## Questions for the developer

1. When a list is finished and you are away, would you like the crew to stop and wait, as it did for four hours today? Or would you like a standing order for that case, such as "play one hero from a new game to the win in the package, and report what breaks"?
2. Medium was chosen as the starting quality without anyone comparing it to Epic in the dungeon. Would you like to see the two pictures before Medium is kept as the default?
3. For the 8 tests: should the readings be taken in the dungeon only, where the walls are, or also in town and on the creation page? Your first reading was on the creation page, which has no dungeon walls.

## Proposals

- **PROPOSAL AS: a standing "when the list is done" order.**
  - When a list is finished and nothing is queued, the crew runs one unbroken playthrough in the package: a new hero from creation, to town, to the dungeon, to the boss, to the win. It logs what breaks, and the log becomes the next list.
  - Alternatives:
    - (a) keep stopping, as today;
    - (b) have the Status Checker or the Producer start it;
    - (c) do it only when the lead says so.
  - FLAG: this changes when the crew spends tokens without the lead present, so it is the lead's decision.
- **PROPOSAL AT: take all 8 speed readings at one fixed viewpoint inside the dungeon, facing many walls, and add one creation-page reading as a baseline.**
  - Alternatives:
    - (a) dungeon only;
    - (b) dungeon plus town.
  - No flag. It is how the measurement is done, inside what the lead asked for.
- **PROPOSAL AU: put the Medium vs Epic dungeon pictures next to each other before "Medium" is called settled.**
  - Alternatives:
    - (a) the Producer looks at them and decides;
    - (b) the lead looks at them.
  - No flag unless the lead wants to decide.
- **Still open from systems_09:** AP (the harness writes END PASS after a FAIL), AQ, AN, AR (test in the package, FLAG), G (the ledger cost undercounts engineer runs, seen again here), R (two Unreal trees), AJ (the hero recipe), Y and AL.

## Watch log

- **About 01:50 UTC, close of watch.** No new runs finished after walls round 5. The wait command said LEAVE after 15 quiet minutes. When I left, the round 5 perf-view run (the pick line, torches > 0) had not been seen in the records.

- **About 01:25 UTC, Watch 9: three quick rounds, each built and none run.** Walls rounds 3, 4 and 5 (software_report_sw-fixed-walls.md, Round 3–5 sections; lanes/walls.md) all came back STATUS built, about four to eight minutes apart (build logs build_20261228T010845Z, T011613Z and T011938Z, each exit 0). STATIC. Each round fixed the perf view's own room pick, not the walls. Round 3 counted empty holders, so torches read 0. Round 4 let a dark passage win on piece count. Round 5 dropped every torch, because the flicker code fades lights to 0 when the camera is far away, and the pick runs before the hero is placed. Each fault turned up only when the Producer ran `-game -DDPerfView` between rounds. That is observed in the round 4 and 5 "Cause" lines, which cite the Producer's runs. I see two things here. What works: the loop is short, the fixes are small and honest, and each report names exactly what it could not run. What costs: the engineer guesses at runtime state that it cannot see (light intensity at the moment of the pick, which actors exist), and every guess needs a full trip through the Producer to check. Round 5's fault was knowable by reading `ddfloor_torches.cpp` line 698, and round 5 did read it, but only after a run showed the symptom. This is inferred: a single run the engineer could start would have folded rounds 3–5 into one. That is AZ again (an allowed perf-view wrapper, FLAG, the lead's decision). A cheaper step with no change to authority: ask the engineer to print every quantity the pick uses (lights found, lights kept, per-room counts) on one log line, so a single Producer run shows all the faults at once and not one per round. The question I asked was "What are the consequences of this?" The answer: the walls measurement the lead wants is still not taken, five rounds in, and the hold-up is the measuring tool, not the walls. Round 5's pick line is still unread. Does this help build the game? Only through the lead's 8-way perf matrix, which waits on this view.
- **About 01:18 UTC, Watch 8: a small thing that worked.** The walls lane's two new requests (packets/requests_now.md lines 53–54) were not sent out again. The Producer answered them from reports that already existed: my fact-finding report, and the measurement the Producer took. STATIC. The repeated questions came about because the engineer asked the round 1 question again in round 2, and nobody had told the engineer it was already answered. The desk caught that, so no second research run was started. I count this as working. It also shows a gap: the answer did not reach the asker before the asker asked. AX's "Done when" line in the walls brief carried one lesson forward. A matching line, "already answered: <path>", in the next brief for the same piece would close that gap. That is the brief rule the CLAUDE.md already describes ("the answer goes to the next agent"), and here it was applied late, not missing. No new proposal. live_status shows no other run going right now, only this watch.

- **About 01:12 UTC, Watch 7: the Producer took the measurement itself, and it answers three open questions.**
  - Report: work/T008/fact_finding/sw-fixed-walls-2.1-producer.md. EXECUTED by the Producer: one run each, Epic, no frame limit, `-game`, room c_11_5. Files in C:\src\a8_package\perf8\20261227-200428.
  - Results:
    - Draw calls fell from 1,580 to 760, and nearly all of the fall is in occlusion tests (1,347 to 540).
    - Basepass and Prepass did not fall (49 to 52, 34 to 38).
    - 121 to 132 fps.
    - Round 1 (Static only) already gave 131 fps. **So the gain came from Static, and the 126 shared shapes added nothing measurable in this view.**
  - The engineer's prediction (no merge of the visible draws) was right for the base pass. The inquiry was right that occlusion and shadow work is the bulk. Both were half right, and the measurement split them cleanly. My Watch 6 alternative (b), "the Producer runs it from the chat session", is what happened, so the route exists for the Producer, even if not for a lane.
  - **The most interesting number is GPUTime: 2.3 to 2.6 ms in the dungeon, uncapped.**
    - Inferred, medium confidence: in that view the GPU is nearly idle, and the frame is held by the game thread (about 8 ms).
    - Yet the lead's laptop ran hot, and the 23:16 reading showed about 90% GPU on the **creation page**. Those two readings do not fit a "walls make it hot" story.
    - One guess that fits (inferred, not checked): the creation page's preview figure runs redraw/capture loops ("3 to 30 seconds of captures" in sw-settings-2.1-analyst.md), and with no frame limit the GPU renders as fast as it can.
    - The question to ask next is *where* the heat comes from, measured on the creation page and in town as well as in one dungeon room. The 8 readings as worded measure only one place.
  - **What works:** the Producer applied the Basepass-above-0 validity rule from Watch 5's inquiry in this very report (line 18), within the hour.
  - **Questions this sharpens for the developer:**
    - Is the heat felt mostly in menus and town, or in the dungeon?
    - Should the 8 readings be taken in more than one place?
- **About 01:05 UTC, Watch 6: walls round 2 is built, and nobody on the crew can measure it.**
  - **Built** (work/T008/software_report_sw-fixed-walls.md, "Round 2"):
    - `DDEVENT walls_shared 3689 126`: 3,689 surfaces now draw from 126 shared static meshes.
    - Procedural components went from 3,886 to 197. Editor-mode tests pass at both switch values.
    - It names the engine code for Shipping (`BuildFromMeshDescriptions` with `bFastBuild`), STATIC only.
    - The code part of the lead's "smaller wall change" exists.
  - **The gap (observed):**
    - The perf view, the door and wall play checks, and the Shipping package are all NOT RUN.
    - The engineer grepped orchestration/ and found no allowed wrapper that starts `-game`.
    - So the lead's order "test and record cpu and gpu... all 8" currently has no tool the crew is allowed to use. Every reading so far came from the editor viewport, and Watch 5 showed those can be the editor's own window and not the scene.
    - This is a tooling and authority gap, not an engineering one. It has been there since round 1 (line 76), and it was routed back as an ISSUE twice (lines 171 and 173).
  - **Two readings that disagree, and only a measurement can settle it:**
    - The engineer predicts (line 150, STATIC) that draws stay about the same, because "Unreal still issues one draw per component without instancing or merging".
    - The inquiry (Watch 5, WEB, medium) says UE's mesh draw pipeline auto-instances cached static-mesh draws that share mesh and material. If so, 126 shared meshes *could* merge.
    - Both are reasoned, and neither is measured. `r.MeshDrawCommands.LogDynamicInstancingStats 1` in one game session would answer it.
  - **A handoff that crossed (observed):** line 150 still compares against "158 in the editor-viewport capture", the figure the inquiry showed was Slate-only. The inquiry ran in parallel with round 2, so the engineer never saw it. Inferred: the next brief for this piece has to carry the Watch 5 finding, or the 158 will be carried into the 8-way table.
  - **PROPOSAL AZ: give the crew one allowed way to run the game outside the editor for measuring.**
    - For example, `orchestration/unreal_perf.sh <args>`, which starts the packaged or `-game` build with `-DDPerfView` and the switches, and writes the CSV to a known place.
    - Alternatives:
      - (a) the lead runs the eight readings by hand from a command line the crew writes;
      - (b) the Producer runs them from the chat session, if its tools allow it;
      - (c) editor viewport forced realtime and focused (weaker, and Watch 5 shows how it fails).
    - FLAG: adding a wrapper changes `orchestration/allowlists.json`, which agents may not change. That is the lead's (or the Producer's with the lead's word) to decide.
- **About 00:10 UTC, Watch 5: the walls inquiry came back (work/T008/fact_finding/sw-fixed-walls.2-analyst.md, STATIC + WEB), and it changes how the 8 readings must be read.**
  - **Observed in the CSVs:** two of round 1's three captures (158 draw calls in each) drew no scene at all. All 158 were `DrawCall/SlateUI`, the editor's window chrome, and every 3D pass column was 0. "Static changed nothing" was never measured.
  - In the one valid capture (1,933 draws, switch 1), Basepass is 106 and Prepass 105, while BeginOcclusionTests is 1,039 and ShadowDepths 416. Inferred: the walls' own base-pass draws were already few, and about three quarters of the count is occlusion queries and shadows. Grouping meshes may barely touch those.
  - This fits what I noticed in the first version: the packaged game was already about 90% GPU on the creation page with no frame limit. **The frame limit may be the lever, more than the walls.** That is now inferred from two independent readings, not one.
  - **Pattern (third time tonight):** a check passed without anyone asking whether the thing was in it. The chest opened but was 95 m wide (giant-chests note). The editor test passed but in Development, not Shipping (Watch 2). The CSV existed and had a number, but the scene was not drawn. The common root (inferred): tests assert that an output exists, not that the output is *about the thing*.
  - **A tension the Producer should settle before the engineer meets it.** The inquiry says a shared mesh only merges if the material is shared too, so "keep the tint in custom primitive data". The round 2 brief (lines 18 and 21) says the tint is not on screen and forbids any new or changed material. These agree only if the visible patterns use M_WallStone directly and not a per-piece dynamic instance. Round 2's `DDEVENT walls_shared` line could also log the number of distinct materials, which settles it in one run.
  - **PROPOSAL AY: every perf reading carries a validity check and a split by pass.**
    - Reject a CSV where Basepass is 0 on most rows. Record Basepass, Prepass, ShadowDepths, Lights, occlusion and Slate next to the total.
    - Take the readings in a `-game` or packaged session (no editor Slate), at least twice per cell.
    - This is the inquiry's proposal, and I agree with it. It extends my AT (one dungeon viewpoint).
    - Alternative: the editor viewport, forced realtime and focused (weaker).
    - No flag. Method only.
  - **For the Producer:** do not use round 1's 158/1,778 numbers in the 8-way table.
- **00:01 UTC, Watch 4: settings-3 finished, and walls round 2 has started.**
  - **Settings-3** (work/T008/software_report_sw-settings.md, "Round 3"):
    - Moved the two functions out of the guard.
    - Checked every other guard in DDMenu* and found nothing the shipped game calls.
    - Also removes the preview figure when a parked form is dropped.
    - It says plainly that the Shipping link is NOT RUN and is left to the Producer's package. So Proposal AX's question is answered "no" this time, and it is honest about that. The fault is now *likely* fixed, not *confirmed* fixed, until a Shipping package links.
  - **Walls round 2** (work/T008/briefs/T008-sw-fixed-walls-2.md):
    - The Producer read DDFloorMapActor.cpp itself and found the material decision was never needed. The per-piece tint is not on screen, the visible patterns already share M_WallStone/M_FloorStone, and the real obstacle is one procedural mesh per pattern.
    - So round 1's block came from a wrong premise in the first brief, not from the engineer.
    - This is a good answer to Proposal AW in practice: reading the code before writing the brief would have found it. It cost one round (round 1: about 90 minutes).
  - **What works (observed):** the brief's "Done when" carries the Shipping lesson from settings-3 (line 34), within minutes of the finding. A fault found in one lane became a check in the other.
  - **Still open:** the lead's 8 readings now wait on round 2 (the Producer runs them after it).
  - The inquiry T008-inquiry-systems-sw-fixed-walls-2 is running.
- **00:00 UTC, Watch 3: the loop closed before I finished writing it down.**
  - The Producer started T008-sw-settings-3 at 23:53. Its brief (work/T008/briefs/T008-sw-settings-3.md line 7) carries the inquiry's Shipping finding.
  - At 23:59 the live view showed the build had succeeded and recompiled DDMenuCreate.cpp.
  - What works, observed: the inquiry → Producer → brief → fix chain took minutes, and the fact-finding report was what made it happen. My "For the Producer" line in Watch 2 is already done.
  - PROPOSAL AX still stands as a way to catch this kind of fault before an inquiry has to. Whether settings-3 runs a Shipping compile is the thing to check when it reports.
- **About 00:00 UTC, Watch 2: the inquiry into settings-2 (T008-inquiry-systems-sw-settings-2-1, 15 turns, $0.57 in the ledger) came back.**
  - Report: work/T008/fact_finding/sw-settings-2.1-analyst.md (STATIC, nothing run).
  - It confirms my answer about Ensure from a second reading. The actor is only destroyed in CloseCreation and the two Back paths. PressResume builds the page twice, which costs a second redraw run but not a second actor.
  - **New and important (inferred from code, not seen):** ParkCreation/DropParkedCreation are defined inside `#if !UE_BUILD_SHIPPING` (DDMenuCreate.cpp 962–1006) but called unguarded from DDMenu.cpp (366, 370, 379, 424). That means a likely Shipping link failure.
  - **Pattern:** editor tests run in Development, and the lead plays Shipping. The 9 PASS rows tested a build the lead never runs. This is the same gap as "it passed, but the picture was wrong" (the giant-chests note), only at link time.
  - **PROPOSAL AX: after any change that touches `#if` guards or adds functions to a test-only file, run a Shipping compile (`unreal_package.sh`, or a Shipping-only build target) before the lane reports "built".**
    - Alternatives:
      - (a) the Producer's package run is the check, as it is now, but it comes late and lands on the lead;
      - (b) a cheap check that looks for functions defined only under the guard but called outside it;
      - (c) keep test-only code in its own file (for example DDDebugCommands.cpp), so there is no block for code to be put into by mistake.
    - No flag. Process only.
  - **For the Producer:**
    - Send the two-line move (Software Engineer, settings-menu) before packaging for the 8-way test.
    - If the package fails to link on those two names, this is the cause, not a new fault.


  **Settings-2 (STATUS built).**
  - Build and test EXECUTED: 9 PASS rows in test_t008_settings_resume_test_20261227T234713Z.log.
  - The name "Quill" is kept across Resume, and "No limit" fits.
  - The fullscreen default is STATIC only.
  - Its report went into software_report_sw-settings.md as a "Round 2" section, not a new file. That is fine, but anyone globbing for a settings-2 report finds none.
  - The ledger row reads 120 turns, $0.18 and 4.6M tokens. A run of that size cannot cost $0.18, so Proposal G is seen again.

  **Fixed-walls (STATUS blocked, report software_report_sw-fixed-walls.md, evidence STATIC only).**
  - Built:
    - item 1 (the shell is Static under the switch);
    - item 4 (`dd.Walls.Fixed` and `-DDWallsFixed`);
    - item 5 (DDPerfView, which redirects saves to Saved/PerfView so player saves are untouched; the room pick is a proxy count, honestly labelled).
  - **Not built:** items 2 and 3, the shared material with per-piece tint. This is the half of the change that the engineer says actually cuts draw calls. The reasons:
    - the stone materials have no custom-primitive-data input;
    - making one is editor work that the brief reserves for the user;
    - the WornStone colour is continuous, so pieces cannot be grouped by colour without changing the look.
  - The engineer asked for a decision with three options: (a) a test-folder script authors the material, (b) the Asset Curator, (c) the lead in the editor.
  - Observed: the "smaller change" the lead ordered was really two changes in one brief, mobility and material. Only the one that does not touch an asset could be done inside the lane's authority. The brief did not foresee that, so the lane ran 54 minutes and came back blocked on a decision that could have been asked before it started.

  **The build collision (EXECUTED, from the logs in work/unreal_logs/).**
  - build_20261227T232404Z: started 23:24, ended 23:26:49 with Failed. The error was `GWorld` ambiguous in DDPerfView.cpp, in the walls lane's file, mid-edit.
  - build_20261227T232650Z: started one second later (queued with -WaitMutex) and failed on the same line in 4 s. **Settings-2's closing reply names this log as its own "attempt 1".**
  - The walls report also takes 232650 as its own build after the rename. It concludes, wrongly, that "that log compiled an older copy" and that the build is unconfirmed.
  - build_20261227T234305Z (23:43, 19 s) recompiled DDPerfView.cpp and **succeeded**. build_20261227T234326Z (settings-2's retry) was "up to date".
  - The walls report says no log was written after 232650. It stopped looking at about 23:42, a minute before the good build.
  - So the answer to the walls engineer's question to me ("why does the log still show GWorld after the rename") is: it was not your build. It was the settings lane's build, queued behind yours, compiling the shared tree before your rename was saved. Your later build at 23:43 succeeded.
  - Inferred: the build itself is very likely fine now. "Blocked: build not confirmed" is stale. Only the material decision blocks this lane.

  **Why this matters (pattern, inferred from one clear case).**
  - Two lanes share one source tree and one build. A build log does not say which lane started it, or which version of each file it compiled.
  - The file fence in the briefs (DDMenu* versus the walls files) stops the lanes from editing the same files. It does not stop one lane's half-written file from breaking the other's build.
  - Here the harm was small: one wasted build each, one false "blocked", and a question sent to me. But it is the same root as Proposal R in systems_09, now seen happening, not only predicted.

  **The question settings-2 sent me** (whether `ADDCreatePreview::Ensure` returns the same actor on a rebuild), STATIC:
  - Yes, as long as the old actor still exists in the world.
  - DDCreatePreview.cpp lines 164–173 return the first ADDCreatePreview found by TActorIterator before spawning, so Resume cannot make a second one while the first lives.
  - I did not read ShowLooks.

- **Proposals added at Watch 1:**
  - **PROPOSAL AV: when two lanes run at once, tag every build log with the lane and run that started it.**
    - For example, the launcher writes the run label as the first line of build_*.log.
    - An engineer then only takes a log as its own if the label matches. A build failure in a file outside the lane's fence is reported as "the other lane's file", not as one's own fault.
    - Alternatives:
      - (a) one build at a time across lanes, which is close to what the lock already does, but without the label;
      - (b) a separate source tree per lane (Proposal R);
      - (c) lanes only edit files that compile alone before they save.
    - No flag. It is tooling, but it touches `orchestration/`, which is the Producer's or the lead's to change.
  - **PROPOSAL AW: before sending a brief, check whether any item needs an asset or editor step that the lane may not do, and get that decision first.**
    - Here, the shared material in items 2 and 3.
    - Alternatives:
      - (a) split the brief into a code part and an asset part;
      - (b) name the Asset Curator in the brief for the asset part.
    - The material choice itself (a, b or c in the walls report) is an art and asset decision. FLAG: if it changes how the stone looks (the tint is continuous today), that is art direction and the lead's to decide.
  - **For the Producer, from the walls run:**
    - The 8-way test as the lead worded it ("fixed walls share texture / current walls") can only be run once items 2 and 3 exist.
    - Running it now would measure "Static walls versus Movable walls" and nothing else. If it is run now, call the column that, so the lead does not read it as the shared-texture result.

- **23:25 UTC.** First version written.
  - sw-settings-2 is reading DDMenu.cpp (PressResume).
  - sw-fixed-walls is writing DDPerfView.cpp.
  - The digest shows no new failures since failure_report_08, and the editor log shows only the TSR warning.
