// T006: carries quest and puzzle progress, and the pending arrival spawn, between the town and the dungeon level.
#include "DDSceneCarry.h"
#include "DDDemoDirector.h"
#include "DDDemoGameMode.h"
#include "DDGameStore.h"
#include "DDGameTypes.h"
#include "DDPuzzleComponent.h"
#include "DDQuestComponent.h"
#include "DDSceneDoorway.h"
#include "DDTownFigure.h"
#include "Camera/PlayerCameraManager.h"
#include "EngineUtils.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"

UDDSceneCarry* UDDSceneCarry::Get(const UWorld* World)
{
	if (!World)
	{
		return nullptr;
	}
	UGameInstance* GI = World->GetGameInstance();
	return GI ? GI->GetSubsystem<UDDSceneCarry>() : nullptr;
}

// T008 new-game: a new, loaded or restored game must not inherit the stash of the game that was running.
void UDDSceneCarry::ResetForNewGame()
{
	PendingSpawn.Empty();
	QuestText.Empty();
	PuzzleText.Empty();
	bHasStash = false;
}

// T007: the trip goes into the store: the destination place, the progress text, and an autosave right away.
// T008 level-game mend: returns false and writes nothing when this level does not belong to the running game.
static bool CarryTripToStore(UWorld* World, EDDPlace Destination, const FString& Quest, const FString* Puzzle)
{
    ADDDemoGameMode* Mode = Cast<ADDDemoGameMode>(UGameplayStatics::GetGameMode(World));
    if (!Mode || !Mode->MayWriteRunningGame(TEXT("stash")))
    {
        return false;
    }
    UDDGameStore* Store = UDDGameStore::Get(World);
    if (!Store || !Store->HasGame())
    {
        return true;
    }
    Store->SetQuestText(Quest);
    if (Puzzle)
    {
        Store->SetPuzzleText(*Puzzle);
    }
    const FString Id = Store->GetActiveCharacterId();
    FDDCharacter Hero;
    if (Store->GetCharacter(Id, Hero))
    {
        Store->MoveCharacter(Id, Destination, Hero.SpotId, Hero.Position, Hero.Yaw);
    }
    Store->AutosaveNow();
    return true;
}

bool UDDSceneCarry::StashDungeon(UWorld* World)
{
	ADDDemoDirector* Director = nullptr;
	for (TActorIterator<ADDDemoDirector> It(World); It; ++It)
	{
		Director = *It;
		break;
	}
	if (!Director)
	{
		UE_LOG(LogTemp, Error, TEXT("UDDSceneCarry: no ADDDemoDirector in this level; progress not stashed."));
		return false;
	}

	UDDQuestComponent* Quest = Director->FindComponentByClass<UDDQuestComponent>();
	UDDPuzzleComponent* Puzzle = Director->FindComponentByClass<UDDPuzzleComponent>();
	const FString QuestOut = Quest ? Quest->SaveStateText() : FString();
	const FString PuzzleOut = Puzzle ? Puzzle->SaveStateText() : FString();
	if (!CarryTripToStore(World, EDDPlace::Town, QuestOut, &PuzzleOut))
	{
		return false;
	}
	QuestText = QuestOut;
	PuzzleText = PuzzleOut;
	bHasStash = true;
	UE_LOG(LogTemp, Log, TEXT("UDDSceneCarry: stashed quest (%d chars) and puzzle (%d chars)."), QuestText.Len(), PuzzleText.Len());
	return true;
}

bool UDDSceneCarry::RestoreDungeon(UWorld* World)
{
	// T007: a plain load has no stash in memory; the store holds the progress. With no Game there is nothing to carry.
	if (!bHasStash)
	{
		UDDGameStore* Store = UDDGameStore::Get(World);
		if (!Store || !Store->HasGame())
		{
			return true;
		}
		QuestText = Store->GetQuestText();
		PuzzleText = Store->GetPuzzleText();
		bHasStash = true;
	}

	ADDDemoDirector* Director = nullptr;
	for (TActorIterator<ADDDemoDirector> It(World); It; ++It)
	{
		Director = *It;
		break;
	}
	if (!Director)
	{
		UE_LOG(LogTemp, Error, TEXT("UDDSceneCarry: no ADDDemoDirector to restore progress into; stash kept."));
		return false;
	}

	FString Error;
	UDDQuestComponent* Quest = Director->FindComponentByClass<UDDQuestComponent>();
	if (Quest && !QuestText.IsEmpty() && !Quest->RestoreStateText(QuestText, Error))
	{
		UE_LOG(LogTemp, Error, TEXT("UDDSceneCarry: quest restore failed: %s"), *Error);
	}

	Error.Reset();
	UDDPuzzleComponent* Puzzle = Director->FindComponentByClass<UDDPuzzleComponent>();
	if (Puzzle && !PuzzleText.IsEmpty() && !Puzzle->LoadStateText(PuzzleText, Error))
	{
		UE_LOG(LogTemp, Error, TEXT("UDDSceneCarry: puzzle restore failed: %s"), *Error);
	}

	return true;
}

bool UDDSceneCarry::StashTown(UWorld* World)
{
	ADDTownFigure* Town = nullptr;
	for (TActorIterator<ADDTownFigure> It(World); It; ++It)
	{
		Town = *It;
		break;
	}
	if (!Town || !Town->GetQuest())
	{
		UE_LOG(LogTemp, Error, TEXT("UDDSceneCarry: no ADDTownFigure in this level; quest not stashed."));
		return false;
	}

	const FString QuestOut = Town->GetQuest()->SaveStateText();
	if (!CarryTripToStore(World, EDDPlace::Dungeon, QuestOut, nullptr))
	{
		return false;
	}
	QuestText = QuestOut;
	bHasStash = true;
	UE_LOG(LogTemp, Log, TEXT("UDDSceneCarry: stashed town quest (%d chars)."), QuestText.Len());
	return true;
}

bool UDDSceneCarry::RestoreTown(UWorld* World)
{
	if (QuestText.IsEmpty())
	{
		// T007: a plain load reads the quest from the store.
		UDDGameStore* Store = UDDGameStore::Get(World);
		if (Store && Store->HasGame())
		{
			QuestText = Store->GetQuestText();
		}
		if (QuestText.IsEmpty())
		{
			return true;
		}
	}

	ADDTownFigure* Town = nullptr;
	for (TActorIterator<ADDTownFigure> It(World); It; ++It)
	{
		Town = *It;
		break;
	}
	if (!Town || !Town->GetQuest())
	{
		UE_LOG(LogTemp, Error, TEXT("UDDSceneCarry: no ADDTownFigure to restore the quest into; stash kept."));
		return false;
	}

	FString Error;
	if (!Town->GetQuest()->RestoreStateText(QuestText, Error))
	{
		UE_LOG(LogTemp, Error, TEXT("UDDSceneCarry: town quest restore failed: %s"), *Error);
	}
	return true;
}

bool UDDSceneCarry::TryPlaceArrival(UWorld* World, const FString& Id)
{
	if (!World)
	{
		return false;
	}

	ADDSceneSpawn* Found = nullptr;
	for (TActorIterator<ADDSceneSpawn> It(World); It; ++It)
	{
		if (It->SpawnId == Id)
		{
			Found = *It;
			break;
		}
	}
	if (!Found)
	{
		UE_LOG(LogTemp, Warning, TEXT("UDDSceneCarry: no ADDSceneSpawn with id '%s' in this level."), *Id);
		return false;
	}

	APlayerController* PC = UGameplayStatics::GetPlayerController(World, 0);
	APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	if (!Pawn)
	{
		return false;
	}

	const FRotator Rot(0.f, Found->GetActorRotation().Yaw, 0.f);
	// Lifted 100 cm so the capsule drops onto the floor instead of starting inside it.
	Pawn->TeleportTo(Found->GetActorLocation() + FVector(0.f, 0.f, 100.f), Rot);
	PC->SetControlRotation(Rot);
	if (PC->PlayerCameraManager)
	{
		PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.f, FLinearColor::Black, false, false);
	}
	ClearPendingSpawn();
	UE_LOG(LogTemp, Log, TEXT("UDDSceneCarry: placed player at spawn '%s'."), *Id);
	return true;
}
