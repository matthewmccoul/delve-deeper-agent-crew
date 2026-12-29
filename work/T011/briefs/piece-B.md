piece: reach-B

Task T011, piece B (the focus rule). You are a development-coder working for the Software Engineer.

## Goal
The player must be able to press E on a thing when they stand within reach of the nearest side of its box, and the dot
counts when it rests anywhere on that box. A big slime and a lamp post must both be reachable. You change
ADDDemoCharacter::UpdateFocusLook to use the box. Another coder (piece A) is adding the helper functions at the same
time in DDDemoInteractable.h/.cpp: use them exactly as the contract declares them; do not define them yourself.

## Read first
- Contract: work/T011/code/contracts/reach.md (all of it).
- S = /mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/
- S/DDDemoCharacter.cpp lines 1-60 (includes and cvars) and lines 975-1165 (UpdateFocusLook) only.

## Write (only S/DDDemoCharacter.cpp, inside UpdateFocusLook)
In the candidate loop (now lines ~1014-1075), replace the measuring part as follows; keep everything from the gate
(`const bool bIsCurrent = ...`) onward unchanged.
1. Reach and height: `float D, H; DDReachGapOf(Cand, Me, D, H);` then filter `D >= Cand->FocusReach() || H >= 250.f || prompt empty` -> continue. (Replaces Dist2D and the |Me.Z - CandLoc.Z| test.)
2. `FBox Box; const bool bBox = DDReachBoxOf(Cand, Box);`
3. If bBox (the new rule):
   - `FVector Hit; if (DDRayHitsBox(Box, Eye, Line, 100000.f, Hit))` -> Angle = 0, LookPoint = Hit.
   - else: `const float Along = FMath::Max(0.f, FVector::DotProduct(Box.GetCenter() - Eye, Line)); const FVector P = Eye + Line * Along; const FVector Q = Box.GetClosestPointTo(P);` LookPoint = Q; Angle = degrees of acos(clamp(dot(Line, (Q - Eye).GetSafeNormal()), -1, 1)); if (Q - Eye).Size() < 1 then Angle = 0.
   - Sight: `if (!DDPointInSight(GetWorld(), this, Cand, LookPoint)) continue;`
   - No MaxRadius / Spread here: the box replaces it.
4. Else (no box: torch holders and things without size): the old code exactly as it is now: DDTargetInSight, DDLookAimOf, the Raw - Covered angle with MaxRadius.
5. PoolDist.Add(D) stays (D is now the gap, so "nearer wins" means nearer side).
6. Line ~1131 (keep-band): replace `BestDist = FVector::Dist2D(Me, Current->GetActorLocation());` with the gap from DDReachGapOf(Current, Me, ...).
7. Update the comment block above the function (lines 979-982) to say: T011 reach: reach is measured to the nearest side of the thing's box, and the dot counts when on the box (dd.Look.Angle forgiveness kept from the box's nearest point); torch holders and size-less things keep the old aim-point rule.
Mark each change with `// T011 reach:`. CandLoc may become unused: remove it if so (avoid an unused-variable warning).
Leave UpdateFocusLegacy, GetLookAimPoint and everything else alone. DDDemoInteractable.h is already included (check).

## Checks
Unreal can't be built by you. Run `orchestration/run_check.sh ls /mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/DDDemoCharacter.cpp`
and read back the edited range once to confirm braces balance and that every helper name matches the contract exactly.

## Stop limits
Stop and report TOO-LARGE if you must read a file not listed. Stop after 25 turns. Edit no other file.
Reply with: what you changed (line ranges), anything uncertain, STATUS, OUTPUTS, ISSUES.
