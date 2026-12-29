// T006: the doorway between town and dungeon, and the arrival spawn points it lands on.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DDSceneDoorway.generated.h"

class UBoxComponent;
class UPrimitiveComponent;
struct FHitResult;

// Named arrival point. The player is placed here when they arrive in a level.
UCLASS()
class ADDSceneSpawn : public AActor
{
	GENERATED_BODY()

public:
	ADDSceneSpawn();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Scene")
	FString SpawnId;
};

// Walking into this box fades out, carries progress, and opens the other level.
UCLASS()
class ADDSceneDoorway : public AActor
{
	GENERATED_BODY()

public:
	ADDSceneDoorway();

	// "town" or "dungeon".
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Scene")
	FString ToMap;

	UPROPERTY(VisibleAnywhere, Category = "Scene")
	TObjectPtr<UBoxComponent> Trigger;

	virtual void BeginPlay() override;

protected:
	UFUNCTION()
	void OnTriggerBegin(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);

private:
	void OpenOtherLevel();

	bool bLeaving = false;
	FTimerHandle LeaveTimer;
};
