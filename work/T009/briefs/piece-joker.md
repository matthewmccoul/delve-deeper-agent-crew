piece: dragon-joker

Task T009, piece `joker`, for development-software-engineer.

## Goal
A dragon in town tells knock-knock jokes, one line per E press, then breathes fire 2 s after the punchline. You write the
C++ actor that does this and hook it into the scene layout. Everything is specified in the contract; follow it exactly
(names, signatures, strings, includes).

## Read (only these)
- `work/T009/code/contracts/dragon.md` (the contract: read all of it first)
- `/mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/DDTalker.h`
- `/mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/DDTalker.cpp` lines 1-50 (includes, JSON reading) and 133-136 (constructor) and 929-947 (Post)
- `/mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/DDDemoInteractable.h`
- `/mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/DDSceneLayout.cpp` lines 1-40 (includes) and 328-467 (AddBareFigure, FindClip, TalkIdFor, AddTalker)

## Write (only these)
- new `/mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/DDDragonJoker.h`
- new `/mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/DDDragonJoker.cpp`
- edit `/mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/DDSceneLayout.cpp`: only the three small changes the
  contract's "Layout hook" lists (one include, one line in TalkIdFor, one block at the top of AddTalker). Change nothing else.

Style: like DDTalker (4-space indent in the new files, short comments starting `// T009 dragon:`). Header has
`#include "DDDragonJoker.generated.h"` last among includes. Forward-declare `USkeletalMeshComponent` and `UAnimSequence` in
the header; include `Components/SkeletalMeshComponent.h`, `Animation/AnimSequence.h`, `TimerManager.h`,
`Dom/JsonObject.h`, `Serialization/JsonReader.h`, `Serialization/JsonSerializer.h` in the .cpp as needed.
Use `FMath::RandRange` for the joke pick.

## Checks
Do NOT run any Unreal build; the engineer builds. Before you finish, re-read your three files against the contract once:
every name and signature in the contract exists, every include you use is there, `Interact`, `GetPrompt`, `GetActions`,
`FocusReach` carry `override`, and `StartFire` / `BackToIdle` are plain member functions usable with SetTimer.
Run: `orchestration/run_check.sh ls -l /mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/DDDragonJoker.h /mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/DDDragonJoker.cpp`

## Stop limits
Stop and report TOO-LARGE if you must read a file not listed. Stop after 25 turns. Reply with what you wrote and the
exact lines you changed in DDSceneLayout.cpp.
