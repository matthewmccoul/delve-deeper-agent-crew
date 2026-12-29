// T004 door part B (PROPOSAL, NOT RUN - Unreal missing until the build runs).
#include "dd/ddfloor_doors.h"
#include "DDFloorDoor.h"

#include <cmath>

#include "Components/BoxComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"
#include "UObject/UObjectGlobals.h"
#include "dd/ddfloor_stone.h"

namespace
{
	constexpr double HalfThick = dd_doors::DOOR_THICKNESS * 0.5;  // 7.5, the door's walk-axis half size
	constexpr double HalfWide = dd_doors::DOOR_WIDTH * 0.5;       // 100, across the hall
	constexpr double Tall = dd_doors::DOOR_HEIGHT;                // 200
	// door_frame opening is 110 wide (1.10 m), centred in the 200 gap; its outer edge is 80 from centre.
	constexpr double OpeningHalf = 55.0;
	constexpr double JambOuterHalf = 80.0;
	constexpr double OpenAngle = 90.0;     // degrees the leaf swings
	constexpr double FillDepth = 20.0;     // half the frame's depth (40 cm)
	constexpr double OpeningTop = 210.0;   // height of the opening the leaf and frame sit in
	constexpr double WallUnit = 400.0;     // T006: the wall stone's UV unit (tiling 4 per 400 units)

	// Triangle soup for one mesh section. Every quad is emitted from both sides, so winding never matters.
	struct FDoorMesh
	{
		TArray<FVector> Verts;
		TArray<int32> Tris;
		TArray<FVector> Normals;
		TArray<FVector2D> UVs;
		TArray<FProcMeshTangent> Tangents;

		// T006: UVs are world distance / 400 along the quad's own edges (the wall stone's scale), and the
		// tangent runs along the first edge, so M_WallStone lines up with the hall walls.
		void AddQuad(const FVector P[4], const FVector& N)
		{
			const int32 Base = Verts.Num();
			const FVector T = (P[1] - P[0]).GetSafeNormal();
			const FVector B = (P[3] - P[0]).GetSafeNormal();
			for (int32 i = 0; i < 4; ++i)
			{
				const FVector D = P[i] - P[0];
				Verts.Add(P[i]);
				Normals.Add(N);
				UVs.Add(FVector2D(D.Dot(T) / WallUnit, D.Dot(B) / WallUnit));
				Tangents.Add(FProcMeshTangent(T, false));
			}
			Tris.Add(Base);
			Tris.Add(Base + 1);
			Tris.Add(Base + 2);
			Tris.Add(Base);
			Tris.Add(Base + 2);
			Tris.Add(Base + 3);
		}

		// Oriented box: centre C, unit axes A[0..2], half sizes H[0..2].
		void AddBox(const FVector& C, const FVector A[3], const double H[3])
		{
			for (int32 i = 0; i < 3; ++i)
			{
				const int32 j = (i + 1) % 3;
				const int32 k = (i + 2) % 3;
				for (int32 s = -1; s <= 1; s += 2)
				{
					const FVector N = A[i] * static_cast<double>(s);
					const FVector Fc = C + N * H[i];
					const FVector P[4] = {
						Fc - A[j] * H[j] - A[k] * H[k],
						Fc + A[j] * H[j] - A[k] * H[k],
						Fc + A[j] * H[j] + A[k] * H[k],
						Fc - A[j] * H[j] + A[k] * H[k],
					};
					AddQuad(P, N);
					const FVector R[4] = { P[3], P[2], P[1], P[0] };
					AddQuad(R, -N);
				}
			}
		}

		// Axis-aligned box from Min to Max (door local space: X walk axis, Y across, Z up).
		void AddAligned(const FVector& Min, const FVector& Max)
		{
			const FVector A[3] = { FVector::XAxisVector, FVector::YAxisVector, FVector::ZAxisVector };
			const FVector C = (Min + Max) * 0.5;
			const double H[3] = { (Max.X - Min.X) * 0.5, (Max.Y - Min.Y) * 0.5, (Max.Z - Min.Z) * 0.5 };
			AddBox(C, A, H);
		}
	};

	// Door model names (Content/T006/<name>/<name>/StaticMeshes/<name>).
	UStaticMesh* LoadDoorModel(const TCHAR* Name)
	{
		const FString Path = FString::Printf(TEXT("/Game/T006/%s/%s/StaticMeshes/%s.%s"), Name, Name, Name, Name);
		return LoadObject<UStaticMesh>(nullptr, *Path);
	}
}

ADDFloorDoor::ADDFloorDoor()
{
	PrimaryActorTick.bCanEverTick = true;

	USceneComponent* Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);

	// The frame and the stone infill stay fixed in the wall. The leaf hangs from the hinge at the opening's
	// left edge, and the collision box swings with it.
	Frame = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Frame"));
	Frame->SetupAttachment(Root);
	Frame->SetRelativeLocation(FVector(0.0, -OpeningHalf, 0.0));
	Frame->SetRelativeRotation(FRotator(0.0, 90.0, 0.0));

	WoodMesh = CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("WoodMesh"));
	WoodMesh->SetupAttachment(Root);
	WoodMesh->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);

	Hinge = CreateDefaultSubobject<USceneComponent>(TEXT("Hinge"));
	Hinge->SetupAttachment(Root);
	Hinge->SetRelativeLocation(FVector(0.0, -OpeningHalf, 0.0));

	// The leaf model runs along +X from its hinge edge; yaw 90 turns that to the hinge's +Y.
	Leaf = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Leaf"));
	Leaf->SetupAttachment(Hinge);
	Leaf->SetRelativeRotation(FRotator(0.0, 90.0, 0.0));
	Leaf->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	Blocker = CreateDefaultSubobject<UBoxComponent>(TEXT("Blocker"));
	Blocker->SetupAttachment(Hinge);
	// The 8 cm leaf (half-thickness 4), 110 long from the hinge, 210 tall.
	Blocker->SetBoxExtent(FVector(4.0, OpeningHalf, 105.0));
	Blocker->SetRelativeLocation(FVector(0.0, OpeningHalf, 105.0));
	Blocker->SetCollisionProfileName(TEXT("BlockAll"));
}

void ADDFloorDoor::Init(const FString& InId, dd_doors::EKind InKind)
{
	DoorId = InId;
	Kind = InKind;
	bRevealed = false;
	bUnlocked = false;
	bBroken = false;
	bForced = false;
	ShakeAge = -1.f;
	bTargetOpen = false;
	Progress = 0.f;

	// T006: the stone infill takes the hall wall material, M_WallStone, so it shows no pale strip. The plain
	// engine material with a colour is only a fallback if M_WallStone did not load.
	static UMaterialInterface* WallStone = LoadObject<UMaterialInterface>(
		nullptr, TEXT("/Game/T004/Wall/M_WallStone.M_WallStone"));
	if (WallStone)
	{
		WoodMesh->SetMaterial(0, WallStone);
		WoodMat = nullptr;
	}
	else
	{
		static UMaterialInterface* BaseMaterial = LoadObject<UMaterialInterface>(
			nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
		if (BaseMaterial)
		{
			WoodMat = WoodMesh->CreateDynamicMaterialInstance(0, BaseMaterial);
		}
	}

	BuildFill();
	Frame->SetStaticMesh(LoadDoorModel(TEXT("door_frame")));
	Frame->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	ApplyLeafModel();
	ApplyColours();
}

void ADDFloorDoor::BuildFill()
{
	// Solid stone beside the frame, from its outer edge out to the hall walls, up to the opening's top.
	FDoorMesh Fill;
	Fill.AddAligned(FVector(-FillDepth, -HalfWide, 0.0), FVector(FillDepth, -JambOuterHalf, OpeningTop));
	Fill.AddAligned(FVector(-FillDepth, JambOuterHalf, 0.0), FVector(FillDepth, HalfWide, OpeningTop));
	WoodMesh->CreateMeshSection(0, Fill.Verts, Fill.Tris, Fill.Normals, Fill.UVs,
		TArray<FColor>(), Fill.Tangents, true);
}

void ADDFloorDoor::ApplyLeafModel()
{
	// Secret until found, then plain; locked and stuck doors use their own leaf.
	const TCHAR* Name = TEXT("door_plain");
	if (Kind == dd_doors::EKind::Secret && !bRevealed)
	{
		Name = TEXT("door_secret");
	}
	else if (Kind == dd_doors::EKind::Locked)
	{
		Name = TEXT("door_locked");
	}
	else if (Kind == dd_doors::EKind::Stuck)
	{
		Name = TEXT("door_stuck");
	}

	UStaticMesh* Model = LoadDoorModel(Name);
	if (!Model)
	{
		UE_LOG(LogTemp, Warning, TEXT("DDFloorDoor: leaf model %s did not load"), Name);
	}
	Leaf->SetStaticMesh(Model);
}

void ADDFloorDoor::ApplyColours()
{
	// T006: the infill is M_WallStone (set in Init), so this only colours the fallback material. It never repaints the stone.
	if (WoodMat)
	{
		WoodMat->SetVectorParameterValue(TEXT("Color"), DDStone::Dungeon());
	}
}

bool ADDFloorDoor::ToggleDoor()
{
	// T006: a door forced open stays open for good.
	if (bForced)
	{
		return false;
	}
	switch (Kind)
	{
	case dd_doors::EKind::Secret:
		if (!bRevealed)
		{
			return false;
		}
		break;
	case dd_doors::EKind::Locked:
		if (!bUnlocked)
		{
			return false;
		}
		break;
	case dd_doors::EKind::Stuck:
		if (!bBroken)
		{
			return false;
		}
		break;
	default:
		break;
	}
	bTargetOpen = !bTargetOpen;
	return true;
}

void ADDFloorDoor::Reveal()
{
	if (Kind == dd_doors::EKind::Secret && !bRevealed)
	{
		bRevealed = true;
		ApplyLeafModel();
		ApplyColours();
	}
}

void ADDFloorDoor::OpenFromUnlock()
{
	if (Kind == dd_doors::EKind::Locked)
	{
		bUnlocked = true;
		bTargetOpen = true;
	}
}

void ADDFloorDoor::Break()
{
	if (Kind == dd_doors::EKind::Stuck)
	{
		bBroken = true;
		bTargetOpen = true;
	}
}

// T006: a forced door (the third blow on a door) opens and stays open for good.
void ADDFloorDoor::ForceOpen()
{
	Reveal();
	bUnlocked = true;
	bBroken = true;
	bRevealed = true;
	bTargetOpen = true;
	bForced = true;
}

// T006: a short leaf wobble for a blow that does not yet open the door (PROPOSAL: 3 degrees, 0.25 s).
void ADDFloorDoor::Shake()
{
	ShakeAge = 0.f;
}

FString ADDFloorDoor::GetInteractPrompt() const
{
	if (bForced)
	{
		return FString();
	}
	if (Kind == dd_doors::EKind::Secret && !bRevealed)
	{
		return FString();
	}
	if (Kind == dd_doors::EKind::Locked && !bUnlocked)
	{
		return TEXT("Locked");
	}
	if (Kind == dd_doors::EKind::Stuck && !bBroken)
	{
		return TEXT("stuck: it will not budge");
	}
	return bTargetOpen ? TEXT("E  Close door") : TEXT("E  Open door");
}

bool ADDFloorDoor::PawnInDoorway() const
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return false;
	}
	const FTransform& Xf = GetActorTransform();
	for (TActorIterator<APawn> It(World); It; ++It)
	{
		const FVector L = Xf.InverseTransformPosition(It->GetActorLocation());
		if (FMath::Abs(L.X) < HalfThick + 40.0 && FMath::Abs(L.Y) < HalfWide + 40.0 && L.Z > -40.0 && L.Z < Tall + 200.0)
		{
			return true;
		}
	}
	return false;
}

void ADDFloorDoor::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	// Opening always runs. Closing waits while a pawn stands in the opening.
	const float Dir = bTargetOpen ? 1.f : -1.f;
	const bool bHoldClose = Dir < 0.f && PawnInDoorway();
	if (Dir > 0.f && Progress <= 0.f)
	{
		// The leaf swings away from the pawn: to the far side of the door (-X when the pawn is on +X).
		if (UWorld* World = GetWorld())
		{
			const FTransform& Xf = GetActorTransform();
			for (TActorIterator<APawn> It(World); It; ++It)
			{
				SwingSign = Xf.InverseTransformPosition(It->GetActorLocation()).X >= 0.f ? 1.f : -1.f;
				break;
			}
		}
	}
	if (!bHoldClose && ((Dir > 0.f && Progress < 1.f) || (Dir < 0.f && Progress > 0.f)))
	{
		Progress = FMath::Clamp(Progress + Dir * DeltaSeconds / static_cast<float>(dd_doors::DOOR_SLIDE_SECONDS), 0.f, 1.f);
	}

	// Ease in and out over the swing.
	const float Eased = Progress * Progress * (3.f - 2.f * Progress);

	// T006: the shake swings the leaf 3 degrees out and back over a quarter second, on top of the swing.
	float ShakeYaw = 0.f;
	if (ShakeAge >= 0.f)
	{
		ShakeAge += DeltaSeconds;
		if (ShakeAge >= 0.25f)
		{
			ShakeAge = -1.f;
		}
		else
		{
			ShakeYaw = SwingSign * 3.f * FMath::Sin(PI * ShakeAge / 0.25f);
		}
	}
	Hinge->SetRelativeRotation(FRotator(0.0, SwingSign * static_cast<float>(OpenAngle) * Eased + ShakeYaw, 0.0));

	// The collision box is live unless the door is fully open.
	const bool bShut = Progress < 1.f;
	const bool bOn = Blocker->GetCollisionEnabled() != ECollisionEnabled::NoCollision;
	if (bOn != bShut)
	{
		Blocker->SetCollisionEnabled(bShut ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
	}
}

ADDFloorDoor* DDSpawnFloorDoor(UWorld* World, AActor* Owner, const FVector& Centre, bool bWalkAlongX,
                               const FString& Id, const FString& DoorType)
{
	if (!World)
	{
		return nullptr;
	}
	const FVector Location(Centre.X, Centre.Y, dd_doors::DOOR_FLOOR_TOP_Z);
	const FRotator Rotation(0.0, bWalkAlongX ? 0.0 : 90.0, 0.0);
	FActorSpawnParameters Params;
	Params.Owner = Owner;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	ADDFloorDoor* Door = World->SpawnActor<ADDFloorDoor>(ADDFloorDoor::StaticClass(), Location, Rotation, Params);
	if (!Door)
	{
		return nullptr;
	}
	Door->Init(Id, dd_doors::KindFromText(DoorType));
	Door->Tags.Add(FName(TEXT("DDType:door")));
	Door->Tags.Add(FName(*FString::Printf(TEXT("DDDoor:%s"), *DoorType)));
	Door->Tags.Add(FName(*FString::Printf(TEXT("DDId:%s"), *Id)));
	if (Owner)
	{
		Door->AttachToActor(Owner, FAttachmentTransformRules::KeepWorldTransform);
	}
	return Door;
}
