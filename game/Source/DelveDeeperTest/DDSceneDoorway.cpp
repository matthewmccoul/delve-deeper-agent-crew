// T006: the doorway between town and dungeon, and the arrival spawn points it lands on.
#include "DDSceneDoorway.h"
#include "DDSceneCarry.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/BoxComponent.h"
#include "Components/SceneComponent.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"

namespace DDDoorwayLevels
{
	const TCHAR* TownLevel = TEXT("/Game/Maps/TownLevel");
	const TCHAR* DungeonLevel = TEXT("/Game/Maps/DemoLevel");
	constexpr float FadeOutSeconds = 0.5f;
	constexpr float HoldBeforeOpenSeconds = 0.6f;
}

ADDSceneSpawn::ADDSceneSpawn()
{
	PrimaryActorTick.bCanEverTick = false;
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
}

ADDSceneDoorway::ADDSceneDoorway()
{
	PrimaryActorTick.bCanEverTick = false;
	Trigger = CreateDefaultSubobject<UBoxComponent>(TEXT("Trigger"));
	SetRootComponent(Trigger);
	Trigger->SetBoxExtent(FVector(150.f, 60.f, 150.f));
	Trigger->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	Trigger->SetCollisionResponseToAllChannels(ECR_Ignore);
	Trigger->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
	Trigger->SetGenerateOverlapEvents(true);
	ToMap = TEXT("dungeon");
}

void ADDSceneDoorway::BeginPlay()
{
	Super::BeginPlay();
	Trigger->OnComponentBeginOverlap.AddDynamic(this, &ADDSceneDoorway::OnTriggerBegin);
}

void ADDSceneDoorway::OnTriggerBegin(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	if (bLeaving)
	{
		return;
	}
	APawn* Pawn = Cast<APawn>(OtherActor);
	if (!Pawn || !Pawn->IsPlayerControlled())
	{
		return;
	}

	UWorld* World = GetWorld();
	UDDSceneCarry* Carry = UDDSceneCarry::Get(World);
	if (!Carry)
	{
		UE_LOG(LogTemp, Error, TEXT("ADDSceneDoorway: no UDDSceneCarry subsystem; doorway ignored."));
		return;
	}

	bLeaving = true;
	const bool bToTown = ToMap.Equals(TEXT("town"), ESearchCase::IgnoreCase);
	if (bToTown)
	{
		// Leaving the dungeon: keep quest and puzzle progress for the next visit.
		Carry->StashDungeon(World);
		Carry->SetPendingSpawn(TEXT("from_dungeon"));
	}
	else
	{
		// T006: leaving town for the mine keeps the town figure's quest for the dungeon's Director.
			Carry->StashTown(World);
			Carry->SetPendingSpawn(TEXT("from_town"));
	}

	if (APlayerController* PC = UGameplayStatics::GetPlayerController(World, 0))
	{
		if (PC->PlayerCameraManager)
		{
			PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, DDDoorwayLevels::FadeOutSeconds, FLinearColor::Black, true, true);
		}
	}

	World->GetTimerManager().SetTimer(LeaveTimer, this, &ADDSceneDoorway::OpenOtherLevel, DDDoorwayLevels::HoldBeforeOpenSeconds, false);
	UE_LOG(LogTemp, Log, TEXT("ADDSceneDoorway: leaving to '%s'."), *ToMap);
}

void ADDSceneDoorway::OpenOtherLevel()
{
	const bool bToTown = ToMap.Equals(TEXT("town"), ESearchCase::IgnoreCase);
	UGameplayStatics::OpenLevel(this, FName(bToTown ? DDDoorwayLevels::TownLevel : DDDoorwayLevels::DungeonLevel));
}
