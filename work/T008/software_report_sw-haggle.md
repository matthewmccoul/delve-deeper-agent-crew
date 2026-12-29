Version 0.1 | Task T008 | Author: development-software-engineer (piece: haggle) | Status: built (not seen-working; QA tests)
Inputs read: work/T008/briefs/T008-sw-haggle.md; work/T008/design/talk-rules.md (sections 6, 7); work/T008/design/screens.md (section 5, section 9); work/T008/design/watcher_lines.json (shopkeeper); the DDMenuShop.cpp, DDGameStore*.cpp/.h, DDGameTypes.h, words.json and DDWatchers.h code named below; the test rows file and the build logs listed under Evidence.
Evidence labels: STATIC (build logs, code inspection); EXECUTED (harness run, rows file and editor log). Nothing here is QA-tested.

## 1. What was built
- Haggle rule (`DDGameStore_Haggle.cpp`, new): once per in-game day, in town, with a shopkeeper who is not hostile. Chance % = clamp(50 + 5 x CHA mod + 5 x shopkeeper stage, 5, 95); stage from -2 to +2. Won: buy 10% cheaper, sell 10% dearer, for the rest of that day. Lost: no change. Both recorded as deeds `haggle:won` / `haggle:lost`. The day tried is saved, so a second try that day is refused. No percentage is shown to the player.
- Save fields (`DDGameTypes.h`, `DDGameStore.cpp`): `HaggleDay` (default -1) and `bHaggleWon` (default false), saved as `haggle_day` and `haggle_won`, loaded with defaults.
- Store API (`DDGameStore.h`): `ShopHaggle` (BlueprintCallable; -1 refused, 0 lost, 1 won), `CanHaggle` (BlueprintPure), `ShopkeeperStage`, `HagglePriceFor`, `HaggleWonToday`.
- Prices (`DDGameStore_World.cpp`): ShopBuy and ShopSell run the price through `HagglePriceFor`.
- Shop UI (`DDMenuShop.cpp`): Haggle button between Sell and Leave; H key (PROPOSAL, unbound) while the shop page is up; question box (E or Enter confirms, Escape cancels); won/lost line; log line; greyed reasons as messages (`ui.shop.haggle.used`, `.hostile`, `.pick`); "(haggled)" price marker; Buy greyed with `ui.shop.no_gold` if gold is short.
- Keyboard focus fix (`DDMenuShop.cpp`): the shop page takes keyboard focus when it opens; it reports `SupportsKeyboardFocus()` true when it has a key handler; `ReplaceContent()` restores focus to the page after a rebuild if focus was inside it. Without this, the first win rebuilt the page, focus left it, and H and E did nothing after that (EXECUTED failure in an earlier run, see Evidence).
- Words (`words.json`): `ui.shop.haggle`, `.used`, `.hostile`, `.pick`, `.ask`, `.won` and `.lost` (the won and lost lines are PLACEHOLDERS for the Narrative Designer), `ui.shop.price.haggled`.
- Not done by me: the healer (secondary; not started, room ran out after haggling).

## 2. Review and fixes
- Build failure at first attempt: the link step failed because UnrealEditor.exe held the DLL (error 9001 / LNK1104). Waited, then rebuilt. Not a code fault.
- Edit anchors: several edits failed on tab depth or an unread file; re-read and re-applied. No code effect.
- Helper placement: an early edit put the haggle helpers after BuildShop; fixed with forward declarations before BuildShop and passing `ShopKey` through the page's `Key` argument.
- Test script fixes (`Tests/t008_haggle_test.py`, outside the brief's named paths, see ISSUES): the first run reached the wrong shop row (R cycled to "Buy and sell"; E ran "Talk to the shopkeeper"); the prompt reader was changed to `get_prompt_text()` (`GetPrompt` returns None from Python); Escape was replaced by clicking Leave (Escape ends the play session).
- Another agent edited `DDMenuShop.cpp` on disk during a run. I did not see that change. I confirmed by Grep that my lines are present (7 matches for `ReplaceContent`, `bKeyFocusGiven`, `SupportsKeyboardFocus`). I did not diff the other agent's change, and the last build (15:54Z) may not include anything it changed after that time. Needs a check by whoever owns that edit.

## 3. Final gap table (haggle piece only)
| Requirement (talk-rules.md 6) | Status | Evidence |
|---|---|---|
| Once-a-day haggle, chance formula, 10% buy/sell change | implemented (EXECUTED for the outcome; formula STATIC) | rows 3, 8, 12 |
| Won kept for the day; lost no change; both recorded as deeds | implemented | rows 3, 8, 12 (deeds 1, 1, 2) |
| Same-day retry refused | implemented | row 5 |
| Next morning, may try again | implemented | rows 6-8 |
| Hostile shopkeeper = Haggle greyed | partial: reason message on press, button not greyed | STATIC (DDMenuStyle::Button always enabled) |
| Shopkeeper stage from watcher | partial: `watchers.json` has only `hobb`; stage is 0 | STATIC |
| Won / lost shopkeeper line from watcher_lines.json | partial: placeholder words; not wired to the file | STATIC |
| "One picture" of the won shop page | NOT MET: picture does not show the shop page (see 4) | EXECUTED picture, viewed |

## 4. Evidence
- STATIC: `work/unreal_logs/build_20261225T130346Z.log` (link failed, EXIT=6, DLL held); `work/unreal_logs/build_20261225T131321Z.log` (Target up to date, Succeeded, EXIT=0); `work/unreal_logs/build_20261225T155444Z.log` (after the focus fix: compiled DDMenuShop.cpp, linked, Result: Succeeded, EXIT=0). Build passes; this is compile evidence, not a test.
- EXECUTED: the play run, game 20261225-110346-6D15AC, rows file `Saved/Screenshots/T008/t008_haggle_test_results.txt` (13 rows, all PASS; script ended cleanly; harness task bqkzvmxbk). Sequence: win on the first day (row 3); same-day retry refused (row 5); rest to the next day (row 6); win again on the new day (row 8); rest (row 10); loss on the third day (row 12); summary (row 13: won=True, lost=True, morning retry=True, days used=3). Row 9 ("next morning try") is a note with no check of its own; the morning retry is shown by row 8.
- Row labels are the test's own day count, so "day 1" in row 8 is the second game day (the state shows HaggleDay 1 before, 2 after). The outcome changes in the rows are the evidence; the item click always reports True, so it proves nothing by itself.
- Picture: `Saved/Screenshots/T008/haggle_won_shop_page.png` (written by the latest run, after the 10:10 chest fix: sky and town are in normal daylight, no giant chest visible). I looked at it once. It shows the town at "Day 1, 20 gold" with the prompt "E Buy and sell / R Something else (2 of 4)" and the shopkeeper's opening line. It does NOT show the shop page, the Haggle button, or a won line. So it is not the "one picture" of the won state the brief asks for.
- Editor log: `Saved/Logs/DelveDeeperTest_2.log` (read by `orchestration/editor_log.py`): 3 warnings, none from haggle: `LogD3D12RHI` TSR 16-bit VALU note; two `DDEVENT minimap footprints overlap` warnings (foreman_office / puzzle_clue_site at 5,2; smelter_hall / puzzle_controls_site at 6,4). No torch-icon warning and no `'generator' object has no attribute 'get'` error appeared in this log. Those two were in earlier logs; not in this one.
- Earlier failed run (before the focus fix): row 13 of that run FAILED on the days after the first win; this is the failure the focus fix addresses.

## 5. NOT RUN
- A shot of the open shop page with the won line (needed for the "one picture" requirement). Needs a short run that stops on the shop page, with `orchestration/unreal_shot.sh <label>` while the window is open.
- Healer (secondary).
- Esc cancel in the haggle question box (DDMenu.cpp closes the menu on Escape; not verified in play).
- Greyed Haggle button styling.
- Lost-line picture; the watcher's line for shopkeeper stage.
- Harness talk check: `dd_moves.talk()` has a false-pass path (not edited by me).

## 6. ISSUES
- Picture: the one picture does not show the won state. Owner: Producer to decide whether a short shot run is worth it now (time and token pace), or the test is accepted without a picture. Not run by me.
- Watcher config: `shopkeeper` has no entry in `watchers.json`, so the stage is always 0. Owner: Systems Designer / AI Integration Engineer.
- Shopkeeper lines: `watcher_lines.json` shopkeeper won/lost lines are not wired (there is no generic line picker; only HobbLine). Placeholder words in `words.json`. Owner: Narrative Designer (words), Software Engineer (picker) when scheduled.
- Greyed Haggle: shows a reason message, not a greyed button. Owner: UI/UX Designer.
- Stale stub: `npc_dialogue.json` lines 73-77, subject "Haggle" with "(Haggling is not finished yet.)". Owner: Narrative Designer / AI Integration Engineer.
- Other agent's edit to `DDMenuShop.cpp` during a run: not reviewed by me; my lines are present. Owner: whoever made the edit; a rebuild and check is needed before anyone trusts the current file.
- Test script `Tests/t008_haggle_test.py` and its rows file are outside the brief's named paths. Flagged for the Producer's record (exception taken for the test run). Owner: Producer.
- Harness: `dd_moves.talk()` false-pass; `'generator' object has no attribute 'get'` error from an earlier run (not in the latest log). Owner: harness owner.
- Missing icon `icon_torch_dark` (editor warning in an earlier log). Owner: Asset Curator.

FACT-FINDERS: CTP - Is a won-state picture needed for the haggle piece to count as done, given the current picture shows only the town view? Why it matters: the brief asks for "one picture" and it is not met; the question decides whether another editor run is spent on it.

STATUS: built
OUTPUTS: work/T008/software_report.md (confirmed by ls below)
ISSUES: see section 6 above.
