piece: day
A short job, in the test first: make a new hero from the page, the way a player does. The healer's part works (`work/T008/software_report_sw-fetch-2.md`). The Development Systems Analyst's answer is `work/T008/fact_finding/sw-fetch-2.2-analyst.md`.

1. The Begin button stays off and says why on its own label ("You cannot begin yet: ..."). In `Tests/t008_healer_wait_test.py`, after the clicks and before Begin, write a row with that label, the line "Points left" and the Strength line. The test presses the first "+" that it finds, and that may not be Strength's.
2. Press the "+" that belongs to Strength. If there is no way to aim at it, add a console command, `dd.form`, in `DDTestInput.cpp` that only reads the form and writes it to the log. Do not change words that the player sees to help a test.
3. A new hero starts with 20 gold (`work/T007/design/rules.md`, line 99), and has 10 left after the fee. The 10 in the last brief was the Producer's mistake.
4. Run the whole test once. Step 6 was mended and has not been run since. If a real player could not get past this page, that is a fault in the game: mend it.

It builds, EXIT=0. Report: `work/T008/software_report_sw-fetch-3.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
