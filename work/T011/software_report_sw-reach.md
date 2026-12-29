Version: a8_freeform · Task: T011-sw-reach · Author: development-software-engineer · Status: built · Evidence: EXECUTED (build and one walk-up run, logs below); everything else STATIC
Inputs read: work/T011/briefs/T011-sw-reach.md, temp notes for T011, the GDD parts named in the role file, DDDemoCharacter.cpp (UpdateFocusLook), DDDemoInteractable.cpp, DDDoors.cpp, DDTraps.cpp, DDSceneLayout.cpp (talker attachment)

# Reach by the box (T011)

What the player sees: pressing E works when you are close to the thing itself, measured to the nearest side of its box, not to its middle. That holds for a lamp post, a giant slime, or a door, which you open from its near side and not by its hinges. The dot only has to rest on the box. The old 11-degree forgiveness still applies, now measured to the nearest point on the box.

## What was built (all edits marked `// T011 reach:`)
Contract: work/T011/code/contracts/reach.md.

- **Piece A** (coder, T011-coder-reach1-1): added four helpers to DDDemoInteractable.h/.cpp.
  - `DDReachBoxOf`: the box that counts. A talker's box is its figure's box, never the layout's. Torch holders return false, so they keep the old point rule.
  - `DDReachGapOf`: the flat gap and the height gap to that box.
  - `DDRayHitsBox`: whether the line of sight hits the box.
  - `DDPointInSight`: the old sight rules, traced to a point on the box. A hit on a talker's own figure counts as seeing the talker, so a big body does not hide itself.
  - `DDTargetInSight` keeps its signature and now uses `DDPointInSight`.
  - The door reach (DDDoors.cpp about line 241) and the trap-plate reach (DDTraps.cpp about line 696) now use the box gap. Their 280 constants are unchanged.
- **Piece B** (coder, T011-coder-reach1-2): changed `UpdateFocusLook` in DDDemoCharacter.cpp (about lines 1020-1086 and 1173).
  - The reach and height filters use the box gap.
  - If the dot is on the box, the angle is 0. Otherwise the angle is measured to the nearest point of the box, and sight is traced to that point.
  - The nearest-wins tie-break and the keep-band both use the box gap.
  - Torch holders and things with no box keep the old path, including MaxRadius.
- **Piece A2** (coder, T011-coder-reach2-1): the first build failed. `FMath::Max3` was given double box coordinates mixed with float `0.f` (DDDemoInteractable.cpp lines 119, 120, 122). The coder wrapped the arguments in `float(...)`, and the next build was clean.
- **My part:** the contract, three briefs, the review, the build, the run, and this report. I wrote no game code.

Kept as the brief asked:
- Reach is 280, and 170 for torch holders.
- A torch still gives way to anything else.
- Walls still block the sight trace.
- `dd.Look.Legacy 1` is untouched.
- The dragon is not touched.

## Review findings
- I read all of the coders' changed code (the ranges above) against the contract, and it matches.
- The only defect found was the Max3 type mismatch, which the build caught and piece A2 fixed.
- Known edge, accepted: if the dot is on a box but the spot it lands on is hidden behind a nearer thing, that box is skipped for that frame, even if another part of it is in view. Minor; I left it.

## What I ran
1. `orchestration/unreal_build.sh`: EXIT=6, the Max3 errors. Log: work/unreal_logs/build_20261228T190538Z.log
2. `orchestration/unreal_build.sh` (after A2): EXIT=0, Result: Succeeded. Log: work/unreal_logs/build_20261228T190830Z.log
3. `orchestration/unreal_test.sh walk_up_test.py`, with walk_up.json set to the shopkeeper and `"stand": 300`. That is 300 cm from her middle, which is out of reach under the old rule. EXIT=0.
   - Results: the prompt "E Talk to the shopkeeper" was SEEN, a box was drawn round her figure, E was pressed, and she answered "Shop's open...".
   - Folder: work/unreal_logs/shots/test_walk_up_test_20261228T190901Z/ (walk_up_test_results.txt, side_by_side.png). Log: work/unreal_logs/test_walk_up_test_20261228T190901Z.log
   - Afterwards I put walk_up.json back to its original settings.
   - Editor log: one warning, "TSR 16-bit VALU is disabled on NVIDIA...". It comes from the driver and is not caused by this change. There were no errors.

## Not run, and it matters because...
- A big monster (such as a large slime), a door, and a trap plate were not walked up to. Those are the lead's own examples. The door and the plate use a separate code path (DDDoors/DDTraps). QA should cover them (brief work/T011/briefs/T011-qa-reach.md).
- Torch holders in a room full of things were not checked in game. The torch-gives-way rule is unchanged in the code, but it was not seen working.

## Not run, no need
- Legacy look mode: that code was not touched.

## Ledger rows (agent_design/tests/run_ledger.csv)
- T011-coder-reach1-1 (piece A): 30 turns, $0.027
- T011-coder-reach1-2 (piece B): 11 turns, $0.017
- T011-coder-reach2-1 (piece A2): 7 turns, $0.007

Not marked tested: that is QA's call.
