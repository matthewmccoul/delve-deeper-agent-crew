// T006: builds the scene from a placement file. Every piece is a plain box until its model exists.
#include "DDSceneLayout.h"

#include "Animation/AnimSequence.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Components/BoxComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/PrimitiveComponent.h"
#include "Components/SceneComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "DDMapLibrary.h"
#include "DDSceneDoor.h"
#include "DDSceneCreature.h"
#include "DDGameStore.h"
#include "DDDemoDirector.h"
#include "DDGodsAct.h"
#include "DDWatchers.h"
#include "EngineUtils.h"
#include "TimerManager.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "DDDragonJoker.h"
#include "DDTalker.h"
#include "DDTalk.h"
#include "DDRules.h"
#include "DDSceneDoorway.h"
#include "DDTorchBarrel.h"
#include "Dom/JsonObject.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Modules/ModuleManager.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "UObject/SoftObjectPath.h"

namespace DDLayout
{
	// Models live at /Game/T006/<model>/<model>.<model> (see Tests/t006_import.py).
	const TCHAR* ModelFolder = TEXT("/Game/T006");
	const TCHAR* CubePath = TEXT("/Engine/BasicShapes/Cube.Cube");
	constexpr float DoorHingeInset = -55.f;
	// Town lamps (T006 town final): warm light in every building, centre of the footprint, head height.
	constexpr float LampIntensity = 5000.f;
	constexpr float LampRadius = 1400.f;
	constexpr float LampHeight = 250.f;
	// Edge blocker defaults (layout pieces of kind "blocker" may override height and thickness).
	constexpr float BlockerHeight = 600.f;
	constexpr float BlockerThickness = 100.f;

	// Yaw is a real Unreal actor yaw: 0 front = +Y, 90 front = -X.
	FVector Front(float Yaw)
	{
		const float A = FMath::DegreesToRadians(Yaw);
		return FVector(-FMath::Sin(A), FMath::Cos(A), 0.f);
	}

	FVector Right(float Yaw)
	{
		const float A = FMath::DegreesToRadians(Yaw);
		return FVector(FMath::Cos(A), FMath::Sin(A), 0.f);
	}
}

namespace
{
	struct FPiece
	{
		FString Id;
		FString Model;
		FString Kind;
		FString To;
		FVector Pos = FVector::ZeroVector;
		FVector Size = FVector(100.f, 100.f, 100.f);
		float Yaw = 0.f;
		bool bSolid = false;
		bool bFloor = false;
		// Door opening centre from bld_doors.json: building axes before yaw (cm from the building centre). Absent = no door.
		bool bHasDoor = false;
		FVector Door = FVector::ZeroVector;
		// Ground drop: a tree or rock is moved onto the town ground by a line trace (layout "drop": true).
		bool bDrop = false;
		// Hobb's name: a text label above a figure (layout "name").
		FString Name;
		// Edge blocker (layout kind "blocker"): an open polyline of [x, y] points relative to pos (cm).
		TArray<FVector2D> Points;
		float Height = DDLayout::BlockerHeight;
		float Thickness = DDLayout::BlockerThickness;
		// Layout "scale" (1 when absent): applied to a piece's model in all three directions when it is placed.
		float Scale = 1.f;
	};

	bool ReadVec3(const TSharedPtr<FJsonObject>& Obj, const TCHAR* Field, FVector& Out)
	{
		const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
		if (!Obj->TryGetArrayField(Field, Arr) || !Arr || Arr->Num() < 3)
		{
			return false;
		}
		Out = FVector((*Arr)[0]->AsNumber(), (*Arr)[1]->AsNumber(), (*Arr)[2]->AsNumber());
		return true;
	}

	bool ParsePiece(const TSharedPtr<FJsonObject>& Obj, FPiece& P)
	{
		if (!Obj->TryGetStringField(TEXT("id"), P.Id))
		{
			return false;
		}
		Obj->TryGetStringField(TEXT("model"), P.Model);
		Obj->TryGetStringField(TEXT("kind"), P.Kind);
		Obj->TryGetStringField(TEXT("to"), P.To);
		double Yaw = 0.0;
		if (Obj->TryGetNumberField(TEXT("yaw"), Yaw))
		{
			P.Yaw = static_cast<float>(Yaw);
		}
		Obj->TryGetBoolField(TEXT("solid"), P.bSolid);
		Obj->TryGetBoolField(TEXT("floor"), P.bFloor);
		if (!ReadVec3(Obj, TEXT("pos"), P.Pos))
		{
			return false;
		}
		ReadVec3(Obj, TEXT("size"), P.Size);
		P.bHasDoor = ReadVec3(Obj, TEXT("door"), P.Door);
		Obj->TryGetBoolField(TEXT("drop"), P.bDrop);
		Obj->TryGetStringField(TEXT("name"), P.Name);
		double Num = 0.0;
		if (Obj->TryGetNumberField(TEXT("height"), Num))
		{
			P.Height = static_cast<float>(Num);
		}
		if (Obj->TryGetNumberField(TEXT("thickness"), Num))
		{
			P.Thickness = static_cast<float>(Num);
		}
		double Scale = 1.0;
		if (Obj->TryGetNumberField(TEXT("scale"), Scale))
		{
			P.Scale = static_cast<float>(Scale);
		}
		const TArray<TSharedPtr<FJsonValue>>* PointArr = nullptr;
		if (Obj->TryGetArrayField(TEXT("points"), PointArr) && PointArr)
		{
			for (const TSharedPtr<FJsonValue>& V : *PointArr)
			{
				const TArray<TSharedPtr<FJsonValue>>* Pair = nullptr;
				if (V.IsValid() && V->TryGetArray(Pair) && Pair && Pair->Num() >= 2)
				{
					P.Points.Add(FVector2D((*Pair)[0]->AsNumber(), (*Pair)[1]->AsNumber()));
				}
			}
		}
		return true;
	}

	// The importer (Tests/t006_import.py) writes each model to /Game/T006/<model>/<model>/StaticMeshes/<model>
	// or /Game/T006/<model>/<model>/SkeletalMeshes/<model>, so try both sub-folders.
	// The asset registry is asked first, so a missing path does not log "Failed to find object".
	UObject* LoadModel(const FString& Model)
	{
		if (Model.IsEmpty())
		{
			return nullptr;
		}
		FAssetRegistryModule& ARM = FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry"));
		const TCHAR* SubFolders[] = { TEXT("StaticMeshes"), TEXT("SkeletalMeshes") };
		for (const TCHAR* Sub : SubFolders)
		{
			const FString Path = FString::Printf(TEXT("%s/%s/%s/%s/%s.%s"), DDLayout::ModelFolder, *Model, *Model, Sub, *Model, *Model);
			const FSoftObjectPath ObjectPath(Path);
			if (!ARM.Get().GetAssetByObjectPath(ObjectPath).IsValid())
			{
				continue;
			}
			if (UObject* Found = ObjectPath.TryLoad())
			{
				return Found;
			}
		}
		return nullptr;
	}

	// A building is a set of part meshes (walls, roof, floor, ...) under /Game/T006/<model>/<model>/StaticMeshes/.
	// Every part keeps the building's own origin, so each part is placed at the building's position and yaw.
	void LoadBuildingParts(const FString& Model, TArray<UStaticMesh*>& Parts)
	{
		FAssetRegistryModule& ARM = FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry"));
		TArray<FAssetData> Assets;
		ARM.Get().GetAssetsByPath(FName(*FString::Printf(TEXT("%s/%s/%s/StaticMeshes"), DDLayout::ModelFolder, *Model, *Model)), Assets, false, false);
		for (const FAssetData& A : Assets)
		{
			if (UStaticMesh* Mesh = Cast<UStaticMesh>(A.GetAsset()))
			{
				Parts.Add(Mesh);
			}
		}
	}

	// The model's idle clip: the animation whose name contains "idle"; if none has that name,
	// the model's only clip (the importer writes one clip per rigged model).
	UAnimSequence* FindIdleClip(const FString& Model)
	{
		FAssetRegistryModule& ARM = FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry"));
		TArray<FAssetData> Assets;
		ARM.Get().GetAssetsByPath(FName(*FString::Printf(TEXT("%s/%s"), DDLayout::ModelFolder, *Model)), Assets, true, false);
		TArray<const FAssetData*> Clips;
		for (const FAssetData& A : Assets)
		{
			if (!A.IsInstanceOf(UAnimSequence::StaticClass()))
			{
				continue;
			}
			if (A.AssetName.ToString().Contains(TEXT("idle"), ESearchCase::IgnoreCase))
			{
				return Cast<UAnimSequence>(A.GetAsset());
			}
			Clips.Add(&A);
		}
		if (Clips.Num() == 1)
		{
			return Cast<UAnimSequence>(Clips[0]->GetAsset());
		}
		return nullptr;
	}

	void FinishComponent(AActor* Owner, USceneComponent* C, const FVector& Loc, float Yaw, const FVector& Scale, bool bCollide)
	{
		C->SetMobility(EComponentMobility::Movable);
		C->SetupAttachment(Owner->GetRootComponent());
		C->SetRelativeLocationAndRotation(Loc, FRotator(0.f, Yaw, 0.f));
		C->SetRelativeScale3D(Scale);
		if (UPrimitiveComponent* Prim = Cast<UPrimitiveComponent>(C))
		{
			Prim->SetCollisionEnabled(bCollide ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
		}
		C->RegisterComponent();
		Owner->AddInstanceComponent(C);
	}

	UStaticMeshComponent* AddStaticPart(AActor* Owner, UStaticMesh* Mesh, const FVector& Loc, float Yaw, const FVector& Scale, bool bCollide, const FLinearColor* Colour)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Owner);
		C->SetStaticMesh(Mesh);
		FinishComponent(Owner, C, Loc, Yaw, Scale, bCollide);
		if (Colour)
		{
			if (UMaterialInstanceDynamic* M = C->CreateAndSetMaterialInstanceDynamic(0))
			{
				M->SetVectorParameterValue(TEXT("Color"), *Colour);
			}
		}
		return C;
	}

	// Drops a point onto the town ground: one vertical line trace, against the ground component only.
	bool DropToGround(UPrimitiveComponent* Ground, const FVector& Pos, float& OutZ)
	{
		FHitResult Hit;
		const FVector Top(Pos.X, Pos.Y, 40000.f);
		const FVector Bottom(Pos.X, Pos.Y, -10000.f);
		const FCollisionQueryParams Params(SCENE_QUERY_STAT(DDLayoutDrop), true);
		if (!Ground->LineTraceComponent(Hit, Top, Bottom, Params))
		{
			return false;
		}
		OutZ = Hit.ImpactPoint.Z;
		return true;
	}

	// Warm lamp at the middle of a building, at head height inside the walls.
	void AddLamp(AActor* Owner, const FPiece& P)
	{
		UPointLightComponent* Lamp = NewObject<UPointLightComponent>(Owner);
		Lamp->SetIntensity(DDLayout::LampIntensity);
		Lamp->SetAttenuationRadius(DDLayout::LampRadius);
		Lamp->SetLightColor(FLinearColor(1.f, 0.78f, 0.5f));
		Lamp->SetCastShadows(false);
		FinishComponent(Owner, Lamp, P.Pos + FVector(0.f, 0.f, DDLayout::LampHeight), 0.f, FVector::OneVector, false);
	}

	// Name label above a figure. The text faces the figure's front (text front is local +X, so yaw + 90).
	// T006: T006 names: the label is 10 cm high and floats 10 cm above the head (Size.Z is head height); BeginPlay turns it to face the player.
	UTextRenderComponent* AddNameLabel(AActor* Owner, const FPiece& P)
	{
		UTextRenderComponent* Label = NewObject<UTextRenderComponent>(Owner);
		Label->SetText(FText::FromString(P.Name));
		Label->SetHorizontalAlignment(EHorizTextAligment::EHTA_Center);
		Label->SetWorldSize(10.f);
		FinishComponent(Owner, Label, P.Pos + FVector(0.f, 0.f, P.Size.Z + 10.f), P.Yaw + 90.f, FVector::OneVector, false);
		return Label;
	}

	// Invisible edge ring: one box per polyline segment, outer face on the line, blocks the player (Pawn channel) only.
	void AddBlockerRing(AActor* Owner, const FPiece& P)
	{
		const int32 N = P.Points.Num();
		for (int32 i = 0; i + 1 < N; ++i)
		{
			const FVector2D A = P.Points[i];
			const FVector2D B = P.Points[i + 1];
			const FVector2D Seg = B - A;
			const float Len = Seg.Size();
			if (Len < KINDA_SMALL_NUMBER)
			{
				continue;
			}
			const FVector2D Dir = Seg / Len;
			FVector2D Normal(-Dir.Y, Dir.X);
			const FVector2D Mid = (A + B) * 0.5f;
			// Inward means toward the layout origin, the town centre.
			if (FVector2D::DotProduct(Normal, -Mid) < 0.f)
			{
				Normal = -Normal;
			}
			const FVector Centre(P.Pos.X + Mid.X + Normal.X * P.Thickness * 0.5f, P.Pos.Y + Mid.Y + Normal.Y * P.Thickness * 0.5f, P.Pos.Z + P.Height * 0.5f);
			const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(Dir.Y, Dir.X));
			UBoxComponent* Wall = NewObject<UBoxComponent>(Owner);
			Wall->SetBoxExtent(FVector(Len * 0.5f, P.Thickness * 0.5f, P.Height * 0.5f));
			FinishComponent(Owner, Wall, Centre, Yaw, FVector::OneVector, true);
			Wall->SetCollisionResponseToAllChannels(ECR_Ignore);
			Wall->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
		}
	}

	// Bare figure: the skeletal mesh is a component of the layout, plays Idle only. Used for town people and as the fallback.
	USkeletalMeshComponent* AddBareFigure(AActor* Owner, USkeletalMesh* Mesh, const FString& Model, const FVector& Loc, float Yaw, bool bCollide)
	{
		USkeletalMeshComponent* C = NewObject<USkeletalMeshComponent>(Owner);
		C->SetSkeletalMesh(Mesh);
		FinishComponent(Owner, C, Loc, Yaw, FVector::OneVector, bCollide);
		C->SetAnimationMode(EAnimationMode::AnimationSingleNode);
		UAnimSequence* Idle = FindIdleClip(Model);
		if (Idle)
		{
			C->PlayAnimation(Idle, true);
		}
		UE_LOG(LogTemp, Log, TEXT("T006 figure %s: plays %s"), *Model, Idle ? *Idle->GetName() : TEXT("none"));
		return C;
	}

	// T006: how a dungeon creature moves. Speeds from moves.md (cm/s). Returns false for every other model.
	struct FCreatureSpec
	{
		float Speed = 0.f;
		bool bWander = true;
		float Lift = 0.f;
	};

	bool CreatureSpecFor(const FString& Model, const FString& Id, FCreatureSpec& Spec)
	{
		if (Model == TEXT("mon_1")) { Spec.Speed = 36.3f; return true; }
		if (Model == TEXT("mon_2")) { Spec.Speed = 26.0f; Spec.Lift = 0.9f; return true; }   // Lift: T006 point 4, Idle sat 0.9 cm into the floor
		if (Model == TEXT("mon_3")) { Spec.Speed = 40.f; return true; }
		if (Model == TEXT("bandit")) { Spec.Speed = 105.f; Spec.bWander = (Id != TEXT("fig_enc_bandit_toll_1")); return true; }
		if (Model == TEXT("bandit_boss")) { Spec.Speed = 0.f; Spec.bWander = false; return true; }
		return false;
	}

	// A clip of the model whose name contains Keyword (case-insensitive). No single-clip fallback.
	UAnimSequence* FindClip(const FString& Model, const TCHAR* Keyword)
	{
		FAssetRegistryModule& ARM = FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry"));
		TArray<FAssetData> Assets;
		ARM.Get().GetAssetsByPath(FName(*FString::Printf(TEXT("%s/%s"), DDLayout::ModelFolder, *Model)), Assets, true, false);
		for (const FAssetData& A : Assets)
		{
			if (A.IsInstanceOf(UAnimSequence::StaticClass()) && A.AssetName.ToString().Contains(Keyword, ESearchCase::IgnoreCase))
			{
				return Cast<UAnimSequence>(A.GetAsset());
			}
		}
		return nullptr;
	}

	FString TalkIdFor(const FString& Model);

		// T006: a dungeon creature gets its own ADDSceneCreature actor (wanders, plays Flavor). Other models stay bare.
	USkeletalMeshComponent* AddFigure(AActor* Owner, USkeletalMesh* Mesh, const FString& Model, const FString& Id, const FVector& Loc, float Yaw, bool bCollide)
	{
		const float CreatureHalfHeightCm = 90.f;   // matches the creature's capsule half height
		FCreatureSpec Spec;
		UWorld* World = Owner->GetWorld();
		if (!World || !CreatureSpecFor(Model, Id, Spec))
		{
			return AddBareFigure(Owner, Mesh, Model, Loc, Yaw, bCollide);
		}
		const FTransform OwnerXf = Owner->GetActorTransform();
		const FVector WorldFeet = OwnerXf.TransformPosition(Loc);
		const FRotator Rot(0.f, OwnerXf.Rotator().Yaw + Yaw, 0.f);
		// T007: a monster the store has recorded dead is not spawned; the caller skips its talker and label too.
		if (UDDGameStore* Store = UDDGameStore::Get(World))
		{
			if (Store->IsMonsterDead(FName(*Id)))
			{
				return nullptr;
			}
		}
		FActorSpawnParameters Params;
		Params.Owner = Owner;
		Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		ADDSceneCreature* Creature = World->SpawnActor<ADDSceneCreature>(ADDSceneCreature::StaticClass(), WorldFeet + FVector(0.f, 0.f, CreatureHalfHeightCm), Rot, Params);
		if (!Creature)
		{
			UE_LOG(LogTemp, Warning, TEXT("T006 creature %s: spawn failed, bare figure used"), *Model);
			return AddBareFigure(Owner, Mesh, Model, Loc + FVector(0.f, 0.f, Spec.Lift), Yaw, bCollide);
		}
		// T007: identity before Setup (a spot recorded dead is hidden there); fight clips after Setup.
		Creature->SetIdentity(FName(*Model), FName(*Id));
		Creature->Setup(Mesh, Model, Spec.bWander, Spec.Speed, FindIdleClip(Model), FindClip(Model, TEXT("walk")), FindClip(Model, TEXT("flavor")), Spec.Lift);
		Creature->SetFightClips(FindClip(Model, TEXT("attack")), FindClip(Model, TEXT("hurt")), FindClip(Model, TEXT("die")), FindClip(Model, TEXT("ready")));
			// T008 talk: an ordinary creature (not a bandit or a town person) gets a talker on its figure (E: talk).
			if (TalkIdFor(Model).IsEmpty())
			{
				if (USkeletalMeshComponent* CreatureFigure = Creature->GetFigureMesh())
				{
					FActorSpawnParameters TalkParams;
					TalkParams.Owner = Owner;
					TalkParams.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
					ADDTalker* Talker = World->SpawnActor<ADDTalker>(ADDTalker::StaticClass(), CreatureFigure->GetComponentLocation(), FRotator::ZeroRotator, TalkParams);
					if (Talker)
					{
						// The player reads the display name ("Cave crawler"), never the id (mon_1).
Talker->ConfigureMonster(DDTalk::GroupOf(Creature->GetMonsterId()), FDDRules::Get().Word(FName(*FString::Printf(TEXT("monsters.%s.name"), *Model))));
						Talker->AttachToComponent(CreatureFigure, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
					}
				}
			}
		return Creature->GetFigureMesh();
	}

	// T006 talk: the people in npc_dialogue.json. Town people by model; every bandit in the dungeon.
	FString TalkIdFor(const FString& Model)
	{
		if (Model == TEXT("bandit")) return TEXT("bandit");
		if (Model == TEXT("healer")) return TEXT("healer_npc");
		if (Model == TEXT("seer")) return TEXT("seer_npc");
		if (Model == TEXT("hobb") || Model == TEXT("shopkeeper") || Model == TEXT("innkeeper")) return Model;
		// T007 mend-4: the clerk behind the adventurers' hall desk speaks the hall_desk lines (npc_dialogue.json).
		if (Model == TEXT("clerk")) return TEXT("hall_desk");
		// T009 dragon: the dragon's jokes come from npc_dialogue.json (id dragon).
		if (Model == TEXT("dragon")) return TEXT("dragon");
		return FString();
	}

	// Spawns a talker and attaches it to the figure, so it follows the figure when the figure moves.
	void AddTalker(AActor* Owner, USkeletalMeshComponent* Figure, const FString& NpcId, int32 StartLine)
	{
		UWorld* World = Owner->GetWorld();
		if (!World || !Figure)
		{
			return;
		}
		// T009 dragon: the dragon gets the joker actor (jokes and fire), not a talker.
		if (NpcId == TEXT("dragon"))
		{
			FActorSpawnParameters Params;
			Params.Owner = Owner;
			ADDDragonJoker* Joker = World->SpawnActor<ADDDragonJoker>(ADDDragonJoker::StaticClass(), Figure->GetComponentLocation(), FRotator::ZeroRotator, Params);
			if (!Joker)
			{
				return;
			}
			if (!Joker->Configure(Figure, FindIdleClip(TEXT("dragon")), FindClip(TEXT("dragon"), TEXT("FireBreath"))))
			{
				Joker->Destroy();
				return;
			}
			Joker->AttachToComponent(Figure, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
			return;
		}
		FActorSpawnParameters Params;
		Params.Owner = Owner;
		ADDTalker* Talker = World->SpawnActor<ADDTalker>(ADDTalker::StaticClass(), Figure->GetComponentLocation(), FRotator::ZeroRotator, Params);
		if (!Talker)
		{
			return;
		}
		if (!Talker->Configure(NpcId, StartLine))
		{
			Talker->Destroy();
			return;
		}
		Talker->AttachToComponent(Figure, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
	}

	// The opening centre is P.Door in building axes (before yaw); the hinge sits 55 cm to one side of it,
	// so the 110 cm leaf closes the 110 cm opening. The leaf is door_town when it exists.
	void AddDoor(AActor* Owner, const FPiece& P, UStaticMesh* LeafMesh)
	{
		const FVector Opening = P.Pos + DDLayout::Right(P.Yaw) * P.Door.X + DDLayout::Front(P.Yaw) * P.Door.Y + FVector(0.f, 0.f, P.Door.Z);
		const FVector Hinge = Opening + DDLayout::Right(P.Yaw) * DDLayout::DoorHingeInset;
		const FTransform Xf(FRotator(0.f, P.Yaw, 0.f), Hinge);
		UWorld* World = Owner->GetWorld();
		// Deferred, so the leaf mesh is set before the door's BeginPlay runs.
		ADDSceneDoor* Door = World->SpawnActorDeferred<ADDSceneDoor>(ADDSceneDoor::StaticClass(), Xf, Owner, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
		if (!Door)
		{
			return;
		}
		if (LeafMesh)
		{
			Door->SetLeafMesh(LeafMesh);
		}
		Door->FinishSpawning(Xf);
	}

	void AddDoorway(AActor* Owner, const FPiece& P)
	{
		FActorSpawnParameters Params;
		Params.Owner = Owner;
		const FVector Centre = P.Pos + FVector(0.f, 0.f, P.Size.Z * 0.5f);
		ADDSceneDoorway* D = Owner->GetWorld()->SpawnActor<ADDSceneDoorway>(ADDSceneDoorway::StaticClass(), FTransform(FRotator(0.f, P.Yaw, 0.f), Centre), Params);
		if (D)
		{
			D->Trigger->SetBoxExtent(P.Size * 0.5f);
			D->ToMap = P.To;
		}
	}

	void AddSpawn(AActor* Owner, const FPiece& P)
	{
		FActorSpawnParameters Params;
		Params.Owner = Owner;
		ADDSceneSpawn* S = Owner->GetWorld()->SpawnActor<ADDSceneSpawn>(ADDSceneSpawn::StaticClass(), FTransform(FRotator(0.f, P.Yaw, 0.f), P.Pos), Params);
		if (S)
		{
			S->SpawnId = P.Id;
		}
	}

	// Torch barrel by the shopkeeper. A model stands on its pivot; the box stand-in is centred on its origin, so it is lifted by half its height.
	void AddTorchBarrel(AActor* Owner, const FPiece& P)
	{
		UStaticMesh* Model = Cast<UStaticMesh>(LoadModel(P.Model));
		FActorSpawnParameters Params;
		Params.Owner = Owner;
		const FVector Loc = Model ? P.Pos : P.Pos + FVector(0.f, 0.f, P.Size.Z * 0.5f);
		ADDTorchBarrel* Barrel = Owner->GetWorld()->SpawnActor<ADDTorchBarrel>(ADDTorchBarrel::StaticClass(), FTransform(FRotator(0.f, P.Yaw, 0.f), Loc), Params);
		if (Barrel)
		{
			Barrel->SetModel(Model, P.Size);
		}
	}
}

ADDSceneLayout::ADDSceneLayout()
{
	PrimaryActorTick.bCanEverTick = true;   // T006: name labels turn to face the player
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
}

// T006: each name label turns to face the player (flat, so it stays level).
void ADDSceneLayout::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const APawn* Player = UGameplayStatics::GetPlayerPawn(this, 0);
	if (!Player)
	{
		return;
	}
	for (const TWeakObjectPtr<UTextRenderComponent>& Weak : NameLabels)
	{
		UTextRenderComponent* Label = Weak.Get();
		if (!Label)
		{
			continue;
		}
		FVector ToPlayer = Player->GetActorLocation() - Label->GetComponentLocation();
		ToPlayer.Z = 0.f;
		if (ToPlayer.IsNearlyZero())
		{
			continue;
		}
		Label->SetWorldRotation(FRotator(0.f, FMath::RadiansToDegrees(FMath::Atan2(ToPlayer.Y, ToPlayer.X)), 0.f));
	}
}

// T007: after a daily update the store lists the monsters it brings back. Each returns to its own spot,
// unless a creature for that spot is already in the world.
void ADDSceneLayout::RespawnMonsters()
{
	SyncPlacedEnemies(); // T008 gods act: placed enemies follow the store's record too
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	if (!Store)
	{
		return;
	}
	int32 BanditTalkCount = 0; // T007: bandit talkers returning in this update are numbered from 0
	for (const FDDDeadMonster& Back : Store->GetLastRespawns())
	{
		bool bAlive = false;
		for (TActorIterator<ADDSceneCreature> It(GetWorld()); It; ++It)
		{
			if (It->GetSpotId() == Back.SpotId)
			{
				bAlive = true;
				break;
			}
		}
		const FDDFigureSpot* Spot = FigureSpots.Find(Back.SpotId);
		if (bAlive || !Spot)
		{
			continue;
		}
		USkeletalMesh* Skel = Cast<USkeletalMesh>(LoadModel(Spot->Model));
		if (!Skel)
		{
			UE_LOG(LogTemp, Warning, TEXT("T007 respawn %s: model missing"), *Spot->Model);
			continue;
		}
		USkeletalMeshComponent* FigureComp = AddFigure(this, Skel, Spot->Model, Back.SpotId.ToString(), Spot->Loc, Spot->Yaw, Spot->bCollide);
		if (!FigureComp)
		{
			continue;
		}
		// Same talker and name label as at level start (the same rules as the level-start spawn).
		const FString TalkId = TalkIdFor(Spot->Model);
		if (!TalkId.IsEmpty())
		{
			AddTalker(this, FigureComp, TalkId, TalkId == TEXT("bandit") ? BanditTalkCount++ : 0);
		}
		if (!Spot->Name.IsEmpty())
		{
			FPiece Piece;
			Piece.Name = Spot->Name;
			Piece.Pos = Spot->Loc;
			Piece.Size = Spot->Size;
			Piece.Yaw = Spot->Yaw;
			if (UTextRenderComponent* Label = AddNameLabel(this, Piece))
			{
				NameLabels.Add(Label);
			}
		}
	}
}

// T008 gods act (place_enemy). Each god's FDDWatcherState::PlacedNode says where its creature stands tonight.
// Spot id is placed_<god>_<node>. Keeps the right one, makes a missing one, and removes any placed creature that is
// no longer wanted (node changed, god no longer acts, hero not in the dungeon, or hero standing on that node).
// A killed placed creature is cleared in the store (ResolveMonsterKill), so it is not made again.
// If the hero stands on the node tonight, nothing is made there (no take-next yet: see report).
void ADDSceneLayout::SyncPlacedEnemies()
{
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	if (!Store)
	{
		return;
	}
	FDDCharacter Hero;
	if (!Store->GetCharacter(Store->GetActiveCharacterId(), Hero))
	{
		return;
	}
	ADDDemoDirector* Director = nullptr;
	for (TActorIterator<ADDDemoDirector> It(GetWorld()); It; ++It)
	{
		Director = *It;
		break;
	}
	if (!Director)
	{
		return; // no director yet; the next daily update or level start syncs again
	}
	APawn* Pawn = UGameplayStatics::GetPlayerPawn(GetWorld(), 0);
	const FVector HeroLoc = Pawn ? Pawn->GetActorLocation() : FVector::ZeroVector;
	// T008 sw-gods-act-3 (D-5): no hero-node skip here. The hero's own room is skipped once, on the night, in PickPlaceNode;
	// a placed creature that is already in the world stays while the hero stands in its room.
	const bool bDungeon = Hero.Place == EDDPlace::Dungeon;

	struct FWant
	{
		FString Id;
		FName God;
		FString Node;
	};
	static const FName Gods[] = { FName(TEXT("god_good")), FName(TEXT("god_neutral")), FName(TEXT("god_evil")) };
	TArray<FWant> Wanted;
	for (const FName& God : Gods)
	{
		FName Node = NAME_None;
		if (const FDDWatcherState* State = DDWatchers::FindState(Hero, God))
		{
			Node = State->PlacedNode;
		}
		if (Node.IsNone() || !bDungeon)
		{
			continue;
		}
		FWant W;
		W.God = God;
		W.Node = Node.ToString();
		W.Id = FString::Printf(TEXT("placed_%s_%s"), *God.ToString(), *W.Node);
		Wanted.Add(W);
	}

	// Remove placed creatures that are no longer wanted; keep the ones that are.
	TArray<FString> Kept;
	for (TActorIterator<ADDSceneCreature> It(GetWorld()); It; ++It)
	{
		const FString Id = It->GetSpotId().ToString();
		if (!Id.StartsWith(TEXT("placed_")))
		{
			continue;
		}
		bool bWanted = false;
		for (const FWant& W : Wanted)
		{
			bWanted = bWanted || W.Id == Id;
		}
		if (bWanted)
		{
			Kept.Add(Id);
		}
		else
		{
			It->Destroy();
		}
	}

	// Make the wanted ones that are not in the world yet, one creature of the god's kind at the node.
	for (const FWant& W : Wanted)
	{
		if (Kept.Contains(W.Id))
		{
			continue;
		}
		const FVector NodePoint = Director->NodeCenterFor(W.Node);
		const FVector ToHero = HeroLoc - NodePoint;
		const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(ToHero.Y, ToHero.X));
		SpawnAmbushCreature(DDGodsAct::MonsterForGod(W.God).ToString(), NodePoint, Yaw, W.Id);
		UE_LOG(LogTemp, Log, TEXT("DDEVENT god_act %s placed %s at %s"), *W.God.ToString(), *W.Id, *W.Node);
	}
}

// T008 ambush: spawns one creature through the same AddFigure path as the level-start figures, but outside FigureSpots.
ADDSceneCreature* ADDSceneLayout::SpawnAmbushCreature(const FString& Model, const FVector& WorldFeet, float WorldYaw, const FString& UniqueId)
{
	USkeletalMesh* Skel = Cast<USkeletalMesh>(LoadModel(Model));
	if (!Skel)
	{
		UE_LOG(LogTemp, Warning, TEXT("T008 ambush %s: model missing"), *Model);
		return nullptr;
	}
	const FTransform OwnerXf = GetActorTransform();
	const FVector Local = OwnerXf.InverseTransformPosition(WorldFeet);
	const float LocalYaw = WorldYaw - OwnerXf.Rotator().Yaw;
	USkeletalMeshComponent* FigureComp = AddFigure(this, Skel, Model, UniqueId, Local, LocalYaw, true);
	ADDSceneCreature* Creature = FigureComp ? Cast<ADDSceneCreature>(FigureComp->GetOwner()) : nullptr;
	if (!Creature)
	{
		UE_LOG(LogTemp, Warning, TEXT("T008 ambush %s: creature not made (dead record or spawn failure)"), *Model);
	}
	return Creature;
}

void ADDSceneLayout::BeginPlay()
{
	Super::BeginPlay();

	// T007: the daily update reports the monsters it brings back, so the layout can put them in their spots.
	if (UDDGameStore* Store = UDDGameStore::Get(GetWorld()))
	{
		Store->OnChanged.AddUniqueDynamic(this, &ADDSceneLayout::RespawnMonsters);
		GetWorld()->GetTimerManager().SetTimerForNextTick(this, &ADDSceneLayout::SyncPlacedEnemies);
	}

	FString Text;
	FString Error;
	if (!UDDMapLibrary::ReadDataFile(LayoutFile, Text, Error))
	{
		UE_LOG(LogTemp, Error, TEXT("ADDSceneLayout: cannot read %s: %s"), *LayoutFile, *Error);
		return;
	}

	TSharedPtr<FJsonObject> Root;
	TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(Text);
	if (!FJsonSerializer::Deserialize(Reader, Root) || !Root.IsValid())
	{
		UE_LOG(LogTemp, Error, TEXT("ADDSceneLayout: %s is not valid JSON"), *LayoutFile);
		return;
	}

	const TArray<TSharedPtr<FJsonValue>>* Items = nullptr;
	if (!Root->TryGetArrayField(TEXT("pieces"), Items) || !Items)
	{
		UE_LOG(LogTemp, Error, TEXT("ADDSceneLayout: %s has no pieces array"), *LayoutFile);
		return;
	}

	UStaticMesh* CubeMesh = LoadObject<UStaticMesh>(nullptr, DDLayout::CubePath);
	if (!CubeMesh)
	{
		UE_LOG(LogTemp, Error, TEXT("ADDSceneLayout: engine cube mesh missing"));
	}
	UStaticMesh* DoorMesh = Cast<UStaticMesh>(LoadModel(TEXT("door_town")));
	if (!DoorMesh)
	{
		UE_LOG(LogTemp, Warning, TEXT("ADDSceneLayout: door_town model missing; doors use the cube leaf"));
	}

	int32 Models = 0;
	int32 Buildings = 0;
	int32 BuildingParts = 0;
	int32 Boxes = 0;
	int32 Figures = 0;
	int32 Doors = 0;
	int32 Spawns = 0;
	int32 Doorways = 0;
	int32 Skipped = 0;
	int32 Lamps = 0;
	int32 TorchBarrels = 0;
	int32 BanditTalkCount = 0;
	int32 Blockers = 0;
	int32 Dropped = 0;
	int32 DropMissed = 0;
	UStaticMeshComponent* TerrainComp = nullptr;
	TArray<FString> BoxIds;

	for (const TSharedPtr<FJsonValue>& Item : *Items)
	{
		const TSharedPtr<FJsonObject>* ObjPtr = nullptr;
		FPiece P;
		if (!Item.IsValid() || !Item->TryGetObject(ObjPtr) || !ObjPtr || !ObjPtr->IsValid() || !ParsePiece(*ObjPtr, P))
		{
			++Skipped;
			continue;
		}

		if (P.Kind == TEXT("spawn"))
		{
			AddSpawn(this, P);
			++Spawns;
			continue;
		}
		if (P.Kind == TEXT("doorway"))
		{
			AddDoorway(this, P);
			++Doorways;
			continue;
		}
		if (P.Kind == TEXT("torch_barrel"))
		{
			AddTorchBarrel(this, P);
			++TorchBarrels;
			continue;
		}
		if (P.Kind == TEXT("blocker"))
		{
			AddBlockerRing(this, P);
			++Blockers;
			continue;
		}

		// Dungeon floor doors are placed by DDFloorMapActor (DDSpawnFloorDoor); skipping here avoids a second, solid copy.
		if (P.Kind == TEXT("door"))
		{
			continue;
		}

		const bool bCollide = P.bSolid || P.bFloor;
		bool bBuilt = false;

		// Buildings first: every part mesh of the building goes in at the building's position and yaw.
		if (P.Kind == TEXT("building"))
		{
			TArray<UStaticMesh*> Parts;
			LoadBuildingParts(P.Model, Parts);
			if (Parts.Num() > 0)
			{
				FBox Total(ForceInit);
				for (UStaticMesh* Part : Parts)
				{
					AddStaticPart(this, Part, P.Pos, P.Yaw, FVector(P.Scale), bCollide, nullptr);
					Total += Part->GetBoundingBox();
				}
				UE_LOG(LogTemp, Log, TEXT("T006 building %s: %d part meshes, bounds min %s max %s (building axes, cm)"),
					*P.Id, Parts.Num(), *Total.Min.ToString(), *Total.Max.ToString());
				bBuilt = true;
				++Buildings;
				BuildingParts += Parts.Num();
			}
		}

		if (!bBuilt)
		{
			UObject* Asset = LoadModel(P.Model);
				// T007 mend-4: a spot whose body asset is missing is reported, not dropped silently.
				if (!Asset)
				{
					UE_LOG(LogTemp, Warning, TEXT("DDSceneLayout: no model asset '%s' for spot '%s'; nothing placed"), *P.Model, *P.Id);
				}

			if (USkeletalMesh* Skel = Cast<USkeletalMesh>(Asset))
			{
				// T007: the spot is recorded before the spawn, so a monster that is dead at load still has its spot for respawn.
				FigureSpots.Add(FName(*P.Id), FDDFigureSpot{P.Model, P.Pos, P.Yaw, bCollide, P.Name, P.Size});
				USkeletalMeshComponent* FigureComp = AddFigure(this, Skel, P.Model, P.Id, P.Pos, P.Yaw, bCollide);
				if (FigureComp)
				{
					++Figures;
					// T006 talk: each person and each bandit gets a talker; bandits begin at different lines.
					const FString TalkId = TalkIdFor(P.Model);
					if (!TalkId.IsEmpty())
					{
						AddTalker(this, FigureComp, TalkId, TalkId == TEXT("bandit") ? BanditTalkCount++ : 0);
					}
					if (!P.Name.IsEmpty())
					{
						if (UTextRenderComponent* Label = AddNameLabel(this, P))
						{
							NameLabels.Add(Label);
						}
					}
				}
			}
			else if (UStaticMesh* Mesh = Cast<UStaticMesh>(Asset))
			{
				FVector Loc = P.Pos;
				if (P.bDrop && TerrainComp)
				{
					float GroundZ = 0.f;
					if (DropToGround(TerrainComp, P.Pos, GroundZ))
					{
						Loc.Z = GroundZ;
						++Dropped;
					}
					else
					{
						++DropMissed;
					}
				}
				UStaticMeshComponent* Placed = AddStaticPart(this, Mesh, Loc, P.Yaw, FVector(P.Scale), bCollide, nullptr);
					// T006 point 1: the piece id is the tag, so the director can hide one piece (HideLayoutPiece).
					if (Placed)
					{
						Placed->ComponentTags.Add(FName(*P.Id));
					}
				if (P.Id == TEXT("town_terrain"))
				{
					TerrainComp = Placed;
				}
				++Models;
			}
			else if (CubeMesh)
			{
				// Box stand-in until the model exists. Floor boxes put their top at pos.z.
				FLinearColor Colour(0.45f, 0.42f, 0.38f);
				if (P.Kind == TEXT("building"))
				{
					Colour = FLinearColor(0.45f, 0.28f, 0.15f);
				}
				else if (P.Kind == TEXT("figure"))
				{
					Colour = FLinearColor(0.8f, 0.15f, 0.1f);
				}
				else if (P.bFloor)
				{
					Colour = FLinearColor(0.35f, 0.45f, 0.25f);
				}
				const float HalfH = P.Size.Z * 0.5f;
				const FVector Centre = P.bFloor ? P.Pos - FVector(0.f, 0.f, HalfH) : P.Pos + FVector(0.f, 0.f, HalfH);
				AddStaticPart(this, CubeMesh, Centre, P.Yaw, P.Size / 100.f, bCollide, &Colour);
				BoxIds.Add(P.Id);
				++Boxes;
			}
		}

		if (P.Kind == TEXT("building"))
		{
			AddLamp(this, P);
			++Lamps;
		}
		if (P.Kind == TEXT("building") && P.bHasDoor)
		{
			AddDoor(this, P, DoorMesh);
			++Doors;
		}
	}

	UE_LOG(LogTemp, Log, TEXT("ADDSceneLayout %s: models %d, boxes %d, figures %d, doors %d, spawns %d, doorways %d, skipped %d"),
		*LayoutFile, Models, Boxes, Figures, Doors, Spawns, Doorways, Skipped);
	UE_LOG(LogTemp, Log, TEXT("ADDSceneLayout %s: buildings from part meshes %d (%d parts)"), *LayoutFile, Buildings, BuildingParts);
	UE_LOG(LogTemp, Log, TEXT("ADDSceneLayout %s: lamps %d, edge blockers %d, dropped to ground %d, drop misses %d"), *LayoutFile, Lamps, Blockers, Dropped, DropMissed);
	UE_LOG(LogTemp, Log, TEXT("ADDSceneLayout %s: torch barrels %d"), *LayoutFile, TorchBarrels);
	if (BoxIds.Num() > 0)
	{
		UE_LOG(LogTemp, Log, TEXT("ADDSceneLayout box stand-ins: %s"), *FString::Join(BoxIds, TEXT(" ")));
	}
}
