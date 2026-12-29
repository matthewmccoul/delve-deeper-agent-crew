// Version: 0.1 (PROPOSAL code, not built, not run)
// Task: T007-sw-chests
// Author role: development-software-engineer
// Status: written to parts_in; the Producer moves it into Source/DelveDeeperTest/ after review
// Inputs read: work/T007/briefs/T007-sw-chests.md; work/T007/design/chests.md; work/T007/register/T007-curator-chest.md;
//   Plugins/DelveDeeperContent/Content/Data/chests.json; DDDemoInteractable.h; DDLoot.h; DDDoors.h; DDRules.h;
//   DDAssets.h; DDGameStore_World.cpp (lines 520-550); DDDemoDirector.cpp (locked-door action page, Say/AddMessage use)
// Evidence label: STATIC (inspection only; NOT BUILT, NOT RUN)
//
// Treasure chests for the first floor. One world subsystem places the seven chests from chests.json.
// Each chest is an ADDDemoInteractable with its own components: base (blocks the way), lid on a
// hinge pivot, hoard inside, and a warm glint light.
// Save state (opened, unlocked, known, drawn contents) lives in UDDGameStore through FDDChestState (JOIN_chests.md).

#pragma once

#include "CoreMinimal.h"
#include "DDDemoInteractable.h"
#include "DDGameTypes.h"
#include "Subsystems/WorldSubsystem.h"
#include "DDChest.generated.h"

class UBoxComponent;
class UPointLightComponent;
class UStaticMeshComponent;
class USceneComponent;
class UDDChestSubsystem;

// One chest as read from chests.json (position in cm, yaw in degrees, as the data gives them).
USTRUCT()
struct FDDChestPlace
{
	GENERATED_BODY()

	UPROPERTY() FString Id;
	UPROPERTY() FString Name;
	UPROPERTY() FString Node;
	UPROPERTY() FString Place;
	UPROPERTY() FVector Position = FVector::ZeroVector;
	UPROPERTY() float YawDeg = 0.f;
	UPROPERTY() FString Table;
	UPROPERTY() int32 LockScale = 0;
	// Live state, filled from the store when the list is asked for.
	UPROPERTY() bool bOpened = false;
	UPROPERTY() bool bUnlocked = false;
	UPROPERTY() bool bKnown = false;
};

// One loot table from chests.json (tables poor, common, rich).
struct FDDChestTable
{
	FString Name;
	int32 GoldMin = 0;
	int32 GoldMax = 0;
	int32 Draws = 1;
	float FavorMult = 1.0f;
	TArray<FDDWeighted> Items; // weight = count from the data
};

// The chest actor. Overrides the interactable's prompt, action page and use.
UCLASS()
class DELVEDEEPERTEST_API ADDChest : public ADDDemoInteractable
{
	GENERATED_BODY()

public:
	ADDChest();

	// Called by the subsystem once, right after spawn.
	void InitChest(const FDDChestPlace& InPlace, const FDDChestTable& InTable);

	// Reads the saved state and shows it at once (no tween when loading a finished state).
	void RefreshFromStore(bool bInstant);

	const FString& GetChestId() const { return Place.Id; }
	const FDDChestPlace& GetPlace() const { return Place; }

	virtual FString GetPrompt() const override;
	virtual void GetActions(TArray<FDDDemoActionEntry>& Out) const override;
	virtual void RunAction(EDDDemoAction Action) override;
	virtual void Interact(bool bAlt) override;
	virtual void Tick(float DeltaSeconds) override;

	// Public so the subsystem can tell the hero's message log; PROPOSAL: needs a public wrapper, see JOIN_chests.md.
	FString LockStateText() const;

private:
	// Opens the chest for the active hero: draws the table once (first opening), gives gold and items,
	// keeps what does not fit inside. Returns true when the lid is up.
	void OpenForHero(bool bBroken);
	// Gives what fits to the active hero; the rest stays in the saved Contents list.
	void GiveContents();
	// Starts a timed lock job (pick or break). Finishes after the rules' seconds.
	void StartLockJob(FName Method);
	void FinishLockJob();
	// Magic: consumes one con_key from the active pack and unlocks at once.
	void UseMagicKey();
	// True when the active hero's pack holds con_key (same check as the locked door page).
	bool ActiveHasMagicKeyHere() const;
	FString ActiveCharacterIdHere() const;
	void SetLidTarget(bool bUp, bool bInstant);
	void UpdateHoardVisibility();

	UPROPERTY(VisibleAnywhere) TObjectPtr<UBoxComponent> BlockBox;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> BaseMesh;
	UPROPERTY(VisibleAnywhere) TObjectPtr<USceneComponent> HingePivot;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> LidMesh;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> HoardMesh;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UPointLightComponent> Glint;

	FDDChestPlace Place;
	FDDChestTable Table;
	int32 LockScale = 0;

	// Lid tween: 0.8 s, eased, from LidFrom to LidTo degrees (roll about the lid's X axis).
	float LidAngle = 0.f;
	float LidFrom = 0.f;
	float LidTo = 0.f;
	float LidTime = 0.8f;
	float LidElapsed = 0.8f;
	// Glint: brief warm pulse after the lid goes up.
	float GlintLeft = 0.f;
	// Hoard hold (T008, 2026-12-25): the gold heap stays up for a few seconds after the lid goes up.
	float HoardHoldLeft = 0.f;

	// Lock job in progress (pick or break), and seconds left on it.
	FName JobMethod = NAME_None;
	float JobLeft = 0.f;
};

// Owns the seven chests of the floor and the sightline check that marks them known.
UCLASS()
class DELVEDEEPERTEST_API UDDChestSubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Deinitialize() override;

	// All chests of the floor, with live state from the store.
	TArray<FDDChestPlace> ListPlaces() const;
	bool IsChestKnown(const FString& Id) const;
	ADDChest* FindChest(const FString& Id) const;

	// Sightline and distance check (6 m, walls block). Runs about twice a second.
	void CheckSight();

	// Message line for the hero (routes to the director's message log, see JOIN_chests.md).
	static void Say(const UWorld* World, const FString& Kind, const FString& Text);

private:
	bool LoadData(TArray<FDDChestPlace>& OutPlaces, TMap<FString, FDDChestTable>& OutTables) const;

	UPROPERTY() TArray<TObjectPtr<ADDChest>> Chests;
	// Every chest place of the floor, in town too (the seer asks from there).
	TArray<FDDChestPlace> AllPlaces;
	FTimerHandle SightTimer;
};

// Plain functions for the minimap and the seer. The World argument is needed to reach the store
// (the brief's shorthand DDChest::IsKnown(id) has no world; see ISSUES in the report).
namespace DDChest
{
	bool IsKnown(const UWorld* World, const FString& Id);
	TArray<FDDChestPlace> List(const UWorld* World);
}
