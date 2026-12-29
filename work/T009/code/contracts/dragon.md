# T009 dragon: code contract (development-software-engineer, v1)

What the player sees: beside the dungeon entrance stands a dragon. E on it runs one knock-knock joke, one line per E press,
the dragon's lines under the dragon's name and the player's lines under the adventurer's name. After the punchline the
dragon waits 2 seconds, plays its `FireBreath` clip once (see-through fire into the air), then goes back to `Idle`.
The next E starts a new joke (not the same one as last time). The fire comes even if the player walks away.

Project: `/mnt/c/src/a7_submission/DelveDeeperTest/` (code in `Source/DelveDeeperTest/`, module API macro not needed: classes
are UCLASS() without an export macro, like ADDTalker).

## Fixed names (shared with the other jobs)
- model `dragon`, file `work/T009/assets/dragon/dragon.glb`, clips `Idle` and `FireBreath`, fits 400 x 400 x 350 cm.
- Unreal folder `/Game/T006/dragon` (the layout looks there: `DDLayout::ModelFolder` + `/dragon`).
- speaker / npc id in `npc_dialogue.json`: `dragon`.

## Data: the entry in npc_dialogue.json (`Plugins/DelveDeeperContent/Content/Data/npc_dialogue.json`, written by job sw-dragon-in)
In the top-level `"npcs"` array:
```json
{ "id": "dragon", "name": "Dragon", "subjects": [],
  "jokes": [ { "setup": "Lettuce", "punchline": "Lettuce in, it's cold out here!" } ] }
```
The existing loader (DDTalk::Load in DDTalker.cpp) ignores `"jokes"` and accepts an empty `"subjects"`. Nothing in DDTalker changes.

## Class ADDDragonJoker (new files DDDragonJoker.h / DDDragonJoker.cpp)
`UCLASS() class ADDDragonJoker : public ADDDemoInteractable`
- `bool Configure(USkeletalMeshComponent* InFigure, UAnimSequence* InIdle, UAnimSequence* InFire);`
  Reads `npc_dialogue.json` with `UDDMapLibrary::ReadDataFile(TEXT("npc_dialogue.json"), Text, Error)` (include `DDMapLibrary.h`),
  finds the npc with id `dragon`, keeps its `name` (fallback `Dragon`) in `DragonName` and `DisplayName`, and its jokes
  (pairs with both strings non-empty). Returns false (and logs an Error with prefix `T009 dragon:`) when there are no jokes.
- `virtual void Interact(bool bAlt) override;` one step per press (bAlt ignored):
  step 0 dragon `Knock knock!` -> step 1 player `Who's there?` -> step 2 dragon `<setup>` -> step 3 player `<setup> who?`
  -> step 4 dragon `<punchline>`, then queue the fire. Then back to step 0 with a new joke.
  `<setup> who?` uses the setup with trailing `.`, `!`, `?`, `,` and spaces removed.
  A new joke is picked at step 0: random index, never the same as the previous joke when there are 2 or more.
- Fire: at the punchline, `GetWorldTimerManager().SetTimer(FireTimer, this, &ADDDragonJoker::StartFire, FireDelaySeconds, false)`
  with `static constexpr float FireDelaySeconds = 2.0f;`. `StartFire()` plays `Fire` once on the figure
  (`Figure->PlayAnimation(Fire, false)`) and sets `IdleTimer` for `Fire->GetPlayLength()`; `BackToIdle()` plays `Idle` looping.
  A missing clip logs a Warning `T009 dragon: ...` and skips that part. A punchline while fire is already queued or playing
  just restarts the timers. Timers belong to the joker actor, so distance from the player does not matter.
- Post: same feed as ADDTalker::Post (DDTalker.cpp line ~929): first `ADDDemoDirector` in the world -> `PostTalk(Speaker, Text)`,
  else first `ADDTownFigure` -> `PostTalk(Speaker, Text)`. Includes `DDDemoDirector.h`, `DDTownFigure.h`, `EngineUtils.h`.
- Player name: `UDDGameStore::Get(World)`, `Store->GetCharacter(Store->GetActiveCharacterId(), Hero)` (FDDCharacter, field `Name`);
  fallback `You`. Includes `DDGameStore.h`, `DDGameTypes.h`.
- `virtual FString GetPrompt() const override;` returns `E  Talk to <DragonName>` at step 0, else `E  Go on`.
- `virtual void GetActions(TArray<FDDDemoActionEntry>& Out) const override { Out.Reset(); }` (no R list; E calls Interact).
- `virtual float FocusReach() const override { return 360.f; }` (the dragon is 400 cm wide).
- Test hooks (UFUNCTION(BlueprintPure)): `int32 GetJokeStep() const`, `int32 GetJokeIndex() const`, `int32 GetJokeCount() const`,
  `FString GetLastSaid() const`, `FString GetLastSpeaker() const`, `int32 GetFireCount() const` (times StartFire ran with a clip).
- Constructor: `DisplayName = TEXT("Dragon");` and hides its stand-in shape the way ADDTalker does (see DDTalker.cpp constructor
  and ADDDemoInteractable::HideStandIn; if ADDTalker does nothing special, do nothing special).
- Members: `TWeakObjectPtr<USkeletalMeshComponent> Figure; UPROPERTY() TObjectPtr<UAnimSequence> Idle; UPROPERTY() TObjectPtr<UAnimSequence> Fire;`
  `TArray<TPair<FString,FString>> Jokes; FString DragonName; int32 Step = 0; int32 JokeIndex = -1; FString LastSaid; FString LastSpeaker; int32 FireCount = 0;`
  `FTimerHandle FireTimer; FTimerHandle IdleTimer;`

## Layout hook (DDSceneLayout.cpp, small edits only)
- `TalkIdFor`: add `if (Model == TEXT("dragon")) return TEXT("dragon");`
- `AddTalker(Owner, Figure, NpcId, StartLine)`: at the top after the World/Figure check, if `NpcId == TEXT("dragon")`:
  spawn `ADDDragonJoker` at `Figure->GetComponentLocation()` (same FActorSpawnParameters as the talker), call
  `Configure(Figure, FindIdleClip(TEXT("dragon")), FindClip(TEXT("dragon"), TEXT("FireBreath")))`; Destroy it if Configure fails,
  else `AttachToComponent(Figure, FAttachmentTransformRules::SnapToTargetNotIncludingScale)`; then return.
  `FindClip` is declared above `AddTalker` already (line ~363). Add `#include "DDDragonJoker.h"`.
- A dragon is not a creature: `CreatureSpecFor` is unchanged, so it is a bare figure playing Idle.

## Import script Tests/t009_dragon_import.py
Modelled on `Tests/t007_import.py`. Imports `work/T009/assets/dragon/dragon.glb` into `/Game/T006/dragon` the same way t007
imports its models (same sub-folder layout, so `DDSceneLayout` finds the skeletal mesh and both clips). Then the fire:
every material slot of the dragon's skeletal mesh whose slot or material name contains `fire` (case-insensitive) gets a
translucent material at opacity `FIRE_OPACITY = 0.35` (constant at the top). Prints one line per step and a last line
`T009 IMPORT OK` or `T009 IMPORT FAILED: <why>`.
