# Why the backup message showed on screen only in run 142323Z (T008, test-tools)

**Version:** 1 · **Task:** T008 · **Author:** Development Systems Analyst (inquiry helper run T008-inquiry-systems-sw-test-tools-1-1)
**Inputs read:** the brief for this question; the sw-test-tools-1 reply (`agent_design/tests/logs/T008-sw-test-tools-1__20261227T140204Z.json`); `work/T008/briefs/T008-sw-create-tidy-1.md` item 7; `DDGameStore.cpp` 1317–1339; `DDMenu.cpp` 340–361, 572–605, 679–750, 1120–1143; `DDTestInput.cpp` (selector parts); `Tests/t008_qa_menu_4_test.py` 59–115 and 300–325; `work/unreal_logs/shots/test_t008_qa_menu_4_test_20261227T142323Z/t008_qa_menu_4_results.txt` rows 17–24.
**Evidence label:** STATIC (code and logs read). I ran nothing; Bash was refused for this run.

## Summary
The menu edit moved the E1 row, not the test-tools change. sw-create-tidy-1 added `BackupNotice` to the Save & Load page, so the backup message now shows on the page as well as in the log. The more important finding is that **E2 ("debugSAVE with no game says so on screen") is a false pass.** The notice from E1 stays on the page through the debugSAVE click, and the E2 check matches its words. debugSAVE itself still says nothing on the page. So the best question is not "what moved the rows" but "do the on-screen rows read only what the last action put there?"

## What I noticed
- **E1 cause (observed, in the code).** In `DDMenu.cpp` 714–716, `PressMakeBackup` now does `BackupNotice = FText::FromString(Message); Rebuild();`, commented "sw-create-tidy-1 item 7: say the result on the page too, not only in the log". Lines 1138–1143 draw `BackupNotice` under the backup row. Before this edit the message went only to `UE_LOG` (line 712). That explains "logged in all four runs, on screen only in the last one". The test-tools change does not touch page text. The engineer's guess was right, and the Producer's likely answer holds.
- **E2 false pass (observed).** `BackupNotice` is cleared only in `Open()` (line 354), when a page is opened afresh. Neither `DoDebugSave` (587–599) nor `AnswerQuestion` (679–699) clears it. Both just rebuild the page. The run shows this directly: the text read for "E2 after debugSAVE" (results row 20) holds `[No Game is loaded; nothing to back up.]` and nothing about debugSAVE failing. The E2 check (test line 323) passes on any of "fail", "no game" or "nothing" appearing anywhere in the text, so it matched E1's leftover notice. With no game loaded, debugSAVE still only logs `debugSAVE of game '': failed.` (line 592).
- **The click helper (observed).** In `DDTestInput.cpp`, two or more part-word matches now click nothing (line 443), and `beside:`/`nth:` choose among them (409–438). That is stricter than before, not looser, so I found nothing in it that lets a click row pass wrongly. A click row (`press`, test line 64) passes when the log says "clicked". Repeated whole-word matches still take the first button and log it (line 457). That case can click the wrong button among identical ones, but the log line shows it.
- **The text reader is wider than the page (observed).** The `texts()` dump (results row 20) walks every window, including the editor's own panels ("Selection Mode", "Place Actors", "Lit"…). Any row that only looks for a common word ("fail", "nothing", "no game") can be satisfied by text outside the game page. For example, "No Games yet." (`DDMenu.cpp` 1076) contains "no game" and would satisfy E1 by itself.
- **A side oddity (observed, cause unknown).** Row 18 records `'Make a backup' in texts=False; 'Yes' in texts=False` while the question box was open, yet pressing "Yes" worked. Either the dump missed the question box or the read came too early. I could not find out which.

## Patterns
An on-screen check of the form "word X appears anywhere in all the text" passes as soon as X is anywhere on screen, whatever put it there. Two rows in one run show this: E1 is a true pass, while E2 passes only on text E1 left behind. My inference: when a page keeps a message between actions, the next row's check needs to know what was there before the action. Otherwise each new message a fix adds to the page can quietly turn later rows green.

## Questions I asked
- *What would have to be true for this to pass wrongly?* Something else on the page holding the same word. Results row 20 shows that is what happened in E2.
- *Who benefits from it showing?* Both suspects were named. The code answers it in two lines: it was the menu edit.
- *What has changed since last time?* Only the page text changed, which settles it. The click helper's changes go the stricter way.

## What I looked into
No helpers were sent and no web searches were made; the code and run records settled it. Confidence is high on the E1 cause and on E2 being a false pass, because both are seen in the code and in the run's own text read. The "No Games yet." risk is about how the check is written, not something seen to happen in a run.

## Proposals
- **PROPOSAL (for the next test-tools / menu brief):** mark E2 FAIL in this run's reading. debugSAVE with no game still says nothing on the page. The fix options are owned by the Software Engineer: (a) have `DoDebugSave` set the page notice too (a small edit, the same pattern as item 7), or (b) grey out debugSAVE while no game is loaded.
- **PROPOSAL (for QA, test method):** make on-screen rows check against what was there before the action. Read the page text before and after, and pass only on words new since the action. Or check the exact message string (`"No Game is loaded; nothing to back up."`) rather than bare words like "no game", "nothing" or "fail". A further option: clear `BackupNotice` on any other button press. That is a game-side change for the Software Engineer to weigh, and it doesn't replace the test fix.
- Neither changes constraints or authority.

STATUS: done
OUTPUTS: none
ISSUES:
- Producer → next brief for test-tools: E1 was moved by sw-create-tidy-1's `BackupNotice` edit (`DDMenu.cpp` 714–716, 1138–1143), not by the test-tools change. E2 in run 142323Z is a false pass on E1's leftover notice (results row 20); debugSAVE with no game still says nothing on the page.
- QA Tester: on-screen rows E1/E2 (and any similar ones) need before/after or exact-string checks. The text dump also includes the editor's own panels.
- Software Engineer: debugSAVE with no game needs a page message or a greyed-out button. Optionally, clear `BackupNotice` on other presses.
- Unknown: why the open question box's text ("Make a backup", "Yes") was missing from the E1 text read (results row 18).
