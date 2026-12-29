The short answer is **no**. That passing check is not evidence for the seer's replay rule. It wouldn't be even if the console seed had worked, because it tests a different property.

---
version: 1 · task: T008 · piece: seer · author: development-systems-analyst (inquiry T008-inquiry-systems-sw-seer-seed-1)
inputs read: `work/T008/briefs/T008-inquiry-systems-sw-seer-seed-1.md`; `work/T008/briefs/T008-sw-seer-seed.md`; `agent_design/tests/logs/T008-sw-seer-seed__20261227T030403Z.json`; `work/T008/software_report_sw-seer-seed.md`; `DDSeer.cpp` lines 21–36 and 485–775; `Tests/t008_seer_test.py` lines 59–65, 321–399 and 773–776; GDD sections Backups and Revision Record (QA-F3)
evidence label: STATIC (I read the code and records). I ran nothing.

## Summary
The passing seed-spread check proves nothing about the seed. The engineer saw this and called it void. But there is a second problem: the check is built so that it can't show the seed matters, even once the seed does get through. `DDSeer::Read` hashes the day into every reading (`DDSeer.cpp:746`), and the test sets a new seed on a new day each time (`t008_seer_test.py:335-336`). Different readings are therefore guaranteed whether the seed works or not. The bigger point is that the replay rule says "same hero, same day, same reading", while the check asks "different seeds, different readings". Those are opposite properties, and passing one doesn't show the other. Before the next run: should the test hold the hero and the day fixed and change only the seed, and then repeat one seed to show the replay?

## What I noticed
- **The pass is void (observed, from the engineer's report).** The editor rejected all 17 `dd.seer.testseed` calls. Its log says "Command not recognized" (editor.log lines 2295–6171, cited in `software_report_sw-seer-seed.md:40-43`). The DLL it loaded came from build 030554, which didn't recompile `DDSeer.cpp`. The engineer said all this plainly without being asked. That honesty is working well, and the crew should keep it.
- **The check can't fail even when the seed works (observed in the code).** The seed is `HashCombine(TestSeed, HashCombine(CharacterId, Day))` (`DDSeer.cpp:746-752`). The loop changes day and seed together, and the world changes too: chests get opened and things get found (`Pool`, lines 527–603). The pass condition is "at least 2 distinct hint texts" (`software_report:21`). So a working seed and a dead seed give the same PASS. The test's own docstring nearly admits it (lines 397–399).
- **The check tests the wrong property for the replay rule (observed).** The replay rule is the comment at `DDSeer.cpp:745`: "Same hero, same day: same dice." That claim is about sameness. Seeds 1000 apart giving different text is about variety. The replay rule has never been tested; the report lists it as NOT RUN (line 52).
- **The engineer's proposed fix wouldn't isolate the seed either (inferred from the code).** ISSUES 3/5 suggests "a second hero on the same day". But `CharacterId` is in the hash, so a second hero gets different dice anyway, and the comparison changes two things at once.
- **The one-reading-a-day rule blocks the obvious test (observed).** `Read` refuses a second reading on the same day (`DDSeer.cpp:756-761`). A same-day test therefore needs a way to undo the day's reading: restore a backup, or clear that one record of the hero's actions (the `seer_read` deed) in the test only.

## Patterns
- This is the second seer run in a row where a passing row stood for something other than what it was named for. The earlier analyst proposals (A/C, in the sw-seer-north-1 reply) were about the seed not reaching the seer. This time the seed failed to reach the seer again, through a stale DLL. *Inferred:* the failure keeps coming back because the test never checks its own setup. Nothing asserts that the console variable exists, or that the store seed reached the seer, before the rows that depend on it. The giant-chest note says the same thing in other words: "ask whether the thing you built is in it."
- The DLL was stale because several engineers were building into one shared project at once (builds 031018–032934 by others, two of them mine-and-duplicate). *Inferred:* nothing confirms which code a test is actually running.

## Questions I asked
- *What would have to be true for this to fail?* Nothing reachable. That is how I found that the check can't fail.
- *What is this actually measuring?* Day plus world plus seed, all at once. It measures day-to-day change in the world, not the seed.
- *What evidence would change the decision?* A same-state pair: same hero, same day, same world, seed A twice, then seed B once.
- *Who is affected downstream?* The lead's ISSUES-2 decision (does a backup reload on the same day give the same reading?). The GDD's revision record (QA-F3) already chose that restoring a backup returns the world to the backup's state, and made backups clunky to discourage using them as quick saves. A seer whose reading can be re-rolled by reloading is the same worry on a small scale. That is a question for the lead, not a rule I'm setting.

## What I looked into
I didn't do a web search. The question can be answered from the code and logs, and the basic principle (when you test whether one input matters, keep every other input fixed and change only that one) is standard enough that a search wouldn't change it. I started no helpers: this inquiry run has only Read, Glob, Grep and WebSearch.

## Questions for the developer
1. Should a seer reading stay the same when you reload a backup on the same day, or may it re-roll? (Analyst question 2. The code now gives "same", because it hashes hero and day.)
2. May the test set the seer's per-day lock back (a test-only reset, or a backup restore) so it can read twice on the same day? Without that, the replay rule can't be shown in-engine.

## Proposals
- **PROPOSAL 1 (a test change, no constraint change):** Replace the seed-spread row with a same-state test, all on one day, with the world untouched. First check that `dd.seer.testseed` exists: any "Command not recognized" in the editor log is a FAIL of the setup, not NOT RUN. Then read with seed A, reset the day's `seer_read` deed, and read with seed A again; the two must be equal (this is the replay rule). Reset again and read with seed B; it must differ, or if it doesn't, the row is NOT RUN with the hint shown. Repeat with seed 0 to show the normal hero+day replay. *Alternatives:* (a) use backup save and restore instead of a deed reset, which also tests ISSUES 2 directly but depends on the backup path working; (b) a C++ automation test that calls `Read` twice with a fixed store, which is cheaper but outside the current test pattern.
- **PROPOSAL 2 (process):** Before any test that depends on new code, check that the build actually contains that change, for example by confirming in the editor log that the console variable is registered. Also, only one engineer should build at a time per test run. This is a Producer routing matter, not an authority change.

---

STATUS: done
OUTPUTS: none
ISSUES:
- Producer: the seer test needs a rewrite, not just a re-run (Proposal 1). Re-running the current test against a fresh DLL would pass whatever the seed does, so on its own it doesn't answer ISSUES 2.
- Lead: Questions for the developer 1 and 2: same reading after a backup reload, and permission for the test to reset the per-day lock.
- Producer: other engineers' builds landed between this engineer's build and test (DLL staleness). Consider one builder per test window (Proposal 2).
