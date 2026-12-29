version: 1
task: T008
label: T008-sw-backups
author role: development-software-engineer (Software Engineer, game)
piece: backups
status: built (code compiles; one editor test run passed; not QA-tested)
inputs read: work/T008/briefs/T008-sw-backups.md; temp notes (gdd-first, lead-team-decides, t008-small-jobs, t008-write-once, t008-side-by-side, t008-one-editor, t008-run-command, t008-own-report, t008-test-scripts, t008-walls, t008-debug-readout); 08_Final_GDD_Extracted.txt (02 Game Mechanics "Death and Persistent World State", 04 Technical Strategy "Saving and loading", "Win and Loss Conditions"); DDGameStore.h/.cpp, DDMenu.h/.cpp (game source, read before edits); Tests/dd_moves.py (helpers only)
evidence labels: STATIC (code inspection), EXECUTED (build and editor test, logs below). Nothing here is QA-tested.

## What was built

Backups were missing (grep for "backup" was empty before the work). Added, in the game's `Source/DelveDeeperTest/`:

- `DDGameStore.h/.cpp` (new functions, placed before `ListGames`):
  - `MakeBackup(FString& OutMessage)`: writes the whole current Game (JSON from `GameToJson`) to one file, `backup`, in the game's save folder, under `GSaveLock`, through the existing `WriteSaveFile` (tmp file, then rename). Logs a `save` event.
  - `HasBackup(GameId)`: file-exists check on `backup`.
  - `RestoreBackup(GameId, OutMessage)`: reads `backup` with no fallback. Missing or broken: reported, nothing deleted. On success it replaces the current Game, bumps `GameSerial` (trap plates reset, as on load), marks clean, logs a `load` event, runs `AutosaveNow()` (so the pre-restore autosave rotates to `autosave_previous`), and broadcasts `OnChanged`.
- `DDMenu.h/.cpp`:
  - `PressMakeBackup()`: confirm first ("Make a backup of this Game now?", or "Replace the backup..." when one exists).
  - `PressRestoreBackup()`: two confirms ("Restore the backup?", then "Are you sure? ... catastrophic glitches"). On success it routes like a load (`RouteAfterLoad`).
  - `BuildSavePage()`: a new row under the "Save & Load" title: "Backup (glitches only)" button, and "Restore backup" only when a backup exists (otherwise "No backup yet.").
- `Tests/dd_backup.py` (new, game project, not in work/): the one test script, using `dd_moves` helpers.

Design readings (PROPOSALS, not approved rules; see ISSUES):
- One backup slot. The GDD says "can be created and restored" but does not say how many.
- "The dead stay as they were in it": the backup is the whole Game, so dead characters, bodies, gear and gold come back exactly as they were in the backup. Restore does not revive anyone. This is my reading.
- "Deliberately clunky": the backup lives under the Save & Load title, not on the quick rows, behind a confirm; restore needs two confirms.

## Checks run

| Check | Command | Result | Log / evidence |
|---|---|---|---|
| Build the editor target | `orchestration/unreal_build.sh` | EXIT=0, "Result: Succeeded" (36/36 steps). Only warning is C4996 in `DDTestInput.cpp` (not mine). | EXECUTED: `work/unreal_logs/build_20261227T071959Z.log` |
| Test 1 (first try) | `orchestration/unreal_test.sh dd_backup.py` | Script failed at import (`dd_moves` not on the path). My mistake; fixed by the same try/except import the other test scripts use. | EXECUTED: `work/unreal_logs/test_dd_backup_20261227T072611Z.log` |
| Test 2 (mended) | `orchestration/unreal_test.sh dd_backup.py` | EXIT=0, 11 rows, all PASS. | EXECUTED: `work/unreal_logs/test_dd_backup_20261227T073020Z.log`; results `work/unreal_logs/shots/test_dd_backup_20261227T073020Z/dd_backup_results.txt`; editor log copied in the same folder |

Test 2 rows (dd_backup_results.txt):
- start_hero: warrior "Backup Test", placed by ApplyActiveCharacter.
- has_backup before make: False.
- make_backup: "Backup made at day 1"; has_backup after: True.
- buy_item torch_dark: gold 20 -> 18, pack 1 -> 2.
- restore_backup: "Restored the backup from day 1".
- gold after restore: 20 (= before); day 1 = day 1.

Editor log: no new Python errors or warnings in test 2 (only the known TSR 16-bit VALU warning from the driver). Test 1's Python import error is the only new error and is explained above.

## What was NOT RUN

- The menu buttons themselves (Backup row, Restore row, the two Ask confirms, the route after restore). The test called the store functions directly, the way `load_game` does. NOT RUN - the Slate button path was not clicked.
- The "dead stay as they were" rule: no death in the test, so a restored dead character was not checked.
- Restore while a daily update is running, and the save file bytes on disk (the `backup` file is checked only through HasBackup and restore).
- Picture of the menu row (no screenshot was taken; the lead's rule: polish and walk-throughs are later).
- Broken-backup handling (a corrupt `backup` file). Code path exists; not run.
- QA: nothing here is marked tested or seen-working.

## Review findings and fixes

- `DDGameStore.cpp` and `DDMenu.cpp` compiled first time with the other engineers' changes in the same build.
- Test script import error (mine): fixed, run again once.
- No other code changed.

## Open ISSUES and owners

- FACT-FINDERS: Systems Designer / Systems Analyst - Is one backup slot right, and is the "clunky" access (under the Save & Load title, two confirms) acceptable? The GDD says only "deliberately clunky" and gives no count. Why it matters: the number of slots and the access route are design calls, and I chose them as PROPOSALS.
- FACT-FINDERS: Systems Designer - "The dead stay as they were in it": I read this as a whole-Game snapshot where restore does not revive anyone. Please confirm, or say what should happen to bodies and gear that are recovered after a restore. Why it matters: it changes whether restore is a rescue tool or only a reset.
- Systems Analyst (process): restore also runs AutosaveNow so the pre-restore state is kept as `autosave_previous`. This is my choice for safety; it is not in the GDD. Please review.
- The GDD does not say whether restore is allowed during a daily update. Current code: no guard. Owner: Systems Designer.
- Owner: Producer - the Save & Load page layout (where the backup row sits) is UI/UX territory. The UI/UX Designer may want to move it.

## Ledger

Look in `agent_design/tests/run_ledger.csv` for rows labelled `T008-sw-backups` (build and the two test runs). Not checked by me in this report.

## Files written

- `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGameStore.h` (edited, small)
- `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGameStore.cpp` (edited, small)
- `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDMenu.h` (edited, small)
- `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDMenu.cpp` (edited, small)
- `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/dd_backup.py` (new)
- `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/software_report_backups.md` (this report)

STATUS: built
OUTPUTS: work/T008/software_report_backups.md; game source DDGameStore.h/.cpp, DDMenu.h/.cpp (game folder); Tests/dd_backup.py (game folder); work/unreal_logs/test_dd_backup_20261227T073020Z.log; work/unreal_logs/shots/test_dd_backup_20261227T073020Z/dd_backup_results.txt; work/unreal_logs/build_20261227T071959Z.log
ISSUES: see "Open ISSUES and owners" above (Systems Designer: slot count, access route, dead-stay reading, restore during daily update; Systems Analyst: autosave on restore; UI/UX: row placement). FACT-FINDERS lines go to the Producer in the final ISSUES line.
