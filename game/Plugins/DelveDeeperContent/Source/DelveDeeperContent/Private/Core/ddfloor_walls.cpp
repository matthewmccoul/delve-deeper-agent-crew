// Wall spawner for the room-and-hall shell, rebuilt to follow the reference BuildWalls
// (reference DDDemoDirector.cpp lines 881-1169: Along, Piece/PieceZ, per-room side emits).
// Units: centimetres, world space. Each wall piece is one scaled cube tagged "DDType:wall", bottom
// SLAB_BOTTOM_Z (-10) and top WALL_TOP_Z (+410), full reference height. The 1/8th test walls are over.
// Walls are not hidden: the reference has no wall hiding (floors of hidden rooms are still hidden elsewhere).

#include "dd/ddfloor_walls.h"
#include "dd/ddfloor_stone.h"

#include "Engine/World.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"

namespace
{
	struct FDDSpawnContext
	{
		UWorld* World;
		AActor* Owner;
		UStaticMesh* Mesh;
		UMaterialInterface* Base;
		FVector Origin;
	};

	struct FDDOpening
	{
		double Lo;
		double Hi;
	};

	// Salt for the wall tints (T003 stone look, PROPOSAL).
	constexpr uint32 WallSalt = 3;

	// Reference Piece box is ExpandBy(2.f) on every side (DDDemoDirector.cpp line 976).
	constexpr double PieceGrow = 2.0;

	// Reference PieceZ skips a piece whose X or Y extent is under 1 (DDDemoDirector.cpp lines 969-971).
	constexpr double MinPieceExtent = 1.0;

	// Spawns one axis-aligned scaled cube attached to Owner. Bounds are in world space relative to the owner's
	// origin; the cube mesh is 100 units. Returns nullptr when the box could not be made.
	AStaticMeshActor* SpawnBox(const FDDSpawnContext& Ctx, double MinX, double MaxX, double MinY, double MaxY, double ZBottom, double ZTop, const FLinearColor& Colour)
	{
		const FVector Centre(
			Ctx.Origin.X + (MinX + MaxX) * 0.5,
			Ctx.Origin.Y + (MinY + MaxY) * 0.5,
			Ctx.Origin.Z + (ZBottom + ZTop) * 0.5);

		FActorSpawnParameters Params;
		Params.Owner = Ctx.Owner;

		AStaticMeshActor* Actor = Ctx.World->SpawnActor<AStaticMeshActor>(Centre, FRotator::ZeroRotator, Params);
		if (!Actor)
		{
			return nullptr;
		}

		UStaticMeshComponent* MeshComp = Actor->GetStaticMeshComponent();
		if (!MeshComp)
		{
			Actor->Destroy();
			return nullptr;
		}

		MeshComp->SetMobility(EComponentMobility::Movable);
		MeshComp->SetStaticMesh(Ctx.Mesh);

		if (Ctx.Base)
		{
			UMaterialInstanceDynamic* Dyn = MeshComp->CreateDynamicMaterialInstance(0, Ctx.Base);
			if (Dyn)
			{
				Dyn->SetVectorParameterValue(TEXT("Color"), Colour);
			}
		}

		Actor->SetActorScale3D(FVector((MaxX - MinX) / 100.0, (MaxY - MinY) / 100.0, (ZTop - ZBottom) / 100.0));

		if (Ctx.Owner)
		{
			Actor->AttachToActor(Ctx.Owner, FAttachmentTransformRules::KeepWorldTransform);
		}
		return Actor;
	}

	// Reference Along (DDDemoDirector.cpp, BuildWalls): emits the parts of [Lo, Hi] that no opening covers.
	// Open is sorted by Lo in place, as the reference does.
	template <typename TEmit>
	void Along(double Lo, double Hi, TArray<FDDOpening>& Open, TEmit Emit)
	{
		Open.Sort([](const FDDOpening& A, const FDDOpening& B)
		{
			return A.Lo < B.Lo;
		});

		double Cur = Lo;
		for (const FDDOpening& O : Open)
		{
			if (O.Lo > Cur)
			{
				Emit(Cur, FMath::Min(O.Lo, Hi));
			}
			Cur = FMath::Max(Cur, O.Hi);
		}
		if (Cur < Hi)
		{
			Emit(Cur, Hi);
		}
	}

	// Reference PieceZ with the reference's FlushRoom box: skipped when X or Y extent is under 1; otherwise one
	// box from WallBottom to WallTop, grown by PieceGrow. Tags: DDType:wall, DDWallSide:<side>, DDWallRoom:<room>.
	bool SpawnPiece(const FDDSpawnContext& Ctx, const FString& RoomLabel, int32 Side, double X0, double X1, double Y0, double Y1)
	{
		if (X1 - X0 < MinPieceExtent || Y1 - Y0 < MinPieceExtent)
		{
			return true;
		}

		const double MidZ = (SLAB_BOTTOM_Z + WALL_TOP_Z) * 0.5;
		const double WorldX = Ctx.Origin.X + (X0 + X1) * 0.5;
		const double WorldY = Ctx.Origin.Y + (Y0 + Y1) * 0.5;
		const double WorldZ = Ctx.Origin.Z + MidZ;
		const FLinearColor Colour = DDStone::WithMoss(DDStone::WornStone(WorldX, WorldY, WorldZ, WallSalt),
			WorldX, WorldY, WorldZ, WallSalt);

		AStaticMeshActor* Actor = SpawnBox(Ctx, X0 - PieceGrow, X1 + PieceGrow, Y0 - PieceGrow, Y1 + PieceGrow,
			SLAB_BOTTOM_Z - PieceGrow, WALL_TOP_Z + PieceGrow, Colour);
		if (!Actor)
		{
			return false;
		}

		Actor->Tags.Add(FName(TEXT("DDType:wall")));
		Actor->Tags.Add(FName(*FString::Printf(TEXT("DDWallSide:%d"), Side)));
		Actor->Tags.Add(FName(*RoomLabel));
		return true;
	}

	// T004 door part A: a lintel over one cut opening, from the door head (SLAB_TOP_Z + DOOR_HEIGHT = 210) up to
		// WALL_TOP_Z (410), spanning the opening [Lo, Hi] and grown by PieceGrow like the other wall pieces, so the
		// lintel runs 208..412 in Z. F0..F1 is the wall's thickness range on its face. Tags: DDType:wall, DDWallPart:lintel,
		// DDWallSide:<side>, DDWallRoom:<room>.
		bool SpawnLintel(const FDDSpawnContext& Ctx, const FString& RoomLabel, int32 Side, double Lo, double Hi, double F0, double F1)
		{
			const bool bAlongX = (Side == 0 || Side == 1);
			const double X0 = bAlongX ? Lo : F0;
			const double X1 = bAlongX ? Hi : F1;
			const double Y0 = bAlongX ? F0 : Lo;
			const double Y1 = bAlongX ? F1 : Hi;
			const double LintelBottomZ = SLAB_TOP_Z + DOOR_HEIGHT;

			const double WorldX = Ctx.Origin.X + (X0 + X1) * 0.5;
			const double WorldY = Ctx.Origin.Y + (Y0 + Y1) * 0.5;
			const double WorldZ = Ctx.Origin.Z + (LintelBottomZ + WALL_TOP_Z) * 0.5;
			const FLinearColor Colour = DDStone::WithMoss(DDStone::WornStone(WorldX, WorldY, WorldZ, WallSalt),
				WorldX, WorldY, WorldZ, WallSalt);

			AStaticMeshActor* Actor = SpawnBox(Ctx, X0 - PieceGrow, X1 + PieceGrow, Y0 - PieceGrow, Y1 + PieceGrow,
				LintelBottomZ - PieceGrow, WALL_TOP_Z + PieceGrow, Colour);
			if (!Actor)
			{
				return false;
			}

			Actor->Tags.Add(FName(TEXT("DDType:wall")));
			Actor->Tags.Add(FName(TEXT("DDWallPart:lintel")));
			Actor->Tags.Add(FName(*FString::Printf(TEXT("DDWallSide:%d"), Side)));
			Actor->Tags.Add(FName(*RoomLabel));
			return true;
		}

		// Gap G names face Side of room R: the face line is Span.MaxY (side 0), Span.MinY (side 1), Span.MaxX (side 2)
	// or Span.MinX (side 3); the along range must lie within the room face. Keeps rooms that share a face line apart.
	bool GapMatchesFace(const FDDRect& R, const FDDGap& G, int32 Side)
	{
		if (G.Side != Side)
		{
			return false;
		}

		switch (Side)
		{
		case 0:
			return R.MinY == G.Span.MaxY && G.Span.MinX >= R.MinX && G.Span.MaxX <= R.MaxX;
		case 1:
			return R.MaxY == G.Span.MinY && G.Span.MinX >= R.MinX && G.Span.MaxX <= R.MaxX;
		case 2:
			return R.MinX == G.Span.MaxX && G.Span.MinY >= R.MinY && G.Span.MaxY <= R.MaxY;
		default:
			return R.MaxX == G.Span.MinX && G.Span.MinY >= R.MinY && G.Span.MaxY <= R.MaxY;
		}
	}

	// Low and high edges of a gap along its wall: X for sides 0 and 1, Y for sides 2 and 3.
	double GapLo(const FDDGap& G, int32 Side)
	{
		return (Side == 0 || Side == 1) ? G.Span.MinX : G.Span.MinY;
	}

	double GapHi(const FDDGap& G, int32 Side)
	{
		return (Side == 0 || Side == 1) ? G.Span.MaxX : G.Span.MaxY;
	}

	bool SameRect(const FDDRect& A, const FDDRect& B)
	{
		return A.MinX == B.MinX && A.MaxX == B.MaxX && A.MinY == B.MinY && A.MaxY == B.MaxY;
	}

	// Reference per-room emits (DDDemoDirector.cpp lines 1116-1129). Open[Side] holds the openings on that face.
	// bSkipSide0 is set for town_entrance, whose -Y side the reference never builds (lines 1121-1126).
	bool BuildRoomWalls(const FDDSpawnContext& Ctx, const FDDRect& R, TArray<FDDOpening>* Open, bool bSkipSide0, const FString& RoomLabel)
	{
		const double T = WALL_THICKNESS;

			// T004 door part A: one lintel per cut opening on each face. Side 0 is skipped with the town entrance (bSkipSide0).
			// A lintel that fails to spawn is reported by SpawnBox's caller path; these calls do not change bOk.
			if (!bSkipSide0)
			{
				for (const FDDOpening& O : Open[0])
				{
					SpawnLintel(Ctx, RoomLabel, 0, O.Lo, O.Hi, R.MinY - T, R.MinY);
				}
			}
			for (const FDDOpening& O : Open[1])
			{
				SpawnLintel(Ctx, RoomLabel, 1, O.Lo, O.Hi, R.MaxY, R.MaxY + T);
			}
			for (const FDDOpening& O : Open[2])
			{
				SpawnLintel(Ctx, RoomLabel, 2, O.Lo, O.Hi, R.MinX - T, R.MinX);
			}
			for (const FDDOpening& O : Open[3])
			{
				SpawnLintel(Ctx, RoomLabel, 3, O.Lo, O.Hi, R.MaxX, R.MaxX + T);
			}
		bool bOk = true;

		if (!bSkipSide0)
		{
			Along(R.MinX - T, R.MaxX + T, Open[0], [&](double Lo, double Hi)
			{
				bOk &= SpawnPiece(Ctx, RoomLabel, 0, Lo, Hi, R.MinY - T, R.MinY);
			});
		}
		Along(R.MinX - T, R.MaxX + T, Open[1], [&](double Lo, double Hi)
		{
			bOk &= SpawnPiece(Ctx, RoomLabel, 1, Lo, Hi, R.MaxY, R.MaxY + T);
		});
		Along(R.MinY, R.MaxY, Open[2], [&](double Lo, double Hi)
		{
			bOk &= SpawnPiece(Ctx, RoomLabel, 2, R.MinX - T, R.MinX, Lo, Hi);
		});
		Along(R.MinY, R.MaxY, Open[3], [&](double Lo, double Hi)
		{
			bOk &= SpawnPiece(Ctx, RoomLabel, 3, R.MaxX, R.MaxX + T, Lo, Hi);
		});
		return bOk;
	}
}

// Returns true when every wall piece was spawned and attached to Owner. The reference wall builder builds no
// storeroom door (its storeroom door is a director-placed interactable), so none is built here.
// TownEntrance, when set, is the room whose -Y side is not built (reference rule).
bool DDSpawnWalls(UWorld* World, AActor* Owner, const TArray<FDDRect>& Rooms, const TArray<FDDGap>& Gaps, const FDDRect* TownEntrance)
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

	UMaterialInterface* Base = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));

	FDDSpawnContext Ctx;
	Ctx.World = World;
	Ctx.Owner = Owner;
	Ctx.Mesh = Mesh;
	Ctx.Base = Base;
	Ctx.Origin = Owner ? Owner->GetActorLocation() : FVector::ZeroVector;

	bool bOk = true;
	for (const FDDRect& R : Rooms)
	{
		TArray<FDDOpening> Open[4];
		for (int32 Side = 0; Side < 4; ++Side)
		{
			for (const FDDGap& G : Gaps)
			{
				if (GapMatchesFace(R, G, Side))
				{
					FDDOpening O;
					O.Lo = GapLo(G, Side);
					O.Hi = GapHi(G, Side);
					Open[Side].Add(O);
				}
			}
		}

		const bool bSkipSide0 = TownEntrance && SameRect(R, *TownEntrance);
		const FString RoomLabel = FString::Printf(TEXT("DDWallRoom:%d,%d"), FMath::RoundToInt(R.MinX), FMath::RoundToInt(R.MinY));
		bOk &= BuildRoomWalls(Ctx, R, Open, bSkipSide0, RoomLabel);
	}

	return bOk;
}
