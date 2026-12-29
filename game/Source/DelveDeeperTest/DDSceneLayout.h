// T006: reads a placement file (town_layout.json) and builds the scene from it.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DDSceneLayout.generated.h"

class UTextRenderComponent;
class ADDSceneCreature;

// T007: where a figure was placed, so a monster the store brings back can return to its spot.
struct FDDFigureSpot
{
	FString Model;
	FVector Loc = FVector::ZeroVector;
	float Yaw = 0.f;
	bool bCollide = false;
	// The name label and its size, so a respawned figure gets the same label as at level start.
	FString Name;
	FVector Size = FVector(100.f, 100.f, 100.f);
};

UCLASS()
class ADDSceneLayout : public AActor
{
	GENERATED_BODY()

public:
	ADDSceneLayout();

	// File name inside the DelveDeeperContent plugin's Content/Data folder.
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Scene")
	FString LayoutFile = TEXT("town_layout.json");

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	// T006: name labels that turn to face the player (filled in BeginPlay).
	TArray<TWeakObjectPtr<UTextRenderComponent>> NameLabels;

	// T007: spot id to placement, filled in BeginPlay for every figure.
	TMap<FName, FDDFigureSpot> FigureSpots;

	// T007: after each daily update (the store's OnChanged), monsters the store brings back return to their spots.
	UFUNCTION()
	void RespawnMonsters();

	// T008 ambush: one ordinary creature of Model, feet at WorldFeet, facing WorldYaw. It is not in FigureSpots,
	// so RespawnMonsters ignores it and a level reload removes it. Returns nullptr if it could not be made.
	ADDSceneCreature* SpawnAmbushCreature(const FString& Model, const FVector& WorldFeet, float WorldYaw, const FString& UniqueId);

	// T008 gods act (place_enemy): keeps one creature per placed god at its node on the active hero's floor. Runs at
	// level start (next tick) and at each daily update. Not a UFUNCTION: it is called from BeginPlay's timer and RespawnMonsters.
	void SyncPlacedEnemies();
};
