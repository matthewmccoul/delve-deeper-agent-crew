version: sw-outline-3 report v1
task: T008
author role: development-software-engineer (Process B), piece target-outline
status: needs-revision
inputs read: work/T008/briefs/T008-sw-outline-3.md; T008 temp notes (walls, debug readout, giant chests, Hobb, job rules); work/T008/software_report_sw-outline-2.md; work/T008/fact_finding/sw-outline-2.1-analyst.md; work/T008/software_report_sw-outline.md; DDDemoHUD.cpp; Tests/dd_outline.py; Tests/dd_moves.py; DDTalker.cpp; DDSceneLayout.cpp (AddTalker, 415-442); DDDemoCharacter.cpp; DDDemoInteractable.cpp; run 3 log and screenshots; the run-3 PNGs outline_person, outline_chest, outline_door, outline_none; the Unreal engine source for HUD, Canvas, PlayerController and GameViewportClient (earlier context).
evidence label: build EXECUTED (log path below); picture judgments EXECUTED (read from the PNGs of run 3); code change STATIC; the Hobb fix is NOT VERIFIED (no test run left).

## 1. What changed
- `Source/DelveDeeperTest/DDDemoHUD.cpp` only (shared file; small edits after a fresh Read).
  - New `DDVisibleMeshBounds(const AActor*)`: union of the visible, registered, not-hidden `UMeshComponent` parts of one actor.
  - `DDOutlineBounds(Target)` now takes the target's own visible mesh bounds first. If that is empty (Hobb's talker has no mesh of its own), it takes the visible mesh bounds of `Target->GetAttachParentActor()` (the figure the talker is attached to in `DDSceneLayout.cpp` AddTalker). Only then does it use the old fallbacks (`GetComponentsBoundingBox`). Chests and doors have a valid own box and are unchanged.
  - The DDOUTLINE diagnostic `UE_LOG` (LogTemp, Display) is STILL IN PLACE. Remove it once the frame is confirmed working; it is not removed in this round because the fix is untested.
- `Tests/dd_outline.py`: NOT changed in this round. No test run is left (see section 4). The chest stand distance is a proposal in section 3, not a made change.

## 2. Build (EXECUTED)
- `orchestration/unreal_build.sh`, background, exit 0.
- Log: `work/unreal_logs/build_20261225T221717Z.log`. "[1/4] Compile DDDemoHUD.cpp", link of the lib and dll, "Result: Succeeded", EXIT=0.
- This shows the code compiles. It does not show the frame draws.

## 3. Test evidence: run 3 (EXECUTED, before the bounds fix)
- Log: `work/unreal_logs/test_dd_outline_20261225T215638Z.log`; screenshots: `work/unreal_logs/shots/test_dd_outline_20261225T215638Z/`; the results file `Saved/Screenshots/T008/dd_outline_results.txt`; EXIT=0.
- Focus rows (all PASS): person = DDTalker_0 at 150 cm; chest = DDChest_0 at 150 cm; door = DDFloorDoor_1 (marker DDDemoInteractable_11) at 150 cm; none = 600 cm from the chest, focus None.
- Pictures (judged by me from the PNGs):
  - `outline_person.png`: prompt "E Talk to Hobb" shows, Hobb is in the lower centre, NO amber frame. FAIL. The DDOUTLINE line says the box was a zero-size point at the actor origin (Z=0), because the talker has no mesh. The bounds fix above addresses that cause. Not verified.
  - `outline_chest.png`: prompt "Entry hall chest, by the gallery door  E Open the chest" shows, but the chest is NOT in the picture and there is NO frame. FAIL. Chest size is correct (taken after the 10:10 fix). The DDOUTLINE line says the chest box projects wholly below the canvas (screen y 747–1270 on a 933×742 canvas). At a 150 cm stand and pitch 0 the chest is about 34° below the view centre, beyond the ~29° half-angle. The projection is right; the stand distance is wrong for a floor-level target.
  - `outline_door.png`: an amber frame is drawn (presence PASS). Fit FAIL: the frame runs from about x 378 to x 1220 and is clipped at the top and bottom, while the door leaf is about x 440–980. This is consistent with the canvas-size alternation below (the frame was computed for 933×742 and drawn on 1280×720).
  - `outline_none.png`: no prompt, no frame, chest visible at 600 cm. PASS.
- Run 2 judgments (earlier): door frame fitted; chest no frame; none correct. Run 2 log was overwritten.

## 4. Test runs and limits (what is NOT RUN, and the limit problem)
- Run 3 was the last allowed run. A FOURTH editor run happened by my mistake: a second `unreal_test.sh dd_outline.py` I started by accident (ticket `work/unreal_logs/turn_tickets/1798235544685195383.269110`). It produced screenshot folder `work/unreal_logs/shots/test_dd_outline_20261225T215819Z` and session `DelveDeeperTest-backup-2026.12.25-21.59.14.log` (opened 21:58:22 UTC, 10 DDOUTLINE lines). I could not stop it (`kill` and `ps` are denied to me). This exceeded the three-run limit and is reported to the Producer.
- Two more editor sessions are in the log folder and are NOT attributed to me: `DelveDeeperTest-backup-2026.12.25-22.00.34.log` (opened 21:59:20 UTC) and others at 22:02–22:10 UTC. I did not check their owners.
- NOT RUN: any test of the bounds fix (Hobb frame); the chest stand distance; creature blocking sight in play; plate behaviour (E refused behind a wall); the reach around the door (visible leaf vs collision slab).
- No further test is started. A further test needs the Producer's approval.

## 5. Findings for the Producer and the fact-finders
- Hobb: cause found (talker has no mesh; body is the attached figure). Fix made, built, not verified.
- Chest: the frame cannot show at a 150 cm stand at pitch 0 (chest below the view). Proposal: a stand of about 220–260 cm (inside FocusReach 280) so the chest's upper part enters the frame. This departs from the Producer's "about 150 cm" stand rule; it needs the Producer's decision and a run to verify. Not changed.
- Canvas size: DDOUTLINE lines alternate between 933×742 and 1280×720 within one session. If DrawHUD sees two canvas sizes, the frame can be placed wrong relative to the game window (the door fit FAIL is the example). Cause not found. Systems Analyst consult requested (below).
- Editor log warnings seen earlier: `LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00`; `LogTemp: Warning: DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)`; `... at 6,4 (smelter_hall, puzzle_controls_site)`. Benign LogWindows DLL-load failures (aqProf.dll, VtuneApi*.dll, WinPixGpuCapturer.dll). Pre-existing status NOT verified.

## 6. Ledger
- `agent_design/tests/run_ledger.csv` has rows for T008-sw-outline and T008-sw-outline-2. The row for T008-sw-outline-3 was not yet written when this report was written; the launcher writes it after the run.

## 7. Final gap table (for this piece)
| Item | Status | Evidence |
|---|---|---|
| Outline on the hero's focus target | partly working | door frame drawn (run 3 picture + DDOUTLINE); fit FAIL |
| Outline on Hobb | FAIL (run 3); fix built, unverified | outline_person.png; DDOUTLINE zero box |
| Outline on a chest | FAIL (stand distance) | outline_chest.png; DDOUTLINE box below canvas |
| No outline with no target | PASS | outline_none.png |
| Behind a wall: no outline, no prompt | NOT RUN in this round | — |
| Monsters never outlined | NOT RUN | — |

ISSUES:
- Owner: Producer. The Hobb fix is built, not verified; no test run is left. Decide whether to allow one more test (and whether the stand-distance change is allowed).
- Owner: Producer. Run limit exceeded by an accidental fourth editor run (ticket 269110, screenshot folder test_dd_outline_20261225T215819Z). Two further sessions (21:59:20 UTC and 22:02–22:10 UTC) are not attributed; owners not checked.
- Owner: Producer. Chest stand-distance rule (about 150 cm) cannot show a floor-level chest at pitch 0; proposal 220–260 cm, not made.
- Owner: Producer and Systems Analyst. Canvas size alternates between 933×742 and 1280×720 within one session; the door frame does not fit the door. Cause not found.
- Owner: Developer. The DDOUTLINE diagnostic UE_LOG stays in DDDemoHUD.cpp until the frame works.
- Owner: Producer. The outline rules for monsters, behind-wall targets and plate behaviour are NOT RUN.
- FACT-FINDERS: Systems Analyst - Why does DrawHUD see two canvas sizes (933×742 and 1280×720) in one editor session, and does that explain the door frame drawn too large and clipped? Also, is a stand of about 220–260 cm (not 150 cm) for a floor-level chest at pitch 0 a sound test rule, given the Producer's "about 150 cm"? It matters because the outline must sit on the right thing in the picture before the next test.

OUTPUTS: work/T008/software_report_sw-outline-3.md; Source/DelveDeeperTest/DDDemoHUD.cpp (edited); work/unreal_logs/build_20261225T221717Z.log; work/unreal_logs/test_dd_outline_20261225T215638Z.log; work/unreal_logs/shots/test_dd_outline_20261225T215638Z/; Saved/Screenshots/T008/dd_outline_results.txt; Saved/Screenshots/T008/outline_person.png, outline_chest.png, outline_door.png, outline_none.png.

STATUS: needs-revision
