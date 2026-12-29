version: 1
task: T008
author role: development-software-engineer (Process B), piece target-outline (sw-outline)
status: blocked (code written and read back; NOT compiled, NOT run; build and test need an approval this session does not have)
inputs read: work/T008/briefs/T008-sw-outline.md; work/inputs/style_guide.md (U2, palette); temp notes t008-*.md (test scripts, run command, one editor, walls, giant chests, hobb, debug readout, write once, job); Tests/dd_moves.py; Tests/dd_traps_test.py; DDDemoHUD.cpp; DDDemoCharacter.h/.cpp (focus, NoPageOpen); DDDemoInteractable.h; DDCombat.cpp (swing target); DDTraps.h/.cpp; DDMenuStyle.h; class declarations of the interactables (Grep)
evidence label: STATIC (inspection and Grep only). Nothing below is SIMULATED or EXECUTED.

## 1. What was built

Target: the one thing the hero can use that the game already names in the prompt (the focus, e.g. "E Open the chest"). Its screen box gets four 2 px Torch amber bars (#E0A040, `DDMenuStyle::TorchAmber()`). Nothing new is searched for: the target is the focus the game already sets. When the focus changes, the outline moves with it; when there is no focus, there is no outline. No outline is drawn while a page is open (`Player->NoPageOpen()` false). Torchlight and the look of everything else are untouched.

Method chosen: HUD frame (`DrawRect`), not custom depth or post-process. Reason: pure C++, nothing to set up in the editor, no change to materials or lighting, and a guaranteed 2 px width (DrawRect is not scaled with the view). The bounds are the target's colliding components' box, falling back to all components' box if the first is invalid; its 8 corners are projected with `ProjectWorldLocationToScreen`. If any corner is behind the camera, no frame is drawn (no frame rather than a wrong one).

## 2. Files changed (all under the project, the crew folder holds only this report and the test rows)

- `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTraps.h`: declares `ADDTrapPlate* NoticedPlateActorNear(UWorld* World);` (about line 136).
- `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTraps.cpp`: defines `NoticedPlateActorNear` (about line 541): the nearest noticed, armed plate within `InteractReachCm`, same rule as before. `NoticedPlateNear(World, OutTrapId)` now calls it; behaviour unchanged.
- `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDDemoHUD.cpp`: `#include "DDMenuStyle.h"`; the focus block sets `Outlined` (focus, or the noticed plate when nothing is in focus, with its prompt unchanged); a new outline block after it (about lines 503–541).
- `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/dd_outline.py` (new): the test, described in section 4.

Shared files (DDGameTypes.h, DDGameStore, DDDemoDirector, DDTalker, words.json) were not touched.

Not changed on purpose: menu focus outlines (DDMenuCreate.cpp lines 245, 276; DDMenuPack.cpp 202; DDMenuStyle.cpp 25) already use Torch amber 2 px. Under U2 these are control focus and count as the "selected control" case, so they stay. The overlap is noted, not changed.

## 3. Static review (what was read, what was checked)

- Names verified by Grep: `DDMenuStyle` namespace (DDMenuStyle.h:18), `TorchAmber()` (DDMenuStyle.h:25), `GetFocus() const` (DDDemoCharacter.h:34), `NoPageOpen() const` (DDDemoCharacter.h:73), `NoticedPlateActorNear` in .h and .cpp, `DDTraps.h` included in DDDemoHUD.cpp.
- Bool `FBox::IsValid` used as a member (correct for UE); `GetComponentsBoundingBox(bool)` is an AActor member; `DrawRect` is the AHUD member already used for the crosshair and the prompt box.
- The loop stops at the first corner that is not visible; the frame is drawn only when all 8 corners are visible. Min/max are set from the first corner, so they are never read unset.
- The derived-to-base assignments (`Outlined = Focus;`, `Outlined = Plate;`) need the full class types: DDDemoInteractable.h and DDTraps.h are both included.
- Not checked: compile (no build run), projection accuracy, whether the box of a chest or door matches its visible shape, colour as seen on screen.

## 4. The test (Tests/dd_outline.py, written; NOT RUN)

Town: `start_hero("warrior")`, then Hobb Teague (DDTalker, matched by NPC id "hobb") 150 cm in front, facing him: picture `outline_person`.
Dungeon: `go_down()`, the nearest DDChest 150 cm in front: `outline_chest`; the nearest DDSceneDoor to the hero from there, 150 cm in front: `outline_door` (door is ADDSceneDoor, which is an interactable; see ISSUES on ADDFloorDoor); the chest again at 600 cm (beyond the 280 cm focus reach): `outline_none`.
Each picture is preceded by a heal and a row `focus-<label>` that records what GetFocus reports, so a picture can be checked against the focus. Pictures are judged from the PNG, not by the script. Rows: `Saved/Screenshots/T008/dd_outline_results.txt`; pictures: `Saved/Screenshots/T008/outline_*.png`.

Note: the window-level check (the outline shown with a page open) is NOT in the script. The brief names only the four pictures; the page-open rule is covered by the code gate only (STATIC).

## 5. Checks run

| Check | Result | Evidence |
|---|---|---|
| `orchestration/turns.sh` (one-editor rule, before any build) | NOT RUN: the command was refused with "This command requires approval" (tried twice, the second time by absolute path) | none |
| `orchestration/unreal_build.sh` | NOT RUN: not started, because the one-editor check above could not be made | none |
| `orchestration/unreal_test.sh dd_outline.py` | NOT RUN: same reason | none |
| `orchestration/unreal_shot.sh` | NOT RUN | none |
| `python3 -I orchestration/editor_log.py` | NOT RUN | none |
| Static read of the HUD and trap edits (section 3) | DONE, no problem found | STATIC |

## 6. NOT RUN items

- Compile of DDTraps.cpp and DDDemoHUD.cpp (build).
- The four pictures, their size, colour (E0A040), 2 px width, placement, and that the outline follows the focus when it changes.
- Outline absent with a page open (code gate only).
- Projection of a close target (a corner behind the camera drops the frame, STATIC only).
- Monsters in reach: not built (see ISSUES).
- Line of sight: not checked (see ISSUES).
- The dd_outline test has never been run; its rows are not evidence.

## 7. Ledger

`agent_design/tests/run_ledger.csv`: no rows for this task yet (no run has been made).

## ISSUES

- **Build and test blocked (owner: Producer).** `orchestration/turns.sh` was refused with "requires approval" from this session, so the one-editor check could not run, and the build and test were not started. Needs: approval for `orchestration/turns.sh`, `orchestration/unreal_build.sh` and `orchestration/unreal_test.sh` in this session. I did not route around it.
- **Monsters not covered (owner: Producer, for the user's decision on U2).** A creature is not an interactable and is never the focus; the only target the game knows is the swing sweep in DDCombat.cpp (~430–451, `LastTargetCreature`), set at swing time. An outline for monsters in reach would need a new per-frame check, which the brief rules out ("nothing new"). Proposal (PROPOSAL, not a rule): outline the creature the next swing would hit, using the sweep's current result, in a later piece. Needs the user's OK before it is built.
- **Focus has no line of sight (owner: Producer, for the Systems Designer).** The focus check (DDDemoCharacter.cpp ~614–684) does not test walls, so the prompt and the outline can show a target through a wall. Walls are full height in every rule. Not changed here; the outline inherits the same behaviour. Needs a rule before the fix.
- **ADDFloorDoor (owner: World Designer / Producer).** No class declaration for `ADDFloorDoor` was found in Source (Grep); `dd_moves.find_door` looks for `DDFloorDoor`. The door picture uses `DDSceneDoor` (an interactable). Confirm which door a player can use, so the test and the outline agree.
- **Reviewers requested (owner: Producer).** Style guide U2 compliance (is the 2 px frame on the focus alone, and is the menu focus outline correctly "control"?), and QA after the build. Not seen working until the Producer marks it.
- FACT-FINDERS: CTP - Should the Torch amber target outline (style guide U2) also cover monsters in reach and a target seen through a wall, and which of those is a rule rather than an implementation choice? The current build covers only the focus, which excludes monsters and sees through walls.

OUTPUTS (confirm with ls before the Producer reads them):
- work/T008/software_report_sw-outline.md
- /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/dd_outline.py
- /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDDemoHUD.cpp (edited)
- /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTraps.cpp (edited)
- /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTraps.h (edited)

STATUS: blocked
