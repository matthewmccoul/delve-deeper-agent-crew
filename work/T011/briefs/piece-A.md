piece: reach-A

Task T011, piece A (helpers + doors + traps). You are a development-coder working for the Software Engineer.

## Goal
The player must be able to press E on a thing when they stand close to the thing's box, not its middle point. You add
the shared helper functions that measure this, and switch the door and trap reach checks to them. Another coder
(piece B) uses your functions in DDDemoCharacter.cpp at the same time, so the names and signatures must match the
contract exactly.

## Read first
- Contract: work/T011/code/contracts/reach.md (all of it; it is the spec).
Game source folder S = /mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/
- S/DDDemoInteractable.cpp lines 1-140 only (DDSightTargetOf, DDSolidBox, DDLookAimOf, DDTargetInSight).
- S/DDDemoInteractable.h lines 160-180 only (the free-function declarations).
- S/DDTalker.h lines 1-50 only (to confirm ADDTalker and its header name).
- S/DDTorchHolder.h lines 1-35 only.
- S/DDDoors.cpp lines 225-242 only.
- S/DDTraps.cpp lines 670-700 only. Check the includes at the top of DDTraps.cpp and DDDoors.cpp (first 30 lines) for DDDemoInteractable.h.

## Write (only these files; small edits)
1. S/DDDemoInteractable.h: declare the four functions from the contract right after the DDLookAimOf declaration, with the contract's comments.
2. S/DDDemoInteractable.cpp:
   - add `#include "DDTalker.h"` and `#include "DDTorchHolder.h"` near the other T008 includes;
   - define DDReachBoxOf, DDReachGapOf, DDRayHitsBox, DDPointInSight after DDLookAimOf, per the contract;
   - DDReachGapOf with a box: dx = max(Box.Min.X - From.X, 0, From.X - Box.Max.X), same for dy; OutFlat = sqrt(dx*dx+dy*dy);
     OutHeight = max(Box.Min.Z - From.Z, 0, From.Z - Box.Max.Z). Without: FVector::Dist2D and FMath::Abs of Z to Thing->GetActorLocation(). Null Thing: OutFlat = OutHeight = BIG_NUMBER.
   - DDRayHitsBox: if Box.IsInside(Eye) -> OutHit = Eye, true. Else slab method per axis (handle |Dir axis| < 1e-6: miss if Eye outside that slab), tEnter = max of the near t's, tExit = min of far t's; hit when tEnter <= tExit && tEnter >= 0 && tEnter <= MaxDist; OutHit = Eye + Dir * tEnter.
   - DDPointInSight: move the body of DDTargetInSight into it, tracing Eye -> Point instead of Eye -> Aim, and add the body-component acceptance (after the HitActor == Goal check): if Goal is an ADDTalker whose root has an attach parent, and Hit.GetComponent() == that parent, return true.
   - DDTargetInSight: keep signature; compute Goal = DDSightTargetOf(Target), DDLookAimOf(Goal, Aim, Spread), return DDPointInSight(World, Viewer, Target, Aim). Null checks stay.
3. S/DDDoors.cpp line 240: replace the Dist2D line with DDReachGapOf(Door, Pawn->GetActorLocation(), Flat, Height); return Flat <= kReachCm; add `#include "DDDemoInteractable.h"` if missing. Update the comment on line 16 to say "to the nearest side of the door's box (T011)".
4. S/DDTraps.cpp line 690: in that nearest-plate loop, keep `Plate->DistanceToPlayer2D()` only as the "player exists" check if it returns negative for none; use DDReachGapOf(Plate, Viewer->GetActorLocation(), Flat, Height) for the distance compared with InteractReachCm and Best (skip when Viewer is null). Do NOT change DistanceToPlayer2D itself or its other callers.
Mark each change with a `// T011 reach:` comment.

## Checks
Unreal can't be built by you. Run: `orchestration/run_check.sh ls /mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/DDDemoInteractable.cpp`
and read back your edited ranges once to confirm braces balance and names match the contract exactly.

## Stop limits
Stop and report TOO-LARGE if you must read a file not listed. Stop after 25 turns. Do not touch DDDemoCharacter.cpp.
Reply with: what you changed (file + line ranges), anything uncertain, STATUS, OUTPUTS, ISSUES.
