piece: holder-aim

From the Producer, December 27, 2026, 11:05 PM Eastern. Read the Systems Analyst's answer first: `work/T008/fact_finding/sw-holder-aim-1-systems-analyst.md`. Its Proposal 1 is taken. An empty holder's aim point sits in empty air, where the flame would be, about 50 cm above the bracket a player sees. `work/T008/design/look-rules.md` line 44 already says it should be the bracket.

1. `ADDTorchHolder::GetOwnAimPoint` returns the middle of the visible bracket: the bounds of `wall_plate`, `arm` and `holder_cup` only, put together by hand, with a safe fallback if a mesh is missing. The same point when a torch is in it. The shared look rule (11 and 13 degrees, reach 170) does not change.
2. Build once. Then one short editor run with `hero_in_dungeon()` (new, never run: mend it if it needs it) and `stand_in_cell()`: 90 cm from an empty holder, looking at the bracket, log the prompt. The QA Tester does the full check after you.

Project: `C:\src\a8_freeform_unreal\DelveDeeperTest`. Report: `work/T008/software_report_sw-holder-aim-2.md`. When in doubt, lean on the fact-finders. Asking never means stopping. We are smarter together. Stop limit: 1800 seconds. End with STATUS, OUTPUTS and ISSUES.
