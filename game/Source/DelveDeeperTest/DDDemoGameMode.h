// Demo-only game mode: first-person character, demo HUD, and the director that sets up the floor.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "Engine/TimerHandle.h"

#include "DDDemoGameMode.generated.h"

class UAudioComponent; // T008 sound

UCLASS()
class ADDDemoGameMode : public AGameModeBase
{
    GENERATED_BODY()

public:
    ADDDemoGameMode();

    // T007: call after the store has made a new active character (SwitchCharacter, NewCharacter, ChooseSwitch, or a load).
    // Puts the pawn where the store says that character stands: here at once, or by travelling to the level they stand in.
    void ApplyActiveCharacter();

    // T008 test hook: the same call the menu's load and new-character routes make, so dd_moves.py can reach it.
    UFUNCTION(BlueprintCallable, Category = "DD|Test")
    void DebugApplyActiveCharacter();

    // T008 level-game mend: this level was started or restored for the game whose GameSerial is LevelGameSerial.
    // Only that game may be written from this level (stash, place); see MayWriteRunningGame.
    bool LevelOwnedByRunningGame() const;
    // T008: a level that started before any game takes the first game made or loaded there (no-op once claimed).
    void ClaimLevelForRunningGame();
    // T008: true when this level may write for the running game; otherwise logs one line saying what was skipped.
    bool MayWriteRunningGame(const TCHAR* Who);

protected:
    virtual void BeginPlay() override;
    // T007: on quit or level change, writes the hero's place and autosaves (not when a trip has already set the destination).
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
    // T006: places the player on the level they arrived in (town square, or the dungeon's from_town spawn / a stashed
    // arrival). Retries a few times until the player pawn exists. Carried state comes from UDDSceneCarry.
    void TryArrival();
    bool IsTownWorld() const;
    // T007: with no trip pending, puts the pawn where the store says the active character stands (this level only).
    bool PlaceFromStore(UWorld* World);
    // T007: writes the pawn's place and facing into the store for the active character.
    void SaveHeroPlace(UWorld* World);
    // T008 body position: bound to the store's OnHurt. On the death blow to the active hero, writes the pawn's place first.
    UFUNCTION()
    void HandleHurt(FString CharacterId, int32 Amount);
    // T007: opens the level the active character stands in (called from StoreTravelTimer after the fade).
    void OpenStoreLevel();

    FTimerHandle ArrivalTimer;
    FTimerHandle StoreTravelTimer;  // T007: holds the fade before a switch travels to another level
    FName StoreTravelLevel;         // T007: the level that OpenStoreLevel opens
    bool bLeavingForSwitch = false; // T007: this level is being left by a switch; its EndPlay must not write the new hero's place
    int32 ArrivalTries = 0;
    bool bCreationOpened = false;  // T007: the creation page opens once, at start, when there is no Game yet
    int32 LevelGameSerial = -1;    // T008: the store's GameSerial of the game this level belongs to; -1 until claimed

    // T008 sound: the town or dungeon ambient loop for this level; stopped in EndPlay.
    UPROPERTY(Transient)
    TObjectPtr<UAudioComponent> AmbientLoop;
};
