// DDTraps.cpp
// Version 3 | Task T008 | Author: development-software-engineer | Status: STATIC (build and picture run pending; see software_report_sw-trap-looks.md)
// Trap plates for kinds gust, pit and dart_volley (traps.json). Until noticed: a plain box. Noticed: the kind's floor model,
// plus a wall piece for darts and gust on the wall nearest the plate. Sprung pit: the broken pit. Disarmed: nothing shown.
// Inputs read: DDTraps.h (version 2), DDGameStore.h, DDGameStore_World.cpp (SpringTrap bResisted, GetGameSerial),
//   DDAssets.h, DDCombat.h, DDSpell.h, DDTorchBag.h, DDSound.h, DDDemoInteractable.h, DDRules.h, traps.json,
//   work/T008/design/trap-finding.md, work/T008/assets/traps/build_traps.py.
// Walls: full reference height is assumed in all rules. No test wall height is used here.

#include "DDTraps.h"

#include "Camera/CameraComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"

#include "DDAssets.h"
#include "DDCombat.h"
#include "DDDemoInteractable.h"
#include "DDGameStore.h"
#include "DDGameTypes.h"
#include "DDRules.h"
#include "DDSound.h"
#include "DDSpell.h"
#include "DDTorchBag.h"

namespace
{
	// All sizes in cm. Sources: traps.json (plate 90 x 90), build_traps.py (model heights). PROPOSAL where marked.
	constexpr float PlateSizeCm = 90.f;
	constexpr float PlateHalfCm = 45.f;
	constexpr float BoxThicknessCm = 3.f;       // the plain box shown until the plate is noticed
	constexpr float FloorPlateTopCm = 4.f;      // gust and dart plate: iron rim top
	constexpr float PitClosedTopCm = 5.6f;      // closed pit: boards and straps
	constexpr float PitOpenTopCm = 5.f;         // broken pit: frame top
	constexpr float PitOpenBottomCm = -60.f;    // broken pit: shaft bottom, below the floor
	constexpr float PitCoverSizeCm = 80.f;      // broken pit: black square inside the 90 cm rim (PROPOSAL)
	constexpr float PitCoverThicknessCm = 0.2f; // broken pit: thin square (PROPOSAL)
	constexpr float PitCoverLiftCm = 0.1f;      // broken pit: square sits this far above the floor, against z-fighting (PROPOSAL)
	constexpr float WallFaceCm = 30.f;          // wall piece face: 30 x 30
	constexpr float WallStandOffCm = 0.2f;      // wall piece stands this far off the wall, against z-fighting (PROPOSAL)
	constexpr float MountHeightCm = 120.f;      // wall piece centre height (brief)
	constexpr float WallRangeCm = 500.f;        // how far to look for a wall (PROPOSAL)
	constexpr float GustMouthOutCm = 5.f;       // the wind starts this far in front of the gust slot (PROPOSAL)
	constexpr float NoticeReachCm = 400.f;      // walking and search notice range (T007 brief)
	constexpr float NoticeReArmCm = 500.f;      // the hero must leave this far before the next notice roll
	constexpr double NoticeRollEverySec = 1.0;  // one notice roll a second in reach (T007 brief)
	constexpr float TriggerHeightCm = 150.f;    // hero centre within this height of the plate
	constexpr float InteractReachCm = 280.f;    // E key reach for disarm
	constexpr float GustEffectSizeCm = 200.f;
	constexpr float GustEffectSeconds = 1.f;
	constexpr float PitDipSeconds = 1.f;        // camera drops and comes back over about one second (Producer, PROPOSAL)
	constexpr float ShakeStrength = 1.f;        // units of DDCombat::ShakeView (owner: combat)
	const TCHAR* CubePath = TEXT("/Engine/BasicShapes/Cube"); // 100 cm: stand-in while a model is missing

	UStaticMesh* LoadEngineCube()
	{
		return LoadObject<UStaticMesh>(nullptr, CubePath);
	}

	UStaticMesh* LoadModelOrCube(FName Id)
	{
		UStaticMesh* Mesh = DDAssets::Mesh(Id);
		return Mesh ? Mesh : LoadEngineCube();
	}

	FName PlateModelFor(FName Kind)
	{
		if (Kind == FName(TEXT("pit"))) return FName(TEXT("trap_pit_closed"));
		if (Kind == FName(TEXT("dart_volley"))) return FName(TEXT("trap_darts_plate"));
		return FName(TEXT("trap_gust_plate"));
	}

	FName WallModelFor(FName Kind)
	{
		return Kind == FName(TEXT("dart_volley")) ? FName(TEXT("trap_darts_wall")) : FName(TEXT("trap_gust_wall"));
	}

	FVector AxisUnit(int32 Axis)
	{
		FVector V = FVector::ZeroVector;
		V[Axis] = 1.f;
		return V;
	}

	// Scales the component so its mesh bounds are TargetCm, then places it: centred in X and Y on Offset;
	// Z sits on the floor (bSitOnFloor) or is centred on Offset.Z. Works for any model pivot.
	void FitToBox(UStaticMeshComponent* Comp, const FVector& TargetCm, bool bSitOnFloor, const FVector& Offset)
	{
		UStaticMesh* Mesh = Comp->GetStaticMesh();
		if (!Mesh)
		{
			return;
		}
		const FBox Box = Mesh->GetBoundingBox();
		const FVector Size = Box.GetSize();
		if (Size.X < KINDA_SMALL_NUMBER || Size.Y < KINDA_SMALL_NUMBER || Size.Z < KINDA_SMALL_NUMBER)
		{
			return;
		}
		const FVector Scale(TargetCm.X / Size.X, TargetCm.Y / Size.Y, TargetCm.Z / Size.Z);
		const FVector Wanted(-TargetCm.X * 0.5f, -TargetCm.Y * 0.5f, bSitOnFloor ? 0.f : -TargetCm.Z * 0.5f);
		// A local point p is drawn at p * Scale + Location, so move the box minimum corner to Offset + Wanted.
		Comp->SetRelativeScale3D(Scale);
		Comp->SetRelativeLocation(Offset + Wanted - FVector(Box.Min.X * Scale.X, Box.Min.Y * Scale.Y, Box.Min.Z * Scale.Z));
	}

	void NoCollision(UStaticMeshComponent* Comp)
	{
		Comp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Comp->SetGenerateOverlapEvents(false);
	}

	void SetShown(UStaticMeshComponent* Comp, bool bShow)
	{
		if (Comp->IsVisible() != bShow)
		{
			Comp->SetVisibility(bShow);
		}
	}
}

ADDTrapPlate::ADDTrapPlate()
{
	PrimaryActorTick.bCanEverTick = true;

	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
	BoxMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("BoxMesh"));
	PlateMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("PlateMesh"));
	BrokenMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("BrokenMesh"));
	CoverMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("CoverMesh"));
	WallMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("WallMesh"));
	BoxMesh->SetupAttachment(Root);
	PlateMesh->SetupAttachment(Root);
	BrokenMesh->SetupAttachment(Root);
	CoverMesh->SetupAttachment(Root);
	WallMesh->SetupAttachment(Root);
}

void ADDTrapPlate::SetSpot(const FString& InTrapId, int32 InNoticeDifficulty, int32 InResistDifficulty)
{
	TrapId = InTrapId;
	NoticeDifficulty = InNoticeDifficulty;
	ResistDifficulty = InResistDifficulty;
}

void ADDTrapPlate::SetKind(FName InKind, int32 InDamageRolls, int32 InDamageSides, bool InResistEachHit, float InDropCm)
{
	Kind = InKind;
	DamageRolls = InDamageRolls;
	DamageSides = InDamageSides;
	bResistEachHit = InResistEachHit;
	DropCm = InDropCm;
}

bool ADDTrapPlate::IsPit() const
{
	return Kind == FName(TEXT("pit"));
}

void ADDTrapPlate::BeginPlay()
{
	// Visuals are built on the first Tick, not here: SpawnActor runs BeginPlay before SetKind.
	Super::BeginPlay();
}

void ADDTrapPlate::BuildVisuals()
{
	SetActorRotation(FRotator(0.f, YawDegrees, 0.f));

	// Plain box: the look until the plate is noticed. Sits on the floor.
	BoxMesh->SetStaticMesh(LoadEngineCube());
	FitToBox(BoxMesh, FVector(PlateSizeCm, PlateSizeCm, BoxThicknessCm), true, FVector::ZeroVector);

	// Found floor model: the closed pit boards, or the gust or dart plate. Sits on the floor.
	const bool bPit = IsPit();
	PlateMesh->SetStaticMesh(LoadModelOrCube(PlateModelFor(Kind)));
	FitToBox(PlateMesh, FVector(PlateSizeCm, PlateSizeCm, bPit ? PitClosedTopCm : FloorPlateTopCm), true, FVector::ZeroVector);

	if (bPit)
	{
		// Broken pit: frame top +5 cm, shaft bottom -60 cm. The floor may cover the shaft (brief).
		BrokenMesh->SetStaticMesh(LoadModelOrCube(FName(TEXT("trap_pit_open"))));
		const float MidZ = (PitOpenTopCm + PitOpenBottomCm) * 0.5f;
		FitToBox(BrokenMesh, FVector(PlateSizeCm, PlateSizeCm, PitOpenTopCm - PitOpenBottomCm), false, FVector(0.f, 0.f, MidZ));

		// The floor covers the shaft. A black square just above the floor, inside the rim, reads as a deep hole by torchlight.
		// Engine cube with a black base colour, as DDDemoInteractable does for the plain shapes. It is lit, not a separate unlit material.
		CoverMesh->SetStaticMesh(LoadEngineCube());
		if (UMaterialInterface* Base = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial")))
		{
			if (UMaterialInstanceDynamic* Mat = CoverMesh->CreateDynamicMaterialInstance(0, Base))
			{
				Mat->SetVectorParameterValue(TEXT("Color"), FLinearColor::Black);
			}
		}
		FitToBox(CoverMesh, FVector(PitCoverSizeCm, PitCoverSizeCm, PitCoverThicknessCm), true, FVector(0.f, 0.f, PitCoverLiftCm));
	}
	else
	{
		WallMesh->SetStaticMesh(LoadModelOrCube(WallModelFor(Kind)));
		FVector Point = FVector::ZeroVector;
		FVector Normal = FVector::ZeroVector;
		if (FindWallSpot(Point, Normal))
		{
			PlaceWall(Point, Normal);
		}
		else
		{
			UE_LOG(LogTemp, Warning, TEXT("DDTrapPlate %s: no wall within %.0f cm; no wall piece placed"), *TrapId, WallRangeCm);
		}
	}

	NoCollision(BoxMesh);
	NoCollision(PlateMesh);
	NoCollision(BrokenMesh);
	NoCollision(CoverMesh);
	NoCollision(WallMesh);
	bBuilt = true;
}

// Four horizontal traces from the plate centre at wall height. The nearest blocking hit is the wall.
bool ADDTrapPlate::FindWallSpot(FVector& OutPoint, FVector& OutNormal) const
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return false;
	}
	const FVector Eye = GetActorLocation() + FVector(0.f, 0.f, MountHeightCm);
	FCollisionQueryParams Params(FName(TEXT("DDTrapWallSpot")), false);
	Params.AddIgnoredActor(this);
	if (APawn* Pawn = UGameplayStatics::GetPlayerPawn(World, 0))
	{
		Params.AddIgnoredActor(Pawn);
	}

	const FVector Dirs[4] = { FVector(1.f, 0.f, 0.f), FVector(-1.f, 0.f, 0.f), FVector(0.f, 1.f, 0.f), FVector(0.f, -1.f, 0.f) };
	float Best = WallRangeCm + 1.f;
	bool bFound = false;
	for (const FVector& Dir : Dirs)
	{
		FHitResult Hit;
		if (World->LineTraceSingleByChannel(Hit, Eye, Eye + Dir * WallRangeCm, ECC_Visibility, Params) && Hit.Distance < Best)
		{
			Best = Hit.Distance;
			OutPoint = Hit.ImpactPoint;
			OutNormal = Hit.ImpactNormal;
			bFound = true;
		}
	}
	if (bFound && FVector::DotProduct(OutNormal, Eye - OutPoint) < 0.f)
	{
		OutNormal = -OutNormal; // make the normal face the plate
	}
	return bFound;
}

// Puts the wall piece on the wall: its back (the middle of the back, the pivot) on the wall, its face toward the plate.
void ADDTrapPlate::PlaceWall(const FVector& WorldPoint, const FVector& WorldNormal)
{
	if (!WallMesh->GetStaticMesh())
	{
		return;
	}
	const FBox Box = WallMesh->GetStaticMesh()->GetBoundingBox();
	const FVector Size = Box.GetSize();
	// Thin axis = smallest extent (the 10 cm depth). The face is the other two. The back is at the Box.Min side (see ISSUES).
	int32 Thin = 0;
	if (Size.Y < Size[Thin]) Thin = 1;
	if (Size.Z < Size[Thin]) Thin = 2;
	const float Face = FMath::Max(Size[(Thin + 1) % 3], Size[(Thin + 2) % 3]);
	if (Face < KINDA_SMALL_NUMBER)
	{
		return;
	}
	const float S = WallFaceCm / Face; // uniform scale: the face is 30 cm whatever the import scale
	WallFrontLocal = AxisUnit(Thin);
	FVector Anchor = Box.GetCenter();
	Anchor[Thin] = Box.Min[Thin];

	const FTransform ActorTM = GetActorTransform();
	const FVector NormalLocal = ActorTM.InverseTransformVectorNoScale(WorldNormal).GetSafeNormal();
	const FQuat Rot = FQuat::FindBetweenNormals(WallFrontLocal, NormalLocal);
	const FVector PointLocal = ActorTM.InverseTransformPosition(WorldPoint + WorldNormal * WallStandOffCm);

	WallMesh->SetRelativeScale3D(FVector(S));
	WallMesh->SetRelativeRotation(Rot.Rotator());
	WallMesh->SetRelativeLocation(PointLocal - Rot.RotateVector(Anchor * S));
	MouthWorldPosition = WorldPoint + WorldNormal * GustMouthOutCm;
	bWallPlaced = true;
}

void ADDTrapPlate::ApplyVisibility(bool bBoxVisible, bool bPlateVisible, bool bBrokenVisible, bool bWallVisible)
{
	SetShown(BoxMesh, bBoxVisible);
	SetShown(PlateMesh, bPlateVisible);
	SetShown(BrokenMesh, bBrokenVisible);
	// The cover goes with the broken pit. Non-pit kinds never pass bBrokenVisible, and they have no cover mesh.
	SetShown(CoverMesh, bBrokenVisible);
	SetShown(WallMesh, bWallVisible && bWallPlaced);
}

bool ADDTrapPlate::IsArmed() const
{
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	return Store && !Store->IsTrapSprung(TrapId) && !Store->IsTrapDisarmed(TrapId);
}

float ADDTrapPlate::DistanceToPlayer2D() const
{
	const APawn* Pawn = UGameplayStatics::GetPlayerPawn(GetWorld(), 0);
	if (!Pawn)
	{
		return -1.f;
	}
	const FVector Delta = Pawn->GetActorLocation() - GetActorLocation();
	return FVector2D(Delta.X, Delta.Y).Size();
}

bool ADDTrapPlate::IsPlayerOnPlate() const
{
	const APawn* Pawn = UGameplayStatics::GetPlayerPawn(GetWorld(), 0);
	if (!Pawn)
	{
		return false;
	}
	const FVector Local = GetActorTransform().InverseTransformPosition(Pawn->GetActorLocation());
	return FMath::Abs(Local.X) <= PlateHalfCm && FMath::Abs(Local.Y) <= PlateHalfCm && FMath::Abs(Local.Z) <= TriggerHeightCm;
}

FString ADDTrapPlate::GetActiveCharacterIdSafe() const
{
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	return Store ? Store->GetActiveCharacterId() : FString();
}

void ADDTrapPlate::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!bBuilt)
	{
		BuildVisuals();
	}
	TickDip();
	if (bBuilt)
	{
		TickState();
	}
}

// A new game or a loaded game changes the store's serial: the plate forgets its notice and any dip.
void ADDTrapPlate::ResetForNewGame()
{
	if (bDipping)
	{
		if (UCameraComponent* Cam = DipCamera.Get())
		{
			Cam->SetRelativeLocation(DipBaseLocation);
		}
	}
	bDipping = false;
	bNoticed = false;
	NextNoticeRollAt = 0.0;
}

void ADDTrapPlate::TickState()
{
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	if (!Store)
	{
		return;
	}

	const int32 Serial = Store->GetGameSerial();
	if (Serial != SeenGameSerial)
	{
		ResetForNewGame();
		SeenGameSerial = Serial;
	}

	if (Store->IsTrapDisarmed(TrapId))
	{
		ApplyVisibility(false, false, false, false);
		return;
	}
	if (Store->IsTrapSprung(TrapId))
	{
		if (IsPit())
		{
			ApplyVisibility(false, false, true, false);
		}
		else
		{
			ApplyVisibility(false, true, false, true);
		}
		return;
	}

	TickNotice();
	ApplyVisibility(!bNoticed, bNoticed, false, bNoticed);

	// Stepping on the plate sets it off, noticed or not.
	if (IsPlayerOnPlate())
	{
		const FString CharId = GetActiveCharacterIdSafe();
		if (CharId.IsEmpty())
		{
			return;
		}
		// T008 PROPOSAL 2: a plate springs only for a hero who is on this level. A hero left in town
		// (for example a new character from a new game) must not be sprung on by a plate left in the dungeon.
		// Checked before any resist roll, so a refused hero uses no dice.
		const bool bTownLevel = GetWorld() && GetWorld()->GetMapName().Contains(TEXT("TownLevel"));
		const EDDPlace HereLevel = bTownLevel ? EDDPlace::Town : EDDPlace::Dungeon;
		FDDCharacter Hero;
		if (!Store->GetCharacter(CharId, Hero) || Hero.Place != HereLevel)
		{
			// T008: one log row for a refused plate (LogEvent is private to the store, so it is written here).
			UE_LOG(LogTemp, Log, TEXT("DDEVENT %s %s"), TEXT("trap"), *FString::Printf(TEXT("character=%s trap=%s result=refused_place hero_place=%s"), *CharId, *TrapId, Hero.Place == EDDPlace::Town ? TEXT("Town") : TEXT("Dungeon")));
			return;
		}
		// Darts roll resist per hit inside the store, so they get no single pre-resist here.
		const bool bResisted = !bResistEachHit && Store->TryResistTrap(CharId, TrapId);
		Spring(bResisted);
	}
}

void ADDTrapPlate::TickNotice()
{
	const float Distance = DistanceToPlayer2D();
	if (Distance < 0.f)
	{
		return;
	}
	if (Distance > NoticeReArmCm)
	{
		NextNoticeRollAt = 0.0;
		return;
	}
	if (bNoticed || Distance > NoticeReachCm)
	{
		return;
	}

	const double Now = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.0;
	if (Now < NextNoticeRollAt)
	{
		return;
	}
	NextNoticeRollAt = Now + NoticeRollEverySec;
	const FString CharId = GetActiveCharacterIdSafe();
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	if (Store && !CharId.IsEmpty() && Store->RollNotice(CharId, NoticeDifficulty))
	{
		bNoticed = true;
	}
}

bool ADDTrapPlate::RollNoticeFromSearch()
{
	if (bNoticed || !IsArmed())
	{
		return false;
	}
	const float Distance = DistanceToPlayer2D();
	if (Distance < 0.f || Distance > NoticeReachCm)
	{
		return false;
	}
	const FString CharId = GetActiveCharacterIdSafe();
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	if (Store && !CharId.IsEmpty() && Store->RollTrapSearch(CharId, NoticeDifficulty))
	{
		bNoticed = true;
		// T007 test aid: a search that found a trap plate, with its id.
		UE_LOG(LogTemp, Log, TEXT("DDEVENT %s %s"), TEXT("search"), *FString::Printf(TEXT("character=%s trap=%s found=true"), *CharId, *TrapId));
		return true;
	}
	return false;
}

void ADDTrapPlate::Spring(bool bResisted)
{
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	const FString CharId = GetActiveCharacterIdSafe();
	if (!Store || CharId.IsEmpty())
	{
		return;
	}
	Store->SpringTrap(CharId, TrapId, bResisted);
	PlayTriggerEffects(bResisted);
}

// Sound for every trigger. Gust: torch out (unless resisted), wind from the slot, view shake.
// Pit: a hero who did not resist has the view dropped (camera only). Darts: view shake only.
void ADDTrapPlate::PlayTriggerEffects(bool bResisted)
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}
	DDSound::PlayAt(World, FName(TEXT("snd_trap")), GetActorLocation());

	if (IsPit())
	{
		if (!bResisted)
		{
			StartDip(World);
		}
		return;
	}

	if (Kind == FName(TEXT("gust")))
	{
		if (!bResisted)
		{
			UDDTorchBag* Bag = UDDTorchBag::Get(World);
			if (Bag && Bag->HasLitHand())
			{
				Bag->ToggleHand();
			}
		}
		DDSpell::PlayEffect(World, FName(TEXT("fx_gust")), MouthWorldPosition, GustEffectSizeCm, GustEffectSeconds);
	}
	DDCombat::ShakeView(World, ShakeStrength);
}

void ADDTrapPlate::StartDip(UWorld* World)
{
	UCameraComponent* Cam = nullptr;
	if (APawn* Pawn = UGameplayStatics::GetPlayerPawn(World, 0))
	{
		Cam = Pawn->FindComponentByClass<UCameraComponent>();
	}
	if (!Cam)
	{
		return;
	}
	DipCamera = Cam;
	DipBaseLocation = Cam->GetRelativeLocation();
	DipStartSeconds = World->GetTimeSeconds();
	bDipping = true;
}

// The view drops DropCm (60 cm for the pit) and comes back over PitDipSeconds, along a half sine. The body does not move.
void ADDTrapPlate::TickDip()
{
	if (!bDipping)
	{
		return;
	}
	UCameraComponent* Cam = DipCamera.Get();
	UWorld* World = GetWorld();
	if (!Cam || !World)
	{
		bDipping = false;
		return;
	}
	const float T = FMath::Clamp(static_cast<float>((World->GetTimeSeconds() - DipStartSeconds) / PitDipSeconds), 0.f, 1.f);
	Cam->SetRelativeLocation(DipBaseLocation - FVector(0.f, 0.f, DropCm * FMath::Sin(PI * T)));
	if (T >= 1.f)
	{
		bDipping = false;
	}
}

namespace DDTraps
{
	void PlaceTraps(UWorld* World)
	{
		if (!World)
		{
			return;
		}
		const TArray<FDDTrapSpot>& Spots = FDDRules::Get().Traps();
		for (const FDDTrapSpot& Spot : Spots)
		{
			if (Spot.Type != FName(TEXT("gust")) && Spot.Type != FName(TEXT("pit")) && Spot.Type != FName(TEXT("dart_volley")))
			{
				continue;
			}
			bool bExists = false;
			for (TActorIterator<ADDTrapPlate> It(World); It; ++It)
			{
				if (It->GetTrapId() == Spot.Id)
				{
					bExists = true;
					break;
				}
			}
			if (bExists)
			{
				continue;
			}

			FActorSpawnParameters Params;
			Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			// Yaw 0: FDDTrapSpot carries no yaw field (see ISSUES).
			const FTransform Transform(FRotator::ZeroRotator, Spot.Position);
			ADDTrapPlate* Plate = World->SpawnActor<ADDTrapPlate>(ADDTrapPlate::StaticClass(), Transform, Params);
			if (Plate)
			{
				Plate->SetSpot(Spot.Id, Spot.NoticeDifficulty, Spot.ResistDifficulty);
				Plate->SetKind(Spot.Type, Spot.DamageRolls, Spot.DamageSides, Spot.bResistEachHit, Spot.DropCm);
			}
		}
	}

	// A failed disarm is handled by the store: it sets the trap off as not resisted (its damage and the torch
	// follow that), so the effects here use the same answer.
	bool TryDisarm(UWorld* World, const FString& TrapId)
	{
		if (!World)
		{
			return false;
		}
		ADDTrapPlate* Target = nullptr;
		for (TActorIterator<ADDTrapPlate> It(World); It; ++It)
		{
			if (It->GetTrapId() == TrapId)
			{
				Target = *It;
				break;
			}
		}
		if (!Target || !Target->IsNoticed() || !Target->IsArmed())
		{
			return false;
		}
		UDDGameStore* Store = UDDGameStore::Get(World);
		const FString CharId = Store ? Store->GetActiveCharacterId() : FString();
		if (!Store || CharId.IsEmpty())
		{
			return false;
		}
		if (Store->TryDisarmTrap(CharId, TrapId))
		{
			return true;
		}
		if (Store->IsTrapSprung(TrapId))
		{
			Target->PlayTriggerEffects(false);
		}
		return false;
	}

	// Search hook: each un-noticed armed plate within 4 m gets one notice roll.
	bool RollSearch(UWorld* World)
	{
		if (!World)
		{
			return false;
		}
		bool bFound = false;
		for (TActorIterator<ADDTrapPlate> It(World); It; ++It)
		{
			if (It->RollNoticeFromSearch())
			{
				bFound = true;
			}
		}
		return bFound;
	}

	ADDTrapPlate* NoticedPlateActorNear(UWorld* World)
	{
		if (!World)
		{
			return nullptr;
		}
		ADDTrapPlate* BestPlate = nullptr;
		float Best = InteractReachCm + 1.f;
		APawn* Viewer = UGameplayStatics::GetPlayerPawn(World, 0);
		for (TActorIterator<ADDTrapPlate> It(World); It; ++It)
		{
			ADDTrapPlate* Plate = *It;
			if (!Plate->IsNoticed() || !Plate->IsArmed())
			{
				continue;
			}
			// T011 reach: DistanceToPlayer2D only tells whether a player exists (-1 when none); the distance is to the nearest side of the plate's box.
			const float Exists = Plate->DistanceToPlayer2D();
			float Distance = -1.f;
			if (Exists >= 0.f && Viewer)
			{
				float Height = 0.f;
				DDReachGapOf(Plate, Viewer->GetActorLocation(), Distance, Height);
			}
			if (Distance >= 0.f && Distance <= InteractReachCm && Distance < Best && DDTargetInSight(World, Viewer, Plate))
			{
				Best = Distance;
				BestPlate = Plate;
			}
		}
		return BestPlate;
	}

	bool NoticedPlateNear(UWorld* World, FString& OutTrapId)
	{
		ADDTrapPlate* Plate = NoticedPlateActorNear(World);
		if (!Plate)
		{
			return false;
		}
		OutTrapId = Plate->GetTrapId();
		return true;
	}
}
