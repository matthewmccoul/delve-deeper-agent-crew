// DDSpell.cpp
// Spells and effects, task T007, Software Engineer piece sw-spells.
// Status: written, not built or run. Lives in parts_in until the Producer moves it into Source/DelveDeeperTest/.
// Includes marked "assumed" name files written by other pieces (sw-fight, sw-doors); check them at sw-join.

#include "DDSpell.h"
#include "DDAssets.h"
#include "DDGameStore.h"
#include "DDGameTypes.h"
#include "DDRules.h"
#include "DDSceneCreature.h"
#include "DDCombat.h"        // assumed: sw-fight, DDCombat::ShowText
#include "DDSearch.h"        // T008 sw-secret-magic: DDSearch::RevealSecretDoor, NearestSecretDoorInReach
#include "DDDemoDirector.h"  // T008 sw-secret-magic: the message log
#include "DDFloorDoor.h"     // T008 sw-secret-magic: ADDFloorDoor (secret doors)
#include "DDDoors.h"         // assumed: sw-doors, DDDoors::Magic
#include "Components/StaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Camera/PlayerCameraManager.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"

namespace
{
	const TCHAR* EffectFolder = TEXT("/Game/T007/Effects/");
	const TCHAR* EffectMaterialPath = TEXT("/Game/T007/Effects/M_EffectStrip.M_EffectStrip");
	const TCHAR* PlaneMeshPath = TEXT("/Engine/BasicShapes/Plane.Plane");
	const TCHAR* SphereMeshPath = TEXT("/Engine/BasicShapes/Sphere.Sphere");
	const TCHAR* FallbackMaterialPath = TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial");

	// Plane.Plane is 100 cm square at scale 1, lying flat with its normal on Z.
	constexpr float PlaneBaseCm = 100.f;
	// Sphere.Sphere is 100 cm across at scale 1; used only when a model is missing.
	constexpr float SphereBaseCm = 100.f;
	// A bolt is taken to touch a creature when its path passes within this distance of the creature's origin.
	constexpr float CreatureHitRadiusCm = 90.f;

	const FLinearColor AmberLight(1.f, 0.55f, 0.15f);
	const FLinearColor TealLight(0.4f, 0.9f, 1.f);
	const FLinearColor HitWhite(1.f, 1.f, 1.f);
	const FLinearColor HealGreen(0.3f, 1.f, 0.4f);
	const FLinearColor MissGrey(0.6f, 0.6f, 0.6f);

	// True when the store can cast the spell now: the caster is alive, knows the spell and has the mana.
	// The store's own checks run too, but it spends mana before it knows whether the cast fails, so check first.
	bool CanCastNow(const UDDGameStore* Store, const FString& CharacterId, FName SpellId, const FDDSpell& Spell)
	{
		FDDCharacter Character;
		if (!Store || !Store->GetCharacter(CharacterId, Character)) return false;
		return !Character.bDead && Character.Mana >= Spell.Mana && Character.Spells.Contains(SpellId);
	}

	// The door id is the "DDId:<id>" tag on the door actor (the same tag DDDemoDirector uses).
	FString DoorIdOf(const AActor* Actor)
	{
		if (!Actor) return FString();
		for (const FName& Tag : Actor->Tags)
		{
			const FString Text = Tag.ToString();
			if (Text.StartsWith(TEXT("DDId:"))) return Text.Mid(5);
		}
		return FString();
	}

	// The caster pawn is never a target of its own spell.
	FCollisionQueryParams QueryIgnoring(const AActor* Ignored)
	{
		FCollisionQueryParams Query;
		if (Ignored) Query.AddIgnoredActor(Ignored);
		return Query;
	}

	// Loads a static mesh by path; nullptr when missing.
	UStaticMesh* LoadMesh(const FString& Path)
	{
		return LoadObject<UStaticMesh>(nullptr, *Path);
	}

	// T008 sw-secret-magic: one line into the message log, through the first demo director in the world.
		void LogLine(UWorld* World, const FString& Text)
		{
			for (TActorIterator<ADDDemoDirector> It(World); It; ++It)
			{
				It->AddMessage(TEXT("Log"), Text);
				return;
			}
		}

		// T008 sw-secret-magic: a door spell against a secret door that is not found yet. CanCastNow has checked the
		// caster and the mana; the spell's own mana is spent, then its chance (Unlock uses the Intelligence chance) is rolled.
		// A hit finds the door through the search path (every secret door) and pays its XP once, through MarkSecretDoorFound.
		// A miss says nothing answers; the mana is gone and the spell's cooldown stays.
		bool CastOnSecretDoor(UWorld* World, UDDGameStore* Store, const FString& CharacterId, const FDDSpell& Spell, const FVector& From, ADDFloorDoor* Door)
		{
			FDDCharacter Character;
			if (!Store || !Door || !Store->GetCharacter(CharacterId, Character)) return false;
			if (!Store->SpendMana(CharacterId, Spell.Mana)) return false;
			FRandomStream Rng;
			Rng.GenerateNewSeed();
			const int32 Pct = FDDRules::Get().MagicUnlockChancePct(FDDRules::Mod(Character.Stats.Int));
			if (!FDDRules::Percent(Rng, Pct))
			{
				DDCombat::ShowText(World, From, TEXT("nothing answers"), MissGrey);
				LogLine(World, TEXT("Nothing answers."));
				return true;
			}
			Store->MarkSecretDoorFound(CharacterId, DoorIdOf(Door));
			DDSearch::RevealSecretDoor(World, Door, TEXT("magic"));
			DDSpell::PlayEffect(World, TEXT("fx_unlock_ring"), Door->GetActorLocation(), 150.f, 0.8f);
			return true;
		}

		// The camera's world position, or the origin when there is no player camera yet.
	FVector CameraLocationOf(const UObject* WorldContext)
	{
		APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(WorldContext, 0);
		return Cam ? Cam->GetCameraLocation() : FVector::ZeroVector;
	}
}

namespace DDSpell
{
	bool Cast(UWorld* World, const FString& CharacterId, FName SpellId, const FVector& From, const FVector& Direction)
	{
		const FDDSpell* Spell = FDDRules::Get().FindSpell(SpellId);
		UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;
		const FVector Forward = Direction.GetSafeNormal();
		if (!Spell || !Store || Forward.IsNearlyZero()) return false;

		APawn* Caster = UGameplayStatics::GetPlayerPawn(World, 0);

		// Bolt: fly as an actor; the bolt resolves its own hit.
		if (Spell->Kind == FName(TEXT("bolt")))
		{
			if (!CanCastNow(Store, CharacterId, SpellId, *Spell)) return false;
			ADDSpellBolt* Bolt = World->SpawnActor<ADDSpellBolt>(ADDSpellBolt::StaticClass(), From, Forward.Rotation());
			if (!Bolt) return false;
				// The mana is spent once, as the bolt leaves the hand; the bolt then rolls its own hit.
				if (!Store->SpendMana(CharacterId, Spell->Mana))
				{
					Bolt->Destroy();
					return false;
				}
			Bolt->Launch(CharacterId, SpellId, Forward, Spell->RangeCm, Spell->SpeedCms, Spell->SlowPct > 0, Caster);
			return true;
		}

		// Self heal (Mend): the store spends the mana and heals; show the motes and the number.
		if (Spell->Kind == FName(TEXT("self_heal")))
		{
			int32 Healed = 0;
			if (!Store->CastSelfHeal(CharacterId, SpellId, Healed)) return false;
			PlayEffect(World, TEXT("fx_heal_motes"), From, 60.f, 1.0f);
			DDCombat::ShowText(World, From, FString::Printf(TEXT("+%d"), Healed), HealGreen);
			return true;
		}

		// Door (Unlock): the door in front, found by a trace of UnlockReachCm.
		if (Spell->Kind == FName(TEXT("door")))
		{
			if (!CanCastNow(Store, CharacterId, SpellId, *Spell)) return false;
			FHitResult Hit;
			const FVector To = From + Forward * UnlockReachCm;
			const bool bHit = World->LineTraceSingleByChannel(Hit, From, To, ECC_Visibility, QueryIgnoring(Caster));
			const FString DoorId = bHit ? DoorIdOf(Hit.GetActor()) : FString();
				// T008 sw-secret-magic: an unfound secret door is found by the spell: the aimed one, else (when the aim
				// hits no door at all) the nearest one within 4 m. A visible door keeps the DDDoors::Magic path below.
				ADDFloorDoor* Aimed = bHit ? ::Cast<ADDFloorDoor>(Hit.GetActor()) : nullptr;
				ADDFloorDoor* Secret = nullptr;
				if (Aimed && Aimed->GetKind() == dd_doors::EKind::Secret && !Aimed->IsRevealed()) Secret = Aimed;
				if (!Secret && DoorId.IsEmpty()) Secret = DDSearch::NearestSecretDoorInReach(World);
				if (Secret) return CastOnSecretDoor(World, Store, CharacterId, *Spell, From, Secret);
			if (DoorId.IsEmpty())
			{
				DDCombat::ShowText(World, From, TEXT("no door"), MissGrey);
				return false;
			}
			if (!DDDoors::Magic(World, DoorId)) return false;
			PlayEffect(World, TEXT("fx_unlock_ring"), Hit.ImpactPoint, 150.f, 0.8f);
			return true;
		}

		return false;
	}

	// T008 sw-secret-magic: the first door spell (kind "door") the active character knows, or NAME_None.
	FName KnownDoorSpell(UWorld* World)
	{
		UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;
		if (!Store) return NAME_None;
		FDDCharacter Character;
		if (!Store->GetCharacter(Store->GetActiveCharacterId(), Character)) return NAME_None;
		for (const FName SpellId : Character.Spells)
		{
			const FDDSpell* Spell = FDDRules::Get().FindSpell(SpellId);
			if (Spell && Spell->Kind == FName(TEXT("door"))) return SpellId;
		}
		return NAME_None;
	}

	void PlayEffect(UWorld* World, FName EffectId, const FVector& Place, float SizeCm, float Seconds)
	{
		if (!World || SizeCm <= 0.f || Seconds <= 0.f) return;
		const FString Name = EffectId.ToString();
		const FString StripPath = FString::Printf(TEXT("%s%s.%s"), EffectFolder, *Name, *Name);
		UTexture2D* Strip = LoadObject<UTexture2D>(nullptr, *StripPath);
		if (!Strip)
		{
			UE_LOG(LogTemp, Warning, TEXT("DDSpell: effect strip missing: %s"), *StripPath);
		}
		ADDSpellEffect* Fx = World->SpawnActor<ADDSpellEffect>(ADDSpellEffect::StaticClass(), Place, FRotator::ZeroRotator);
		if (Fx) Fx->Play(Strip, SizeCm, Seconds);
	}
}

ADDSpellBolt::ADDSpellBolt()
{
	PrimaryActorTick.bCanEverTick = true;

	Model = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Model"));
	RootComponent = Model;
	Model->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Model->SetCastShadow(false);

	Glow = CreateDefaultSubobject<UPointLightComponent>(TEXT("Glow"));
	Glow->SetupAttachment(Model);
	Glow->SetAttenuationRadius(300.f);
	Glow->SetIntensity(2000.f);
	Glow->SetCastShadows(false);
}

void ADDSpellBolt::Launch(const FString& InCharacterId, FName InSpellId, const FVector& InDir, float InRangeCm, float InSpeedCms, bool bInFrost, AActor* InCaster)
{
	CharacterId = InCharacterId;
	SpellId = InSpellId;
	Dir = InDir.GetSafeNormal();
	RangeCm = InRangeCm;
	SpeedCms = InSpeedCms;
	bFrost = bInFrost;
	Caster = InCaster;

	// The model is fx_frost_shard for frost, fx_firebolt_core for fire. If it is missing, a small sphere stands in.
	const FName ModelId = bFrost ? FName(TEXT("fx_frost_shard")) : FName(TEXT("fx_firebolt_core"));
	if (UStaticMesh* Mesh = DDAssets::Mesh(ModelId))
	{
		Model->SetStaticMesh(Mesh);
	}
	else
	{
		UE_LOG(LogTemp, Warning, TEXT("DDSpell: bolt model missing, sphere used: %s"), *ModelId.ToString());
		if (UStaticMesh* Sphere = LoadMesh(SphereMeshPath))
		{
			Model->SetStaticMesh(Sphere);
		}
		const float Scale = (bFrost ? 0.1f : 0.15f) * 100.f / SphereBaseCm;
		Model->SetWorldScale3D(FVector(Scale));
	}

	Glow->SetLightColor(bFrost ? TealLight : AmberLight);
}

void ADDSpellBolt::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (bDone) return;
	UWorld* World = GetWorld();
	if (!World) return;

	const FVector Start = GetActorLocation();
	const float Step = FMath::Min(SpeedCms * DeltaSeconds, RangeCm - Travelled);
	if (Step <= 0.f)
	{
		Burst(Start);
		return;
	}
	const FVector End = Start + Dir * Step;
	const FVector Seg = End - Start;

	// The nearest living creature whose origin passes within CreatureHitRadiusCm of this step.
	ADDSceneCreature* Target = nullptr;
	FVector TargetAt = FVector::ZeroVector;
	float TargetDist = TNumericLimits<float>::Max();
	for (TActorIterator<ADDSceneCreature> It(World); It; ++It)
	{
		ADDSceneCreature* Creature = *It;
		if (!Creature || Creature->IsDead()) continue;
		const FVector P = Creature->GetActorLocation();
		const float T = FMath::Clamp(FVector::DotProduct(P - Start, Seg) / FMath::Max(Seg.SizeSquared(), KINDA_SMALL_NUMBER), 0.f, 1.f);
		const FVector Closest = Start + Seg * T;
		if (FVector::Dist(P, Closest) > CreatureHitRadiusCm) continue;
		const float D = FVector::Dist(Start, Closest);
		if (D < TargetDist)
		{
			TargetDist = D;
			Target = Creature;
			TargetAt = Closest;
		}
	}

	// The nearest wall on this step. Creatures are skipped here (the creature check above handles them), so a
	// creature standing in front of a wall does not hide the wall. The multi-trace is sorted nearest first.
	FCollisionQueryParams Query = QueryIgnoring(Caster.Get());
	Query.AddIgnoredActor(this);
	TArray<FHitResult> Hits;
	World->LineTraceMultiByChannel(Hits, Start, End, ECC_Visibility, Query);
	bool bWallHit = false;
	FVector WallAt = FVector::ZeroVector;
	for (const FHitResult& H : Hits)
	{
		if (H.GetActor() && !Cast<ADDSceneCreature>(H.GetActor()))
		{
			bWallHit = true;
			WallAt = H.ImpactPoint;
			break;
		}
	}
	const float WallDist = bWallHit ? FVector::Dist(Start, WallAt) : TNumericLimits<float>::Max();

	if (Target && TargetDist <= WallDist)
	{
		HitCreature(Target, TargetAt);
		return;
	}
	if (bWallHit)
	{
		Burst(WallAt);
		return;
	}

	Travelled += Step;
	SetActorLocation(End);
}

void ADDSpellBolt::HitCreature(ADDSceneCreature* Target, const FVector& At)
{
	UWorld* World = GetWorld();
	UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;

	// ResolveSpellBolt rolls the hit and the damage (the mana was spent at launch). TakeBlow then applies it.
	int32 Damage = 0;
	const bool bHit = Store && Store->ResolveSpellBolt(CharacterId, SpellId, Target->GetMonsterId(), Damage);
	if (bHit)
	{
		Target->TakeBlow(CharacterId, Damage, bFrost);
		DDCombat::ShowText(World, At, FString::Printf(TEXT("hit %d"), Damage), bFrost ? TealLight : HitWhite); // T008 sw-float-1: one text, "hit N".
		}
	else
	{
		DDCombat::ShowText(World, At, TEXT("miss"), MissGrey);
	}
	Burst(At);
}

void ADDSpellBolt::Burst(const FVector& At)
{
	if (bDone) return;
	bDone = true;
	DDSpell::PlayEffect(GetWorld(), FName(bFrost ? TEXT("fx_frost_burst") : TEXT("fx_firebolt_burst")), At, 120.f, 0.6f);
	Destroy();
}

ADDSpellEffect::ADDSpellEffect()
{
	PrimaryActorTick.bCanEverTick = true;

	Square = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Square"));
	RootComponent = Square;
	Square->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Square->SetCastShadow(false);
}

void ADDSpellEffect::Play(UTexture2D* Strip, float SizeCm, float Seconds)
{
	Lifetime = FMath::Max(Seconds, KINDA_SMALL_NUMBER);
	Age = 0.f;
	LastFrame = -1;

	// Plane.Plane is 100 cm square and faces +Z; Tick turns +Z toward the camera.
	if (UStaticMesh* Plane = LoadMesh(PlaneMeshPath))
	{
		Square->SetStaticMesh(Plane);
	}
	Square->SetWorldScale3D(FVector(SizeCm / PlaneBaseCm));

	UMaterialInterface* Base = LoadObject<UMaterialInterface>(nullptr, EffectMaterialPath);
	if (!Base)
	{
		UE_LOG(LogTemp, Warning, TEXT("DDSpell: %s missing, fallback material used"), EffectMaterialPath);
		Base = LoadObject<UMaterialInterface>(nullptr, FallbackMaterialPath);
	}
	if (Base)
	{
		Mat = Square->CreateDynamicMaterialInstance(0, Base);
	}
	if (Mat)
	{
		if (Strip)
		{
			Mat->SetTextureParameterValue(TEXT("Strip"), Strip);
		}
		Mat->SetScalarParameterValue(TEXT("Frame"), 0.f);
	}
}

void ADDSpellEffect::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	Age += DeltaSeconds;
	if (Age >= Lifetime)
	{
		Destroy();
		return;
	}

	// The strip is 8 frames read left to right, top to bottom; the material maps "Frame" to the cell.
	const int32 Frame = FMath::Min(FrameCount - 1, FMath::FloorToInt(Age / Lifetime * FrameCount));
	if (Mat && Frame != LastFrame)
	{
		LastFrame = Frame;
		Mat->SetScalarParameterValue(TEXT("Frame"), static_cast<float>(Frame));
	}

	// Face the camera: the plane's +Z points at the eye.
	const FVector ToCamera = CameraLocationOf(this) - GetActorLocation();
	if (!ToCamera.IsNearlyZero())
	{
		SetActorRotation(FRotationMatrix::MakeFromZ(ToCamera).Rotator());
	}
}
