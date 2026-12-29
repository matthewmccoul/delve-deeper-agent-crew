version: 1
task: T008
piece: look (sw-look-3)
author role: development-software-engineer
status: built
inputs read: work/T008/briefs/T008-sw-look-3.md; work/T008/fact_finding/qa-look.1-analyst.md; agent_design/tests/logs/T008-sw-look__20261227T063712Z.json; agent_design/tests/logs/T008-sw-look-2__20261227T071248Z.json (0 bytes, exit 124; treated as incomplete); game Source files DDDemoInteractable.h/.cpp, DDTorchHolder.h/.cpp, DDTraps.h/.cpp, DDDemoCharacter.cpp, DDDemoDirector.cpp, DDTownFigure.cpp; game Tests dd_moves.py, dd_outline.py; unreal_logs build and test logs and results file named below; temporary notes for T008 (listed by the hook).
evidence label: EXECUTED for the build (exit 0) and the holder test run (exit 0, 0 FAIL rows); STATIC for code reading and the dd_outline.py edit (not run).

## 1. What the brief asked and what was there

sw-look-2 had no report and its ledger row timed out (exit 124 at 3600 s, empty log), so it was treated as incomplete. The look rule was still wrong for torch holders: the holder's root Mesh has no mesh asset and default collision, so `GetComponentsBoundingBox(false)` gives a zero-extent box at the wall face. The aim then lands on the wall.

## 2. What I changed (game folder: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/)

Proposal B from the analyst (not the wall-tagging or the short-trace option, both rejected: see section 5).

- `Source/DelveDeeperTest/DDDemoInteractable.cpp` (STATIC): added `#include "DDTraps.h"`; added `DDSolidBox` (valid box with largest size >= 2 cm). `DDLookAimOf` now uses the colliding-only box, falls back to the all-components box when it is not solid, aims at the box centre (or the root if neither is solid), clamps Z to root +25 cm, and then lets the class give its own aim point: `ADDDemoInteractable` via `GetOwnAimPoint`, `ADDTrapPlate` via `GetWallAimPoint`. `DDTargetInSight` is unchanged.
- `Source/DelveDeeperTest/DDDemoInteractable.h` (STATIC): `virtual bool GetOwnAimPoint(FVector& OutAim) const { return false; }`.
- `Source/DelveDeeperTest/DDTorchHolder.h` / `.cpp` (STATIC): `GetOwnAimPoint` override returns the flame base in world space (`HolderFlameOffset` = (0, 10, 53.4), 10 cm out from the wall).
- `Source/DelveDeeperTest/DDTraps.h` (STATIC): inline `GetWallAimPoint` returns `MouthWorldPosition` when `bWallPlaced`.
- `Tests/dd_moves.py` (STATIC; exercised by the holder run): `stand_at` takes its pitch from `GetLookAimPoint`, with a bounds-origin fallback.
- `Tests/dd_outline.py` (STATIC, NOT RUN): `stands` uses `GetLookAimPoint` per candidate; pitch from the aim point.
- `Tests/t008_look_holder_aim.py` (new; the single run script): town Figure check, then the dungeon holders (8 checked, all 95 found), then up to 6 trap plates (INFO only), logging the aim, old-aim approximation, and sight lines per target.

Not edited: `DDDemoCharacter.cpp` (UpdateFocusLook and GetLookAimPoint already call the shared code), `DDTownFigure.cpp` (another piece's work), `DDTraps.cpp`.

## 3. Checks and evidence

- Build: `orchestration/unreal_build.sh`. Build 1 failed (EXIT=6) on C4458 in `DDTownFigure.cpp` (lines 136 and 283: `Id` hides the member). That file is not mine and I did not edit it. Build 2 succeeded (`work/unreal_logs/build_20261227T083111Z.log`, EXIT=0, "Target is up to date"). Note: the up-to-date check was read from the build log; I could not stat the Binaries folder from the sandbox. EXECUTED (build exit 0).
- Holder aim run: `orchestration/unreal_test.sh t008_look_holder_aim.py` (log `work/unreal_logs/test_t008_look_holder_aim_20261227T083313Z.log`, exit 0; results `work/unreal_logs/shots/test_t008_look_holder_aim_20261227T083313Z/t008_look_holder_aim_results.txt`, 65 rows, END PASS, 0 FAIL rows).

Results from that run (EXECUTED, read from the results file):
- Logged aim point and hit for holder 1: root `Mesh` has `mesh=none`, collision QUERY_AND_PHYSICS; colliding-only bounds: origin (0,-150,172), extent (0,0,0). All-components bounds: extent (4,7,31) at (0,-143,203). Old-aim approximation (0,-150,197) gives a BLOCKED sight line. New aim (GetLookAimPoint) (0,-140,225): clear from eye (114,-114,164).
- Holders 1 to 8: new aim clear (simple and complex lines), focus PASS at 150 cm. Holder 1 pictured: `Saved/Screenshots/T008/look_holder_1.png` (path as the run reported it; not re-checked by me).
- Town Figure: no mesh, box extent (0,0,0) at (-2990,-1960,100); new aim (-2990,-1960,125) clear from eye (-2964,-1812,154); focus PASS.
- Trap plates 1 to 3: aim clear (INFO only; plates are not focus candidates, so their focus is NOT verified).
- go_down PASS (place DUNGEON); 95 DDTorchHolder in the dungeon.

Source reading (STATIC): e08 is linked (`DDDemoDirector.cpp` ~505–515: `LinkedDoor = FindFloorDoor("e08")`, marker placed at the door). So the earlier "e08 unlinked" issue is stale. e09: the secret marker has no prompt until found (design: hidden stays hidden); `FindSecretDoor` then calls `SpawnDoorMarker(E09)`, which sets `LinkedDoor`. So e09's E marker is linked after the find. Both are STATIC; not run.

## 4. NOT RUN

- The no-focus case (`dd_outline.py` focus-outline_none row).
- `Tests/dd_outline.py` as a whole, including the §5 pitch-0 outline risk under the 11° gate.
- Storeroom door e08 focus and E prompt (linked in source only).
- Trap-plate focus (plates are not focus candidates; aims read clear only).
- Mysterious Figure behind his drain: he is `DDTownFigure` with no mesh; focus PASS and aim clear only. The drain geometry was not looked at.
- Hidden-thing checks through walls beyond the holder sight lines.
- Any judgement of the holder 1 picture. QA or the analyst should judge it.

## 5. Why this way

- Rejected (A): tagging the holder as `DDSightPiece` of the wall. That lets the eye see through the wall, and the analyst warned against it.
- Rejected (C): stopping the trace short of the aim. It sees through thin walls.
- Chosen (B): the near-zero box counts as no box, and the holder gives its own aim point. A wall is not made part of a thing.

## 6. Open ISSUES

- FACT-FINDERS: QA - re-run the look check 4 and the `dd.Look.Legacy` comparison on the holder and Figure aims, and judge `look_holder_1.png`. Why: the holder rule now depends on an own-aim override that only the holder run has tested.
- Holder test logging bug (owner: development-software-engineer, my test script): the old-aim row's hit actor name is unreadable ("'NoneType' object has no attribute 'get_actor'"). The old-aim BLOCKED result is therefore not tied to a named actor. Fix in `_hit_info` before any re-run.
- Shared-editor overlap (owner: Producer): the screenshot from this run (`unreal_shot.sh holder_aim_running`) landed in another piece's run folder, `test_t008_sw_fight_talk_test_20261227T083115Z`, because that piece's run was active in the shared editor. The holder run's own results file is intact. Stop running overlapping editor tests.
- DDTownFigure.cpp C4458 (owner: errands piece): build 1 failed on `Id` shadowing. Build 2 passed; the owner should confirm the fix is theirs.
- Minimap warnings (owner: world/map piece, not look code): `LogTemp: Warning: DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)` and at 6,4 (smelter_hall, puzzle_controls_site). New since the last run. Also `LogD3D12RHI: TSR 16-bit VALU disabled on NVIDIA (driver < 610.00)` (environment, not a defect).
- Lead decisions still open (the nine questions in `work/T008/design/decisions-*.md`): the look rules from sw-look-1 (torch-holder give-way, noticed-plate focus kind, Descent-on-E) are not mine to settle.

## 7. Status

Built, not seen working. Seen-working is for the Producer to mark after QA review.

STATUS: built
OUTPUTS: work/T008/software_report_sw-look-3.md; work/unreal_logs/build_20261227T083111Z.log; work/unreal_logs/test_t008_look_holder_aim_20261227T083313Z.log; work/unreal_logs/shots/test_t008_look_holder_aim_20261227T083313Z/t008_look_holder_aim_results.txt; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/{DDDemoInteractable.h,DDDemoInteractable.cpp,DDTorchHolder.h,DDTorchHolder.cpp,DDTraps.h}; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/{dd_moves.py,dd_outline.py,t008_look_holder_aim.py}
ISSUES: see section 6 (QA re-check and picture judgement; holder test logging bug; editor-overlap screenshot; DDTownFigure C4458 owner; minimap overlap owner; lead decisions).
FACT-FINDERS: QA - re-run look check 4 and the dd.Look.Legacy comparison on the holder and Figure aims, and judge look_holder_1.png; why: the holder aim rests on a new own-aim override that only the holder run has tested.
