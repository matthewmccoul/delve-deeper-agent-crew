// T006: carries quest and puzzle progress, and the pending arrival spawn, between the town and the dungeon level.
// Lives on the game instance, so it survives OpenLevel.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "DDSceneCarry.generated.h"

class UWorld;

UCLASS()
class UDDSceneCarry : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	static UDDSceneCarry* Get(const UWorld* World);

	// T008 new-game: forgets what was carried for the game that was running (pending spawn, quest and puzzle text, the
	// stash flag). Called when a game is started, loaded or restored, so the next level reads the new game's store.
	void ResetForNewGame();

	void SetPendingSpawn(const FString& Id) { PendingSpawn = Id; }
	bool HasPendingSpawn() const { return !PendingSpawn.IsEmpty(); }
	FString GetPendingSpawn() const { return PendingSpawn; }
	void ClearPendingSpawn() { PendingSpawn.Empty(); }
	// True once any level has stashed the quest (the town figure or the dungeon Director).
	bool HasStash() const { return bHasStash; }

	// Reads quest and puzzle state from the dungeon's Director (dungeon level only).
	bool StashDungeon(UWorld* World);
	// Writes the stashed quest and puzzle state back into the dungeon's Director. The stash is kept, so a retried
	// arrival can run again; the next exit overwrites it.
	bool RestoreDungeon(UWorld* World);
	// T006: reads the quest from the town's Mysterious Figure (town level only), for the trip into the mine.
	bool StashTown(UWorld* World);
	// T006: writes the stashed quest into the town's Mysterious Figure. True with nothing stashed (a fresh start).
	bool RestoreTown(UWorld* World);
	// Teleports the player pawn to the ADDSceneSpawn with this id, and fades in.
	bool TryPlaceArrival(UWorld* World, const FString& Id);

private:
	FString PendingSpawn;
	FString QuestText;
	FString PuzzleText;
	bool bHasStash = false;
};
