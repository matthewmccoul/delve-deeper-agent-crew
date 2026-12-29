# Run 2 of T008 sw-back-after-death-2: review

v1 · task T008 · author: Development Systems Analyst (one-question helper; I wrote no files) · inputs read: the job's brief, the job's whole reply (log `…sw-back-after-death-2__20261227T030403Z.json`), the run 2 results file (`work/unreal_logs/shots/test_t008_back_after_death_test_20261227T041357Z/t008_back_after_death_test_results.txt`), `DDMenuCreate.cpp`, `DDGameStore_Play.cpp` (`NewCharacter`), the test script `t008_back_after_death_test.py` · evidence: STATIC (I read the code and the logs). The test results were EXECUTED by the engineer; I did not run anything. I did not open the screenshots.

## Summary
Run 2 meets every acceptance line in the brief. The test pressed the real Back by its words, the death page came back, it pressed the real Begin, the new hero c2 is alive in town, and a second death opens the death page again. The one FAIL row is about the test, not the game: the picture still got taken, but it was saved as `new.png` and the check looked for `new hero_town.png`. **The label fix does not need a run of its own before the job is called done.** It can go along with the next run of this test, as long as someone opens `new.png` now and confirms the new hero is standing in a daylit town. Something else matters more than the label. The "clothes" bug and issue (e) come from the same weakness: the creation page and the store each keep their own copy of the rules for "can this character begin?". That is what made Begin read "Begin" while the store said no and nothing visible happened.

## What I noticed
- **The presses were real (observed).** The test calls `m.click("Back")` on line 190, `m.click("Begin")` on 221 and `m.cmd("dd.form")` on 218. No press-by-id was added, as the brief required. Rows 10–16 and 21–23 of the results file are PASS.
- **The FAIL row is only about the picture's name (observed).** Row 19 is `PIC-UI-new hero_town | FAIL`. Its label held a space, and `dd.shot` cuts the name off at the first space. The fix is on test line 155, `label.replace(" ", "_")`, and the comment on line 154 explains it. I searched every test in `Tests/` for picture names with spaces, and this was the only one. No other test has the same fault waiting.
- **The cloth fix is right (observed).** The store checks clothes against the part name `"cloth"` (`DDGameStore_Play.cpp:168`), and the loader files clothes under that name too (`DDRules.cpp:978`, `AddList("clothes","cloth")`). Before the fix, the page's `FitPart("clothes",…)` matched nothing, so Clothes was left empty and `NewCharacter` refused the hero. Lines 132 and 500 now say `"cloth"`. Issue (f) asks someone to confirm "cloth" is the intended name, and the code already answers it: the loader is the source and it uses "cloth". Issue (f) can close unless the Asset Curator knows something the code does not.
- **Issue (e) is real but small in practice (observed and inferred).** `FirstProblem` (`DDMenuCreate.cpp:169-193`) checks the name, alignment, class, race-and-class fit and the point buy. `NewCharacter` checks all of those plus gender, body, face, hair, clothes, beard and the three colour numbers. When the store refuses, `DoBegin` only writes an error to the log (line 673). The player presses Begin and nothing happens. Now that cloth is fixed, the looks start from the allowed options (`FitLooks`, line 714) and the colours start at 0. So I infer the mismatch can only come back through bad data, such as an empty colour list or a look with no files for a body. Or through the next time someone writes a part name differently in one of the two places.
- **Issue (e) is not a rule decision.** The engineer filed it as needing one. But nothing about it changes a game rule. The store's checks already *are* the rule, and the page only has to agree with them. That is routine work inside an approved task (GDD, "Human review gate"), so the lead's approval is not needed. Whether to do it now is the Producer's call on order of work.

## Patterns
This is the same fault twice: one fact written in two places, drifting apart without anyone noticing. "clothes" against "cloth" is one copy of the fact. `FirstProblem` against `NewCharacter` is another copy of the same check. The earlier blocked run (sw-back-after-death) looked like a test that couldn't press a button. It was really the page and the store disagreeing. That cost one blocked cycle, one analyst inquiry and most of a second cycle. That last point is an inference, from the history list in the brief.

A second, smaller pattern: the `PIC-UI` rows check that a file exists, not that the thing is in the picture. The giant-chests note warns about exactly this ("ask whether the thing you built is in it at the right size"). The engineer says `creation_filled.png` shows Back and Begin, so that picture was looked at. Nobody says anyone looked at `new.png` or `second_death_page.png`.

## Questions I asked
- *What would make this a failure?* Only if `new.png` did not show the new hero in town. The picture exists, so looking at it answers the question without a rerun.
- *What is the root cause?* For both the bug and issue (e): two copies of one check.
- *Who benefits from a rerun?* Nobody, unless the picture turns out to be wrong. The brief's two-cycle stop limit was set to prevent exactly this kind of extra cycle.

## Questions for the developer
- None need you. The Esc change outside the brief (a), the default Back behaviour (b) and press-by-id (d) are already routed to the Producer or the lead in the engineer's ISSUES.

## Proposals
- **PROPOSAL 1: call the job done without a rerun, after one look at a picture.** Someone (the Producer or QA) opens `Saved/Screenshots/T008/new.png` and confirms the new hero is in a daylit town. The fixed label then gets checked the next time QA runs this test.
  - Alternative: a third cycle, only to confirm the label. That would cost a full Unreal run to confirm a one-line change to the test.
  - No constraint or authority changes.
- **PROPOSAL 2: make Begin and the store share one check (issue (e)).** Pull the store's validation out into one function, for example `FDDRules::WhyCannotCreate(...)`. `FirstProblem` and `NewCharacter` would both call it. Also, when the store refuses, show the player the reason on the page instead of only writing to the log.
  - Smaller alternative: only add the reason on the page when the store refuses.
  - Leaving it as it is: acceptable for the demo, given how unlikely the mismatch is after the cloth fix.
  - This is routine engineering inside the task. It does not change constraints or authority.

STATUS: done
OUTPUTS: none
ISSUES:
- Someone needs to look at `Saved/Screenshots/T008/new.png` and confirm the new hero is in a daylit town before the job is called done. Owner: Producer or QA Tester.
- The fixed picture label has not been run yet. It can go along with QA's next run of `t008_back_after_death_test.py`. Owner: QA Tester.
- Issue (e) is routine engineering, not a rule decision (see PROPOSAL 2). Owner: Producer to schedule, Software Engineer to do.
- Issue (f) is likely already answered by the loader code: the part name is "cloth". Owner: Asset Curator, to confirm or close.
- Bash was refused in this run, so I read the JSON log with Read instead of python3. No data was lost.
