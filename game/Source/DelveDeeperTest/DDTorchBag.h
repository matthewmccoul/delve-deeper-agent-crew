// T006 torch carry, T007 rework: the torches are equipment. The bag keeps no torches of its own. It reads the active
// character: the torch worn in the Weapon slot is the one in hand, torches in the pack are unlit, and torches placed in
// brackets are kept by the Game in its TorchText. Lives in the game instance so it survives the town/dungeon map change.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"

#include "DDTorchBag.generated.h"

class UWorld;

UCLASS()
class UDDTorchBag : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	// Most torches carried at once, the one in hand included.
	static constexpr int32 MaxCarried = 3;
	// Seconds of burning time each torch starts with (items.json torch_dark, torch_seconds).
	static constexpr float TorchSeconds = 3600.f;

	static UDDTorchBag* Get(const UWorld* World);

	// T006 tests: the bag of this world, for Python (unreal.DDTorchBag.get_bag(world)).
	UFUNCTION(BlueprintPure, Category="Torch")
	static UDDTorchBag* GetBag(const UWorld* World) { return Get(World); }

	// Adds one fresh torch to the active character's pack (AddItem torch_dark, 1). False when three are already carried
	// or the pack is full.
	UFUNCTION(BlueprintCallable, Category="Torch")
	bool TakeOne();

	// Torch in hand: puts it away unlit and brings back the weapon held before. No torch in hand: lights the pack torch
	// with the least time left. Returns true when something changed.
	UFUNCTION(BlueprintCallable, Category="Torch")
	bool ToggleHand();

	// Torches carried by the active character, the one in hand included. Placed torches are not counted.
	UFUNCTION(BlueprintPure, Category="Torch")
	int32 Carried() const;

	UFUNCTION(BlueprintPure, Category="Torch")
	bool HasLitHand() const;

	// Seconds left on the torch in hand; 0 when none is lit.
	UFUNCTION(BlueprintPure, Category="Torch")
	float HandSeconds() const;

	// Seconds left on each unlit pack torch (they do not burn down).
	UFUNCTION(BlueprintPure, Category="Torch")
	TArray<float> PackSeconds() const;

	// Test only: sets the seconds left on the torch in hand. Does nothing when no torch is lit.
	UFUNCTION(BlueprintCallable, Category="Torch")
	void SetHandSeconds(float Seconds);

	// Called every frame. The torch in hand and each placed torch lose time; pack torches do not. A torch that reaches
	// zero goes out and leaves the hand (or the wall), and a screen line says so.
	UFUNCTION(BlueprintCallable, Category="Torch")
	void Advance(float Seconds);

	// The latest screen line (for example "Your torch burns out."), and how many seconds ago it was set.
	UFUNCTION(BlueprintPure, Category="Torch")
	FString LastLine() const { return LineText; }

	UFUNCTION(BlueprintPure, Category="Torch")
	float LineAge() const;

	// Torches placed on walls: holder id to seconds left. A cache of the Game's TorchText, read in when it changes and
	// written back on placement, removal and about every 5 seconds of burning.
	mutable TMap<FString, float> Placed;

	// T006 point 2: puts a torch into the empty holder Id. The torch in hand goes first; otherwise the pack torch with the
	// least time left. False when the holder already holds one or no torch is carried.
	UFUNCTION(BlueprintCallable, Category="Torch")
	bool PlaceAt(FString Id);

	// T006 point 2: takes the torch out of holder Id into the pack, unlit, with its time left. False when the holder is
	// empty or three torches are already carried.
	UFUNCTION(BlueprintCallable, Category="Torch")
	bool TakeFrom(FString Id);

	// Number of torches placed on walls.
	UFUNCTION(BlueprintPure, Category="Torch")
	int32 PlacedCount() const;

	// Seconds left on the torch in holder Id; 0 when the holder is empty.
	UFUNCTION(BlueprintPure, Category="Torch")
	float PlacedSeconds(FString Id) const;

	// Test only: sets the seconds left in holder Id. Removes the torch at 0 or less. Does nothing when the holder is empty.
	UFUNCTION(BlueprintCallable, Category="Torch")
	void SetPlacedSeconds(FString Id, float Seconds);

		// T008 new-game: forgets the screen line and the placed-torch cache of the game that was running. Called when a
		// game is started, loaded or restored.
		void ResetForNewGame();

private:
	class UDDGameStore* GetStore() const;
	bool WornTorch(struct FDDItemStack& OutTorch) const;
	void SetLine(const FString& Text);
	void BurnOutHand();
	void LoadPlaced() const;
	void WriteText();

	// The TorchText last read or written, so a change made elsewhere (a loaded save) is picked up.
	mutable FString WrittenText;
	// Clock time of the next periodic write of placed torches' seconds.
	float NextTextWriteAt = 0.f;

	FString LineText;
	bool bHasLine = false;
	float LineAt = 0.f;
	float Clock = 0.f;
};
