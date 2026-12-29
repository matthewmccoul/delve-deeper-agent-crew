// DDLoot.cpp
// T007 sw-loot. Gold and loot piles on the floor of "this place", as interactables.
//
// "This place" = the set of spot ids of the monster spots in this level (ADDSceneCreature actors stay
// in the level after death, hidden) plus the active character's spot when that character is in the
// dungeon. A pile belongs to this place when its SpotId is in that set.
// Piles are placed on the floor at their stored position, never inside a wall. When the nine candidate
// points near the stored position are all blocked, the pile is not shown (logged as a warning).

#include "DDLoot.h"

#include "DDAssets.h"
#include "DDGameStore.h"
#include "DDSceneCreature.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"

namespace
{
	const FName kGoldMesh(TEXT("loot_gold"));
	const FName kSackMesh(TEXT("loot_sack"));
	const TCHAR* kFallbackMesh = TEXT("/Engine/BasicShapes/Cube.Cube");
	constexpr float kFallbackScale = 0.2f;
	constexpr float kCandidateStep = 60.f;      // cm, offset tried when the stored spot is blocked
	constexpr float kTraceUp = 200.f;           // cm above the stored point where the floor trace starts
	constexpr float kTraceDown = 500.f;         // cm below the stored point where the floor trace ends
	constexpr float kClearHeight = 40.f;        // cm above the floor for the blocking test
	constexpr float kClearRadius = 20.f;        // cm, radius of the blocking test sphere

	// Finds a floor point near Center that is free of blocking geometry (walls, columns, props).
	// Tries Center first, then the eight compass offsets at kCandidateStep.
	bool FindFloorSpot(UWorld* World, const FVector& Center, FVector& OutSpot)
	{
		const float S = kCandidateStep;
		const FVector Offsets[] = {
			FVector::ZeroVector,
			FVector(S, 0.f, 0.f), FVector(-S, 0.f, 0.f),
			FVector(0.f, S, 0.f), FVector(0.f, -S, 0.f),
			FVector(S, S, 0.f), FVector(S, -S, 0.f),
			FVector(-S, S, 0.f), FVector(-S, -S, 0.f),
		};

		for (const FVector& Offset : Offsets)
		{
			const FVector Xy = Center + Offset;
			const FVector Top = Xy + FVector(0.f, 0.f, kTraceUp);
			const FVector Bottom = Xy - FVector(0.f, 0.f, kTraceDown);

			FHitResult Hit;
			FCollisionQueryParams Params(SCENE_QUERY_STAT(DDLootFloor), false);
			if (!World->LineTraceSingleByChannel(Hit, Top, Bottom, ECC_WorldStatic, Params))
			{
				continue; // no floor under this point
			}

			const FVector Floor = Hit.ImpactPoint;
			const FVector Test = Floor + FVector(0.f, 0.f, kClearHeight);
			if (World->OverlapBlockingTestByChannel(Test, FQuat::Identity, ECC_WorldStatic,
				FCollisionShape::MakeSphere(kClearRadius), Params))
			{
				continue; // a wall or other blocking geometry is in the way
			}

			OutSpot = Floor;
			return true;
		}
		return false;
	}
}

// ---------------------------------------------------------------------------
// ADDLootPile
// ---------------------------------------------------------------------------

ADDLootPile::ADDLootPile()
{
	PrimaryActorTick.bCanEverTick = false;

	Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Body"));
	// T008 D-HID-1: keep the inherited root (the base's Mesh) and hang Body on it; see DDSearch.cpp.
	Body->SetupAttachment(RootComponent);
	Body->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
}

void ADDLootPile::Init(const FDDGroundItem& Ground)
{
	GroundId = Ground.Id;
	bGoldOnly = Ground.Item.Id.IsNone() && Ground.Gold > 0;

	UStaticMesh* PileMesh = DDAssets::Mesh(bGoldOnly ? kGoldMesh : kSackMesh);
	if (PileMesh)
	{
		Body->SetStaticMesh(PileMesh);
		SetActorScale3D(FVector::OneVector);
	}
	else
	{
		// Stand-in until the Asset Curator's mesh is in the project: a small cube.
		Body->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, kFallbackMesh));
		SetActorScale3D(FVector(kFallbackScale));
	}
}

FString ADDLootPile::GetPrompt() const
{
	return bGoldOnly ? TEXT("Take the gold") : TEXT("Take what is here");
}

void ADDLootPile::Interact(bool bAlt)
{
	if (bAlt)
	{
		return; // no alternate action for a pile
	}

	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	if (!Store || GroundId.IsEmpty())
	{
		return;
	}

	// A full pack is reported by the store ("shop_pack_full") and the pile stays.
	// On success the store broadcasts OnChanged and the subsystem redraws, removing this pile.
	Store->PickUpGround(Store->GetActiveCharacterId(), GroundId);
}

void ADDLootPile::GetActions(TArray<FDDDemoActionEntry>& Out) const
{
	Out.Reset();
}

void ADDLootPile::RunAction(EDDDemoAction Action)
{
	// Piles have no actions of their own; E (Interact) takes the pile.
}

// ---------------------------------------------------------------------------
// UDDLootSubsystem
// ---------------------------------------------------------------------------

void UDDLootSubsystem::Deinitialize()
{
	if (UWorld* World = GetWorld())
	{
		if (UDDGameStore* Store = UDDGameStore::Get(World))
		{
			Store->OnChanged.RemoveDynamic(this, &UDDLootSubsystem::OnStoreChanged);
		}
	}
	Piles.Reset();
	Super::Deinitialize();
}

void UDDLootSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	if (UDDGameStore* Store = UDDGameStore::Get(&InWorld))
	{
		// Loading or a restore changes the piles; keep the level in step with the store.
		Store->OnChanged.AddUniqueDynamic(this, &UDDLootSubsystem::OnStoreChanged);
	}
	Redraw();
}

void UDDLootSubsystem::OnStoreChanged()
{
	Redraw();
}

void UDDLootSubsystem::Redraw()
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}

	for (ADDLootPile* Pile : Piles)
	{
		if (IsValid(Pile))
		{
			Pile->Destroy();
		}
	}
	Piles.Reset();

	UDDGameStore* Store = UDDGameStore::Get(World);
	if (!Store)
	{
		return;
	}

	// Every pile in the store, in town and in the dungeon (T007 sw-parts-build-2).
	const TArray<FDDGroundItem> All = Store->GroundAll();
	for (const FDDGroundItem& Ground : All)
	{
		if (Ground.Item.Id.IsNone() && Ground.Gold <= 0)
		{
			continue; // nothing in this pile
		}

		// A pile with no free place near its spot is put on its own spot, where it was left.
		FVector Where = Ground.Position;
		if (!FindFloorSpot(World, Ground.Position, Where))
		{
			UE_LOG(LogTemp, Log, TEXT("DDLoot: pile %s has no free place near %s; shown on its own spot."),
				*Ground.Id, *Ground.Position.ToString());
		}

		ADDLootPile* Pile = World->SpawnActor<ADDLootPile>(ADDLootPile::StaticClass(),
			FTransform(FRotator::ZeroRotator, Where));
		if (!Pile)
		{
			continue;
		}
		Pile->Init(Ground);
		Piles.Add(Pile);
	}
}

// ---------------------------------------------------------------------------
// DDLoot
// ---------------------------------------------------------------------------

void DDLoot::ShowPiles(UWorld* World)
{
	if (!World)
	{
		return;
	}
	if (UDDLootSubsystem* Subsystem = World->GetSubsystem<UDDLootSubsystem>())
	{
		Subsystem->Redraw();
	}
}
