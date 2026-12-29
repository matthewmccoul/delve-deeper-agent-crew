// DDLoot.h
// T007 sw-loot. Shows the gold and loot piles that lie on the floor of "this place"
// (see DDLoot.cpp). A pile is an interactable: E takes it through UDDGameStore::PickUpGround.
// Walls are at their full reference height for every rule (the 1/8th test walls do not apply).

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "DDDemoInteractable.h"
#include "DDGameTypes.h"
#include "DDLoot.generated.h"

class UStaticMeshComponent;

// One pile on the floor. Gold alone uses loot_gold; anything else uses loot_sack.
UCLASS()
class ADDLootPile : public ADDDemoInteractable
{
	GENERATED_BODY()

public:
	ADDLootPile();

	// Sets the pile's store id and mesh. The actor is placed by the caller (UDDLootSubsystem).
	void Init(const FDDGroundItem& Ground);

	// Store id of the pile (FDDGroundItem::Id), used by PickUpGround.
	const FString& GetGroundId() const { return GroundId; }

	// True when the pile is gold only (drawn as loot_gold).
	bool IsGoldOnly() const { return bGoldOnly; }

	virtual FString GetPrompt() const override;
	virtual void Interact(bool bAlt) override;
	virtual void GetActions(TArray<FDDDemoActionEntry>& Out) const override;
	virtual void RunAction(EDDDemoAction Action) override;

private:
	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UStaticMeshComponent> Body;

	FString GroundId;
	bool bGoldOnly = false;
};

// Keeps the piles of this place on screen. Redraws on UDDGameStore::OnChanged and when a level loads.
UCLASS()
class UDDLootSubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void Deinitialize() override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;

	// Destroys the current piles and spawns one per pile of this place.
	void Redraw();

private:
	// Bound to UDDGameStore::OnChanged; must be a UFUNCTION for the dynamic delegate.
	UFUNCTION()
	void OnStoreChanged();

	UPROPERTY()
	TArray<TObjectPtr<ADDLootPile>> Piles;
};

namespace DDLoot
{
	// Redraws the piles of this place in the given world. Does nothing when there is no world or no store.
	void ShowPiles(UWorld* World);
}
