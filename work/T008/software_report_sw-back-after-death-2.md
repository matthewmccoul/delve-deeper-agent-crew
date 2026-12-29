version: 1
task: T008
job: sw-back-after-death-2 (piece: whole-game)
author: development-software-engineer (Software Engineer, Process B)
status: built (not seen-working; only the Producer marks seen-working after review; QA tests)
brief: work/T008/briefs/T008-sw-back-after-death-2.md
inputs read: brief; work/T008/software_report_sw-back-after-death.md (job 1, BLOCKED); work/T008/fact_finding/inquiry-systems-sw-back-after-death-1.1-research.md; work/T008/fact_finding/sw-back-after-death.1-analyst.md; work/T008/analysis/systems_06.md; the T008 temporary notes (debug readout, giant chests, Hobb, town daylight, walls); GDD 02 (Win and Loss, Death and Persistent World State), 03 AI Architecture (role table), 04 Technical Strategy (saving), 05 Revision Record; project DDMenuCreate.cpp, DDMenu.h/.cpp, DDTestInput.cpp, DDGameStore_Play.cpp, DDRules.cpp, looks.json, Tests/dd_moves.py, Tests/t008_back_after_death_test.py.
evidence labels used below: STATIC (read or inspected), EXECUTED (built or run, with log path). Nothing here is SIMULATED.

## 1. Result in one paragraph

The job's goal was the "Back after a death" loop: the death page reaches creation, creation's Back returns to the death page, a new hero can be created with Begin, and a second death shows the death page again. Run 2 (cycle 2 of 2, EXECUTED) passed every behaviour row. The one FAIL row is a test-side label bug (a space in a screenshot name); the picture was written under a different name. That label is now fixed in the test file, but a rerun has not been done. Both test cycles in this brief are now used, so the fixed label needs a run approved by the Producer or the lead before it is confirmed. The creation page's bottom Buttons row is visible in the picture, with Back and Begin on screen.

## 2. Root causes found and fixed

| # | Symptom in job 1 / early job 2 | Cause | Fix | Evidence |
|---|---|---|---|---|
| A | Begin read "Begin" but the store refused the form (`LogDDCreate Error: Begin: NewCharacter refused the form`) | The creation page used part name `"clothes"`. The looks loader and the store use `"cloth"`. `Options("clothes")` was empty, so `Looks.Clothes` became NAME_None, and `NewCharacter`'s `PartFits(Looks.Clothes, "cloth")` refused the form. | DDMenuCreate.cpp line ~131 (`FitPart(TEXT("cloth"), ...)`, with a comment) and line ~499 (Clothes stepper uses `TEXT("cloth")`). | STATIC; build 040628 EXECUTED; run 2 Begin closed the menu. |
| B | Clipped bottom Buttons row (Back and Begin cut off) | Viewport and column height: the Buttons row sat in the same box as the columns and was pushed off the bottom (STATIC inference from job 1 analysis). | Creation layout is now an SVerticalBox: title (AutoHeight), an SScrollBox holding the columns (FillHeight 1.0), and the Buttons row (AutoHeight, pinned). The rest scrolls, the buttons stay on screen. This is a layout detail, not a rule. | STATIC; EXECUTED picture `creation_filled.png` shows Back and Begin on screen. |
| C | Test found the new hero still reading as the old one (HERO id stayed c1) | The test kept Brann's id after Begin. | Test-only: `adopt_active_hero()` reads `get_active_character_id` from the store after Begin and sets the id and name. | Run 2 row "new hero: active hero id PASS (active=c2, previous test hero c1)". |
| D | `PIC-UI-new hero_town` FAIL, no `new hero_town.png` | `dd.shot` takes the name only up to a space. The run wrote `new.png`. | Test-only: `check_new_hero` now calls `shot_ui("%s_town" % label.replace(" ", "_"))`, giving `new_hero_town`. Not yet confirmed by a run. | EXECUTED: `Saved/Screenshots/T008/new.png` exists; run 2 row FAIL. |

## 3. Changes made (files)

Project (`/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, the most recent fork; checked before editing):

- `Source/DelveDeeperTest/DDMenuCreate.cpp`
  - Includes: `Widgets/Layout/SScrollBox.h` and `Widgets/SBoxPanel.h`. (`Widgets/Layout/SBoxPanel.h` and `Widgets/Layout/SVerticalBox.h` both give C1083 in this engine; `Widgets/SBoxPanel.h` builds and matches DDMenu.cpp and DDMenuStyle.cpp.)
  - `FitLooks`: clothes part name `"cloth"` (fix A).
  - `LookSection`: Clothes stepper part name `"cloth"` (fix A).
  - `Creation(World)`: SVerticalBox with title, SScrollBox of columns, pinned Buttons row (fix B).
  - `DDDumpCreationForm()` (test only, in `#if !UE_BUILD_SHIPPING`): logs "DD form: ..." lines for `dd.form`.
  - Back on the creation page (from job 1): when `Menu->CreationWasOpenedFromDeath()`, it removes the preview and calls `Menu->Open(TEXT("death"))`; otherwise it closes creation.
- `Source/DelveDeeperTest/DDMenu.h` and `DDMenu.cpp` (from job 1): `bool bCreationFromDeath`, `CreationWasOpenedFromDeath()`. `PressNewCharacter` sets it when opened from "death"; `Open` and `Close` clear it. See ISSUE (a) for `PressEscape`.
- `Source/DelveDeeperTest/DDTestInput.cpp` (test only, inside `#if !UE_BUILD_SHIPPING`):
  - `dd.click` now logs why it rejected each matching text: `dd.click: rejected '<text>' for '<widget>': zero size, not drawn (clipped, hidden or not yet painted)`, and `dd.click: rejected '<text>' for '<widget>': a shorter match was found first`.
  - `dd.form` (read-only; calls `DDDumpCreationForm()`) and `dd.shot <name>` (`FScreenshotRequest::RequestScreenshot(Path, true, false)` into `Saved/Screenshots/T008/<name>.png`).
  - The pre-existing C4996 warning at line ~174 (`APlayerController::InputKey`) is not from this job; it was already there.
- `Tests/dd_moves.py` (test harness, job 2): `shot_ui(label)` calls `dd.shot`, polls up to 20 s for the PNG, checks the PNG signature, and writes a `PIC-UI-<label>` row.
- `Tests/t008_back_after_death_test.py` (rewritten job 2; edited this cycle): `adopt_active_hero()`; the call after Begin; and the label fix (fix D).

Not changed: `DDGameStore_Play.cpp` and `DDRules.cpp` (read only). No rule, no saved-data format, no looks.json change.

## 4. Builds (EXECUTED)

| Build | Log | Result |
|---|---|---|
| 030554 | `work/unreal_logs/build_20261227T030554Z.log` | DDTestInput.cpp compiled; one pre-existing C4996 warning (line ~174). |
| 032600 | `work/unreal_logs/build_20261227T032600Z.log` | Succeeded, EXIT=0. |
| 040628 | `work/unreal_logs/build_20261227T040628Z.log` | Succeeded, EXIT=0. Only DDMenuCreate.cpp recompiled (1/4), for fix A. |

Earlier failed builds (030729, 030739, 030744, 031018, 030749, 031658, 031709, 032128) were C1083 include errors, fixed as described in section 2. Their logs are in `work/unreal_logs/`.

Last build after the test-only edits: none needed. The test edits are Python only, and the label fix (D) has not been run.

## 5. Test runs (EXECUTED)

Test cycle 1 of this brief: `orchestration/unreal_test.sh t008_back_after_death_test.py` (background task buileyfci, EXIT=0). Run folder `work/unreal_logs/shots/test_t008_back_after_death_test_20261227T033840Z/`. Result: Begin refused (fix A found from this run). Creation Back PASS. New hero FAIL (Begin did not close the menu, HERO id bug).

Test cycle 2 of this brief (last allowed): `orchestration/unreal_test.sh t008_back_after_death_test.py` (background task bl4a6pf76, EXIT=0). Log `work/unreal_logs/test_t008_back_after_death_test_20261227T041357Z.log`. Run folder `work/unreal_logs/shots/test_t008_back_after_death_test_20261227T041357Z/` (contains `t008_back_after_death_test_results.txt`, `editor.log`, `window_log.txt`, `shot_23-14-24.png`, `shot_23-14-54.png`, `shot_23-15-25.png`).

Results (from `t008_back_after_death_test_results.txt`, EXECUTED):

| Row | Result |
|---|---|
| start_hero (Brann, warrior, id=c1) | PASS |
| read_hero (gold=20 hp=13 level=1 day=1 place=TOWN) | PASS |
| go_down (place DUNGEON) | PASS |
| first death: monster kills hero (hp=0 after 11.2 s) | PASS |
| PIC-UI-first_death_page | PASS |
| first death: death page open (is_open=True page=death dead_flag=True) | PASS |
| PIC-UI-creation_from_death | PASS |
| death: New character opens creation (page=creation) | PASS |
| PIC-UI-after_back_death_page | PASS |
| **creation Back: returns to the death page** (page=death) | **PASS** |
| **creation Back: the dead hero is still dead** (dead_flag=True) | **PASS** |
| PIC-UI-creation_filled | PASS |
| **new hero: Begin closes the menu** (is_open=False page=None) | **PASS** |
| **new hero: active hero id** (active=c2, previous test hero c1) | **PASS** |
| **new hero: in town** (place=TOWN level=TownLevel) | **PASS** |
| **new hero: alive** (hp=12 dead_flag=False) | **PASS** |
| new hero: camera roll (proxy) (roll=0.00 pitch=0.00) | PASS (a proxy, not a brightness reading) |
| new hero: brightness | NOT RUN (by design; judge from picture) |
| PIC-UI-new hero_town | **FAIL** (label has a space; `new.png` written instead) |
| go_down (place DUNGEON) | PASS |
| second death: monster kills hero (hp=0 after 6.8 s) | PASS |
| PIC-UI-second_death_page | PASS |
| **second death: death page opens again** (is_open=True page=death dead_flag=True) | **PASS** |
| END | PASS (23 rows) |

Note: the death-page, creation-page and town rows read game state at runtime (store and menu calls) inside the run, so they are EXECUTED, as the run logged them.

Shared editor log: when I read it after the run, another run had overwritten `Saved/Logs/DelveDeeperTest.log`, so the only line now showing is the environment warning (LogD3D12RHI TSR 16-bit VALU). The run-2 warnings below come from that run's own task output (bl4a6pf76), not the shared log:
- LogD3D12RHI: TSR 16-bit VALU disabled on NVIDIA (environment).
- LogTemp: DDEVENT minimap footprints overlap at (5,2) foreman_office / puzzle_clue_site, and (6,4) smelter_hall / puzzle_controls_site (for the World Designer).
- LogCharacterMovement: GetSimulationTimeStep max iterations 8 hit for DDDemoCharacter_0 (Walking).
- No looks.json loader warning and no LogDDCreate refusal in run 2.

## 6. Pictures looked at (EXECUTED pictures, STATIC judgement)

Pictures are read from the project's `Saved/Screenshots/T008/` folder. They were taken after the 10:10 AM Dec 25 chest fix (the run was 23:13 Eastern Dec 26), so the light and colour can be judged.

- `creation_filled.png`: the creation page with Name "Maren", Race Human, Gender Female, Alignment Neutral, Class Warrior, 19 points left (STR 14, others 6). The bottom row shows **Back** (left) and **Begin** (right), on screen, with Begin reading "Begin". The scroll area is cut off above the buttons, and the pinned Buttons row works. The title overlaps faintly with a "Drafts" line (a cosmetic issue, for the UI/UX Designer).
- `new.png` (the new hero, after Begin; the label was truncated from "new hero_town"): HUD shows "Maren Lv 1 Warrior", HP 12/12, Mana 3/3, XP 0/150, Day 1, 20 gold, TownLevel; first-person view of a wooden door labelled "Open"; hands holding a sword; hotbar Hand / Shield / Mend / Healing potion x1; "Torches 0 of 3". This shows the new hero in town. Brightness was NOT measured; a light/colour judgement by eye was not recorded for this job.
- `second_death_page.png`: "You have died." Maren; "Your body lies where you fall. Your gear and gold stay with it."; Wait and Switch buttons; "Someone may find your body. The time is random."; "Pick a character to go and fetch the body." The death page shows again on the second death.
- Not viewed in this job: `after_back_death_page.png` and `first_death_page.png` (run 2; the row checks read page=death), and the run-folder captures `shot_23-14-24.png`, `shot_23-14-54.png`, `shot_23-15-25.png`.

## 7. Checks and evidence labels

| Claim | Label | Source |
|---|---|---|
| Begin refused because of the clothes part name; fixed | EXECUTED (refusal found in run 1 log; build 040628; run 2 Begin closes the menu) | run 1 editor log lines around the refusal; run 2 log |
| Creation Back returns to the death page | EXECUTED | run 2 results file, row "creation Back: returns to the death page PASS" |
| Dead hero still dead after Back | EXECUTED | run 2 row, dead_flag=True |
| New hero created and active (c2), in town, alive | EXECUTED | run 2 rows |
| Second death shows the death page | EXECUTED | run 2 row, is_open=True page=death |
| Buttons row on screen on the creation page | EXECUTED (picture) + STATIC (layout code) | `creation_filled.png` |
| dd.click rejection logs | STATIC (code) | DDTestInput.cpp; not exercised in this job's run (no rejection happened) |
| dd.form output | EXECUTED | run 1 editor log lines ~7914-7923: "DD form: name 'Maren', race human, alignment Neutral, class warrior", "Begin button reads 'Begin'", "first problem ''", "Points left: 19" |
| Label-with-space cause | EXECUTED (file `new.png` written) | `Saved/Screenshots/T008/new.png` |
| Label fix works | NOT RUN | needs a run (see ISSUES) |
| Brightness of the new hero's town view | NOT RUN | by design |

## 8. NOT RUN and limits

- **Brightness check** of the new hero's view (row "new hero: brightness"): NOT RUN, by design. The camera roll proxy PASS is not a brightness reading.
- **Label fix (fix D)**: written into the test, not run. `new_hero_town.png` is not yet confirmed.
- **Esc on the death-origin creation page**: not pressed in this test.
- **Press-by-id**: NOT added. The lead has not decided whether it should be used; the test presses real text only, as the brief says.
- **Two-cycle stop limit**: both cycles are used. Any further run needs the Producer's or the lead's decision.
- **Viewport**: run 1 used 1536x912; the earlier analysis recorded 933x742. The layout was judged at the run's viewport only.
- **Game is not tested**: this report does not say the game is tested. QA tests.

## 9. Ledger

Ledger pointer: `agent_design/tests/run_ledger.csv` (crew folder), label prefix `T008`. Rows to look at: run 1 (`test_t008_back_after_death_test_20261227T033840Z`) and run 2 (`test_t008_back_after_death_test_20261227T041357Z`), plus builds 030554, 032600, 040628.

## 10. ISSUES and FACT-FINDERS

ISSUES (open, with owner):
- (a) **Esc on death-origin creation.** `PressEscape` in the creation branch does nothing when `bCreationFromDeath` is true. This is beyond the brief (job 1 change). Owner: Producer, needs a yes or no. Without a yes, the change should be reverted in DDMenu.cpp.
- (b) **Default Back behaviour.** Back on the death-origin creation page returns to the death page (current). Owner: lead, to confirm this is the wanted behaviour.
- (c) **Creation-page fit.** Scroll with pinned Buttons row is done as a layout detail. Clipped text in the Race and Class rows is visible in `creation_filled.png`. Owner: UI/UX Designer, to review the layout.
- (d) **Press-by-id NOT added.** Owner: lead, to decide if it is wanted.
- (e) **Begin reads "Begin" when the store would refuse.** `FirstProblem` does not check looks or colour indices (`PartFits` in `NewCharacter` does). Fix A removes the cause for the clothes part, but the mismatch can recur. A proposal: add look and colour checks to `FirstProblem` so Begin reads "Cannot ..." when the store would refuse. This is a rule-adjacent change and needs a rebuild and a test run. Owner: Producer to approve, then Software Engineer.
- (f) **Part name contract.** The clothes part was named wrongly in the creation page (fix A). Owner: Systems Designer or Asset Curator, to confirm `"cloth"` is the intended part name in `looks.json` and the store.
- (g) **Body look contract.** `looks.json` bodies have no `files` block; `FileBodies` is each body's own id. Owner: Asset Curator with Systems Designer, to confirm this is the intended contract.
- (h) **`dd.shot` with a space in the label.** It writes only the text before the space. The test now avoids spaces. A console fix (take the rest of the line) would be a C++ change. Owner: Software Engineer, optional.
- (i) **Pre-existing C4996 warning** at DDTestInput.cpp line ~174 (`APlayerController::InputKey`). Not from this job. Owner: Software Engineer, later.
- (j) **Minimap footprint overlaps** (DDEVENT warnings, rows above). Owner: World Designer.
- (k) **Brightness check of the new hero's view**: NOT RUN. Owner: QA Tester, with a photo judged by eye.
- (l) **Label fix unconfirmed.** Needs one run to write `new_hero_town.png`. Owner: Producer or lead, to decide if a run is allowed beyond the two-cycle limit.

FACT-FINDERS: Systems Analyst - please review this run's result (creation Back, Begin, second death all passing; label FAIL is a test-side space in the shot name; the clothes part-name fix; the Begin/store mismatch in issue (e)), and say whether the label fix needs a run before the job is called done.

FACT-FINDERS: UI/UX Designer - please look at `Saved/Screenshots/T008/creation_filled.png` (the pinned Buttons row, and clipped Race and Class text at the viewport used) and say whether the creation page layout is acceptable for the demo.

STATUS: built
OUTPUTS: work/T008/software_report_sw-back-after-death-2.md; Source/DelveDeeperTest/DDMenuCreate.cpp; Source/DelveDeeperTest/DDMenu.h; Source/DelveDeeperTest/DDMenu.cpp; Source/DelveDeeperTest/DDTestInput.cpp; Tests/dd_moves.py; Tests/t008_back_after_death_test.py (all in /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/); work/unreal_logs/build_20261227T030554Z.log; work/unreal_logs/build_20261227T032600Z.log; work/unreal_logs/build_20261227T040628Z.log; work/unreal_logs/test_t008_back_after_death_test_20261227T041357Z.log; work/unreal_logs/shots/test_t008_back_after_death_test_20261227T041357Z/t008_back_after_death_test_results.txt; Saved/Screenshots/T008/creation_filled.png, new.png, second_death_page.png
ISSUES: see section 10 (a)-(l); owners named. The label fix (l) is in the test file and is not yet run; the two-cycle limit of this brief is used.
