piece: reach-A2 (fix)
Task: T011-sw-reach. Piece A2, a compile fix to piece A.

Goal: the Unreal build fails in DDReachGapOf because FMath::Max3 gets mixed types: Box.Min.X / From.X are double (UE5 FVector is double) and 0.f is float, so the template cannot deduce T.

File to read and write (only this one): /mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/DDDemoInteractable.cpp, lines 114-124 only.

Exact change, lines 119, 120 and 122: make every Max3 argument float, for example
    const float Dx = FMath::Max3(float(Box.Min.X - From.X), 0.f, float(From.X - Box.Max.X));
and the same for Dy (Y) and OutHeight (Z). Change nothing else.

Build errors being fixed:
DDDemoInteractable.cpp(119,33): error C2672: 'FMath::Max3': no matching overloaded function found
(and 120, 122)

Acceptance check: orchestration/run_check.sh ls /mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/DDDemoInteractable.cpp
(You cannot build Unreal; the engineer builds.)

Stop limit: stop after 10 turns; stop and report TOO-LARGE if you must read any other file.
