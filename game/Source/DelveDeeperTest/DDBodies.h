// DDBodies.h
// T007 (sw-body): the player dies. The death sequence, and the dead character's body lying on the dungeon floor
// until someone carries it home.
// Version 0.1 | task T007 | author development-software-engineer (sw-body) | status: written, not built
// Inputs read: work/T007/design/parts.md, work/T007/briefs/T007-sw-body.md, DDGameStore.h, DDGameTypes.h,
//              DDDemoInteractable.h, DDDemoDirector.cpp (SpawnActor and Setup pattern).
// Evidence: STATIC (inspection only; not built).
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "Components/SkeletalMeshComponent.h"
#include "DDDemoInteractable.h"
#include "DDGameTypes.h"
#include "DDBodies.generated.h"

class ADDDemoDirector;
class UDDGameStore;

namespace DDBodies
{
	// Places the bodies that lie in the world's current place, as floor interactables. Call it on level load and
	// on the store's OnChanged. Calling it again replaces what it placed before; it does nothing when nothing changed.
	void PlaceBodies(UWorld* World);
}

// The floor interactable for one body: the character's model lying on its back, with "Carry <name> home" (E).
UCLASS()
class ADDBodyInteractable : public ADDDemoInteractable
{
	GENERATED_BODY()

public:
	// Call once after SpawnActor. Id is the character id. Loads body_m or body_f with face, hair, beard and clothes
	// by path; when the parts are missing it shows a plain dark box instead.
	void Build(ADDDemoDirector* InDirector, const FString& InCharacterId, const FString& InName,
			   const FDDAppearance& Looks, FName Gender);

	virtual FString GetPrompt() const override;
	virtual void Interact(bool bAlt) override;
	virtual void GetActions(TArray<FDDDemoActionEntry>& Out) const override;
	virtual void RunAction(EDDDemoAction Action) override;

	// The name shown in the prompt ("Carry <name> home").
	FString BodyName;

private:
	void CarryHome();

	UPROPERTY()
	TArray<TObjectPtr<USkeletalMeshComponent>> PartMeshes;
};

// One per world. Runs the death sequence, places the bodies on level load and on OnChanged.
UCLASS()
class UDDBodiesSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	// Places the bodies of the current place. Replaces the placed bodies only when the list has changed.
	void PlaceNow();

	// T008 after-death mend: ends the fallen view (death sequence, black fade, upright, pawn height) when a living
	// hero is made or loaded as active. Called by ADDDemoGameMode::ApplyActiveCharacter, the one path all routes use.
	// Does nothing when no death view is held or running.
	void ClearFallenState();

private:
	// Store signals (dynamic delegates need UFUNCTION).
	UFUNCTION()
	void HandleDied(FString CharacterId);

	UFUNCTION()
	void HandleChanged();

	void StartDeathSequence();
	// T007 mend 1: stands the view upright and clears the fade once the dead hero is no longer active.
	void RestoreAfterDeath();

	TWeakObjectPtr<UDDGameStore> BoundStore;
	TArray<TWeakObjectPtr<ADDBodyInteractable>> Placed;
	FString LastSignature;

	// Death sequence state (see DDBodies.cpp for the timings).
	bool bDying = false;
	bool bFadeStarted = false;
	bool bMenuOpened = false;
	// T007 mend 1: true from the death page opening until the dead hero is no longer active.
	bool bHeldAfterDeath = false;
	FString DyingCharacterId;
	float DyingElapsed = 0.f;
	TWeakObjectPtr<APawn> DyingPawn;
	TWeakObjectPtr<APlayerController> DyingController;
	FVector DyingStart = FVector::ZeroVector;
	FRotator DyingRotation = FRotator::ZeroRotator;
};
