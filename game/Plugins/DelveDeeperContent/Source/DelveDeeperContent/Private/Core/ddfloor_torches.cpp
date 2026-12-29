#include "dd/ddfloor_torches.h"

#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Engine/PointLight.h"
#include "Engine/StaticMesh.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Math/RotationMatrix.h"
#include "Math/UnrealMathUtility.h"
#include "ProceduralMeshComponent.h"

namespace
{
	// Reference values, DDDemoDirector.cpp AddTorch (lines 1044-1097) and Pillars (lines 1131-1161).
	// Heights are z above the room floor; inward distances are from the inside face of the wall.
	constexpr double TorchEdgeClear = 25.0;          // reference lines 1138-1148
	// T004 r2: the torch's foot sits on the wall at the reference bracket apex height (reference line 1052, Up*172).
	// T004 simple-r2: this is now the height of the bottom of the wall plate, which stands on the wall face.
	constexpr double TorchBaseZ = 172.0;
	// T006 step 4: the torch is now the dark walnut torch_simple_r3 model at its real size (its units are centimetres; its
	// size is checked on the picture, not measured). Nothing is scaled. Its origin is the bottom centre of the wall
	// plate on the plate's back face, so the plate sits on the wall face with no gap. Model axes after import: X across the
	// wall, +Y out of the wall into the room, +Z up.
	// flame_socket (INTEGRATE.md: glTF 0.0, 0.632, 0.10 m; in the import x 0, out 10.0, up 63.2 cm; the socket is not
	// readable as an Unreal socket, so these values are the estimate to check on the picture).
	const FVector TorchFlameSocket(0.0, 10.0, 63.2);
	// T004 r4: the light moved off the stick. T004 simple-r2: the light now sits at the model's flame_socket (see SpawnTorch).
	// T004 cold-r1: dimmed from the reference 0.6 cd so the stone reads cold dark grey with deep shadow between torches.
	// T004 r3: dimmed again to 0.15 cd; in r2 the light made the stick and wall hot white (r2 ISSUE 3).
	// T004 r8: dimmer and tighter (M2: dim torch light against cold, dark stone, deep shadow). Was 0.15 cd and radius 800.
	// T004 r13: 0.35 cd so the shaft and bracket catch the flame's own warm light (veto: torches must be affected by light).
	// T006 round 2 (2026-12-23): at radius 500 the falloff is ~0.25 across a 700 room, so the room stayed black while the
	// stone next to a torch went hot. Radius 900 spreads the light across the room (about 0.9 of peak at 420 cm); the
	// intensity is cut so the stone by the torch is not hot. Was 35 cd at radius 500 (round 1), 0.6 (reference line 1089), 0.15 in r3.
	// T006 ceiling job (2026-12-23): 25 -> 14 cd. Door was bright orange (84 average), room 54, hall 30 on the straight pictures.
	constexpr float TorchLightIntensity = 14.0f;     // Candelas; Tick sets it to this x flicker every frame, so change it here, not live
	constexpr float TorchLightRadius = 900.0f;       // T006 round 2: was 500 (reference line 1092; r8 800; r13 500 kept deep shadow between torches)
	// T006 round 2: the specular highlight of a point light makes the cream spot on a wall; keep the diffuse light, cut the highlight.
	constexpr float TorchLightSpecularScale = 0.3f;
	// T004 cold-r1: near-neutral, barely warm, instead of the reference orange (1.0, 0.62, 0.22).
	// T004 r13: warm torch amber, so the light tints its own bracket and the stone near it (style guide: warm light against cold stone).
	// T006 ceiling job: redder, dim warm red-orange (was 0.50, 0.18), per the sw-light wish list.
	const FLinearColor TorchLightColour(1.0f, 0.34f, 0.12f);
	// T006 step 4: falloff exponent with inverse-squared falloff off (a lower value gives a softer, wider pool). Tune on the picture.
	constexpr float TorchLightFalloffExponent = 2.0f;    // was (0.82, 0.80, 0.78) in cold-r1; reference line 1087 orange (1.0, 0.62, 0.22)

	// T004 r3: the flame is a camera-facing quad showing one cell of the flipbook atlas (flame_note_r3.md: 6 x 5 cells,
	// 30 frames, 30 frames a second). Width and height are our choice (the curator suggested 25 x 35; PROPOSAL).
	constexpr float TorchFlameFps = 30.0f;
	constexpr int32 TorchFlameFrames = 30;
	constexpr int32 TorchFlameCols = 6;
	constexpr int32 TorchFlameRows = 5;
	constexpr double TorchFlameWidth = 20.7;         // cm (T006 step 4: was 18.0)
	constexpr double TorchFlameHeight = 27.6;        // cm (T006 step 4: was 24.0)
	constexpr double TorchFlameSink = 9.8;           // the flame's base sits this far below the socket (T006 step 4: 3.0 + 6.8)

	struct FTorchFace
	{
		// Sides 0 and 1 have their wall line along Y and run along X; sides 2 and 3 the reverse.
		bool bNormalY;
		double A0;
		double Len;
		double Line;
		double InwardSign;
	};

	struct FTorchOpening
	{
		double Lo;
		double Hi;
	};

	// T004 simple-r2: the imported parts, in import order. Each part keeps the mesh slots and materials it was imported
	// with; no material value is changed here. Names match the assets under /Game/Props/Torch/torch_simple_r2.
	const TCHAR* const TorchPartNames[] = {
		TEXT("wall_plate"), TEXT("arm"), TEXT("holder_cup"), TEXT("holder_soot"), TEXT("shaft"), TEXT("shaft_soot"),
		TEXT("head_band_1"), TEXT("head_band_2"), TEXT("head_band_3"), TEXT("head_band_4"), TEXT("head_band_5"), TEXT("head_soot") };
	constexpr int32 TorchPartCount = static_cast<int32>(UE_ARRAY_COUNT(TorchPartNames));

	// Root-space data for the flame. The flame's base point is the flame_socket sunk slightly into the head top.
	struct FTorchModel
	{
		FVector FlameOffset = FVector::ZeroVector;   // root-space base point of the flame quad
	};

	bool SameRect(const FDDRect& A, const FDDRect& B)
	{
		return A.MinX == B.MinX && A.MaxX == B.MaxX && A.MinY == B.MinY && A.MaxY == B.MaxY;
	}

	FTorchFace MakeFace(const FDDRect& Room, int32 Side)
	{
		FTorchFace Face;
		Face.bNormalY = (Side <= 1);
		if (Face.bNormalY)
		{
			Face.A0 = Room.MinX;
			Face.Len = Room.MaxX - Room.MinX;
			Face.Line = (Side == 0) ? Room.MinY : Room.MaxY;
		}
		else
		{
			Face.A0 = Room.MinY;
			Face.Len = Room.MaxY - Room.MinY;
			Face.Line = (Side == 2) ? Room.MinX : Room.MaxX;
		}
		Face.InwardSign = (Side == 0 || Side == 2) ? 1.0 : -1.0;
		return Face;
	}

	bool GapMatchesFace(const FDDRect& Room, int32 Side, const FDDRect& Span)
	{
		switch (Side)
		{
		case 0:
			return Room.MinY == Span.MaxY && Span.MinX >= Room.MinX && Span.MaxX <= Room.MaxX;
		case 1:
			return Room.MaxY == Span.MinY && Span.MinX >= Room.MinX && Span.MaxX <= Room.MaxX;
		case 2:
			return Room.MinX == Span.MaxX && Span.MinY >= Room.MinY && Span.MaxY <= Room.MaxY;
		case 3:
			return Room.MaxX == Span.MinX && Span.MinY >= Room.MinY && Span.MaxY <= Room.MaxY;
		default:
			return false;
		}
	}

	// Every opening on this face of the room. The reference has no torch hiding, so no hide id is read here.
	void CollectOpenings(const FDDRect& Room, int32 Side, const TArray<FDDGap>& Gaps, TArray<FTorchOpening>& Out)
	{
		Out.Reset();
		for (const FDDGap& Gap : Gaps)
		{
			if (Gap.Side != Side || !GapMatchesFace(Room, Side, Gap.Span))
			{
				continue;
			}
			FTorchOpening Opening;
			if (Side <= 1)
			{
				Opening.Lo = Gap.Span.MinX;
				Opening.Hi = Gap.Span.MaxX;
			}
			else
			{
				Opening.Lo = Gap.Span.MinY;
				Opening.Hi = Gap.Span.MaxY;
			}
			Out.Add(Opening);
		}
	}

	// Slide rule, as in the reference DDDemoDirector Pillars (lines 1138-1148): a torch within 25 of an opening
	// (edge to edge) is moved to 25 before the opening's low edge if it is at or below the opening's midpoint,
	// otherwise to 25 past its high edge; every opening is checked in turn, using the current position.
	// The torch is then kept only if it is clear of every opening and at least 25 from each end of the face.
	// Returns false when the torch is dropped.
	// Frac is the position along the face, 0 at the first end and 1 at the other (T006 step 4: a fraction, not a third).
	bool PlaceAlongFace(const FTorchFace& Face, double Frac, const TArray<FTorchOpening>& Openings, double& OutT)
	{
		double C = Face.A0 + Face.Len * Frac;

		for (const FTorchOpening& O : Openings)
		{
			if (C + TorchEdgeClear > O.Lo && C - TorchEdgeClear < O.Hi)
			{
				C = (C <= 0.5 * (O.Lo + O.Hi)) ? (O.Lo - TorchEdgeClear) : (O.Hi + TorchEdgeClear);
			}
		}

		bool bClear = (C - TorchEdgeClear >= Face.A0) && (C + TorchEdgeClear <= Face.A0 + Face.Len);
		for (const FTorchOpening& O : Openings)
		{
			if (C + TorchEdgeClear > O.Lo && C - TorchEdgeClear < O.Hi)
			{
				bClear = false;
			}
		}

		if (!bClear)
		{
			return false;
		}

		OutT = C;
		return true;
	}

	// A point on the wall face line at position T along the face, height Z above the floor.
	FVector FacePoint(const FVector& Origin, const FTorchFace& Face, double T, double Z)
	{
		if (Face.bNormalY)
		{
			return FVector(Origin.X + T, Origin.Y + Face.Line, Origin.Z + Z);
		}
		return FVector(Origin.X + Face.Line, Origin.Y + T, Origin.Z + Z);
	}

	// Distance into the room from the wall face. With Distance 1 this is the unit inward axis.
	FVector InwardOffset(const FTorchFace& Face, double Distance)
	{
		const double Step = Face.InwardSign * Distance;
		return Face.bNormalY ? FVector(0.0, Step, 0.0) : FVector(Step, 0.0, 0.0);
	}

	// One chosen torch spot: the room index, the wall side, and the position along that face.
	struct FTorchSpot
	{
		int32 Room;
		int32 Side;
		double T;
	};

	// The face choice for every lit torch (T006 step 4). DDSpawnTorches spawns these; DDFindHolderPlaces reads them to know
	// which faces already hold a lit torch. The entrance room's -Y side is never chosen.
	void ChooseTorchSpots(const TArray<FDDRect>& Rooms, const TArray<FDDGap>& Gaps, const FDDRect* TownEntrance, TArray<FTorchSpot>& Out)
	{
		Out.Reset();
		TArray<FTorchOpening> Openings;
		for (int32 RoomIndex = 0; RoomIndex < Rooms.Num(); ++RoomIndex)
		{
			const FDDRect& Room = Rooms[RoomIndex];
			const bool bEntranceRoom = TownEntrance && SameRect(Room, *TownEntrance);
			// Torch count (T006 step 4): a corridor square gets one torch, a big room (more than 1.5 times the 700 x 700 room
			// footprint) gets four, and any other room gets two. Each side gets at most one torch.
			const double RoomWidth = Room.MaxX - Room.MinX;
			const double RoomHeight = Room.MaxY - Room.MinY;
			const bool bCorridor = FMath::Min(RoomWidth, RoomHeight) < 500.0;
			const bool bBig = !bCorridor && (RoomWidth * RoomHeight > 1.5 * 700.0 * 700.0);
			const int32 Want = bCorridor ? 1 : (bBig ? 4 : 2);
			int32 Placed = 0;
			for (int32 Side = 0; Side < 4; ++Side)
			{
				if (bEntranceRoom && Side == 0)
				{
					continue;
				}
				const FTorchFace Face = MakeFace(Room, Side);
				CollectOpenings(Room, Side, Gaps, Openings);

				// The middle of the face first; a quarter in from either end if that spot is blocked. A corridor square's torch
				// goes only on a face with no opening, so it never sits beside a passage.
				if (Placed < Want && (!bCorridor || Openings.Num() == 0))
				{
					const double Fractions[3] = { 0.5, 0.25, 0.75 };
					for (const double Frac : Fractions)
					{
						double T = 0.0;
						if (!PlaceAlongFace(Face, Frac, Openings, T))
						{
							continue;
						}
						++Placed;
						FTorchSpot Spot;
						Spot.Room = RoomIndex;
						Spot.Side = Side;
						Spot.T = T;
						Out.Add(Spot);
						break;
					}
				}
			}
		}
	}

	// Makes a bare actor at Location with a scene component root, then attaches it to Owner with KeepWorldTransform.
	// The torch parts are children of that root, so their offsets are relative to Location.
	AActor* SpawnHolder(UWorld* World, const FVector& Location, const FActorSpawnParameters& Params)
	{
		AActor* Holder = World->SpawnActor<AActor>(Location, FRotator::ZeroRotator, Params);
		if (!Holder)
		{
			return nullptr;
		}
		USceneComponent* Root = NewObject<USceneComponent>(Holder, TEXT("TorchRoot"));
		if (!Root)
		{
			Holder->Destroy();
			return nullptr;
		}
		Holder->SetRootComponent(Root);
		Root->RegisterComponent();
		Holder->SetActorLocation(Location);   // SetRootComponent can reset the actor to the new root's origin; pin it again
		return Holder;
	}

	// T004 simple-r2: loads the 12 parts of the imported torch model. A missing part is logged and left out, so the
	// count check in DDSpawnTorches reports it.
	TArray<UStaticMesh*> LoadTorchParts()
	{
		TArray<UStaticMesh*> Meshes;
		for (const TCHAR* Name : TorchPartNames)
		{
			const FString Path = FString::Printf(TEXT("/Game/Props/Torch/torch_simple_r3/torch_simple_r3_PLACEHOLDER/StaticMeshes/%s.%s"), Name, Name);
			if (UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, *Path))
			{
				Meshes.Add(Mesh);
			}
			else
			{
				UE_LOG(LogTemp, Warning, TEXT("[DDTorch] missing torch part %s"), Name);
			}
		}
		UE_LOG(LogTemp, Display, TEXT("[DDTorch] simple-r3 parts %d of %d"), Meshes.Num(), TorchPartCount);
		return Meshes;
	}

	// The flame (T004 r3): a vertical quad in local XZ, base at the flame's origin, that the flicker turns to face the
	// player each frame. It shows one cell of the flipbook atlas through M_TorchFlame, through a dynamic instance that
	// is returned in OutMat (null if the material is missing). It sits at the flame_socket and casts no shadow.
	UProceduralMeshComponent* AddFlamePart(AActor* Holder, USceneComponent* Root, UMaterialInterface* FlameMaterial,
		const FTorchModel& Model, UMaterialInstanceDynamic*& OutMat)
	{
		OutMat = nullptr;
		UProceduralMeshComponent* Flame = NewObject<UProceduralMeshComponent>(Holder, TEXT("TorchFlame"));
		if (!Flame)
		{
			return nullptr;
		}
		const double HalfW = 0.5 * TorchFlameWidth;
		TArray<FVector> Verts;
		TArray<int32> Tris;
		TArray<FVector> Normals;
		TArray<FVector2D> UVs;
		// UV (0,0) is the top-left of the cell, so the picture is upright when the quad faces the player.
		Verts.Add(FVector(-HalfW, 0.0, TorchFlameHeight)); UVs.Add(FVector2D(0.0, 0.0));
		Verts.Add(FVector(HalfW, 0.0, TorchFlameHeight));  UVs.Add(FVector2D(1.0, 0.0));
		Verts.Add(FVector(HalfW, 0.0, 0.0));               UVs.Add(FVector2D(1.0, 1.0));
		Verts.Add(FVector(-HalfW, 0.0, 0.0));              UVs.Add(FVector2D(0.0, 1.0));
		for (int32 V = 0; V < 4; ++V)
		{
			Normals.Add(FVector(0.0, 1.0, 0.0));
		}
		Tris.Add(0); Tris.Add(1); Tris.Add(2);
		Tris.Add(0); Tris.Add(2); Tris.Add(3);

		Flame->SetupAttachment(Root);
		Flame->SetRelativeLocation(Model.FlameOffset);
		Flame->RegisterComponent();
		Flame->CreateMeshSection(0, Verts, Tris, Normals, UVs, TArray<FColor>(), TArray<FProcMeshTangent>(), false);
		Flame->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Flame->SetCastShadow(false);
		if (FlameMaterial)
		{
			OutMat = Flame->CreateDynamicMaterialInstance(0, FlameMaterial);
		}
		return Flame;
	}

	// Spawns one torch: the 12 parts of the imported torch model at real size, a flame quad at the flame_socket and a point
	// light at the same point. Torches adds 1 when the holder is made; Lights adds 1 when the light is made. Each torch adds
	// one record to Flicker. Returns true when every part and piece was spawned. Torches are never hidden.
	bool SpawnTorch(UWorld* World, const FVector& Origin, const FTorchFace& Face, double T, const TArray<UStaticMesh*>& Meshes,
		UMaterialInterface* FlameMaterial, const FTorchModel& Model, const FActorSpawnParameters& Params, int32& Torches,
		int32& Lights, TArray<FDDTorchFlicker>& Flicker)
	{
		bool bOk = true;
		const float Phase = static_cast<float>(Torches) * 1.37f;   // reference AddTorch: Phase = TorchCount * 1.37

		// The model's origin (bottom centre of the plate, on its back face) is placed on the wall face at TorchBaseZ.
		const FVector HolderLocation = FacePoint(Origin, Face, T, TorchBaseZ);
		AActor* Holder = SpawnHolder(World, HolderLocation, Params);
		if (!Holder)
		{
			return false;
		}
		++Torches;
		USceneComponent* Root = Holder->GetRootComponent();

		// Yaw only, so the torch stays upright: the model's +Y (out of the wall) turns to point into the room from this face.
		const FVector Inward = InwardOffset(Face, 1.0);
		const double Yaw = FMath::RadiansToDegrees(FMath::Atan2(-Inward.X, Inward.Y));
		Holder->SetActorRotation(FRotator(0.0, Yaw, 0.0));

		// Each imported part is a child of the root at the root's origin: the import already holds every part in the
		// model's own frame. Each keeps its imported slots and materials, and the default lighting channel lets the torch
		// light light them (T004 r12, r14b, simple-r2).
		for (UStaticMesh* Mesh : Meshes)
		{
			const FName PartName(*FString::Printf(TEXT("Torch_%s"), *Mesh->GetName()));
			UStaticMeshComponent* Part = NewObject<UStaticMeshComponent>(Holder, PartName);
			Part->SetupAttachment(Root);
			Part->SetStaticMesh(Mesh);
			Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Part->RegisterComponent();
		}
		bOk = (Meshes.Num() == TorchPartCount);

		UMaterialInstanceDynamic* FlameMat = nullptr;
		UProceduralMeshComponent* FlameComp = AddFlamePart(Holder, Root, FlameMaterial, Model, FlameMat);
		if (!FlameComp || !FlameMat)
		{
			bOk = false;
		}
		if (FlameMat)
		{
			FlameMat->SetScalarParameterValue(TEXT("FlameGain"), 1.1f);   // T004 r7: softer than the material's 2.0
		}

		// Light (T004 simple-r2): the point light sits at the model's flame_socket: the wall face line at the socket's height
		// above the foot, and the socket's distance out from the wall. Intensity, colour and radius are the TorchLight*
		// constants above (r16: 0.35 candelas, warm orange, radius 500), no shadows.
		const FVector LightPoint = FacePoint(Origin, Face, T, TorchBaseZ + TorchFlameSocket.Z) + InwardOffset(Face, TorchFlameSocket.Y);
		UPointLightComponent* LightComp = nullptr;
		APointLight* Light = World->SpawnActor<APointLight>(LightPoint, FRotator::ZeroRotator, Params);
		if (Light)
		{
			LightComp = Cast<UPointLightComponent>(Light->GetLightComponent());
			if (LightComp)
			{
				LightComp->SetMobility(EComponentMobility::Movable);
				LightComp->IntensityUnits = ELightUnits::Candelas;
				LightComp->SetIntensity(TorchLightIntensity);
				LightComp->SetLightColor(TorchLightColour);
				LightComp->SetAttenuationRadius(TorchLightRadius);
					LightComp->SetSpecularScale(TorchLightSpecularScale);   // T006 round 2: no cream highlight on walls
				LightComp->SetCastShadows(false);
				// T006 step 4: no inverse-squared falloff; a softer exponent so the light falls away slowly from the torch.
				LightComp->SetUseInverseSquaredFalloff(false);
				LightComp->SetLightFalloffExponent(TorchLightFalloffExponent);
			}
			if (Params.Owner)
			{
				Light->AttachToActor(Params.Owner, FAttachmentTransformRules::KeepWorldTransform);
			}
			++Lights;
		}
		else
		{
			bOk = false;
		}

		// Keep the live parts for the per-frame flicker (reference FTorch).
		FDDTorchFlicker Record;
		Record.Light = LightComp;
		Record.Glow = FlameMat;
		USceneComponent* FlameScene = FlameComp;
		Record.GlowMesh = FlameScene;
		Record.BaseIntensity = TorchLightIntensity;
		Record.Phase = Phase;
		Flicker.Add(Record);

		// Holder and its parts are attached to the owner so the floor's ClearFloor removes them with the rest.
		if (Params.Owner)
		{
			Holder->AttachToActor(Params.Owner, FAttachmentTransformRules::KeepWorldTransform);
		}
		return bOk;
	}
}

// T006 hand torch: one flame and one dim light on any parent (the held torch). The flame is the same quad and material as
// SpawnTorch; the flame base sits at Offset from Parent and the light sits at the flame's socket height above it. The light
// is a child of Parent, so it moves with the hand. Call this once per Owner: the component names are fixed.
bool DDAttachTorchFire(AActor* Owner, USceneComponent* Parent, const FVector& Offset, FDDTorchFlicker& OutRecord)
{
	// Dim and short, so the hand lights its own area and does not turn the walls orange (SpawnTorch is 14 cd, radius 900).
	constexpr float HandTorchIntensity = 3.0f;    // Candelas; DDUpdateTorchFlicker multiplies this by its flicker each frame
	constexpr float HandTorchRadius = 350.0f;     // cm

	OutRecord = FDDTorchFlicker();
	if (!Owner || !Parent)
	{
		return false;
	}

	UMaterialInterface* FlameMaterial = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Materials/M_TorchFlame.M_TorchFlame"));
	FTorchModel Model;
	Model.FlameOffset = Offset;
	UMaterialInstanceDynamic* FlameMat = nullptr;
	UProceduralMeshComponent* FlameComp = AddFlamePart(Owner, Parent, FlameMaterial, Model, FlameMat);
	if (FlameMat)
	{
		FlameMat->SetScalarParameterValue(TEXT("FlameGain"), 1.1f);   // same as SpawnTorch
	}

	UPointLightComponent* LightComp = NewObject<UPointLightComponent>(Owner, TEXT("HandTorchLight"));
	if (LightComp)
	{
		LightComp->SetupAttachment(Parent);
		LightComp->SetRelativeLocation(Offset + FVector(0.0, 0.0, TorchFlameSink));   // the flame_socket height, as in SpawnTorch
		LightComp->SetMobility(EComponentMobility::Movable);
		LightComp->IntensityUnits = ELightUnits::Candelas;
		LightComp->SetIntensity(HandTorchIntensity);
		LightComp->SetLightColor(TorchLightColour);
		LightComp->SetAttenuationRadius(HandTorchRadius);
		LightComp->SetSpecularScale(TorchLightSpecularScale);
		LightComp->SetCastShadows(false);
		LightComp->SetUseInverseSquaredFalloff(false);
		LightComp->SetLightFalloffExponent(TorchLightFalloffExponent);
		LightComp->RegisterComponent();
	}

	USceneComponent* FlameScene = FlameComp;
	OutRecord.Light = LightComp;
	OutRecord.Glow = FlameMat;
	OutRecord.GlowMesh = FlameScene;
	OutRecord.BaseIntensity = HandTorchIntensity;
	OutRecord.Phase = 0.0f;
	return FlameComp != nullptr && FlameMat != nullptr && LightComp != nullptr;
}

// Spawns two torches per face of every room. The town entrance room's -Y side is not built (reference rule),
// so its torches on that side are not built either. Torches are never hidden and carry no tags.
bool DDSpawnTorches(UWorld* World, AActor* Owner, const TArray<FDDRect>& Rooms, const TArray<FDDGap>& Gaps,
	const FDDRect* TownEntrance, int32& OutTorches, int32& OutLights, TArray<FDDTorchFlicker>& OutFlicker)
{
	OutTorches = 0;
	OutLights = 0;
	OutFlicker.Reset();
	if (!World)
	{
		return false;
	}

	const FVector Origin = Owner ? Owner->GetActorLocation() : FVector::ZeroVector;

	// T004 simple-r2: the imported torch model (12 parts, real size) and our own flame material M_TorchFlame.
	const TArray<UStaticMesh*> Meshes = LoadTorchParts();
	UMaterialInterface* FlameMaterial = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Materials/M_TorchFlame.M_TorchFlame"));

	// The flame's base point: the flame_socket, sunk into the top of the head.
	FTorchModel Model;
	Model.FlameOffset = FVector(TorchFlameSocket.X, TorchFlameSocket.Y, TorchFlameSocket.Z - TorchFlameSink);
	// A missing part or material is reported through the return value; the torches are still placed.
	bool bOk = (Meshes.Num() == TorchPartCount) && (FlameMaterial != nullptr);

	FActorSpawnParameters Params;
	Params.Owner = Owner;

	TArray<FTorchSpot> Spots;
	ChooseTorchSpots(Rooms, Gaps, TownEntrance, Spots);
	for (const FTorchSpot& Spot : Spots)
	{
		const FTorchFace Face = MakeFace(Rooms[Spot.Room], Spot.Side);
		if (!SpawnTorch(World, Origin, Face, Spot.T, Meshes, FlameMaterial, Model, Params, OutTorches, OutLights, OutFlicker))
		{
			bOk = false;
		}
	}
	return bOk;
}

// T006 point 1: the empty holders. Dark rooms (corridor squares with no lit torch) get one place each, on a face with no
// opening if one fits, else on any face that fits. Lit rooms get one place on a face with no lit torch; if every face has
// one, a quarter of a lit face, at least 150 cm from its lit torch. Lit corridor squares get none. The list is cleared first.
bool DDFindHolderPlaces(const FVector& Origin, const TArray<FDDRect>& LitRooms, const TArray<FDDRect>& DarkRooms,
	const TArray<FDDGap>& Gaps, const FDDRect* TownEntrance, TArray<FDDTorchPlace>& Out)
{
	Out.Reset();
	const double Fractions[3] = { 0.5, 0.25, 0.75 };

	// Makes one place at T along Face: foot of the wall plate, yaw as SpawnTorch sets it, id from whole centimetres.
	auto AddPlace = [&Out, &Origin](const FTorchFace& Face, double T)
	{
		const FVector Loc = FacePoint(Origin, Face, T, TorchBaseZ);
		const FVector Inward = InwardOffset(Face, 1.0);
		FDDTorchPlace Place;
		Place.Location = Loc;
		Place.Yaw = (float)FMath::RadiansToDegrees(FMath::Atan2(-Inward.X, Inward.Y));
		Place.Id = FString::Printf(TEXT("h_%d_%d"), FMath::RoundToInt(Loc.X), FMath::RoundToInt(Loc.Y));
		Out.Add(Place);
	};

	// Dark rooms: a face with no opening first (pass 0), then any face that fits (pass 1).
	for (const FDDRect& Room : DarkRooms)
	{
		const bool bEntranceRoom = TownEntrance && SameRect(Room, *TownEntrance);
		bool bDone = false;
		for (int32 Pass = 0; Pass < 2 && !bDone; ++Pass)
		{
			for (int32 Side = 0; Side < 4 && !bDone; ++Side)
			{
				if (bEntranceRoom && Side == 0)
				{
					continue;
				}
				TArray<FTorchOpening> Openings;
				CollectOpenings(Room, Side, Gaps, Openings);
				if (Pass == 0 && Openings.Num() > 0)
				{
					continue;
				}
				const FTorchFace Face = MakeFace(Room, Side);
				for (const double Frac : Fractions)
				{
					double T = 0.0;
					if (PlaceAlongFace(Face, Frac, Openings, T))
					{
						AddPlace(Face, T);
						bDone = true;
						break;
					}
				}
			}
		}
	}

	// Lit rooms: the same face choice that DDSpawnTorches made for the lit torches.
	TArray<FTorchSpot> LitSpots;
	ChooseTorchSpots(LitRooms, Gaps, TownEntrance, LitSpots);
	for (int32 RoomIndex = 0; RoomIndex < LitRooms.Num(); ++RoomIndex)
	{
		const FDDRect& Room = LitRooms[RoomIndex];
		// A lit corridor square (narrower than 500 cm) gets no holder.
		if (FMath::Min(Room.MaxX - Room.MinX, Room.MaxY - Room.MinY) < 500.0)
		{
			continue;
		}
		const bool bEntranceRoom = TownEntrance && SameRect(Room, *TownEntrance);
		bool bHasLit[4] = { false, false, false, false };
		double LitT[4] = { 0.0, 0.0, 0.0, 0.0 };
		for (const FTorchSpot& Spot : LitSpots)
		{
			if (Spot.Room == RoomIndex)
			{
				bHasLit[Spot.Side] = true;
				LitT[Spot.Side] = Spot.T;
			}
		}

		bool bDone = false;
		// First choice: a face that got no lit torch.
		for (int32 Side = 0; Side < 4 && !bDone; ++Side)
		{
			if ((bEntranceRoom && Side == 0) || bHasLit[Side])
			{
				continue;
			}
			TArray<FTorchOpening> Openings;
			CollectOpenings(Room, Side, Gaps, Openings);
			const FTorchFace Face = MakeFace(Room, Side);
			for (const double Frac : Fractions)
			{
				double T = 0.0;
				if (PlaceAlongFace(Face, Frac, Openings, T))
				{
					AddPlace(Face, T);
					bDone = true;
					break;
				}
			}
		}

		// Every face has a lit torch: a quarter of a lit face, at least 150 cm from that face's lit torch.
		for (int32 Side = 0; Side < 4 && !bDone; ++Side)
		{
			if ((bEntranceRoom && Side == 0) || !bHasLit[Side])
			{
				continue;
			}
			TArray<FTorchOpening> Openings;
			CollectOpenings(Room, Side, Gaps, Openings);
			const FTorchFace Face = MakeFace(Room, Side);
			const double Quarters[2] = { 0.25, 0.75 };
			for (const double Frac : Quarters)
			{
				double T = 0.0;
				if (PlaceAlongFace(Face, Frac, Openings, T) && FMath::Abs(T - LitT[Side]) >= 150.0)
				{
					AddPlace(Face, T);
					bDone = true;
					break;
				}
			}
		}
	}
	return true;
}

// Reference FTorch update (DDDemoDirector.cpp lines 1460-1472): flicker F from two-plus-three sines, light intensity
// base*scale*F, glow Flicker scalar F*scale, and visibility from the on/off switch.
// T004 r3 adds, per flame: a yaw-only turn to face the player camera; the flipbook cell for the frame (30 a second, each
// torch starting at its own frame); and a small width and height wobble. In the editor there is no player camera, so the
// flames keep their last facing.
void DDUpdateTorchFlicker(TArray<FDDTorchFlicker>& Torches, float Clock, bool bOn, float Scale)
{
	UWorld* World = nullptr;
	for (const FDDTorchFlicker& T : Torches)
	{
		if (USceneComponent* FlameMesh = T.GlowMesh.Get())
		{
			World = FlameMesh->GetWorld();
			break;
		}
	}
	const APlayerCameraManager* Cam = World ? UGameplayStatics::GetPlayerCameraManager(World, 0) : nullptr;
	const FVector CamLoc = Cam ? Cam->GetCameraLocation() : FVector::ZeroVector;
	// T006 step 4: distance fade and cull. A torch is at full light up to TorchFadeStart, fades to none at TorchCullDistance,
	// and its light and flame are hidden beyond that. With no player camera (the editor) nothing is faded or culled.
	constexpr double TorchFadeStart = 600.0;         // cm
	constexpr double TorchCullDistance = 1400.0;     // cm

	for (const FDDTorchFlicker& T : Torches)
	{
		const float F = 1.0f
			+ 0.09f * FMath::Sin(Clock * 6.1f + T.Phase)
			+ 0.05f * FMath::Sin(Clock * 11.7f + T.Phase * 1.9f)
			+ 0.035f * FMath::Sin(Clock * 19.3f + T.Phase * 2.7f);
		float Fade = 1.0f;
		bool bInRange = true;
		if (Cam)
		{
			if (const USceneComponent* Anchor = T.GlowMesh.Get())
			{
				const double Dist = FVector::Dist(CamLoc, Anchor->GetComponentLocation());
				Fade = static_cast<float>(FMath::Clamp((TorchCullDistance - Dist) / (TorchCullDistance - TorchFadeStart), 0.0, 1.0));
				bInRange = Dist < TorchCullDistance;
			}
		}
		const bool bShow = bOn && bInRange;
		if (UPointLightComponent* Light = T.Light.Get())
		{
			Light->SetVisibility(bShow);
			Light->SetIntensity(T.BaseIntensity * Scale * F * Fade);
		}
		if (USceneComponent* FlameMesh = T.GlowMesh.Get())
		{
			FlameMesh->SetVisibility(bShow);
			if (Cam)
			{
				// Turn about the vertical axis so the quad's face points at the camera.
				const FVector D = CamLoc - FlameMesh->GetComponentLocation();
				const float Yaw = static_cast<float>(FMath::Atan2(-D.X, D.Y));
				FlameMesh->SetWorldRotation(FQuat(FVector::UpVector, Yaw));
			}
			const float Wobble = Clock * 5.2f + T.Phase;
			FlameMesh->SetRelativeScale3D(FVector(1.0 + 0.06 * FMath::Sin(Wobble), 1.0,
				1.0 + 0.08 * FMath::Sin(Clock * 5.2f + T.Phase * 1.3f + 1.0f)));
		}
		if (UMaterialInstanceDynamic* Glow = T.Glow.Get())
		{
			Glow->SetScalarParameterValue(TEXT("Flicker"), F * Scale);
			// Flipbook cell: frame = floor(Clock x 30) + the torch's own offset, modulo 30; col = frame mod 6; row = frame / 6.
			int32 Frame = (FMath::FloorToInt(Clock * TorchFlameFps) + FMath::FloorToInt(T.Phase * 4.0f)) % TorchFlameFrames;
			if (Frame < 0)
			{
				Frame += TorchFlameFrames;
			}
			const int32 Col = Frame % TorchFlameCols;
			const int32 Row = Frame / TorchFlameCols;
			Glow->SetVectorParameterValue(TEXT("FrameOffset"),
				FLinearColor(static_cast<float>(Col) / TorchFlameCols, static_cast<float>(Row) / TorchFlameRows, 0.0f, 0.0f));
		}
	}
}
