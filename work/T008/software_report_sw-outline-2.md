# T008 software report: target outline and sight (sw-outline-2)

- Version: sw-outline-2, v1
- Task ID: T008
- Piece: target-outline
- Author role: development-software-engineer
- Status: needs-revision (code compiles and runs; the outline does NOT yet show on the person or the chest, and the door and "none" pictures do not match their intended targets)
- Brief: `work/T008/briefs/T008-sw-outline-2.md`
- Inputs read: the brief; `work/T008/software_report_sw-outline.md` (previous job); temp notes for T008 (run-command rule, Hobb, giant-chest note, debug readout); `Source/DelveDeeperTest/DDDemoCharacter.cpp` (Tick focus loop, ~lines 620-690); `DDDemoHUD.cpp` (~lines 470-545); `DDDemoInteractable.h/.cpp`; `DDTraps.cpp` (NoticedPlateActorNear); `DDChest.cpp` (model scale); `DDMenuStyle.h` (TorchAmber); `Tests/dd_outline.py`; `Tests/dd_moves.py`; `Saved/Screenshots/T008/dd_outline_results.txt`; the four pictures; logs listed below.
- Evidence labels used: STATIC (code reading), EXECUTED (build and test logs, and pixel counts on the PNG files), SIMULATED (reasoning about why the focus went where it did, marked where used).

## 1. What was changed

1. **Sight helper (`DDDemoInteractable.h/.cpp`).**
   - `DDSightTargetOf(AActor*)`: a door marker (`ADDDemoInteractable` with a valid `LinkedDoor`) answers with its `ADDFloorDoor`. Anything else answers with itself.
   - `DDTargetInSight(UWorld*, APawn* Viewer, AActor* Target)`: one `LineTraceSingleByChannel(ECC_Visibility)` from the viewer's eye (`GetPlayerViewPoint` when a player controller exists, else `GetPawnViewLocation`) to the target's bounds centre, aim kept at least 25 cm above the root (so a flush plate is still hit). The viewer and its attached actors are ignored. No hit = in sight. A hit counts only if the hit actor is the target or is attached to it. Anything else solid blocks the target.
2. **Focus (`DDDemoCharacter.cpp`, Tick).** After the reach, height and empty-prompt checks, a candidate that fails `DDTargetInSight` is skipped. A target behind a wall gets no focus, no prompt and no outline.
3. **Noticed plate (`DDTraps.cpp`, `NoticedPlateActorNear`).** The plate must also be in sight. E and the HUD plate prompt both use it. Effect: E on a plate behind a wall is refused. This is intended, but it is a change in behaviour and is listed in ISSUES.
4. **HUD outline (`DDDemoHUD.cpp`).** Focus branch: `Outlined = DDSightTargetOf(Focus)`, so a door marker frames its door. Plate branch: unchanged. The outline is four 2 px `DrawRect` bars in `DDMenuStyle::TorchAmber()` (224, 160, 64) around the screen box of the eight projected bounds corners. Drawn only when `Player->NoPageOpen()` and every corner projects.
5. **Test script (`Tests/dd_outline.py`, project folder).** The door picture now targets the plain `DDFloorDoor` found by `dd_moves.find_door("plain")`, 150 cm in front of its `DDDemoInteractable` Door marker (`door_marker()`, accepted only within 200 cm horizontally). The person, chest and "none" pictures keep their earlier design. Each step heals the hero first.

Monsters get no outline (as the brief asks): the HUD only outlines focus or a noticed plate, and creatures are not interactables.

## 2. Build evidence (EXECUTED)

- `orchestration/unreal_build.sh` (my run): `work/unreal_logs/build_20261225T181224Z.log`. Reported "Target is up to date".
- The earlier build `work/unreal_logs/build_20261225T180113Z.log` compiled the edited files (DDDemoCharacter.cpp, DDDemoHUD.cpp, DDDemoInteractable.cpp, DDTraps.cpp). Result: Succeeded; no error or warning lines. I rely on this log, because the up-to-date line only shows the DLL is current with it.
- DDDemoInteractable.cpp and .h were compiled in that same build.

## 3. Test evidence (EXECUTED)

- `orchestration/unreal_test.sh dd_outline.py` (run once, alone, in the visible editor). Exit 0. Log: `work/unreal_logs/test_dd_outline_20261225T184618Z.log`. Results: `Saved/Screenshots/T008/dd_outline_results.txt` (14 rows; FAIL rows = none; NOT RUN rows = none). Screen shots also in `work/unreal_logs/shots/test_dd_outline_20261225T184618Z/` (9 files).
- Results rows that matter:
  - outline_person: `DDTalker_0` (Hobb Teague) at 150 cm, focus = Hobb. PASS (the script's own PASS only means the steps ran, not that the line showed).
  - outline_chest: `DDChest_0` at 150 cm, focus = chest. PASS (same caveat).
  - outline_door: door `DDFloorDoor_1`, its Door marker `DDDemoInteractable_11`. Hero stood 150 cm from the marker. **Focus was `DDChest_0`, not the marker.**
  - outline_none: hero 600 cm from `DDChest_0`. **Focus was `DDDemoInteractable_11` (the door marker).**

## 4. What the pictures show (EXECUTED: looked at each PNG, and counted exact amber pixels with Pillow 12.1.1 on each file; inline command, no log file)

The picture names were matched to the rows by their prompt text, and the pixel counts confirmed the match. My first read had them the wrong way round; the counts corrected it.

| Picture | Prompt on screen | Exact amber pixels (224,160,64 ±4) | What it shows |
|---|---|---|---|
| outline_person.png | E Talk to Hobb | 0 | Hobb Teague in front, no line anywhere. |
| outline_chest.png | Entry hall chest, E Open the chest | 0 | No chest visible in the frame; a wall and the hero's shield. No line. |
| outline_door.png | Entry hall chest, E Open the chest | 0 | The focus is the chest, so the door is not the target here. No line. |
| outline_none.png | E Open door | 1364 | One line only: a 2 px vertical amber line at x = 523–524, full height (y 0–719). The other three sides of the frame are not drawn. |

So the line is **not** drawn around the person or the chest, and the door picture has no line. The only amber is a single 2 px edge in the picture where the focus is the door marker. It is not a closed frame around the door.

The brief's four pictures are therefore not met:
- person with the line: NOT MET (no line).
- chest with the line: NOT MET (no line; the chest itself is not visible in its own picture).
- door with the line: NOT MET (the focus was the chest in that picture; the marker is in focus only in the "none" picture).
- chest too far, without the line: NOT MET (the hero was 600 cm from the chest but still within reach of the door marker, so the none case was not a none case).

## 5. Why (STATIC, partly SIMULATED)

- **Focus rows (confirmed in code, STATIC).** `DDDemoCharacter.cpp` Tick: candidates within reach are ranked by "in the 35-degree cone first", then by the smaller angle or the nearer distance. In the door row the chest is also within reach of the spot 150 cm from the door, so it can win. In the none row, 600 cm from the chest is out of the chest's reach, but the door marker is within reach, so the marker wins. The test placements were wrong, not the focus rule. (SIMULATED: this explains the two focus rows; the exact distances were not re-measured.)
- **No outline on the person and the chest (partly confirmed, cause NOT found).** `DDDemoHUD.cpp` draws nothing unless all eight bounds corners project (`ProjectWorldLocationToScreen` returns true). The one drawn line in the none picture shows that some corners project far outside the screen, so the bounds are large or include a component far from the actor. I have not measured the bounds of `DDTalker`, `DDChest` or the door frame. Candidates to check: a non-colliding or hidden component in the bounds (`GetComponentsBoundingBox(false)` vs `(true)`), or a corner close to the camera. I have not verified any of these.
- **Chest not visible in its picture (cause NOT found).** `DDChest.cpp` uses `kModelScale = 1.f` (the 100x giant-chest fault is mended in the source). The focus trace (`DDTargetInSight`) accepted the chest as in sight, so no solid object blocks it in the trace. Why the chest does not appear in the picture is not known. Possibilities: the chest is out of the frame at that camera pose, or hidden by the hero's own mesh. Not verified.

I did not change the code after the run. Any fix now would be a guess at a cause I have not measured, and the brief allows one run only.

## 6. What is needed to finish (for the Producer)

1. A diagnostic run, to be approved by the Producer: log, for each focused target, its bounds (min, max, and whether `(false)` or `(true)` was used), the eight projected corners and the `ProjectWorldLocationToScreen` results, and the hero's and target's world positions. That tells us which corner fails and why. The diagnostic must not change the outline's look.
2. The test placements fixed, so each picture is what its name says:
   - door row: stand 150 cm in front of the door marker AND more than 280 cm from the chest (FocusReach), so the marker is the only focus. The results row should then print focus = the marker.
   - none row: a spot more than 280 cm from every interactable in reach (chest, door marker, Hobb), so the results row prints focus = None. Then the picture has no line by design.
   - chest row: stand in front of the chest with the chest in the frame. Check the picture shows the chest.
3. The outline geometry fixed according to the diagnostic in step 1. A closed frame is needed. A single edge is not acceptable.

Only after 1–3 would a second test run be useful. The brief says run once; this needs the Producer's OK for a second run.

## 7. Checks

- Run now (EXECUTED): build log, test log, results file, pixel counts on the four PNGs (section 4).
- Not run: the diagnostic in section 6 (1); the second test run (section 6); the monster case (monsters are not part of the brief's checks; they get no outline by design); a check on E behind a wall (the trace logic is in code, STATIC only); creatures standing between eye and target (see ISSUES).
- Not played, not QA-tested. Nothing here says the outline is tested or seen working.

## 8. Review findings

- Done by me, STATIC: the helper, the focus loop, the plate check, the HUD door bounds, the test script. No compile errors in the logs.
- Not reviewed by another agent yet. The brief asks that the pictures be looked at by everyone who needs to look: the Producer and QA have not seen these PNGs.

## 9. Log and ledger

- Logs: `work/unreal_logs/build_20261225T181224Z.log`; `work/unreal_logs/build_20261225T180113Z.log`; `work/unreal_logs/test_dd_outline_20261225T184618Z.log`.
- Results: `Saved/Screenshots/T008/dd_outline_results.txt`; pictures `Saved/Screenshots/T008/outline_*.png` and `work/unreal_logs/shots/test_dd_outline_20261225T184618Z/`.
- Ledger: `agent_design/tests/run_ledger.csv`, label prefix T008 (sw-outline and sw-outline-2 rows).

## 10. Editor log (`python3 -I orchestration/editor_log.py` output, test run)

- 3 warnings, no errors:
  - LogD3D12RHI: "TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00". A driver note, not ours.
  - LogTemp: "DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)". Not from this piece; for the World Designer.
  - LogTemp: "DDEVENT minimap footprints overlap at 6,4 (smelter_hall, puzzle_controls_site)". Not from this piece; for the World Designer.

## 11. ISSUES

- **Owner: Producer.** Outline not yet working: missing on the person and the chest, a single edge (not a frame) on the door marker, no chest in the chest picture. Status needs-revision. The Producer must not mark "seen working".
- **Owner: Producer.** Approve the diagnostic run and a second test run (section 6), or give another direction. The test placements for the door and none rows must be fixed first.
- **Owner: Producer / Systems Designer.** A creature between the eye and a target blocks the sight trace. The rule is "solid between eye and target blocks it"; creatures are solid. Decide whether creatures should block sight for focus. Not verified in play.
- **Owner: Producer.** The noticed-plate change means E on a plate behind a wall is refused. This follows from the brief ("a target behind a wall gets neither the line nor the prompt"), but it changes the plate rule; confirm it is wanted.
- **Owner: World Designer / Producer.** DDEVENT minimap footprint overlaps at 5,2 and 6,4 (log warnings above). Not this piece.
- **Owner: Producer.** The Hobb and giant-chest temp notes are in force for T008; this report does not judge light, colour or chest size beyond the pictures listed.

FACT-FINDERS: Development Systems Analyst - The HUD outline draws only when all eight bounds corners project to the screen, and on the T008 test the chest and the Hobb talker show no line while a door marker shows one edge only. The cause is not yet measured (bounds size, a far or hidden component, or a corner near the camera). We need a second opinion on how to measure bounds and projection for these actors before a diagnostic run is approved, and on whether the focus rule (in-cone first, then nearest) is the right one for the test placements.

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-outline-2.md
ISSUES: see section 11 (Producer: approve diagnostic run and second test run; fix door and none placements; outline geometry needs a closed frame; creature sight and plate change to confirm).
