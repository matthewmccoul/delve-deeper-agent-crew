Yes, the save-and-reload check is an acceptable stand-in. I'd go further: it's the better method, because it does what the brief was trying to get at and the literal second-hero method can't. Two things are still missing from the test, and one question for the lead remains open. I ran nothing; this comes from reading the code and the records.

---
version: 1 · task: T008 · piece: seer · author: development-systems-analyst (inquiry T008-inquiry-systems-sw-seer-seed-2-1)
inputs read: `work/T008/briefs/T008-inquiry-systems-sw-seer-seed-2-1.md`; `work/T008/briefs/T008-sw-seer-seed-2.md`; `work/T008/software_report_sw-seer-seed-2.md`; `work/T008/fact_finding/sw-seer-seed.1-analyst.md`; the engineer's reply log (searched only, `T008-sw-seer-seed-2__20261227T040346Z.json`); `DDSeer.cpp` lines 21–24 and 480–819; `Tests/t008_seer_test.py` lines 240–390, plus a search for the seed commands
evidence label: STATIC. The engineer's in-editor results are EXECUTED, by them, at the log paths in their report.

## Summary
The brief asked for "a second hero on the same day". The point behind that was to compare two seeds in the same state instead of across days. A second hero can't do that: `DDSeer::Read` mixes the hero's id into the seed (`DDSeer.cpp:746`), so changing the hero changes two things at once. Reloading one save before each reading keeps the hero, day, daily-reading record, hints, gold and world the same, and changes only `dd.seer.testseed`. That is the clean comparison. It was also alternative (a) of PROPOSAL 1 in the last analyst report. The design now has something the old check lacked: it can fail. If the seed never reaches the seer, all three seeds give the same reading and the "different seeds" row fails. The best open question is about the seer's normal state, seed 0: should a reading re-roll when someone reloads a save on the same day? Nobody has decided, and nothing has tested it.

## What I noticed
- **The method isolates the seed (observed in the code).** Every random draw in `Read` comes from one stream seeded from hero, day and test seed (lines 746–753). `Pool` and `MakeHint` use that same stream while a reading runs, including the random choice of god (lines 580–588). With hero, day and world fixed, the test seed is the only input that changes.
- **The two rows work as a pair, and both are there (observed, lines 340–354).** "Same seed twice gives the same reading" passes even if the seed is ignored. "Different seeds give different readings" fails if the seed is ignored. Together they show the seed is used and gives the same result every time. The comparison uses the outcome, kind, thing and full hint text, so it isn't fooled by look-alike readings. The results were 9001, 9002 and 9003 all different, and 9001 identical when repeated (software report lines 24–31).
- **The engineer said plainly where they departed from the brief, and why (report lines 34–35).** That honesty keeps working well.
- **Gap 1: the setup check from PROPOSAL 1 is not in the test (observed).** The test has no line that checks for "Command not recognized" (my search turned up only lines 332 and 451). The engineer confirmed by hand from the editor log that the command was registered. Next time, a stale DLL would show up as an unexplained FAIL rather than a clear setup FAIL. That's better than the old silent pass, but still not what PROPOSAL 1 asked for.
- **Gap 2: the normal seed is not tested (observed).** PROPOSAL 1 also asked for a seed-0 replay. Without it, nothing shows that ordinary play gives the same reading after a same-day reload, which is the lead's open question.
- **Smaller gap (inferred):** each reading records day, daily-reading record and hint count only as a note (line 329). Nothing checks that those values match the state saved at the start. The engineer's table says they matched. A check row would make that proof stand on its own.
- **What a reload restores is not checked (not traced).** I didn't read `dd_moves.load_game`, or whether the chest list is part of the save. It probably doesn't matter here: nothing between readings opens chests or kills monsters, so the world stays the same whether or not the load restores it.

## Patterns
In the last two seer runs, a passing row didn't prove the thing it was named for. This run breaks that pattern: the new rows can fail, and they test the right property. My inference is that the fix came from following one analyst proposal closely, which suggests these handoffs work when the proposal says exactly which rows to write.

## Questions I asked
- *What would have to be true for this to fail?* The seed not being used makes the "different seeds" row fail, and the result not repeating makes the "same seed" row fail. Both can happen, so this is a real test.
- *What is this actually measuring?* The test seed alone. A second hero would measure hero plus seed.
- *What was the brief's real purpose?* To compare in the same state, not across days. The reload method serves that purpose, and the literal wording doesn't.

## What I looked into
No helpers (this run can't start them) and no web search: keeping every other input fixed and changing one is standard practice, and the code answers the rest.

## Questions for the developer
1. Should a seer reading stay the same, or re-roll, when someone reloads a save on the same day? With seed 0 the code gives "same", because it hashes only hero and day. The GDD's QA-F3 entry, about backups being clunky so players won't use them as quick saves, suggests "same", but that is your call.
2. Is the test's save slot (47, `save_game`) the same path as the GDD's backup restore, or a separate save? If it's separate, these rows say nothing yet about backups.

## Proposals
- **PROPOSAL A (test only, no change to constraints or authority):** Accept the reload method in place of the second hero. Drop the second-hero row: it can't isolate the seed. Add three things to `same_state_case`:
  1. Fail the setup if "Command not recognized" appears after any `dd.seer.testseed` command.
  2. Add a seed-0 pair, read twice after a reload, that must match.
  3. Check before each reading that day, daily-reading record, hints and gold match the saved state.

  *Alternatives:* reset the daily-reading record instead of reloading (cheaper, but it doesn't touch the save path), or write a C++ automation test that calls `Read` directly.

STATUS: done
OUTPUTS: none
ISSUES:
- Producer: accept the reload method in place of the second-hero comparison, and put PROPOSAL A's three additions in the next seer brief (Software Engineer).
- QA Tester (via Producer): review the same-state rows; the engineer may not mark them tested.
- Lead (via Producer): Questions for the developer 1 and 2: same-day reload behaviour with seed 0, and whether slot 47 is the GDD's backup path.
