#include "dd/ddfloor_floors.h"
#include "dd/ddfloor_visibility.h"
#include "dd/ddfloor_stone.h"

#include "Engine/World.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"

namespace
{
	// Reference PieceZ grows every ceiling box by 2 on every side (DDDemoDirector.cpp lines 969-978, ExpandBy(2)).
	constexpr double CeilingGrow = 2.0;

	constexpr uint32 FloorSalt = 1;

	// Spawns one stone box owned by Owner and attached to it, so GetAttachedActors on Owner sees it.
	// Rect is relative to the owner origin. Floors get worn-stone colour and the shell hide id. Ceilings keep
	// the base material colour, never take a hide id (ceilings stay drawn, CD-97), and block collision.
	// Returns false when the box could not be made.
	bool DDSpawnBox(UWorld* World, AActor* Owner, const FVector& Origin, UStaticMesh* Mesh,
		UMaterialInterface* BaseMaterial, const FDDRect& Rect, double ZBottom, double ZTop, const FName& Tag, uint32 Salt, bool bCeiling)
	{
		const double CentreX = (Rect.MinX + Rect.MaxX) * 0.5;
		const double CentreY = (Rect.MinY + Rect.MaxY) * 0.5;
		const double CentreZ = (ZBottom + ZTop) * 0.5;
		const FVector Location = Origin + FVector(CentreX, CentreY, CentreZ);

		FActorSpawnParameters Params;
		Params.Owner = Owner;

		AStaticMeshActor* Piece = World->SpawnActor<AStaticMeshActor>(Location, FRotator::ZeroRotator, Params);
		if (!Piece)
		{
			return false;
		}

		UStaticMeshComponent* MeshComponent = Piece->GetStaticMeshComponent();
		if (!MeshComponent)
		{
			Piece->Destroy();
			return false;
		}

		MeshComponent->SetMobility(EComponentMobility::Movable);
		MeshComponent->SetStaticMesh(Mesh);
		if (bCeiling)
		{
			MeshComponent->SetCollisionProfileName(TEXT("BlockAll"));  // reference FlushRoom, DDDemoDirector.cpp line 999
		}

		if (BaseMaterial)
		{
			UMaterialInstanceDynamic* Dynamic = MeshComponent->CreateDynamicMaterialInstance(0, BaseMaterial);
			if (Dynamic && !bCeiling)
			{
				Dynamic->SetVectorParameterValue(TEXT("Color"),
					DDStone::WornStone(Location.X, Location.Y, Location.Z, Salt));
			}
		}

		// The cube mesh is 100 units on each side.
		Piece->SetActorScale3D(FVector(
			(Rect.MaxX - Rect.MinX) / 100.0,
			(Rect.MaxY - Rect.MinY) / 100.0,
			(ZTop - ZBottom) / 100.0));

		Piece->Tags.Add(Tag);
		if (!bCeiling)
		{
			DDHideShellPiece(Piece, Rect.HideId);  // hidden floors of hidden rooms and halls (ui-shell 1a, 2a)
		}

		if (Owner)
		{
			Piece->AttachToActor(Owner, FAttachmentTransformRules::KeepWorldTransform);
		}
		return true;
	}
}

bool DDSpawnFloorSlabs(UWorld* World, AActor* Owner, const TArray<FDDRect>& Floors, const TArray<FDDRect>& Ceilings)
{
	if (!World)
	{
		return false;
	}

	UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (!Mesh)
	{
		return false;
	}

	UMaterialInterface* BaseMaterial = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));

	const FVector Origin = Owner ? Owner->GetActorLocation() : FVector::ZeroVector;
	bool bAllSpawned = true;

	const FName FloorTag(TEXT("DDType:floor"));
	for (const FDDRect& Rect : Floors)
	{
		bAllSpawned &= DDSpawnBox(World, Owner, Origin, Mesh, BaseMaterial, Rect, SLAB_BOTTOM_Z, SLAB_TOP_Z, FloorTag, FloorSalt, false);
	}

	// Ceilings match the reference: the room rect grown by 2 in X and Y and by 2 at top and bottom (408..432).
	const FName CeilingTag(TEXT("DDType:ceiling"));
	for (const FDDRect& Source : Ceilings)
	{
		FDDRect Rect = Source;
		Rect.MinX -= CeilingGrow;
		Rect.MaxX += CeilingGrow;
		Rect.MinY -= CeilingGrow;
		Rect.MaxY += CeilingGrow;
		Rect.HideId = NAME_None;
		bAllSpawned &= DDSpawnBox(World, Owner, Origin, Mesh, BaseMaterial, Rect,
			CEIL_Z_BOTTOM - CeilingGrow, CEIL_Z_TOP + CeilingGrow, CeilingTag, 0, true);
	}
	return bAllSpawned;
}
