// DDTraps.h
// Version 3 | Task T008 | Author: development-software-engineer | Status: STATIC (not built, not tested)
// Version 3 adds CoverMesh (the pit's black square, shown with the broken pit).
// Inputs read: work/T008/briefs/T008-sw-trap-looks.md, work/T008/design/trap-finding.md,
//   work/T008/design/trap_lines.json, work/T008/assets/traps/build_traps.py,
//   Plugins/DelveDeeperContent/Content/Data/traps.json, DDGameStore.h, DDTraps.h (version 1),
//   DDCombat.h, DDSpell.h, DDTorchBag.h, DDGameTypes.h (FDDTrapSpot).
//
// Traps of kind "gust", "pit" and "dart_volley" (traps.json). One ADDTrapPlate actor per spot.
// Until the plate is found, the hero sees a plain box. Found: the kind's own floor model (pit: closed boards),
// plus a wall piece (darts and gust) on the wall nearest the plate. Sprung pit: the broken pit. Each actor starts by itself (Tick).
//
// Walls: full reference height is assumed for all rules. The test wall height is one adjustable constant elsewhere.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"

#include "DDTraps.generated.h"

class UStaticMeshComponent;
class USceneComponent;
class UCameraComponent;
class UWorld;

// One trap plate. Placed by DDTraps::PlaceTraps at the traps.json "pos" (plate centre, floor level).
UCLASS()
class ADDTrapPlate : public AActor
{
	GENERATED_BODY()

public:
	ADDTrapPlate();

	// Set once, right after spawning. Called by DDTraps::PlaceTraps.
	void SetSpot(const FString& InTrapId, int32 InNoticeDifficulty, int32 InResistDifficulty);
	// The kind's own numbers, from traps.json (damage rolls x sides, per-hit resist, pit drop).
	void SetKind(FName InKind, int32 InDamageRolls, int32 InDamageSides, bool InResistEachHit, float InDropCm);
	// Darts resist each hit in the store, so the single pre-resist is skipped for them.
	bool ResistsEachHit() const { return bResistEachHit; }
	// T008 look: once the plate sits on a wall, the point in front of that wall where its gust comes out (its aim point).
	// False before it is wall-placed; then the plate's own bounds are used.
	bool GetWallAimPoint(FVector& OutAim) const { if (!bWallPlaced) { return false; } OutAim = MouthWorldPosition; return true; }

	// Readable from Python. Returns by value.
	UFUNCTION(BlueprintPure, Category="DD")
	FString GetTrapId() const { return TrapId; }

	// True once the player has noticed the plate (by walking near it or by a search).
	UFUNCTION(BlueprintPure, Category="DD")
	bool IsNoticed() const { return bNoticed; }

	// True when the plate can still be triggered: not sprung and not disarmed in the game store.
	UFUNCTION(BlueprintPure, Category="DD")
	bool IsArmed() const;

	// Notice roll from a search: rolls once when the player is within 4 m and the plate is not yet noticed. True when noticed now.
	bool RollNoticeFromSearch();

	// Sets the trap off. bResisted is the result of a TryResistTrap roll made earlier.
	// The store's SpringTrap is idempotent, so this is safe to call again.
	void Spring(bool bResisted);

	// Torch, wind, view dip or shake, per kind. Used by Spring and by DDTraps::TryDisarm after a failed disarm sprang the plate.
	void PlayTriggerEffects(bool bResisted);

	// Horizontal distance in cm from the player pawn's centre to the plate centre. Returns -1 if no pawn.
	float DistanceToPlayer2D() const;

	// True when the player's centre is over the plate (45 cm half-size, height within 150 cm of floor).
	bool IsPlayerOnPlate() const;

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

private:
	bool IsPit() const;
	void BuildVisuals();
	bool FindWallSpot(FVector& OutPoint, FVector& OutNormal) const;
	void PlaceWall(const FVector& WorldPoint, const FVector& WorldNormal);
	void ApplyVisibility(bool bBoxVisible, bool bPlateVisible, bool bBrokenVisible, bool bWallVisible);
	void TickState();
	void TickNotice();
	void ResetForNewGame();
	void StartDip(UWorld* World);
	void TickDip();
	FString GetActiveCharacterIdSafe() const;

	UPROPERTY(VisibleAnywhere)
	TObjectPtr<USceneComponent> Root;

	// The plain box (engine cube). Shown until the plate is found.
	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UStaticMeshComponent> BoxMesh;

	// Found floor model: the closed pit boards, or the gust or dart plate. Shown once noticed (and while armed).
	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UStaticMeshComponent> PlateMesh;

	// Pit only: the broken pit (rim, hanging planks, shaft below the floor). Shown once the pit is sprung.
	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UStaticMeshComponent> BrokenMesh;

	// Pit only: a black square just above the floor inside the rim, shown with the broken pit. The floor covers the shaft,
	// so this square is what reads as a deep hole by torchlight. The floor itself is not cut.
	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UStaticMeshComponent> CoverMesh;

	// Wall piece (darts or gust), on the wall nearest the plate. Shown once noticed or sprung.
	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UStaticMeshComponent> WallMesh;

	FString TrapId;
	int32 NoticeDifficulty = 1;
	int32 ResistDifficulty = 1;
	// Kind "gust" (default), "pit" or "dart_volley".
	FName Kind = FName(TEXT("gust"));
	int32 DamageRolls = 0;
	int32 DamageSides = 0;
	bool bResistEachHit = false;
	float DropCm = 0.f;

	bool bNoticed = false;
	double NextNoticeRollAt = 0.0;       // game time of the next notice roll; 0 again when the player walks away
	bool bBuilt = false;
	bool bWallPlaced = false;            // a wall piece exists for this kind (darts, gust)
	FVector WallFrontLocal = FVector(1.f, 0.f, 0.f); // the wall piece's face direction, in its own mesh frame
	int32 SeenGameSerial = -1;           // the store's game serial when this plate last reset (new or loaded game)

	// Pit camera dip (camera only, not the body).
	TWeakObjectPtr<UCameraComponent> DipCamera;
	FVector DipBaseLocation = FVector::ZeroVector;
	double DipStartSeconds = 0.0;
	bool bDipping = false;

	FVector MouthWorldPosition = FVector::ZeroVector;   // gust wind starts at the wall piece
	float YawDegrees = 0.f;             // traps.json "yaw" (FDDTrapSpot has no yaw field: 0 is used)
};

namespace DDTraps
{
	// Spawns one ADDTrapPlate per FDDTrapSpot of type gust, pit or dart_volley in FDDRules::Get().Traps().
	// Skips a spot if a plate with the same id is already in the world. Call at level start.
	void PlaceTraps(UWorld* World);

	// E key, on a noticed plate: tries to disarm it for the active character.
	// Returns true if the plate was disarmed. On a failed roll the store sets the trap off; this function
	// then plays that kind's effects (the torch goes out only for the gust, unless the earlier resist roll held it).
	bool TryDisarm(UWorld* World, const FString& TrapId);

	// Search hook: each un-noticed armed plate within 4 m gets one notice roll (store RollNotice).
	// Call from DDSearch::SearchHere. True when a trap plate was noticed.
	bool RollSearch(UWorld* World);

	// E key helper: true when the player is within about 280 cm of a noticed, armed plate in sight.
	// OutTrapId receives the id of the nearest such plate. Use it to show "E  Disarm plate".
	bool NoticedPlateNear(UWorld* World, FString& OutTrapId);

	// The noticed, armed plate the E key would disarm (within reach and in sight), or nullptr. Same rule as NoticedPlateNear.
	ADDTrapPlate* NoticedPlateActorNear(UWorld* World);
}
