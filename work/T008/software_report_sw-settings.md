version: 1
task: T008
piece: settings-menu (sw-settings)
author: development-software-engineer
status: built (Done-when only partly met; see NOT RUN)
inputs read: work/T008/briefs/T008-sw-settings.md; GDD 03 AI Architecture, Coordination and Human Review, 04 Technical Strategy, 02 Game Mechanics (Systems, Resources and Progression; Death and Persistent World State); engine GameUserSettings.h/.cpp, Scalability.cpp, BaseEngine.ini; DDMenu.h/.cpp, DDMenuStyle.h; Tests/dd_moves.py; Tests/t008_settings_test.py; Config/DefaultEngine.ini (token line not printed); Saved/Config/WindowsEditor/GameUserSettings.ini; Saved/Screenshots/T008/t008_settings_test_results.txt
evidence labels: BUILD EXECUTED; TEST EXECUTED (one visible editor run, partial); code paths STATIC

## What was built

1. **Settings page** beside Save & Load and Help in the pause menu (`DDMenu.cpp`, `BuildSettingsPage()`). Four groups of buttons, the current value shown in brackets:
   - Overall quality: Low / Medium (default) / High / Epic, via `UGameUserSettings::SetOverallScalabilityLevel`.
   - Frame limit: 30 / 60 (default) / 90 / 120 / 144 / No limit (0), via `SetFrameRateLimit`.
   - VSync: On / Off (default), via `SetVSyncEnabled`.
   - Window: Fullscreen window / Windowed, via `SetFullscreenMode` (EWindowMode 1 and 2).
   - Each press calls `PressSetting`, which then calls `ApplySettings(false)` and `SaveSettings()`, so the change applies at once and is written to `GameUserSettings.ini`. No second settings system was written.
2. **Defaults once per save folder** (`UDDMenu::Initialize`). If `[DelveDeeper.Settings] GraphicsDefaultsVersion` is below 1 in `GGameUserSettingsIni`, it sets quality 1 (Medium), frame limit 60, VSync off, writes the marker 1, applies and saves. Later choices are not wiped because the marker stops the rewrite. Existing players with an earlier file (Epic, no limit) get the defaults once.
3. **Reachable from character creation.** A "Settings" button sits at the top right of the creation page (`BuildPage`, creation branch). With no hero, Resume from Settings returns to creation (`PressResume`). The help text on the Settings page says so.
4. **Stopgap removed.** The `[SystemSettings]` section with `t.MaxFPS=60` is gone from `Config/DefaultEngine.ini`. Grep for `SystemSettings|MaxFPS` in `Config/` returns no matches.

Not changed: dungeon walls, meshes, materials, lights, colours, Debug Notes box, new art, `DDMenuCreate.cpp`.

## Build

- `orchestration/unreal_build.sh`: exit 0, "Result: Succeeded". Log: `work/unreal_logs/build_20261227T230044Z.log`. Evidence: EXECUTED.
- No warnings from my files, no C4458. The one warning shown is C4996 in `DDTestInput.cpp(230,8)` (`APlayerController::InputKey` deprecated), not my file.

## Test run (one visible editor run, EXECUTED)

Command: `orchestration/unreal_test.sh t008_settings_test.py`, exit 0.
Log: `work/unreal_logs/test_t008_settings_test_20261227T231244Z.log`.
Pictures: `work/unreal_logs/shots/test_t008_settings_test_20261227T231244Z/`.
Results: `Saved/Screenshots/T008/t008_settings_test_results.txt`.

| Row | Result | Detail |
|---|---|---|
| open settings | PASS | page=settings |
| quality epic | PASS | live sg.ViewDistanceQuality=3 |
| quality medium | PASS | live sg.ViewDistanceQuality=1 |
| fps 30 | PASS | ini FrameRateLimit=30; live t.MaxFPS=30 |
| fps no limit | PASS | ini FrameRateLimit=0; live t.MaxFPS=0 |
| fps 60 | PASS | ini FrameRateLimit=60; live t.MaxFPS=60 |
| vsync on | PASS | ini bUseVSync=True |
| vsync on live (info) | INFO | live r.VSync=0 (see finding 1) |
| vsync off | PASS | ini bUseVSync=False |
| window windowed | PASS | ini FullscreenMode=2 |
| window fullscreen | PASS | ini FullscreenMode=1 |
| defaults marker | PASS | GraphicsDefaultsVersion=1 |
| reopen | PASS | same session, not a restart: ini values held; live t.MaxFPS=60, sg.ViewDistanceQuality=1 |
| Medium vs Epic pictures | NOT RUN | see below |

Pictures:
- `Saved/Screenshots/T008/t008_settings_test_001_settings_page_before.png`: the page, with Medium, 60, Off and Fullscreen window in brackets, the Settings button in the menu, and the help text. Looked at: complete. Cosmetic only, left for later under the gdd-first note: the "No limit" label is clipped at the right edge of its button.
- `Saved/Screenshots/T008/t008_settings_test_002_settings_page_reopened.png`: reopened page (not reviewed in detail).

Checks not made by the run: the quality keys are not checked in `GameUserSettings.ini` (see finding 2).

## Review findings

1. **VSync On does not reach `r.VSync` in the editor.** Engine `BaseEngine.ini` `[SystemSettingsEditor] r.VSync=0` makes `ApplyNonResolutionSettings` skip the user VSync value in the editor (GameUserSettings.cpp ~506–531). So VSync On cannot be confirmed live in the editor. The saved `bUseVSync` is correct. A packaged build (no editor section) should follow the user setting, but that is NOT RUN. Engine config has no `[SystemSettings] r.VSync`, so the removal of the stopgap is what lets it follow. Owner: QA on a packaged build.
2. **Quality keys (`sg.*`) are not written to `GameUserSettings.ini` in the editor.** `SaveSettings` sends them to the editor settings file (`GEditorSettingsIni`) via `Scalability::SaveState`, which is flushed only at editor exit. The packaged build writes them to `GameUserSettings.ini`. The test checks live `sg.ViewDistanceQuality` instead. Owner: QA on a packaged build, to confirm the file holds the sg keys after a restart.
3. **Test path bug, fixed.** The first run read `Config/Windows`, so every ini row said "no file". Now `Config/WindowsEditor`. The live checks and the saved-file checks now agree.
4. **Editor-log warning (new, not from my code):** `LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00.` This is a renderer advisory in `Saved/Logs/DelveDeeperTest.log`. It came from the warning list that `unreal_test.sh` printed at the end of the run (`work/unreal_logs/test_t008_settings_test_20261227T231244Z.log`); I did not run `editor_log.py` separately. Its link to the lead's heat question is not checked. Owner: the development team's rendering owner, to decide whether it matters.

## NOT RUN (and why)

- **Medium vs Epic, torch-lit dungeon view and town view.** Not captured. The run did not walk into the dungeon. The lead's question, "does Medium lose anything a player needs", is therefore NOT ANSWERED. I cannot say from evidence whether Medium loses anything a player needs. That needs the two pictures side by side. Next step: a short dungeon-walk test (torch lit) and a town view, run once at Medium and once at Epic, with the same `t008_settings_test` moves.
- **True restart.** The reopen row is in the same editor session. Whether the values survive a restart is NOT RUN.
- **Migration from an earlier package.** Code is STATIC only (`Initialize`, marker check). Not tested with an existing `GameUserSettings.ini` from an Epic, no-limit build. Note: the marker already exists in the current folder, so the test would need a fresh folder or a copy with the marker removed.
- **New-player creation path.** The "Settings" button on the creation page and Resume back to creation with no hero are STATIC only. Not run in a new save.
- **Packaged build** (VSync following the user setting; sg keys in `GameUserSettings.ini`). Not run; needs the user or QA.
- **Ledger.** The launcher writes ledger rows; I did not write any. Look for rows with prefix `T008-sw-settings` in `agent_design/tests/run_ledger.csv`.

## Evidence summary

- BUILD: EXECUTED (build log above).
- Settings page, values, saves and live engine reads: EXECUTED (test log above, partial).
- Migration marker, creation-page button, Resume path, stopgap removal: STATIC.
- VSync on in packaged build; sg keys on disk in packaged build; restart; medium vs epic views; new-player path: NOT RUN.

## ISSUES

- **Producer / user: window mode has no default in the brief.** Migration leaves the engine's current `FullscreenMode` (the saved file now holds 1, fullscreen window, from the test). Decide the default.
- **Producer: creation-page Settings with a hero present.** Resume from Settings opened from creation closes the menu instead of returning to creation (by design of `PressResume`, since creation is only for a no-hero start). Confirm this is the wanted behaviour.
- **QA: packaged build check** for VSync and for `sg.*` keys in `GameUserSettings.ini` (findings 1 and 2).
- **Lead's question (Medium vs Epic): open.** Needs the dungeon and town pictures. FACT-FINDERS: none requested yet. If the team wants a view-quality judgement without a picture comparison, ask the Systems Analyst or the QA Tester how to decide "a player needs" for torch-lit dungeon visibility.
- **Renderer advisory (finding 4):** owner to review the TSR/driver warning.

FACT-FINDERS: QA Tester - needs a packaged build test plan for VSync and sg keys, and the Medium-vs-Epic dungeon and town comparison; the editor run cannot prove either, and the lead asked whether Medium loses anything a player needs.

## Round 2 (brief T008-sw-settings-2, label T008-sw-settings-2)

Round 2 answers the three items in the brief, plus the round-one ISSUES on the window default and on Resume from creation with a hero.

### What changed

1. **Resume goes back where the player came from.**
   - `DDMenu.h`: new member `FName ReturnPage` (the full page that opened Settings; NAME_None when none); new `DDMenuPages::ParkCreation()` and `DropParkedCreation()`.
   - `DDMenuCreate.cpp`: the live creation form is remembered (`GLiveForm`). `ParkCreation()` keeps it in `GParkedForm` while Settings is open over it. `DDMenuPages::Creation(World)` reuses the parked form when it is for the same world, so typed name and choices survive the rebuild. Looks defaults and `FitLooks` run only for a new form. `DropParkedCreation()` runs on Close, and when a page other than creation or Settings is opened.
   - `DDMenu.cpp`: `Open(settings)` records `ReturnPage` (only when the page before it is a full page) and parks creation when that is the page before. `PressResume()` on Settings with a `ReturnPage` reopens that page and rebuilds it. Esc on Settings with a `ReturnPage` calls `PressResume()`. Pause-menu Resume (no `ReturnPage`) closes the menu as before. Close clears `ReturnPage`.
   - Other full pages (shop, inn, death, rest) reach this path, but Settings is only reachable from creation today; the other pages are STATIC only.
2. **Window default: fullscreen window.** `DDMenu.cpp`, `UDDMenu::Initialize`, inside the first-time defaults block, after `SetVSyncEnabled(false)`: `S->SetFullscreenMode(EWindowMode::WindowedFullscreen);`. The marker (`GraphicsDefaultsVersion`) is NOT bumped, so it stays 1. Folders that already hold the marker keep their current window mode. Evidence: STATIC.
3. **"No limit" has room.** `DDMenuStyle.h/.cpp`: new `DDMenuStyle::RowWeighted(Items, Weights)`; each item takes a share of the row in proportion to its weight (a missing weight counts as 1.0). `DDMenu.cpp` `BuildSettingsPage()`: the frame-limit row uses weights `{1,1,1,1,1,2}`, so "No limit" gets twice the width of the others. Evidence: EXECUTED (picture below): the whole label sits inside its button with room on both sides.

Help text on the Settings page now says: Resume or Esc goes back to the page Settings was opened from, or closes the menu from the pause menu.

### Build

- Attempt 1: `orchestration/unreal_build.sh`, log `work/unreal_logs/build_20261227T232650Z.log`, exit 6, "Result: Failed (OtherCompilationError)": `DDPerfView.cpp(440,2): error C2872: 'GWorld': ambiguous symbol`. `DDPerfView.cpp` is not my file: it is the other engineer's half-finished edit. Waited about five minutes and retried.
- Attempt 2: log `work/unreal_logs/build_20261227T234326Z.log`, exit 0, "Result: Succeeded", "Target is up to date" with 0 actions. Checked that `Binaries/Win64/UnrealEditor-DelveDeeperTest.dll` is newer than all six files I edited (Glob, sorted by time: the DLL listed last). So the DLL contains my edits.
- The compile of my files was done by a build whose output is not in my log. No C4458 and no warnings from my files appear in the logs I could read, but compile warnings for my files are NOT VERIFIED for this round.
- Evidence: BUILD EXECUTED (both logs above).

### Test (one visible editor run, EXECUTED)

Script: `Tests/t008_settings_resume_test.py`. Command: `orchestration/unreal_test.sh t008_settings_resume_test.py`, exit 0.
Log: `work/unreal_logs/test_t008_settings_resume_test_20261227T234713Z.log`.
Pictures: `Saved/Screenshots/T008/t008_settings_resume_001_settings_page_no_limit.png` and `..._002_creation_after_resume.png`. Run folder: `work/unreal_logs/shots/test_t008_settings_resume_test_20261227T234713Z/`.
Results: `Saved/Screenshots/T008/t008_settings_resume_results.txt`.

| Row | Result | Detail |
|---|---|---|
| start_hero | PASS | hero Pip (thief), placed |
| open creation with hero | PASS | page=creation |
| typed name before Settings | PASS | form name 'Quill' |
| open settings from creation | PASS | page=settings |
| picture: settings, No limit | PASS | "No limit" fully inside its button |
| resume returns to creation | PASS | page=creation, menu open |
| typed name after Resume | PASS | form name 'Quill' |
| picture: creation after Resume | PASS | "Quill" in the name box; one preview figure; Settings button top right |
| END | PASS | 9 rows |

The name check reads the `dd.form` line in the editor log (LogDDCreate), read by `_log_since`. The creation check reads `menu.current_page()`.

Editor log: the only warning is the TSR advisory from round one (`LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA...`); no new warnings or errors from this round's code.

### Not checked in this round (NOT RUN)

- Esc on Settings with a return page: STATIC only (the code path calls `PressResume()`); the one short run the brief asked for did not press Esc.
- Pause-menu Resume (closes the menu): STATIC only; not in this test.
- Window default in a fresh folder (no marker): STATIC only. The picture shows "[ Fullscreen window ]" selected in this editor session, but the test did not check that this came from the first-time default. The ini file was not read this round, so where the value came from is not established.
- The no-hero creation path and the other full pages (shop, inn, death, rest): STATIC only.
- The preview actor on reuse: the picture after Resume shows one preview figure. The count of `ADDCreatePreview` actors in the world was NOT logged, so duplicates are not ruled out.
- Packaged build (VSync follows the user setting; quality kept after restart; old settings replaced): NOT RUN. Left to the Producer, per the brief.
- Medium vs Epic pictures: NOT RUN. Left to the Producer, per the brief.

### Round 2 evidence summary

- BUILD: EXECUTED (two logs; one failure in another engineer's file, one success).
- Resume round trip, typed name kept, No limit label fits: EXECUTED.
- Window default, Esc path, pause Resume, other full pages, no-hero path, preview count: STATIC or NOT RUN as above.

### Round 2 ISSUES

- **Producer: round-one issues closed by this round.** Window default (now fullscreen window on first run; marker not bumped). Resume from creation with a hero (now returns to creation with the values kept).
- **Preview actor on reuse:** count `ADDCreatePreview` actors after a Resume, or confirm that `Ensure` returns the same actor. FACT-FINDERS: Development Systems Analyst - please check whether `ADDCreatePreview::Ensure` returns the same actor on a rebuild, and whether `ShowLooks` on reuse is harmless; the one picture shows one figure, but the count was not logged.
- **Compile warnings for my files:** NOT VERIFIED for this round; the compile that built the DLL is not in my log. Owner: whoever reads the full UBT log for the 234326 build.
- **Other engineer:** `DDPerfView.cpp` `GWorld` ambiguity failed build attempt 1; the later build succeeded. Not my file; no action from me.

STATUS: built
OUTPUTS: work/T008/software_report_sw-settings.md; Source/DelveDeeperTest/DDMenu.h; Source/DelveDeeperTest/DDMenu.cpp; Config/DefaultEngine.ini; Tests/t008_settings_test.py; Saved/Screenshots/T008/t008_settings_test_results.txt; work/unreal_logs/build_20261227T230044Z.log; work/unreal_logs/test_t008_settings_test_20261227T231244Z.log
ISSUES: see the ISSUES section above (window default; creation Resume with a hero; packaged-build checks for VSync and sg keys; Medium vs Epic comparison NOT RUN; restart, migration and new-player paths NOT RUN; TSR driver advisory in the editor log).

## Round 3 (brief T008-sw-settings-3, label T008-sw-settings-3)

- **Shipped-call fix:** `DDMenuPages::ParkCreation()` and `DropParkedCreation()` moved out of the `dd.skin` `#if !UE_BUILD_SHIPPING` block in `DDMenuCreate.cpp`. The `dd.skin` comment and command sit together under their own guard again. Scan of rounds 1 and 2: no other guard in the `DDMenu*` files wraps code the shipped game calls (`DDMenuStyle` has no guards; the guards hold `dd.skin`, `dd.form`, the debug save buttons and the dev XP button).
- **Preview figure:** `DropParkedCreation()` now calls `ADDCreatePreview::Remove` on the parked form's world before it resets the form. This runs when Settings closes (`Close()` drops it) and when Settings is left for a page other than creation. Returning to creation does not drop the form, so the reuse path is unchanged.
- **Build:** EXECUTED, `work/unreal_logs/build_20261227T235600Z.log`, Result Succeeded, EXIT=0. The run compiled `DDMenuCreate.cpp` and linked the DLL. The log has no `warning C` lines and no C4458. The DLL timestamp could not be listed (sandbox path rule); the link step in this run is the evidence.
- **NOT RUN:** the editor test (not asked for); the Shipping package and its link (the Producer packages it); the figure removal in play (STATIC only).

### Round 3 ISSUES

- **Producer: Shipping link is untested.** Package the Shipping build with `orchestration/unreal_package.sh` to confirm the link. The editor build is Development and cannot show it.
- **Live creation page closed by `Close()`:** a creation page that is live (not parked) and closed through `Close()` without `CloseCreation` still leaves its preview in the world. The brief covers parked forms only, so this is not changed. Owner: Producer, to decide whether it needs a brief.
- **Open from round 2 (unchanged):** Medium vs Epic comparison; packaged-build checks for VSync and sg keys; TSR driver advisory.

STATUS: built (round 3 of T008-sw-settings; no editor test, so not seen-working)
OUTPUTS: work/T008/software_report_sw-settings.md; work/unreal_logs/build_20261227T235600Z.log; Source/DelveDeeperTest/DDMenuCreate.cpp (project copy at C:\src\a8_freeform_unreal\DelveDeeperTest)
ISSUES: Shipping package and link (Producer); live creation close path preview (Producer); round-2 items listed above.

## Round 4 (brief T008-sw-settings-4, label T008-sw-settings-4)

- **Cause (STATIC, engine source `GameUserSettings.cpp`):** `ApplyNonResolutionSettings` applies the levels to the engine (`Scalability::SetQualityLevels`) only when `GEngine->IsInitialized()`. `SetOverallScalabilityLevel` changes only the in-memory `ScalabilityQuality`. So at first start the Medium value never reached the `sg.*Quality` cvars; `SaveSettings` then wrote Epic (3) back, while the marker was written as 1 before that.
- **Fix, in `UDDMenu::Initialize` (DDMenu.cpp only; the header is unchanged):**
  - Medium is applied through `Scalability::SetQualityLevels` (level 1 on every group), then `SetOverallScalabilityLevel(1)`, 60 fps, VSync off, windowed fullscreen, `ApplySettings(false)`, `SaveSettings()`. These are the same first-start defaults as before.
  - The engine is read back with `Scalability::GetQualityLevels().GetSingleQualityLevel()` and `GetFrameRateLimit()`. The marker is written only when the readback matches (quality 1 and fps 60 on a first start), then flushed to `GGameUserSettingsIni`.
  - Log line: `DDEVENT graphics_defaults quality=<n> fps=<n>` (Log verbosity on a match, Warning with the note "marker not raised" on a mismatch). The log line is emitted by the engine that runs the code, not checked by an editor run.
  - Marker raised from 1 to 2. The early return now tests `Done >= 2`.
  - Marker 1 (tonight's package) gets the Medium once only if the file still reads Epic (3). Any other level there was set by the player on the Settings page and is kept; the readback then only has to show a single level (not mixed), and the marker goes to 2. This is how I read "A player's later choices must still stay as they are." See ISSUES.
  - Include added: `#include "Scalability.h"`.
- **Step 3, press on the Settings page saves quality (STATIC, not run):** `PressSetting("quality")` calls `SetOverallScalabilityLevel`, then `ApplySettings(false)`. The engine has started on the page, so `ApplyNonResolutionSettings` calls `Scalability::SetQualityLevels` (`IsInitialized()` true, and `bEnableScalabilitySettings` defaults to true). `SaveSettings` then calls `Scalability::SaveState`, which writes the `sg.*` values. So the press is saved from the live levels. I found no defect in that path. Nothing ran to show it.
- **Later starts (STATIC):** `UGameUserSettings::LoadSettings` reads the cvars back into `ScalabilityQuality` (`Scalability::GetQualityLevels()`), so a saved choice applies on the next start. The first start applies through the new `Initialize` path.
- **Build:** EXECUTED, editor target `DelveDeeperTestEditor` Win64 Development. The first attempt (`work/unreal_logs/build_20261228T015917Z.log`) failed with `C2065: 'FQualityLevels'` (the type is in the `Scalability` namespace); fixed to `Scalability::FQualityLevels`. The second attempt (`work/unreal_logs/build_20261228T015932Z.log`) succeeded, EXIT=0, and compiled `DDMenu.cpp` and linked the DLL. The log has no `DDMenu.cpp` warning or error lines.
- **NOT RUN:**
  - the editor test (the editor keeps its quality in another file, per the brief, so it cannot show this);
  - the Shipping package and the first-start path in a fresh folder (the Producer proves it with the next package);
  - the restart after a press (the load of a saved quality);
  - the marker-1 migration with a changed player level, and the Epic-chosen-at-marker-1 case (both STATIC only);
  - the `DDEVENT graphics_defaults` line in a real run.

### Round 4 ISSUES

- **Producer: the packaged first-start check.** In the next Shipping package, on a fresh folder, check that `sg.*Quality` read 1 in `GameUserSettings.ini`, `GraphicsDefaultsVersion=2`, and the `DDEVENT graphics_defaults quality=1 fps=60` line is in the log. Then check that the Settings page shows Medium.
- **Producer: Epic chosen at marker 1.** A player who chose Epic on the Settings page in tonight's package is indistinguishable in the file from an untouched Epic default. Under the rule above, that player gets Medium once. The brief asks that later choices stay; the Producer should decide whether this one case is acceptable, or whether marker-1 files should be left alone entirely.
- **FACT-FINDERS: Development Systems Analyst** - please check the marker-1 rule above: whether a file at marker 1 that reads Epic is always the untouched default, given that the package could have written Epic itself. The answer decides whether the migration resets anything a player chose.
- **Open from round 2 and 3 (unchanged):** Medium vs Epic comparison; packaged-build checks for VSync and sg keys; TSR driver advisory; Shipping link of `DDMenuCreate.cpp`; the live creation close path preview.

STATUS: built (round 4 of T008-sw-settings; editor build EXECUTED; the first-start change is STATIC, not run; not seen-working)
OUTPUTS: work/T008/software_report_sw-settings.md; Source/DelveDeeperTest/DDMenu.cpp (project copy at C:\src\a8_freeform_unreal\DelveDeeperTest); work/unreal_logs/build_20261228T015917Z.log; work/unreal_logs/build_20261228T015932Z.log
ISSUES: Producer - packaged first-start check (next package); Producer - Epic chosen at marker 1 (decide whether accepted); Development Systems Analyst - marker-1 rule (FACT-FINDERS line below); round-2/3 items above.
