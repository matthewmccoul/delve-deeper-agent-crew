version: 1
task: T008
piece: target-outline (sw-outline-4)
label: T008-sw-outline-4
author role: development-software-engineer
status: needs-revision (Hobb Teague's outline still fails; chest, door and none pass by inspection)
inputs read: work/T008/briefs/T008-sw-outline-4.md; work/T008/packets/stopped_jobs_dec25.md; work/T008/software_report_sw-outline-3.md; work/T008/fact_finding/sw-outline-3.1-analyst.md; work/T008/packets/ (stopped job note); temp notes t008-debug-readout, t008-giant-chests, t008-hobb (delivered by hook); DDDemoHUD.cpp (lines 376-486); DDSceneLayout.cpp (lines 372-442, 555-580); Tests/dd_outline.py; the four pictures of this run; dd_outline_results.txt of this run; editor_log.py output.
evidence labels: EXECUTED (build and test logs below); STATIC (code read; pictures viewed); SIMULATED (the geometry estimate below is reasoned, not measured).

## What changed in this piece

- `Source/DelveDeeperTest/DDDemoHUD.cpp`, `DDOutlineBounds` (lines ~446-486):
  - A door's outline is now the leaf alone: `DDDoorLeafOf(Target)` finds the static mesh part named "Leaf" (both ADDFloorDoor and ADDSceneDoor name it so) and returns its box. The frame, the wall piece and the blocker are no longer in the box.
  - A talker's box is now taken from its figure first (`DDFigureBoundsOf`: the talker's root attach parent, the skeletal figure). Before, the talker's own visible parts were tried first.
  - If a talker's box is still missing or under 20 cm on any side, `DDPersonBoxAt` gives a person-sized box: 60 cm wide and deep, 180 cm high, standing on the spot's floor level. This fallback did not trigger in this run (the figure box was valid and larger than 20 cm), which is why the frame stayed large.
- The `DDOUTLINE` log line: not present in the project source (grep finds no such string). Removed as the brief asks.
- `Tests/dd_outline.py`: not edited in this piece (it was fixed earlier; the chest look-down is in the test: aim up 30 cm, pitch -41.8 deg on the chest picture).
- Screen sizes (933x742 before maximise, 1280x720 after): left alone, as the brief asks.

## Build

- `orchestration/unreal_build.sh`: EXIT=0. Log `work/unreal_logs/build_20261227T000657Z.log` ("Target is up to date", 0 actions, "Result: Succeeded"). Earlier run `work/unreal_logs/build_20261227T000613Z.log` also EXIT=0.
- The compile of the current DDDemoHUD.cpp is in `work/unreal_logs/build_20261227T000531Z.log` (line 22, `[1/7] Compile [x64] DDDemoHUD.cpp`; line 27, link of UnrealEditor-DelveDeeperTest.dll). The later builds report up to date, so that object is current. Label: EXECUTED (log path), with the link to this exact edit inferred from build order.

## Test (run once)

- `orchestration/unreal_test.sh dd_outline.py` (visible editor, one run). Log `work/unreal_logs/test_dd_outline_20261227T000716Z.log`; results `work/unreal_logs/shots/test_dd_outline_20261227T000716Z/dd_outline_results.txt`; editor log and window screenshot in the same folder (`shot_19-07-43.png`).
- The script rows all PASS (11 rows; start_hero, focus and picture for person, chest, door and none; FAIL rows=[]; NOT RUN rows=[]). The script passing is mechanical; the judgement below is from the PNG files.
- Pictures (overwritten by this run) in `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/`:

| Picture | Judgement (viewed this session) |
|---|---|
| outline_person.png | FAIL. Hobb Teague is focused ("E Talk to Hobb", name label visible). The orange frame runs from x about 43 to 1071, from y about 405 down past the bottom edge (y 720). Hobb stands at about x 520-710. The frame is about 1028 px wide at 150 cm, roughly four times his body width; its centre (about 557) is off Hobb (about 615). It is not a box on him. |
| outline_chest.png | PASS by inspection. The frame (about x 447-832, y 225-495) encloses the entry-hall chest, lid to base. The chest is at the right size in this picture (no giant chest). |
| outline_door.png | PASS by inspection, with a caveat. The frame (about x 489-878, from the top edge to the bottom edge) sits round the door leaf in front of the camera; the frame and its top and bottom run off the picture because the leaf is close. Not measured. |
| outline_none.png | PASS. No frame, chest and door far off, no target. |

The window screenshot `shot_19-07-43.png` shows the same oversized Hobb frame (before maximise).

## Why Hobb's frame is still wrong (reasoned, not measured: SIMULATED)

- The only box used for a talker is its figure's `Bounds.GetBox()`, because the figure box is valid and above 20 cm, so the person fallback never runs.
- At 150 cm with a 90 degree horizontal field of view on a 1280 px canvas, a 60 cm box would be about 256 px wide, and Hobb's visible body is about 190 px. The frame is about 1028 px wide, which implies a box about 240 cm wide at that distance, or a box corner near the camera.
- So the figure's Bounds (the bare figure's skeletal mesh box) are probably much larger than the person (for example an asset's extended bounds), or the box reaches close to the eye. Neither is measured. The fix I would test is to read the figure's bounds directly, and use a person box whenever the figure box is wider than about 1 m, but that is a decision for the Systems Analyst and the Producer, and it changes the rule the brief sets.

## NOT RUN

- No diagnostic was added (the brief says one run; a new log line would need a new build and run).
- No measurement of Hobb's figure bounds or the projected corners.
- No check of the minimap overlap warning (outside this piece).
- QA has not tested the outline. Nothing here is "tested".

## Editor log (`python3 -I orchestration/editor_log.py`, this run)

- LogD3D12RHI TSR 16-bit VALU warning (driver; not from this piece).
- LogTemp DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site) and at 6,4 (smelter_hall, puzzle_controls_site). Outside the outline work; reported as new to this agent, not investigated.

## ISSUES

1. Hobb Teague's outline frame is about four times too wide and off-centre at 150 cm (outline_person.png). The brief's acceptance is not met. Owner: Producer, via a new brief or the Systems Analyst.
2. FACT-FINDERS: Systems Analyst (or CTP) - Hobb Teague's outline frame in Saved/Screenshots/T008/outline_person.png is about 1028 px wide and off-centre at 150 cm, and it is the same after the change to figure-first order in DDOutlineBounds. Need to know: which box the talker's figure gives (its Bounds, which may include a large extended or fixed bounds), whether a corner of that box is near the camera, and whether the 20 cm person fallback should also run when the figure box is much wider than a person. Matters because the brief requires the frame to sit on Hobb, and the fix needs a measurement that the current single run does not give.
3. The minimap footprint overlap warnings in the editor log (see above): Owner: Producer, to route to the World Designer if it matters.
4. Door outline: judged by picture only; the leaf is close to the camera, so the frame runs off the picture. A second look from a farther stand would confirm it. Owner: Producer, if the lead wants it checked.

OUTPUTS: work/T008/software_report_sw-outline-4.md
