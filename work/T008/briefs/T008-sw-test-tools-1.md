piece: test-tools

The shared test helpers have cost whole test runs today. The Development Systems Analyst lists five cases in `work/T008/analysis/systems_08.md` (Watch 21, Proposal AB). The last one: a click on "No" matched part of the editor's own "Diagnostics" button, its popup took the next presses, and New Character looked broken when it works. A helper that says a working thing is broken can get the working thing "fixed" into a broken one.

This job is `Tests/dd_moves.py` and `DDTestInput.cpp` only:

1. **Clicks.** `dd.click` looks only inside the game's own window or viewport, never at the editor's buttons. It takes the whole text first. If there is no whole match, a part match still works as it does now, because many tests rely on it ("Qathief level"), and the log says it was a part match and names the button it took. If two buttons match in part, it says so and clicks neither.
2. **Repeated buttons.** The creation page has six "+" buttons with the same text, so a click reaches only STR's. Allow choosing by the words beside it, for example the "+" on the DEX row, or by its number among the matches. `Tests/t008_qa_menu_4_test.py` worked around this by finding places: read how.
3. **Pictures.** Each picture gets a name no other picture in the run has: the test's name and a counter, with the given name kept in it.
4. **The log.** Where a step reads the log for what just happened, it starts from the end of the file at the moment the step began.

Change no game rule and no player screen. `DDTestInput.cpp` stays out of shipping builds as it is now. Old tests must still run without edits.

One build, one run: `Tests/t008_qa_menu_4_test.py` as it is. Compare with its last results (117 PASS; the FAIL rows are E1, E2, "T page says why", "M page says why" and D5 hp). sw-create-tidy-1 is changing the menu pages now, so a row that differs because of its words is not yours: say which. Report in ten lines: `work/T008/software_report_sw-test-tools-1.md`, with one short paragraph a QA Tester can read to use the new choices.

Other engineers build at the same time. If a build fails in a file that is not yours, wait a few minutes and build again. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. `unreal_test.sh` waits its own turn. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
