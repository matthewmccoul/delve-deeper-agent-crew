version: 1
task: T008
piece: target-outline (sw-outline-5)
author role: development-software-engineer
status: needs-revision (person frame still wrong by picture; stop limit of two test runs reached)
inputs read: work/T008/briefs/T008-sw-outline-5.md; work/T008/fact_finding/sw-outline-4.1-analyst.md; work/T008/software_report_sw-outline-4.md; DDDemoHUD.cpp; DDSceneLayout.cpp (read only); Tests/dd_outline.py (read only); the measure run and confirm run logs; the four pictures in Saved/Screenshots/T008/
evidence label: BUILD EXECUTED; SCRIPT ROWS EXECUTED; PICTURE JUDGMENT by reading the PNG files (my own look, not QA)

## 1. Brief steps and what happened

| Step | Result |
|---|---|
| (a) Measure first: one temporary log line | Done. Run `test_dd_outline_20261227T014644Z` (EXECUTED). Figure bounds 166.13 x 166.13 x 168.33 cm, centred on the figure origin (-409.332, 4023.897, 51.637). Eye (-526.07, 3933.93, 154.15), FOV 90. Nearest box corner only 28.7 cm from the eye. Pelvis bone (-416.53, 4037.19, 46.63); head bone (-412.72, 4032.68, 116.89). Log line found in the run's editor.log, line 2239. |
| (b) Body-anchored box and two-sided guard, no attach-parent step for talkers | Done in code. `DDTalkerBodyBox` (pelvis and head bones), `DDPersonSized` (20 to 120 cm on every side), `DDPersonBoxAt` fallback (60 x 60 x 180 cm at the actor location). Talkers take no attach-parent step. |
| (c) Stale comment near lines 703-704 | Done. The draw-block comment now describes the current behaviour. |
| (d) Remove the log line | Done. `T008MEASURE` appears 0 times in the source and 0 times in the confirm run's editor.log. The temporary `Camera/PlayerCameraManager.h` include is removed. |
| Build | EXECUTED. `work/unreal_logs/build_20261227T020421Z.log`, Result: Succeeded, compiled DDDemoHUD.cpp. This is the build for the current file. |
| Confirm test run | EXECUTED. `work/unreal_logs/shots/test_dd_outline_20261227T021921Z/dd_outline_results.txt`. Every script row PASS; FAIL rows=[]; NOT RUN rows=[]. The script does not judge the frame's fit, so the pictures were judged separately (below). |

Test runs used: 2 of 2 (measure, confirm). No third run was made.

## 2. Picture judgment (my own look at the four PNGs)

| Picture | File | Judgment |
|---|---|---|
| Hobb (person) | `Saved/Screenshots/T008/outline_person.png` | **FAIL, still wrong.** The frame is about 360 px wide, against Hobb's body at about 200 px (x 460 to 820; Hobb about x 520 to 715). It runs from y 207 to the bottom of the canvas (718, clamped), while his head top is near y 455. So it stands about 250 px above the head. It is roughly centred on him sideways, but it is not a box round the person alone. |
| Chest | `outline_chest.png` | PASS by eye. The frame sits round the chest (about x 448 to 832, y 225 to 495). |
| Door | `outline_door.png` | PASS by eye. The frame sits on the door leaf (about x 488 to 878, top at the door's top). |
| No target | `outline_none.png` | PASS by eye. No frame is drawn when no target is focused. |

## 3. Why the person frame is still wrong (analysis, not yet proven)

- The code as written should give a box about 60 cm square, from z = 51.6 cm (the actor origin) up to head + 15 cm (about 132 cm), which is 80 cm tall. At 150 cm that box's top should land near the head, about y 450 to 540. The frame's top is about y 207, which is roughly 190 cm high on the same scale. Nothing in the body box reaches that height.
- So one of these is true, and I cannot tell which from the pictures:
  1. The bone positions in the confirm run differ from the measure run (Hobb's pose may differ, for example a seated or hunched idle on the crate), so the head bone is higher than 117 cm.
  2. The fallback (`DDPersonBoxAt`, top at about 232 cm) was used, and its projection is not what I estimated.
  3. The frame is drawn from a different box than the one I read.
- A second, smaller fault, found by reading the code: `Floor = Talker->GetActorLocation().Z` is the figure's origin (about 52 cm), not the floor. The figure's bounds run down to about -32 cm, so the box's bottom edge is at mid-body. The bottom is clamped off-screen in this picture, so it did not show here, but it is wrong and should be fixed with the top.
- I have NOT changed code after the confirm run. The stop limit (two runs) is reached, and a fix I cannot test would be a guess. The brief says to ask when unsure.

## 4. Work done and not done

- Done: code changes listed in section 1; build and script evidence; my own look at the four pictures.
- Not done: a log line in the draw path printing the box corners and the bone positions of the confirm run (needs a third run, beyond the stop limit); the Floor fix (needs the same run to confirm); the question below.
- NOT RUN: a third test run; any QA judgment (QA tests); the lead's or critic's look at the pictures (I looked, but the brief asks for those people to look too).

## 5. Open questions and asks

1. **Permission for one more test run** (the Producer or the lead decides): add one temporary log line in the talker draw path (bone positions, box corners, which branch was taken), run `orchestration/unreal_test.sh dd_outline.py` once, then fix the top and the floor and remove the line. This needs a new stop limit from the Producer.
2. **Scope question for the user (through the Producer):** should Hobb's frame hold him alone (current, per "a box of the person alone") or take in his props (the crate, crutch, sack and tin cup)? Asked, not decided.
3. **FACT-FINDERS:** the Analyst's question about UE 5.8 skeletal `Bounds` (physics bodies or mesh bounds, and whether they follow the pose) is still open. It would explain why the figure's own bounds are 166 cm.
4. Editor log for the confirm run (`python3 -I orchestration/editor_log.py`): four warnings, no errors from this piece. `LogD3D12RHI` (TSR 16-bit VALU disabled on NVIDIA). `LogTemp` DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site) and at 6,4 (smelter_hall, puzzle_controls_site), each twice. `LogCharacterMovement` max iterations hit for `DDDemoCharacter_0`. These are not from this piece; the minimap overlap belongs to the world or content side.

## 6. Evidence list

- Build: `work/unreal_logs/build_20261227T020421Z.log` (EXECUTED, Succeeded)
- Measure run: `work/unreal_logs/shots/test_dd_outline_20261227T014644Z/` (results, editor.log line 2239, shot_20-47-09.png) (EXECUTED)
- Confirm run: `work/unreal_logs/shots/test_dd_outline_20261227T021921Z/` (dd_outline_results.txt, editor.log, window_log.txt, shot_21-19-48.png) (EXECUTED)
- Pictures: `Saved/Screenshots/T008/outline_person.png`, `outline_chest.png`, `outline_door.png`, `outline_none.png` (EXECUTED files; judgment in section 2)
- Ledger: `agent_design/tests/run_ledger.csv`, label prefix T008 (not checked in this pass)

## 7. Ledger and notes

- The earlier build `build_20261227T020816Z.log` compiled other agents' files and not DDDemoHUD.cpp. It is not my build.
- The measure line was found in the test's editor.log, not in `Saved/Logs/DelveDeeperTest.log`. Use the run's editor.log for test log lines.
