// T009 dragon: a dragon in town that tells knock-knock jokes (one line per E press) and breathes fire after the punchline.
#pragma once

#include "CoreMinimal.h"
#include "DDDemoInteractable.h"
#include "TimerManager.h"
#include "DDDragonJoker.generated.h"

class UAnimSequence;
class USkeletalMeshComponent;

// The dragon's talk and fire. Stands on the dragon's figure (attached to it) and runs one joke in five E presses.
UCLASS()
class ADDDragonJoker : public ADDDemoInteractable
{
    GENERATED_BODY()

public:
    ADDDragonJoker();

    // Reads the dragon's jokes from npc_dialogue.json. Returns false (and logs an Error) when there are no jokes.
    bool Configure(USkeletalMeshComponent* InFigure, UAnimSequence* InIdle, UAnimSequence* InFire);

    virtual void Interact(bool bAlt) override;
    virtual FString GetPrompt() const override;
    virtual void GetActions(TArray<FDDDemoActionEntry>& Out) const override { Out.Reset(); }
    virtual float FocusReach() const override { return 360.f; }

    // T009 tests: the joke step (0-4), the joke index, the joke count, the last line said and its speaker, and how often fire ran.
    UFUNCTION(BlueprintPure)
    int32 GetJokeStep() const { return Step; }
    UFUNCTION(BlueprintPure)
    int32 GetJokeIndex() const { return JokeIndex; }
    UFUNCTION(BlueprintPure)
    int32 GetJokeCount() const { return Jokes.Num(); }
    UFUNCTION(BlueprintPure)
    FString GetLastSaid() const { return LastSaid; }
    UFUNCTION(BlueprintPure)
    FString GetLastSpeaker() const { return LastSpeaker; }
    UFUNCTION(BlueprintPure)
    int32 GetFireCount() const { return FireCount; }

private:
    // Says one line: shows it in the game's message feed and records it for the tests.
    void SayLine(const FString& Speaker, const FString& Text);
    void Post(const FString& Speaker, const FString& Text) const;
    // The adventurer's name from the store, or "You".
    FString HeroName() const;
    // Plays the Fire clip once, then schedules BackToIdle.
    void StartFire();
    // Plays the Idle clip, looping.
    void BackToIdle();

    TWeakObjectPtr<USkeletalMeshComponent> Figure;
    UPROPERTY()
    TObjectPtr<UAnimSequence> Idle;
    UPROPERTY()
    TObjectPtr<UAnimSequence> Fire;

    // Pairs of (setup, punchline) from the dragon's entry in npc_dialogue.json.
    TArray<TPair<FString, FString>> Jokes;
    FString DragonName;
    int32 Step = 0;
    int32 JokeIndex = -1;
    FString LastSaid;
    FString LastSpeaker;
    int32 FireCount = 0;

    FTimerHandle FireTimer;
    FTimerHandle IdleTimer;
};
