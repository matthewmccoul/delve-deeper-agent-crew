// DDDoors.h - sw-doors (T007). Door picking, breaking, key and magic use, and opening doors that the store
// says are open when a level loads. All rolls go through UDDGameStore::AttemptDoor. Status: STATIC, not compiled.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "DDDoors.generated.h"

namespace DDDoors
{
	// Starts a timed pick of the door (FDDRules::PickAttemptSeconds). Returns true when the pick has started.
	// The roll happens when the time is up. A failed pick can be started again.
	bool Pick(UWorld* World, const FString& DoorId);

	// Starts one blow at the door (FDDRules::BreakStrikeSeconds). Returns true when the blow has started.
	// The blow has its own roll when the time is up: success forces the door open, failure shakes it.
	bool Break(UWorld* World, const FString& DoorId);

	// Uses one magic key on the door at once. Returns true when the door opened. The key is used up.
	bool Key(UWorld* World, const FString& DoorId);

	// The unlock spell on the door at once (DDSpell.cpp already spent the cast time). Returns true when the door opened.
	bool Magic(UWorld* World, const FString& DoorId);
}

// One per world. Holds the single timed door job (pick or break) and opens doors the store already has open.
UCLASS()
class UDDDoorsSubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void Deinitialize() override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;

	// Used by the DDDoors functions above.
	bool StartTimed(const FString& DoorId, FName Method, float Seconds);
	bool UseAtOnce(const FString& DoorId, FName Method);
	UFUNCTION() void SyncDoors();

private:
	void FinishJob();
	void CheckReach();
	void CancelJob(const TCHAR* Reason);
	bool InReach(const FString& DoorId) const;
	class ADDFloorDoor* FindDoor(const FString& DoorId) const;
	void Say(const TCHAR* Line) const;

	FString JobCharacterId;
	FString JobDoorId;
	FName JobMethod;
	bool bJobBusy = false;
	FTimerHandle JobTimer;
	FTimerHandle ReachTimer;
};
