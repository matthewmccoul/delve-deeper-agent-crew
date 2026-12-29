piece: seer

The seer's test-seed variable is now in the code but has not been proven. Read first: `work/T008/software_report_sw-seer-seed.md`. Confirm the editor loads a DLL built after that edit, then run the seer test once; the "Command not recognized" lines should be gone. To prove the seed matters, compare two seeds in the same state (a second hero on the same day), not across days. Do not make the store seed drive other gameplay rolls. One build and one run.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.

Also read `work/T008/fact_finding/sw-seer-seed.1-analyst.md` and rewrite the test as its PROPOSAL 1 says (same seed twice must match, a second seed must differ, resetting the day's seer_read deed inside the test only). "Command not recognized" in the log is a setup FAIL.
