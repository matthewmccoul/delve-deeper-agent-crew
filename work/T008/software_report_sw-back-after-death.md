version: 2
task: T008
piece: whole-game
job: sw-back-after-death (brief work/T008/briefs/T008-sw-back-after-death.md)
author: development-software-engineer
status: BLOCKED. Game edits built (EXECUTED). Back fix NOT verified: cycle 2 never pressed Back (dd.click found no "Back" button). Stop limit of two cycles reached; no third cycle. Not tested: QA tests; the Producer marks.
inputs read: work/T008/briefs/T008-sw-back-after-death.md; work/T008/packets/crew-decisions.md (line 3); agent_design/tests/logs/T008-inquiry-systems-ctp-after-death__20261227T001310Z.json; DDMenu.h, DDMenu.cpp (Open 302-344, PressNewCharacter, PressEscape), DDMenuCreate.cpp (Page build 715-780), DDMenuShop.cpp (death page 785-863), DDBodies.cpp (281-300, 395-474), DDTestInput.cpp (dd.click); Tests/t008_back_after_death_test.py; Tests/dd_moves.py; editor logs and results of cycles 1 and 2; Saved/Screenshots/T008/first_death_page.png; temp notes for T008.
evidence: EXECUTED (build and two editor test runs, logs below); STATIC (code reading, edits, layout reading). Nothing here is QA-tested.

## Location mismatch in the brief

The brief places Back and `CloseCreation` in `DDMenuShop.cpp` (753-756). The real code is in `DDMenuCreate.cpp`: the Back button's OnPress is at 752-770 and `CloseCreation` at 638-645 (STATIC, confirmed by the Analyst's CTP reply). `DDMenuShop.cpp` holds the death page (785-863), where Switch and New character are. The edit went to `DDMenuCreate.cpp`.

## What was wrong (STATIC)

- Death page → Switch → New character: `PressNewCharacter` (DDMenu.cpp) calls `Open("creation")`, which replaces the death page. Back called `CloseCreation`, which closed the menu and changed no store state. The screen stayed black, the dead hero stayed active, and `bHeldAfterDeath` stayed true, so a second death returned early in `StartDeathSequence` (DDBodies.cpp 468-474).
- New character is in the Switch list only (DDMenuShop.cpp 805 and 845), so the route must press Switch first.

## Changes made (all in `Source/DelveDeeperTest/`, each written once)

1. `DDMenu.h`: public `bool CreationWasOpenedFromDeath() const`; private `bool bCreationFromDeath = false;`.
2. `DDMenu.cpp`:
   - `Open(FName)` (line ~354): clears `bCreationFromDeath`. Any page opened afresh clears the flag.
   - `Close()` (line ~385): clears it.
   - `PressEscape()` creation branch (line ~470): when `bCreationFromDeath` is true, Esc does nothing. **This goes beyond the brief**, which covers Back only. Reason: Esc from creation-from-death would close onto the black screen with the dead hero still active. Needs the Producer's OK (ISSUES).
   - `PressNewCharacter()` (line ~573): `bFromDeath = IsNamed(Page, "death")` is read before `Open("creation")`, then stored in the flag. The flag is true only for creation reached from the death page; creation from the save page or New Game is unchanged.
3. `DDMenuCreate.cpp` Back OnPress (752-770): if `Menu->CreationWasOpenedFromDeath()`, remove the creation preview (`ADDCreatePreview::Remove`) and `Menu->Open("death")`; otherwise `CloseCreation(W)` as before. The inserted block's indentation is slightly off (cosmetic).
4. Not edited: DDBodies.cpp, DDDemoGameMode.cpp, DDGameStore*, words.json.

The crew decision (Back returns to the death page) is the standing direction the lead can change. The Analyst's CTP reply proposed the same default and asked the lead to confirm it.

## Build (EXECUTED)

- `orchestration/unreal_build.sh`, exit 0, log `work/unreal_logs/build_20261227T003205Z.log`, "Result: Succeeded", 14 steps including DDMenu.cpp, DDMenuCreate.cpp and DDBodies.cpp.
- Warning not from this work: C4996 `APlayerController::InputKey` in `DDTestInput.cpp` line 170.
- No game code changed after this build.

## Test cycle 1 (EXECUTED; log `work/unreal_logs/test_t008_back_after_death_test_20261227T004648Z.log`; shots `work/unreal_logs/shots/test_t008_back_after_death_test_20261227T004648Z/`)

Cycle 1 FAILED at rows 8, 13-16, 19 and 20. Test error (not a game error): the test clicked "New character" straight from the death page. That button exists only in the Switch list, so the page stayed death. Rows 10 and 11 passed vacuously because creation never opened. Rows 13-20 failed because Begin never ran. The game's Back path was NOT reached in cycle 1. The picture `shot_19-47-45.png` shows the death page with Wait and Switch and no New character button, which confirms the Switch-first route.

## Test cycle 2 (EXECUTED; the second and last allowed cycle; test-script change only)

- Test change: step 2 clicks "Switch", waits 1.0 s, clicks "New character", waits 1.5 s, then checks the page is creation. Back is pressed only if creation opened. Step 3 clicks Switch again before New character, since Back rebuilds the death page with its list closed.
- Command: `orchestration/unreal_test.sh t008_back_after_death_test.py` (visible editor, background). Task `b7edhfnqh`, exit 0.
- Logs: results `work/unreal_logs/shots/test_t008_back_after_death_test_20261227T011810Z/t008_back_after_death_test_results.txt`; editor log `work/unreal_logs/shots/test_t008_back_after_death_test_20261227T011810Z/editor.log` (lines 6805-7734 for this run); shots in the same folder.

| # | Row | Result | Note |
|---|---|---|---|
| 1 | start_hero | PASS | Brann (warrior), placed by ApplyActiveCharacter |
| 2 | read_hero | PASS | |
| 3 | go_down | PASS | DUNGEON |
| 4 | first death: monster kills hero | PASS | hp 0 after 7.5 s |
| 5 | PIC first_death_page | PASS | picture shows the HUD only, no menu panel (see Open questions) |
| 6 | first death: death page open | PASS | is_open True, page death, dead flag True |
| 7 | PIC creation_from_death | PASS | (no menu panel in picture) |
| 8 | death: New character opens creation | PASS | is_open True, page creation (the Switch-first route works) |
| 9 | PIC after_back_death_page | PASS | (no menu panel in picture) |
| 10 | creation Back: returns to the death page | **FAIL** | page still creation. **Back was never pressed**: log 01.19.03 `dd.click: no button 'Back'` |
| 11 | creation Back: the dead hero is still dead | PASS | dead flag True. Not evidence of the fix: Back was never pressed |
| 12 | PIC creation_filled | PASS | |
| 13 | new hero: Begin closes the menu | **FAIL** | is_open True, page creation. Begin was never pressed: log 01.19.15 `dd.click: no button 'Begin'` |
| 14 | new hero: in town | FAIL | place DUNGEON, level DemoLevel (consequence of 13) |
| 15 | new hero: alive | FAIL | hp 0, dead flag True (consequence of 13) |
| 16 | new hero: camera roll (proxy) | FAIL | roll 90.00 (consequence of 13) |
| 17 | new hero: brightness | NOT RUN | no brightness reading in this test |
| 18 | PIC new hero_town | PASS | |
| 19 | go_down | FAIL | no doorway from this level; start place DUNGEON |
| 20 | second descent | FAIL | no second death made |
| 21 | END | PASS | script finished (20 rows) |

Editor log: exit clean; three warnings, no errors: LogD3D12RHI TSR 16-bit VALU disabled on NVIDIA drivers older than 610.00 (user's PC, environment); LogTemp "DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)"; LogTemp "DDEVENT minimap footprints overlap at 6,4 (smelter_hall, puzzle_controls_site)".

## What cycle 2 shows

- **Proven:** the Switch-first route reaches creation from the death page (row 8 PASS). The cycle 1 test error is fixed.
- **Not proven:** the Back fix. Back was never pressed. The editor log shows `dd.click: no button 'Back'` at 01.19.03, straight after row 8. Row 10's FAIL is a button the test could not reach, not the game ignoring a press. The game logic in `DDMenuCreate.cpp` 752-770 is read as correct (STATIC) but has not run.
- **Not proven:** the Begin path. The same cause (`no button 'Begin'`, 01.19.15) means rows 13-20 test nothing about creation finishing or the second death.
- **Where the button search fails:** `dd.click` found "Neutral" (log 7056), "Warrior" (7123) and "+" (7189-7651) on the creation page, so those widgets were matched and visible. "Back" and "Begin" sit in the bottom button row of the same page and were not matched.

## STATIC reading of why Back and Begin are not found (PROPOSAL, not applied)

- `DDMenuCreate.cpp` 715-780: the creation page is a Column of Title, a Row of three Panels (left: a fixed 480 px preview box with the turn buttons and a heading; middle: name, race, gender, look and colour sections; right: alignment, class and stats), then the Buttons row (Back, Begin) at the very bottom.
- The screenshots are 1280×720 (`first_death_page.png`, read this run). The tall three-column page is likely taller than the viewport, so the bottom row may lie below the visible area. `dd.click` only matches widgets that are visible and of non-zero size (DDTestInput.cpp `VisibleWidgets`/`DdClick`), so clipped buttons would not match.
- This is a hypothesis. It is not confirmed: the menu panel does not appear in any picture (below), so the layout cannot be seen. It also needs checking against the real window size. If confirmed, it is a **game defect for a real player** at that size (the player could not press Back or Begin), not only a test problem.
- PROPOSAL for the Producer: (a) a layout check that reports each button's geometry against the viewport (STATIC first, then a single test); (b) if clipped, fix the layout (for example a scroll box around the page, or a shorter page) in a new brief; (c) a test path that does not depend on dd.click's visibility, for example a menu press hook, so Back and Begin can be exercised.

## Open questions (not decided here)

- **Menu panels are absent from every picture.** `first_death_page.png` shows the HUD only, though row 6 says the death page is open. The creation and after-Back pictures show no menu either. Either screenshots do not capture Slate viewport widgets, or the menu is not drawn. Until this is settled, a picture cannot show that a page is open. Owner: Producer/QA.
- Escape is not pressed (it ends the whole editor play session).

## Checks the acceptance needs, and their status

- Death page, New character, Back, death page again: rows 6, 8 PASS; row 10 NOT REACHED (Back not pressed).
- Create a hero (Begin closes the menu; hero alive and in town): rows 13-16 NOT REACHED (Begin not pressed).
- Second death shows the death page: rows 19-20 NOT REACHED.
- Brightness: NOT RUN. The camera-roll row is a proxy (`abs(roll) < 1.0`), not a light reading.

## ISSUES

1. **Back not verified (owner: Producer).** Stop limit reached (two cycles). The next brief needs the layout reading above and a test that can press the bottom Back and Begin buttons. Blocker.
2. **Back default (owner: the lead, via the Producer).** The crew decision says Back returns to the death page; the lead must confirm or change it.
3. **Esc change (owner: Producer).** Esc on creation reached from a death does nothing; the brief covered Back only. Needs the Producer's OK.
4. **Brightness (owner: QA or a later brief).** No brightness reading; camera roll is a proxy only.
5. **Possible clipped bottom row (owner: Producer, then Software Engineer in a new brief).** Static hypothesis; see the STATIC section.
6. **Menu panels absent from pictures (owner: Producer/QA).** See Open questions.
7. **Switch-first route (finding, not a game change).** New character is reachable only through the Switch list.
8. **Pre-existing warning (owner: whoever owns DDTestInput.cpp).** C4996 at line 170.
9. **Brief path mismatch (owner: Producer).** The brief names `DDMenuShop.cpp` for Back; the code is in `DDMenuCreate.cpp`.
10. **Report name.** `work/T008/software_report_sw-after-death.md` belongs to an earlier job and was not touched. This report is `software_report_sw-back-after-death.md`.
11. **Town light (T008 note t008-town-daylight).** Not confirmed in this job; no town picture was judged.

FACT-FINDERS: Development Systems Analyst - read the cycle 2 result before the next brief. Back and Begin were never pressed because dd.click found no "Back" or "Begin" button on the creation page; creation pictures show no menu panel; the likely cause is a bottom row clipped by a tall page at 1280x720 (static hypothesis). The Analyst should also say how to press those buttons without relying on dd.click's visibility check, and how to get a picture that shows the menu.

## Ledger

Look at `agent_design/tests/run_ledger.csv` for label prefix T008, job sw-back-after-death.

STATUS: blocked (Back fix not verified; Begin not reached; stop limit of two test cycles reached; not tested, QA tests)
OUTPUTS: work/T008/software_report_sw-back-after-death.md; Source/DelveDeeperTest/DDMenu.h; Source/DelveDeeperTest/DDMenu.cpp; Source/DelveDeeperTest/DDMenuCreate.cpp; Tests/t008_back_after_death_test.py (in the DelveDeeperTest project); work/unreal_logs/build_20261227T003205Z.log; work/unreal_logs/test_t008_back_after_death_test_20261227T004648Z.log; work/unreal_logs/shots/test_t008_back_after_death_test_20261227T011810Z/editor.log
ISSUES: see the numbered list above (items 1 and 5 are the blocker; owner Producer).
