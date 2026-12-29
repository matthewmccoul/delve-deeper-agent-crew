piece: joker-fix1
Task: T009. Piece: joker-fix1 (second try at piece joker).

Goal: the Unreal build fails on three locals in DDDragonJoker.cpp that hide members of the base class ADDDemoInteractable (warning C4458, treated as an error). Rename the locals only. Change nothing else.

File to read and write (the only one): /mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/DDDragonJoker.cpp

Exact changes:
1. Line 85 area, inside Configure: rename the local `FString Id;` to `FString NpcId;`, and update its use on the next line (`TryGetStringField(TEXT("id"), NpcId) || NpcId != TEXT("dragon")`).
2. Line 235 area, inside StartFire: rename the local `USkeletalMeshComponent* Mesh` to `SkelMesh`, and update every use of it in that function.
3. Line 249 area, inside BackToIdle: the same rename, `Mesh` to `SkelMesh`, in that function.

Do not touch the header, DDSceneLayout.cpp or any other file. Do not build Unreal.

Acceptance check:
orchestration/run_check.sh grep -n "SkelMesh\|NpcId" /mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/DDDragonJoker.cpp

Stop limits: if you would need to read any other file, stop and report TOO-LARGE. Stop after 15 turns.
End with STATUS, OUTPUTS, ISSUES.
