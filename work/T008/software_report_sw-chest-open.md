version: 1
task: T008
job: sw-chest-open (piece: chests; label T008-sw-chest-open)
author role: development-software-engineer
status: built (the chest opened; no game code changed)
inputs read: work/T008/briefs/T008-sw-chest-open.md; work/T008/fact_finding/sw-chest-new-tops.1-analyst.md; work/T008/software_report_sw-chest-new-tops.md; Tests/t008_chest_look.py (rewritten this run); Tests/dd_moves.py (read only); DDDemoCharacter.cpp/.h; DDChest.cpp; DDGameStore.h; temporary notes for T008
evidence label: EXECUTED (run log below) for the rows and the editor log; the picture reading is STATIC (looked at by eye, not measured)

## What was done
1. `Tests/t008_chest_look.py` now calls `yield from m.go_down()` first (the old run never left town, which is why the earlier pictures showed grass and trees), stands 150 cm from chest_01 facing it, and aims the camera down so the whole chest is in the picture.
2. Before the first E press it wrote the "focus before E" row. It PASSED: the hero had the chest in focus (demo id chest_01, object DDChest_0), prompt "Entry hall chest, by the gallery door  E  Open the chest".
3. After the press the "chest opened" row passes only on the log line `DDEVENT chest_hoard_hold chest_01`, which it found. The store cannot be read from Python (GetChest is not a UFUNCTION), so the log line is the outcome check. The gold also grew 20 -> 25 and the pack 1 -> 2, shown as information.
4. Three pictures were taken, named as the brief asks.

No game code was edited. No build was run in this job. The chest works as it stands.

## Run
- Command: `orchestration/unreal_test.sh t008_chest_look.py` (background), run at 18:14 on the PC clock (after the 10:10 AM giant-chest fix, so the pictures are valid).
- Exit: EXIT=0.
- Results file: `work/unreal_logs/shots/test_t008_chest_look_20261225T231431Z/t008_chest_look_results.txt`
- Editor log copy: `work/unreal_logs/shots/test_t008_chest_look_20261225T231431Z/editor.log` (the editor's own log is `Saved/Logs/DelveDeeperTest.log`)
- Runner log `work/unreal_logs/test_t008_chest_look_20261225T231431Z.log` is 0 bytes again. This is the runner issue the Systems Analyst raised (its proposal 3); the results file and editor log above hold the full output.

## Rows (from the results file)
| Row | Result |
|---|---|
| start_hero | PASS (Ada, warrior) |
| go_down | PASS (town -> DUNGEON via DDSceneDoorway_0) |
| pick chest | PASS (chest_01) |
| stand_in_front | PASS (150.0 cm) |
| aim | PASS (pitch -36.3, yaw 115.3) |
| focus before E | PASS (focus is chest_01) |
| PIC-chest_look_shut | PASS |
| PIC-chest_look_open | PASS |
| chest opened | PASS (hoard line `DDEVENT chest_hoard_hold chest_01 seconds 3.0`; gold 20->25, pack 1->2) |
| PIC-chest_look_empty | PASS |
| END | PASS (10 rows) |

## Pictures (saved in the editor's Saved/Screenshots/T008/)
Paths: `C:/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/chest_look_shut.png`, `chest_look_open.png`, `chest_look_empty.png`.
- chest_look_shut.png: the lid is shut, the whole chest is in the frame at about half the picture width (right size, not a blur), and the "Entry hall chest, by the gallery door  E  Open the chest" prompt shows.
- chest_look_open.png: the lid is up and rising, the gold is already 25 (up from 20), the log reads "Info: The lid creaks up" and "Gain: You find 5 gold", and the prompt now says "(open)".
- chest_look_empty.png: the lid is fully open about five seconds after the press and the prompt says "(open)"; the hero's hand and blade cover most of the interior, so I cannot confirm from this picture alone that the heap has shrunk.

The debug lines on screen ("Storeroom puzzle", "Quest (Mysterious Figure)") were not judged, per the temporary note.

## Notes and limits
- The hoard-hold line prints only when the chest has gold or contents. This chest had both, so the pass is valid. An empty chest would print no hold line and would FAIL this rule; that is a check limit, not a game fault, and it is not seen here.
- The picture of the heap at the right size is not clear enough to call it confirmed; the log line and gold change are the evidence of opening.
- Editor warnings in this run (read from the editor log, not checked against earlier runs): LogD3D12RHI TSR 16-bit VALU warning (driver); two `DDEVENT minimap footprints overlap` warnings (at 5,2: foreman_office / puzzle_clue_site; at 6,4: smelter_hall / puzzle_controls_site). These are outside this job; the minimap overlap belongs to the World Designer or whoever owns the minimap.
- NOT RUN: a second E press; a picture at the 3-second hold end; an empty-chest test; the shot_18-14-55.png periodic screenshot was not viewed.

## Ledger
Label prefix T008-sw-chest-open (agent_design/tests/run_ledger.csv).

## ISSUES
- Runner: `unreal_test.sh` writes a 0-byte runner log; owner is the maintainer of `unreal_test.sh` (analyst proposal 3). Not fixed here.
- Minimap footprint overlap warnings in the editor log: owner World Designer. Not fixed here.
- No FACT-FINDERS request needed for this job, since the chest opened.

STATUS: built
OUTPUTS: work/T008/software_report_sw-chest-open.md; work/unreal_logs/shots/test_t008_chest_look_20261225T231431Z/t008_chest_look_results.txt; work/unreal_logs/shots/test_t008_chest_look_20261225T231431Z/editor.log; Saved/Screenshots/T008/chest_look_shut.png; Saved/Screenshots/T008/chest_look_open.png; Saved/Screenshots/T008/chest_look_empty.png
ISSUES: see above (runner 0-byte log; minimap overlap warnings)
