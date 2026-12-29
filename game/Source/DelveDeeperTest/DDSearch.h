// DDSearch.h - sw-doors (T007). Searching for hidden places (3 s, within 4 m), the quiet notice roll when the
// adventurer first comes near a place, and the search_stone marker with a glint for a found place.
// T008: search rolls go through UDDGameStore::SearchHidden, walk-by notice rolls through UDDGameStore::NoticeHidden;
// both end in the shared FindHidden. Compiled in the T008 build (see work/unreal_logs); not QA-tested.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "DDDemoInteractable.h"
#include "DDGameTypes.h"
#include "DDSearch.generated.h"

class UStaticMeshComponent;
class UPointLightComponent;
class ADDFloorDoor;

namespace DDSearch
{
	// Starts a 3-second search (FDDRules::SearchSeconds) for the active adventurer, around where they stand.
	// Trap plates and secret doors in 4 m are rolled at once; when the time is up every hidden place in 4 m that is
	// not yet found gets one roll. found_nothing is said once, only when nothing at all was found.
	void SearchHere(UWorld* World);

	// T008 sw-secret-magic: the unfound secret door nearest the adventurer within 4 m (same reach as a search), or nullptr.
	ADDFloorDoor* NearestSecretDoorInReach(UWorld* World);

	// T008 sw-secret-magic: shows a secret door that a search or a spell has found (Via is "search" or "magic").
	// E09 goes through the demo director; every other secret door is revealed directly. A log line is written either way.
	void RevealSecretDoor(UWorld* World, ADDFloorDoor* Door, const FString& Via);

	// E on a found stone: calls UDDGameStore::TakeHidden. Returns true when the stone is empty now (taken this time
	// or before), so the caller removes it. A full pack leaves the place and its stone in place.
	bool TakeStone(UWorld* World, const FString& SpotId);
}

// The marker for a found hidden place: a search_stone mesh (plain cube when the mesh is missing) with a glint.
UCLASS()
class ADDSearchStone : public ADDDemoInteractable
{
	GENERATED_BODY()

public:
	ADDSearchStone();

	// Sets the place this stone marks and loads its mesh. Called once, right after spawning.
	void Init(const FString& InSpotId, bool bInTaken = false);
		// T007: bInTaken means the contents were already taken: the hole shows and nothing can be taken again.
	const FString& GetSpotId() const { return SpotId; }

	virtual FString GetPrompt() const override;
	virtual void Interact(bool bAlt) override;
	virtual void Tick(float DeltaSeconds) override;

private:
	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> Body;

	UPROPERTY()
	TObjectPtr<UPointLightComponent> Glint;

	void ShowHole();

	FString SpotId;
	bool bTaken = false;
	float Clock = 0.f;
};

// One per world. Runs the search timer, the notice roll on approach, and shows the stones of places already found.
UCLASS()
class UDDSearchSubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void Deinitialize() override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;

	// bFoundNow: a trap or secret door was found by the search that is starting (SearchHere).
	void BeginSearch(bool bFoundNow);

private:
	void FinishSearch();
	void NoticeTick();
	void SpawnFoundStones();
	void SpawnStone(const FDDHiddenSpot& Spot);

	FVector SearchOrigin = FVector::ZeroVector;
	bool bSearching = false;
	// True when this search has found something so far; FinishSearch says found_nothing only when it is false.
	bool bFoundThisSearch = false;
	FTimerHandle SearchTimer;
	FTimerHandle NoticeTimer;
	TSet<FString> Noticed;
	TSet<FString> Spawned;
};
