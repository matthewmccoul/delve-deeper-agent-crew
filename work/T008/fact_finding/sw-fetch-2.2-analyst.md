## Summary

The Begin button most likely stayed disabled because the eight "+" clicks did not all land on Strength. The test's `m.click("+")` presses the first visible button whose text contains "+", and nothing in the test makes that Strength. If Strength stayed at 6 or 8, Warrior is refused (it needs Strength 12), and the button then says "You cannot begin yet: Not open to this character yet." This is an inference from the code, not a run. The test already has a way to read the true reason from the button label, and the test never logs it. Each step's rules check out on paper; the failure is in how the clicks are aimed.

## What I noticed

- **The button states its own reason (STATIC).** `DDMenuCreate.cpp` 681-690: `BeginWords` writes "You cannot begin yet:" plus the first failing reason onto the disabled button. The reasons come from `FirstProblem` (lines 161-185) in this order: name, alignment, class, class-not-allowed (`ui.create.class_no`, "Not open to this character yet."), then points (`ui.create.need_points`). Strings are in `Plugins/DelveDeeperContent/Content/Data/words.json` lines 118-123.
- **The label still contains "begin" (STATIC).** Because the label keeps the word "begin", `m.click("Begin")` finds the button even while it is disabled, and the click does nothing. The test does not log the label, so the reason is lost.
- **`dd.click` picks by text, not by row (STATIC).** `DDTestInput.cpp` lines 222-273: it checks every visible TextBlock whose text contains all the words, takes the shortest text, and on a tie keeps the first one it found (`Text.Len() < BestLen`, strict). For "+", every "+" button ties at length 1, so the winner is whichever "+" comes first in `VisibleWidgets()` order. I did not read that ordering, so I cannot say which row it is. The test comment ("the first '+' on the page") assumes Strength comes first; that is not verified.
- **Stat rules agree with each other (STATIC).** `StatLine` (lines 599-611) allows "+" only while the stat is below the race maximum and points remain. `PointBuyLegal` charges 1 point per point above the race minimum. The human minimum is 6 and the maximum 15, so 8 spent points is legal and under the 27 available. Warrior needs `str` 12 and allows good or neutral (`rules.json`). Since human is the default race, Neutral plus Warrior passes the class check only if Strength reaches 12.
- **The name path is probably sound (STATIC).** `dd.type` sends real key events to the name box, not a direct text set (`DDTestInput.cpp` 362-394), so `OnTextChanged` should fire and write `F->Name`. Not confirmed by a run.
- **`FDDStats` defaults are 6 (STATIC).** `DDGameTypes.h` 287-291, so the test's "start at 6" assumption holds.
- **Strength-only failure is one of several (inferred).** Other causes (a click not registering, a "Neutral" or "Warrior" click hitting something else) would leave different reasons on the label, so the label alone can tell them apart.

## Patterns

- Both failures the engineer reported, Begin disabled and case-sensitive matching, are test-side: the harness picks widgets by loose text match and does not log the state it depends on. The game code under test is behaving as written. (Inferred from the code I read.)
- The engineer's own "8 points spent" and "str 14" were assumptions, not readings. A check of the live state would have caught this.

## Questions I asked

- *Where could the expected thing be going, and what do I not know?* The answer depends on `VisibleWidgets()` order, which I have not read. That is the biggest gap.
- *Is the test reading the state it depends on?* No. The Begin label holds the reason, and the test never reads it.
- *What is the shortest path to the true answer?* Log the label (or `Points left` and the Strength value) after the clicks, before Begin.

## What I looked into

- Read `DDTestInput.cpp` (`dd.click` 222-273, `dd.type` 362-394), `dd_moves.py` (`click` line 84), `DDMenuCreate.cpp` (name box 405, `Pick`/`Fixed` 256-362, `StatLine` 599-611, `BeginWords` 681-690, `Creation` 749-751), `words.json` 118-123, `DDGameTypes.h` 283-295. Used no web search and no Bash.
- Not read: `VisibleWidgets()` ordering, `AlignmentSection` (509-545), and how the harness reads `page_text()`.
- Evidence labels: all STATIC. Nothing was EXECUTED. No confidence figure beyond "likely" for the Strength explanation.

## Questions for the developer

- Should the test assert the live state (Strength value, `Points left`, the Begin label) before pressing Begin, so a bad step fails with its reason, not as a silent disabled button? (Proposal below; the choice of test design is yours.)
- Is the Begin label's "You cannot begin yet" wording meant to stay as the reason text? It is what makes the reason readable, so I would keep it.

## Proposals

- **PROPOSAL (test-side, no authority change):** after the 8 "+" clicks, read the page (`page_text`) and log the lines "Points left", the STR line, and the Begin label, and fail with the label's text if Begin stays disabled. This turns the next run's failure into a named reason. The test is the Software Engineer's or QA's file; I do not edit it.
- **PROPOSAL (test-side):** click "+" on the Strength row by its position, not by the first "+" in the page. Option A: give the STR "+" a unique label or hook. Option B: read the page's order first and log it. Option A changes game UI text for a test, so it needs the UI/UX Designer's view.
- **PROPOSAL (test hook, Software Engineer):** add a `dd.form` console command in `DDTestInput.cpp` that logs `F->Name`, `Alignment`, `ClassId`, each stat, and `FirstProblem(*F)` to the log. That gives a direct readout of the form without relying on labels. This is a read-only addition; it does not change any game rule.
- No process-level change needed beyond these. The lesson is the one the engineer already noted: a test should read the state it depends on before it claims a result.

Suggested next inquiry (for the next pass, if wanted): read `VisibleWidgets()` ordering and `AlignmentSection`, then confirm which "+" the test clicked.

STATUS: done
OUTPUTS: none
ISSUES: The sw-fetch-2 engineer and QA (test owner) should add a log of the Begin label and the Strength value after the "+" clicks, so the next run shows the reason. The software engineer owns the optional `dd.form` hook. The Producer routes this; no game-rule change is proposed, so no approval is needed. Not verified: `VisibleWidgets()` order and the live state. Open items from the sw-fetch-2 reply (start gold 20 vs 10; the mended step 6 test not rerun) are outside this question.
