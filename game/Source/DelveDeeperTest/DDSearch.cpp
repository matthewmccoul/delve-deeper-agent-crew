// DDSearch.cpp - sw-doors (T007). See DDSearch.h. Status: STATIC, not compiled, not run.
#include "DDSearch.h"

#include "DDAssets.h"
#include "DDDemoDirector.h"
#include "DDFloorDoor.h"
#include "DDGameStore.h"
#include "DDRules.h"
#include "DDTraps.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "EngineUtils.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"

namespace
{
	// 4 m around the adventurer (the brief's search and notice radius).
	constexpr float kSearchReachCm = 400.f;
	// How often the notice check looks for a hidden place the adventurer has newly come near.
	constexpr float kNoticeCheckSeconds = 0.25f;
	// Glint: light intensity sways between base - swing and base + swing.
	constexpr float kGlowBase = 800.f;
	constexpr float kGlowSwing = 400.f;
	constexpr float kGlowRate = 3.f;
	// Plain cube used when the search_stone mesh is missing (scaled down to a small marker).
	constexpr float kFallbackScale = 0.2f;

	const FName kSearchStoneMesh(TEXT("search_stone"));
	// T007: the stone and the hole left behind once its contents are taken (effects.md, search_stone).
	const TCHAR* kStoneMeshPath = TEXT("/Game/T007/search_stone/search_stone/StaticMeshes/stone");
	const TCHAR* kHoleMeshPath = TEXT("/Game/T007/search_stone/search_stone/StaticMeshes/hole");
	const TCHAR* kFallbackMesh = TEXT("/Engine/BasicShapes/Cube.Cube");

	// Where the player's pawn stands. False when there is no pawn yet.
	bool PlayerSpot(const UWorld* World, FVector& OutSpot)
	{
		const APawn* Pawn = UGameplayStatics::GetPlayerPawn(World, 0);
		if (!Pawn)
		{
			return false;
		}
		OutSpot = Pawn->GetActorLocation();
		return true;
	}
}

// ---------------------------------------------------------------- namespace DDSearch

void DDSearch::RevealSecretDoor(UWorld* World, ADDFloorDoor* Door, const FString& Via)
{
	if (!World || !Door)
	{
		return;
	}
	ADDDemoDirector* Director = nullptr;
	for (TActorIterator<ADDDemoDirector> It(World); It; ++It)
	{
		Director = *It;
		break;
	}
	// E09 goes through the director: its FindSecretDoor reveals the room pieces and writes the log line.
	if (Door->GetDoorId() == TEXT("e09") && Director)
	{
		Director->FindSecretDoor(Via);
		return;
	}
	Door->Reveal();
	if (Director)
	{
		Director->AddMessage(TEXT("Log"), FDDRules::Get().Word(FName(TEXT("hidden_door_found"))));
	}
}

ADDFloorDoor* DDSearch::NearestSecretDoorInReach(UWorld* World)
{
	FVector Here = FVector::ZeroVector;
	if (!World || !PlayerSpot(World, Here))
	{
		return nullptr;
	}
	ADDFloorDoor* Best = nullptr;
	float BestDist = kSearchReachCm;
	for (TActorIterator<ADDFloorDoor> It(World); It; ++It)
	{
		ADDFloorDoor* Door = *It;
		if (!Door || Door->GetKind() != dd_doors::EKind::Secret || Door->IsRevealed())
		{
			continue;
		}
		const float Dist = FVector::Dist2D(Door->GetActorLocation(), Here);
		if (Dist <= BestDist)
		{
			Best = Door;
			BestDist = Dist;
		}
	}
	return Best;
}

void DDSearch::SearchHere(UWorld* World)
{
	if (!World)
	{
		return;
	}
	UDDGameStore* Store = UDDGameStore::Get(World);
	const FString CharacterId = Store ? Store->GetActiveCharacterId() : FString();

	// Each trap plate within 4 m gets one notice roll (T007 sw-parts-build-2).
	bool bFoundNow = DDTraps::RollSearch(World);

	// Each secret door within 4 m that is not yet revealed gets one roll with the store's search chance (T007).
	FVector Here = FVector::ZeroVector;
	if (Store && !CharacterId.IsEmpty() && PlayerSpot(World, Here))
	{
		for (TActorIterator<ADDFloorDoor> It(World); It; ++It)
		{
			ADDFloorDoor* Door = *It;
			if (!Door || Door->GetKind() != dd_doors::EKind::Secret || Door->IsRevealed())
			{
				continue;
			}
			if (FVector::Dist2D(Door->GetActorLocation(), Here) > kSearchReachCm)
			{
				continue;
			}
			if (Store->RollSecretDoor(CharacterId, Door->GetDoorId()))
			{
				bFoundNow = true;
				DDSearch::RevealSecretDoor(World, Door, TEXT("search"));
			}
		}
	}

	if (UDDSearchSubsystem* Sub = World->GetSubsystem<UDDSearchSubsystem>())
	{
		// bFoundNow: a trap or a secret door was found by this search; the hidden-place search reports nothing-found only if this is false.
		Sub->BeginSearch(bFoundNow);
	}
}

bool DDSearch::TakeStone(UWorld* World, const FString& SpotId)
{
	UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;
	if (!Store)
	{
		return false;
	}
	// TakeHidden gives the contents once. When the pack has no room it says shop_pack_full and the place stays untaken.
	Store->TakeHidden(Store->GetActiveCharacterId(), FName(*SpotId));
	// True when the stone is empty now (taken this time or before), so E removes it.
	return Store->IsHiddenTaken(SpotId);
}

// ---------------------------------------------------------------- ADDSearchStone

ADDSearchStone::ADDSearchStone()
{
	PrimaryActorTick.bCanEverTick = true;

	Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Body"));
	// T008 D-HID-1: keep the inherited root (the base's Mesh) and hang Body on it, so the actor's root is the one the
	// aim point and the actor location follow. SetRootComponent here left the base Mesh detached at the world origin.
	Body->SetupAttachment(RootComponent);
	// QueryOnly so the stone can be hit by a trace, but it does not block the adventurer's walk.
	Body->SetCollisionEnabled(ECollisionEnabled::QueryOnly);

	Glint = CreateDefaultSubobject<UPointLightComponent>(TEXT("Glint"));
	Glint->SetupAttachment(Body);
	Glint->SetRelativeLocation(FVector(0.f, 0.f, 60.f));
	Glint->SetIntensity(kGlowBase);
	Glint->SetLightColor(FLinearColor(1.f, 0.85f, 0.5f));
	Glint->SetAttenuationRadius(250.f);
	Glint->SetCastShadows(false);
}

void ADDSearchStone::Init(const FString& InSpotId, bool bInTaken)
{
	SpotId = InSpotId;
	bTaken = bInTaken;
	if (bTaken)
	{
		ShowHole();
		return;
	}

	// T007: the import writes the stone at this exact path; the search_stone id is the older lookup.
	UStaticMesh* StoneMesh = DDAssets::MeshAtPath(kStoneMeshPath);
	if (!StoneMesh)
	{
		StoneMesh = DDAssets::Mesh(kSearchStoneMesh);
	}
	if (StoneMesh)
	{
		Body->SetStaticMesh(StoneMesh);
	}
	else
	{
		// Mesh missing: plain cube, so the place still shows and can be taken.
		Body->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, kFallbackMesh));
		SetActorScale3D(FVector(kFallbackScale));
	}
}

FString ADDSearchStone::GetPrompt() const
{
	if (bTaken)
	{
		return FString();
	}
	return FDDRules::Get().Word(FName(TEXT("take_stone")));
}

void ADDSearchStone::Interact(bool bAlt)
{
	(void)bAlt;
	if (bTaken)
	{
		return;
	}
	// T007: once its contents are taken the stone becomes the hole, and stays in place.
	if (DDSearch::TakeStone(GetWorld(), SpotId))
	{
		ShowHole();
	}
}

void ADDSearchStone::ShowHole()
{
	bTaken = true;
	if (Glint)
	{
		Glint->SetVisibility(false);
	}
	UStaticMesh* Hole = DDAssets::MeshAtPath(kHoleMeshPath);
	if (!Hole)
	{
		UE_LOG(LogTemp, Warning, TEXT("T007 search hole mesh missing at %s"), kHoleMeshPath);
	}
	Body->SetStaticMesh(Hole);
}

void ADDSearchStone::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	Clock += DeltaSeconds;
	if (Glint)
	{
		Glint->SetIntensity(kGlowBase + kGlowSwing * FMath::Sin(Clock * kGlowRate));
	}
}

// ---------------------------------------------------------------- UDDSearchSubsystem

void UDDSearchSubsystem::Deinitialize()
{
	if (UWorld* World = GetWorld())
	{
		World->GetTimerManager().ClearTimer(SearchTimer);
		World->GetTimerManager().ClearTimer(NoticeTimer);
	}
	bSearching = false;
	Super::Deinitialize();
}

void UDDSearchSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);

	InWorld.GetTimerManager().SetTimer(
		NoticeTimer,
		FTimerDelegate::CreateUObject(this, &UDDSearchSubsystem::NoticeTick),
		kNoticeCheckSeconds,
		true);

	// Doors found on an earlier play stay revealed. E09 is left to the demo director (see ISSUES in the report).
	if (UDDGameStore* Store = UDDGameStore::Get(&InWorld))
	{
		for (TActorIterator<ADDFloorDoor> It(&InWorld); It; ++It)
		{
			ADDFloorDoor* Door = *It;
			if (Door && Door->GetKind() == dd_doors::EKind::Secret && !Door->IsRevealed()
				&& Door->GetDoorId() != TEXT("e09") && Store->IsSecretDoorFound(Door->GetDoorId()))
			{
				Door->Reveal();
			}
		}
	}

	SpawnFoundStones();
}

void UDDSearchSubsystem::BeginSearch(bool bFoundNow)
{
	if (bSearching)
	{
		// A trap or secret door found by this search still counts for the search in progress.
		bFoundThisSearch = bFoundThisSearch || bFoundNow;
		return;
	}
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}
	UDDGameStore* Store = UDDGameStore::Get(World);
	if (!Store || Store->GetActiveCharacterId().IsEmpty())
	{
		return;
	}
	if (!PlayerSpot(World, SearchOrigin))
	{
		return;
	}

	bSearching = true;
	bFoundThisSearch = bFoundNow;
	World->GetTimerManager().SetTimer(
		SearchTimer,
		FTimerDelegate::CreateUObject(this, &UDDSearchSubsystem::FinishSearch),
		FDDRules::Get().Tuning().SearchSeconds,
		false);
}

void UDDSearchSubsystem::FinishSearch()
{
	bSearching = false;

	UWorld* World = GetWorld();
	UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;
	if (!Store)
	{
		return;
	}
	const FString CharacterId = Store->GetActiveCharacterId();
	if (CharacterId.IsEmpty())
	{
		return;
	}

	// One roll per hidden place in range that is not yet found. SearchHidden marks a find and gives its XP; it pays nothing.
	bool bFound = bFoundThisSearch;
	bFoundThisSearch = false;
	for (const FDDHiddenSpot& Spot : FDDRules::Get().Hidden())
	{
		if (Store->IsHiddenFound(Spot.Id))
		{
			continue;
		}
		if (FVector::Dist2D(Spot.Position, SearchOrigin) > kSearchReachCm)
		{
			continue;
		}
		if (Store->SearchHidden(CharacterId, Spot.Id))
		{
			bFound = true;
			SpawnStone(Spot);
		}
	}

	// One line for the whole search, and only when nothing at all was found (no trap, door or hidden place).
	if (!bFound)
	{
		// T007 test aid: one DDEVENT line for an empty search. LogEvent is private to the store, so the line is written here.
		UE_LOG(LogTemp, Log, TEXT("DDEVENT %s %s"), TEXT("search"), *FString::Printf(TEXT("character=%s found=nothing"), *CharacterId));
		Store->SayLine(TEXT("found_nothing"));
	}
}

void UDDSearchSubsystem::NoticeTick()
{
	UWorld* World = GetWorld();
	UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;
	if (!Store)
	{
		return;
	}
	const FString CharacterId = Store->GetActiveCharacterId();
	FVector Here = FVector::ZeroVector;
	if (CharacterId.IsEmpty() || !PlayerSpot(World, Here))
	{
		return;
	}

	// The first time the adventurer comes within 4 m of a place: one quiet notice roll for that place.
	for (const FDDHiddenSpot& Spot : FDDRules::Get().Hidden())
	{
		if (Noticed.Contains(Spot.Id) || Store->IsHiddenFound(Spot.Id))
		{
			continue;
		}
		if (FVector::Dist2D(Spot.Position, Here) > kSearchReachCm)
		{
			continue;
		}
		Noticed.Add(Spot.Id);
		// T008: a notice that succeeds is a find, through the same store path as a search (mark, search_found XP once, its line); then the stone shows.
		if (Store->NoticeHidden(CharacterId, Spot.Id))
		{
			SpawnStone(Spot);
		}
	}
}

void UDDSearchSubsystem::SpawnFoundStones()
{
	UWorld* World = GetWorld();
	UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;
	if (!Store)
	{
		return;
	}
	// A found place keeps its stone until its contents are taken.
	for (const FDDHiddenSpot& Spot : FDDRules::Get().Hidden())
	{
		if (Store->IsHiddenFound(Spot.Id))
		{
			SpawnStone(Spot);
		}
	}
}

void UDDSearchSubsystem::SpawnStone(const FDDHiddenSpot& Spot)
{
	UWorld* World = GetWorld();
	if (!World || Spawned.Contains(Spot.Id))
	{
		return;
	}
	Spawned.Add(Spot.Id);

	const FTransform Where(FRotator(0.f, Spot.Yaw, 0.f), Spot.Position);
	ADDSearchStone* Stone = World->SpawnActor<ADDSearchStone>(ADDSearchStone::StaticClass(), Where);
	if (Stone)
	{
		// T007: a taken place comes back as its hole, not as a stone to take again.
		UDDGameStore* Store = UDDGameStore::Get(World);
		Stone->Init(Spot.Id, Store && Store->IsHiddenTaken(Spot.Id));
	}
}
