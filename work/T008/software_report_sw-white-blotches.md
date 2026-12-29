version: 1
task: T008
piece: settings (short name sw-white-blotches)
author role: development-software-engineer
status: built (not QA-tested; QA Tester marks tested)
inputs read: work/T008/briefs/T008-sw-white-blotches.md; work/T008/fact_finding/sw-settings-5-producer.md; DDMenu.cpp; DDMenuCreate.cpp; DDMenu.h; DDMenuStyle.h (PitBlack); DDCreatePreview.h; Tests/dd_moves.py; Tests/t008_sw_create_tidy_test2.py (pattern); T008 temp notes (gdd-first, lead-team-decides, t008-one-editor, t008-shared-builds, t008-small-jobs, t008-write-once, t008-own-report, t008-run-command, t008-screen-checks, t008-test-scripts, t008-side-by-side)
evidence label: STATIC (code reading), EXECUTED (build and editor test, logs below)

## What was asked
On the Settings page and the creation page, before any hero exists, bright white streaks and blotches showed across the top and left behind the dark menu cover. Make those pages show a plain dark background with no white. Keep the hero preview on creation. Keep the pause menu as it is (world dimmed). Take nothing out. Move the Settings button off the Alignment panel on the creation page.

## Cause (hypothesis, STATIC)
The menu frame (SDDMenuFrame) drew a 60% dark scrim over the live world. With no hero in town, the world behind it still showed through and the bright values clipped to white at the top and left. A hero in town hides them enough. The creation preview is a render-target image, so an opaque world cover does not affect it. The hypothesis is consistent with the screenshots but was not measured.

## What changed (STATIC; all edits in the project's Source/DelveDeeperTest/, written once)
1. `DDMenu.cpp`, class `SDDMenuFrame`:
   - Outer border is now `SAssignNew(ScrimBorder, SBorder)` (same brush, colour and padding as before).
   - New public `void SetOpaqueCover(bool bOpaque)`: sets the border colour to PitBlack with alpha 1.0 when opaque, otherwise alpha 0.6 (the old scrim).
   - New private member `TSharedPtr<SBorder> ScrimBorder;`.
2. `DDMenu.cpp`, `UDDMenu::Rebuild()`: after `Buttons.Reset();`, `Frame->SetOpaqueCover(!(Hooks.HasActiveCharacter && Hooks.HasActiveCharacter()));`. So with no active hero the cover is opaque; with a hero it stays 0.6 and the pause menu looks as before.
3. `DDMenu.cpp`, `BuildPage()` creation branch: the top-right Settings overlay was removed.
4. `DDMenuCreate.cpp`, the creation Buttons row: a `Fixed("Settings", Never(), Always(), ...)` button sits between Quit-to-desktop and the Begin item. Its press calls `UDDMenu::Get(W)->Open(TEXT("settings"))`, as the old overlay did.

No change to DDMenu.h, DDCreatePreview.*, or any other file.

## Build (EXECUTED)
- Command: `orchestration/unreal_build.sh` (background task bbje26nv6, exit 0).
- Log: `work/unreal_logs/build_20261228T021209Z.log`.
- Compiled DDMenu.cpp and DDMenuCreate.cpp, linked the editor DLL. Result: Succeeded.
- Grep of the log for warnings or errors in the two files: none (no C4458).

## Editor test (EXECUTED)
- Script (new, in the shared Tests folder, named for this job): `Tests/t008_sw_white_shots_test.py`.
- Run: `orchestration/unreal_test.sh t008_sw_white_shots_test.py`, visible window, exit 0.
- Log: `work/unreal_logs/test_t008_sw_white_shots_test_20261228T021320Z.log`.
- Rows: `work/unreal_logs/shots/test_t008_sw_white_shots_test_20261228T021320Z/t008_sw_white_shots_test_results.txt`.
- Launch state: `has_game=False`, no active character (no hero), page `save`. So the no-hero case was the one tested.
- S1: creation page opened, PASS.
- S2: Settings button pressed on the creation page, page = settings, PASS.
- Pictures (both read and checked):
  - `Saved/Screenshots/T008/t008_sw_white_shots_test_001_creation_nohero_sw_white.png`: creation page, dark background, no white at the top or left. Preview still shows the figure. Settings sits in the bottom button row, not over the Alignment panel.
  - `Saved/Screenshots/T008/t008_sw_white_shots_test_002_settings_from_creation_sw_white.png`: Settings page, dark background, no white.
- Editor log: one warning, `LogD3D12RHI: TSR 16-bit VALU is disabled on NVIDIA...`, which is driver-related and not from this change. No new warnings or errors.
- Note: the `unreal_shot.sh` call made while the test was still queued was refused (window not open). The test's own pictures above are the ones used.

## NOT RUN
- A press on the creation-page Settings button when a hero exists: not run. The cover is 0.6 in that case by design; the pause menu was not looked at with a hero.
- The pause menu with a hero (the 0.6 dim should look as before): NOT RUN.
- Whether the Settings button moved from the top right in the Begin path with a name typed: not run (the layout picture shows it in the bottom row).
- Pressing Settings from the pause menu or the Character page: not touched.
- Restart after a press on the Settings page: NOT RUN (the Producer's first-start fact-finding note lists it as not run).

## Review findings
- The Settings page text (DDMenu.cpp, Settings page, not changed by me) still reads "Settings can also be opened from the character creation page (top right)." The button is now in the bottom row. This line is now wrong. I did not change it: it is player-facing text, which the UI/UX Designer owns. Proposed text: "(bottom row)". See ISSUES.

## Final gap table
- Scope items from the brief: white removed on Settings and creation with no hero (EXECUTED by picture); Settings button moved off the Alignment panel (EXECUTED by picture); preview kept (EXECUTED by picture); pause menu unchanged (STATIC only; NOT RUN with a hero).

## Ledger rows to look at
`agent_design/tests/run_ledger.csv`, label prefix T008 / sw-white-blotches.

## Open ISSUES
- UI/UX Designer (through the Producer): the Settings page text names the top right for the creation-page Settings button; update it to the bottom row. Exact current text is in DDMenu.cpp, Settings page. (Done by sw-settings-text, T008, Dec 27: DDMenu.cpp now reads "Settings can also be opened from the character creation page (bottom row).", and a search of Source and the DelveDeeperContent data shows no other player-readable copy. Build: EXECUTED, one editor build, Result: Succeeded, EXIT=0, DDMenu.cpp compiled, log work/unreal_logs/build_20261228T021833Z.log. No editor test run.)
- QA Tester (through the Producer): look at the pause menu with a hero, and the creation page with a hero present (not run here).
- FACT-FINDERS: none needed for this piece.

STATUS: built
OUTPUTS: work/T008/software_report_sw-white-blotches.md; work/unreal_logs/build_20261228T021209Z.log; work/unreal_logs/test_t008_sw_white_shots_test_20261228T021320Z.log; work/unreal_logs/shots/test_t008_sw_white_shots_test_20261228T021320Z/; Tests/t008_sw_white_shots_test.py; DDMenu.cpp and DDMenuCreate.cpp (project Source/DelveDeeperTest/)
ISSUES: stale top-right wording on the Settings page (UI/UX Designer, via Producer); pause menu with a hero not run (QA Tester, via Producer)
