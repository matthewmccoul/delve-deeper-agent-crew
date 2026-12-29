// T007 hands b: the first-person hands (STATIC; NOT RUN until the build and the picture are done, see work/T007/tests/hands.md).
// Two static parts on the camera: RightHand and LeftHand. Models are hand_<id> static meshes from work/T007/assets/hands/,
// one mesh each, origin at the grip (handle along Unreal Z, forearm toward -Y). See DDViewArms.h.
// Numbers below come from work/T007/briefs/T007-sw-hands-1.md unless marked PROPOSAL (a value the spec does not give).
// The wall height is a test setting (one constant elsewhere); the wall pull here assumes the reference height.

#include "DDViewArms.h"

#include "Camera/CameraComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "DDAssets.h"
#include "DDGameStore.h"
#include "DDGameTypes.h"
#include "DDRules.h"

namespace
{
	const TCHAR* T007Root = TEXT("/Game/T007/");
	const FName BodyFemale(TEXT("body_f"));
	const FName FistId(TEXT("wpn_fist"));       // bare fist: hand_wpn_fist
	const FName CastHandId(TEXT("cast"));       // left hand during Cast: hand_cast
	const FName TorchId(TEXT("torch_dark"));    // the torch sits in the weapon slot; its hand is hand_torch_dark

	const FName ClipIdle(TEXT("Idle"));
	const FName ClipSwing(TEXT("Swing"));
	const FName ClipSwing2(TEXT("Swing2"));
	const FName ClipCast(TEXT("Cast"));
	const FName ClipBlock(TEXT("Block"));
	const FName ClipHurt(TEXT("Hurt"));

	// ===== PLACES AND TILTS (cm from the eye: X forward, Y right, Z up; degrees) =====
	// Place and tilt go together. Each hand is yawed -90 under the camera first (mesh +Y becomes forward, mesh -X becomes
	// right), then tipped by its tilt in the camera's axes. The weapon's blade runs along the mesh's +Z, so its tip is the
	// final rotation of (0,0,1). With Pitch p and Roll r that tip is (-cos r sin p, sin r, cos r cos p) (T007 round d).
	// Right hand: the tip must be X +0.35 (forward) and Y -0.25 (in towards the middle): sin r = -0.25, so r = -14.5;
	// cos r sin p = -0.35, so p = -21.2. Left hand: Y +0.1, so r = +5.7. The first-tilt sign of r was the wrong way round.
	// BeginPlay logs the tip of each hand (DDEVENT hand_tip) to check these numbers.
	const FVector RightRestPlace(40.f, 15.f, -13.f);
	const FRotator RightTilt(-21.2f, 0.f, -14.5f); // Pitch, Yaw, Roll
	const FVector LeftRestPlace(50.f, -28.f, -20.f); // T007 round d: low on the left, so a shield covers only the lower left quarter
	const FRotator LeftTilt(-21.2f, 0.f, 5.7f);
	const float HandYaw = -90.f;
	const float HandBrightness = 0.45f;            // T007 round d: multiplies the base colour of EVERY slot of both hand parts

	// ===== MOVE NUMBERS (offsets and turns of the whole part, eased) =====
	const FVector BlockPlace(34.f, -4.f, -8.f); // the shield's place in Block
	const float BlockTime = 0.15f;              // Block: shield to BlockPlace in 0.15 s
	const float BlockTurn = 90.f;               // Block without a shield: the weapon turns across the view (PROPOSAL: 90 degrees)
	const float IdlePeriod = 3.5f;              // Idle: breathes 0.4 cm up and down over 3.5 s
	const float IdleBreath = 0.4f;
	const float WalkStride = 100.f;             // PROPOSAL: one figure of eight per 100 cm walked (the spec gives its shape, not its stride)
	const float WalkHalfWidth = 0.6f;           // Walk: a figure of eight, 1.2 cm wide (Y) ...
	const float WalkHalfHeight = 0.4f;          // ... and 0.8 cm high (Z)
	const float SwingTime = 0.55f;              // fallback only: a Swing takes the held weapon's swing_s from the item data
	const float BlowFraction = 0.5f;            // the blow lands at swing time x this; MUST equal kBlowFraction in DDCombat.cpp
	const float ThroughTime = 0.12f;            // Swing: the through is 0.12 s, its middle on the blow
	const FVector SwingWindPlace(30.f, 14.f, 6.f);  // PROPOSAL: the stroke starts upper right (Y 14; 28 cm across to Y -14)
	const FVector SwingEndPlace(42.f, -14.f, -6.f); // PROPOSAL: and ends lower left, 12 cm forward of the rest place
	const float SwingWindPitch = 35.f;          // Swing: the wind-up turns the blade 35 degrees back
	const float SwingBlade = 95.f;              // Swing: the through turns the blade 95 degrees, blade leading
	const float PunchReach = 24.f;              // bare fist: punches 24 cm straight forward, furthest on the blow
	const FVector CastPlace(38.f, -8.f, -6.f);  // Cast: the open left hand, palm forward
	const float CastDrop = 12.f;                // PROPOSAL: the hand rises from 12 cm below its rest
	const float CastRiseTime = 0.25f;           // PROPOSAL: rises 0 to 0.25 s, holds to 0.4 s
	const float CastPushAt = 0.4f;              // the spell leaves at 0.4 s
	const float CastPush = 10.f;                // and the hand pushes 10 cm forward ...
	const float CastPushTime = 0.1f;            // ... over 0.4 to 0.5 s (PROPOSAL length)
	const float CastSinkAt = 0.5f;              // PROPOSAL: then sinks away until the move ends
	const float CastTime = 0.7f;                // Cast: 0.7 s
	const float HurtTime = 0.35f;               // Hurt: 0.35 s
	const float HurtPush = 5.f;                 // Hurt: both hands jerk 5 cm down and back
	const float RiseTime = 0.25f;               // a new weapon rises in 0.25 s
	const float RiseDrop = 12.f;                // PROPOSAL: from 12 cm below its place
	const float WalkBlendTime = 0.3f;           // PROPOSAL: idle and walk blend over 0.3 s
	const float WallRange = 55.f;               // a wall nearer than 55 cm draws the hands back
	const float WallPullMax = 15.f;             // by up to 15 cm
	const float WalkSpeed = 20.f;
	// T008 hands, sw-hand-5: the blade's metal. The step-1 read named the parameters: metal and metal_edge carry MetallicFactor
	// (0.0) and RoughnessFactor (0.7). Roughness 0.9 spreads the specular so the edge has no bright white line.
	const float BladeMetallic = 0.f;
	const float BladeRoughness = 0.9f;

	// T008 hands, sw-hand-5: writes the skin slot's BaseColorFactor as an absolute colour (not imported x colour).
	void SetSkinColour(UStaticMeshComponent* Part, const FLinearColor& Colour)
	{
		const int32 SlotCount = Part->GetNumMaterials();
		for (int32 Index = 0; Index < SlotCount; ++Index)
		{
			UMaterialInterface* Mat = Part->GetMaterial(Index);
			if (Mat && Mat->GetFName() == FName(TEXT("skin")))
			{
				if (UMaterialInstanceDynamic* Dyn = Part->CreateAndSetMaterialInstanceDynamicFromMaterial(Index, Mat))
				{
					Dyn->SetVectorParameterValue(TEXT("BaseColorFactor"), Colour);
				}
			}
		}
	}               // cm/s on the ground: above this the pawn counts as walking

	// Eases 0..1 in and out.
	float Smooth(float X)
	{
		const float C = FMath::Clamp(X, 0.f, 1.f);
		return C * C * (3.f - 2.f * C);
	}

	// Loads hand_<Id> from /Game/T007/hand_<Id>/hand_<Id>/StaticMeshes/hand_<Id>. The exact path is used, so no
	// placeholder box can stand in for a missing model. Null when the model is not imported.
	UStaticMesh* LoadHand(FName Id)
	{
		const FString Leaf = FString(TEXT("hand_")) + Id.ToString();
		return DDAssets::MeshAtPath(FString(T007Root) + Leaf + TEXT("/") + Leaf + TEXT("/StaticMeshes/") + Leaf);
	}

	struct FArmsTints
	{
		FLinearColor Skin = FLinearColor::White;  // chosen tone divided by the base skin colour, per channel
		FLinearColor Cloth = FLinearColor::White; // chosen cloth colour
	};

	FArmsTints ArmsTintsFor(const FDDAppearance& Looks)
	{
		FArmsTints T;
		const TArray<FColor>& Tones = FDDRules::Get().SkinTones();
		const TArray<FColor>& Cloths = FDDRules::Get().ClothColours();
		const FColor Base = FDDRules::Get().SkinBase();
		// The same ratios as DDBodies.cpp (TintRatio) and DDCreatePreview.cpp (Ratio), in linear light (T008 sw-preview-7).
		// Skin is tone over base, cloth is cloth over white, both through FromSRGBColor.
		if (Tones.IsValidIndex(Looks.SkinTone))
		{
			const FLinearColor Tone = FLinearColor::FromSRGBColor(Tones[Looks.SkinTone]);
				const FLinearColor BaseLin = FLinearColor::FromSRGBColor(Base);
			T.Skin = FLinearColor(
				BaseLin.R > 0.0f ? Tone.R / BaseLin.R : 1.0f,
				BaseLin.G > 0.0f ? Tone.G / BaseLin.G : 1.0f,
				BaseLin.B > 0.0f ? Tone.B / BaseLin.B : 1.0f,
				1.0f);
		}
		if (Cloths.IsValidIndex(Looks.ClothColour))
		{
			const FColor Cloth = Cloths[Looks.ClothColour];
			T.Cloth = FLinearColor::FromSRGBColor(Cloth); // linear light, as the preview's cloth (T008 sw-preview-7)
		}
		return T;
	}

	// The rotation of a hand: the -90 yaw first, then the tilt in the camera's axes, then the move's extra turn.
	FQuat HandRotation(const FRotator& Tilt, const FRotator& Extra)
	{
		const FQuat YawQ(FRotator(0.f, HandYaw + Extra.Yaw, 0.f));
		const FQuat TiltQ(FRotator(Tilt.Pitch + Extra.Pitch, 0.f, Tilt.Roll + Extra.Roll));
		return TiltQ * YawQ;
	}
}

UDDViewArmsComponent::UDDViewArmsComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UDDViewArmsComponent::BeginPlay()
{
	Super::BeginPlay();

	APawn* Owner = Cast<APawn>(GetOwner());
	if (!Owner)
	{
		return;
	}

	// Both hands hang from the camera (the eye); with no camera they hang from the pawn's root.
	UCameraComponent* Cam = Owner->FindComponentByClass<UCameraComponent>();
	USceneComponent* Eye = Cam ? static_cast<USceneComponent*>(Cam) : Owner->GetRootComponent();

	RightHand = NewObject<UStaticMeshComponent>(Owner, TEXT("DDRightHand"));
	LeftHand = NewObject<UStaticMeshComponent>(Owner, TEXT("DDLeftHand"));
	for (UStaticMeshComponent* Part : { RightHand.Get(), LeftHand.Get() })
	{
		Part->SetCastShadow(false);
		Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Owner->AddInstanceComponent(Part);
		Part->AttachToComponent(Eye, FAttachmentTransformRules::KeepRelativeTransform);
		Part->RegisterComponent();
		Part->SetRelativeLocation(Part == RightHand.Get() ? RightRestPlace : LeftRestPlace);
		Part->SetRelativeRotation(HandRotation(Part == RightHand.Get() ? RightTilt : LeftTilt, FRotator::ZeroRotator));
		Part->SetVisibility(false);
	}

	// The torch flame and light are a child of the right hand part. The flame's foot sits at the stick's top,
	// (0, 0, 27) cm in the mesh's own axes, with no further offset (T007 round d). They show only while the torch
	// is lit in the hand (DDUpdateTorchFlicker in TickComponent).
	// T007 round d: log where each blade tip points in camera axes (X forward, Y right), to check the roll signs.
	// The blade runs along the mesh's +Z, so the tip is the final rotation applied to (0,0,1).
	UE_LOG(LogTemp, Log, TEXT("DDEVENT hand_tip right=(%.3f, %.3f, %.3f) left=(%.3f, %.3f, %.3f)"),
		HandRotation(RightTilt, FRotator::ZeroRotator).RotateVector(FVector(0.f, 0.f, 1.f)).X,
		HandRotation(RightTilt, FRotator::ZeroRotator).RotateVector(FVector(0.f, 0.f, 1.f)).Y,
		HandRotation(RightTilt, FRotator::ZeroRotator).RotateVector(FVector(0.f, 0.f, 1.f)).Z,
		HandRotation(LeftTilt, FRotator::ZeroRotator).RotateVector(FVector(0.f, 0.f, 1.f)).X,
		HandRotation(LeftTilt, FRotator::ZeroRotator).RotateVector(FVector(0.f, 0.f, 1.f)).Y,
		HandRotation(LeftTilt, FRotator::ZeroRotator).RotateVector(FVector(0.f, 0.f, 1.f)).Z);

	const bool bTown = GetWorld() && GetWorld()->GetMapName().Contains(TEXT("TownLevel"));
	const FVector TorchFlameOffset(0.f, 0.f, 27.f);
	FDDTorchFlicker Flame;
	if (DDAttachTorchFire(Owner, RightHand, TorchFlameOffset, Flame))
	{
		// The plugin's quad is 27.6 cm tall and rises from its origin. The flicker sets the flame's own scale to about 1.0
		// every frame, so the 14 cm size goes on a parent instead: a scale-only component at the stick top (0, 0, 27) cm,
		// scaled to 14 / 27.6. The flame is moved under it with its foot at that component's origin. The light goes to the
		// flame's centre (27 + 7 cm); it stays where the flame is.
		const float FlameScale = 14.f / 27.6f;
		if (USceneComponent* FlameRoot = Flame.GlowMesh.Get())
		{
			if (USceneComponent* FlameSize = NewObject<USceneComponent>(Owner, TEXT("HandTorchFlameSize")))
			{
				FlameSize->SetupAttachment(RightHand);
				FlameSize->SetRelativeLocation(TorchFlameOffset);
				FlameSize->SetRelativeScale3D(FVector(FlameScale));
				FlameSize->RegisterComponent();
				FlameRoot->AttachToComponent(FlameSize, FAttachmentTransformRules::KeepRelativeTransform);
				// T007 round d, mend 2 check: where the held flame really is in the world (stick top = hand + tilt x (0,0,27)).
				UE_LOG(LogTemp, Log, TEXT("DDEVENT torch_flame hand=(%.1f, %.1f, %.1f) stick_top=(%.1f, %.1f, %.1f) flame=(%.1f, %.1f, %.1f) size_scale=%.3f"),
					RightHand->GetComponentLocation().X, RightHand->GetComponentLocation().Y, RightHand->GetComponentLocation().Z,
					FlameSize->GetComponentLocation().X, FlameSize->GetComponentLocation().Y, FlameSize->GetComponentLocation().Z,
					FlameRoot->GetComponentLocation().X, FlameRoot->GetComponentLocation().Y, FlameRoot->GetComponentLocation().Z,
					FlameSize->GetComponentScale().X);
			}
			FlameRoot->SetRelativeLocation(FVector::ZeroVector);
				// T007 round d, mend 3 check (after the zeroing): the flame's final world place, its visibility and its scale.
				UE_LOG(LogTemp, Log, TEXT("DDEVENT torch_final hand=(%.1f, %.1f, %.1f) flame=(%.1f, %.1f, %.1f) flame_visible=%d flame_scale=(%.3f, %.3f, %.3f)"),
					RightHand->GetComponentLocation().X, RightHand->GetComponentLocation().Y, RightHand->GetComponentLocation().Z,
					FlameRoot->GetComponentLocation().X, FlameRoot->GetComponentLocation().Y, FlameRoot->GetComponentLocation().Z,
					FlameRoot->IsVisible() ? 1 : 0,
					FlameRoot->GetComponentScale().X, FlameRoot->GetComponentScale().Y, FlameRoot->GetComponentScale().Z);
		}
		if (UPointLightComponent* FlameLight = Flame.Light.Get())
		{
			FlameLight->SetRelativeLocation(FVector(0.f, 0.f, 34.f));
		}
		Flame.BaseIntensity = bTown ? 0.5f : 5.0f;
		if (UPointLightComponent* L = Flame.Light.Get())
		{
			L->SetAttenuationRadius(900.0f);
		}
		if (bTown && Flame.Glow.Get())
		{
			Flame.Glow.Get()->SetVectorParameterValue(TEXT("FlameTint"), FLinearColor(1.4f, 0.95f, 0.4f));
		}
		TorchFlicker.Add(Flame);
	}

	if (UDDGameStore* Store = UDDGameStore::Get(GetWorld()))
	{
		Store->OnChanged.AddDynamic(this, &UDDViewArmsComponent::Refresh);
	}

	Refresh();
	PlayMove(ClipIdle);
}

void UDDViewArmsComponent::EndPlay(const EEndPlayReason::Type Reason)
{
	if (UDDGameStore* Store = UDDGameStore::Get(GetWorld()))
	{
		Store->OnChanged.RemoveDynamic(this, &UDDViewArmsComponent::Refresh);
	}
	Super::EndPlay(Reason);
}

// Loads a hand model into a part and tints it. A missing model logs DDEVENT missing_hand once per id: the right part
// falls back to the bare fist (bFistFallback), the left part hides. Never a box.
bool UDDViewArmsComponent::SetHandModel(UStaticMeshComponent* Part, FName ModelId, bool bFistFallback)
{
	if (!Part)
	{
		return false;
	}
	UStaticMesh* Mesh = LoadHand(ModelId);
	if (!Mesh)
	{
		if (!MissingLogged.Contains(ModelId))
		{
			MissingLogged.Add(ModelId);
			UE_LOG(LogTemp, Log, TEXT("DDEVENT missing_hand %s"), *ModelId.ToString());
		}
		if (bFistFallback && ModelId != FistId)
		{
			return SetHandModel(Part, FistId, false);
		}
		Part->SetStaticMesh(nullptr);
		Part->SetVisibility(false);
		return false;
	}
	Part->SetStaticMesh(Mesh);
	TintPart(Part);
	Part->SetVisibility(true);
	return true;
}

void UDDViewArmsComponent::TintPart(UStaticMeshComponent* Part)
{
	if (!Part)
	{
		return;
	}
	// T008 hands: the last tint left a copy of each material on the part. The copy is named by the engine, not "skin",
	// so DDAssets::Tint (which matches by the name it finds) skipped it and the first colour stuck. The copies are
	// cleared here, so every tint starts from the imported materials. The log line lists the names found before clearing.
	FString Seen;
	const int32 SeenCount = Part->GetNumMaterials();
	for (int32 Slot = 0; Slot < SeenCount; ++Slot)
	{
		const UMaterialInterface* M = Part->GetMaterial(Slot);
		Seen += FString::Printf(TEXT("%s%s"), Slot > 0 ? TEXT(",") : TEXT(""), M ? *M->GetName() : TEXT("none"));
	}
	Part->EmptyOverrideMaterials();
	if (!Part->GetStaticMesh())
	{
		UE_LOG(LogTemp, Log, TEXT("DDEVENT hand_tint %s no_mesh"), *Part->GetName());
		return;
	}
	// T007 round d: every material slot of the part gets HandBrightness on top of its colour. Skin and sleeve use
	// their own tints; any other slot is plain white at that brightness.
	const FLinearColor Dim(HandBrightness, HandBrightness, HandBrightness, 1.f);
	// T008 hands, sw-hand-cold-3: in TOWN the skin slot is written without the 0.45 dim, so the hand carries the same
	// albedo as the townspeople's skin (DDBodies: tone ratio only, no dim). The dungeon keeps HandBrightness, so the
	// torchlit look there is unchanged. Sleeve and the other slots keep the dim everywhere.
	// Same test as ADDDemoGameMode::IsTownWorld, which is private there: the town level's map name.
	const UWorld* HandWorld = Part->GetWorld();
	const bool bTownHand = HandWorld && HandWorld->GetMapName().Contains(TEXT("TownLevel"));
	const float SkinDimValue = bTownHand ? 1.f : HandBrightness;
	const FLinearColor SkinDim(SkinDimValue, SkinDimValue, SkinDimValue, 1.f);
	const FLinearColor SkinWrite = SkinTint * SkinDim;
	const FLinearColor ClothWrite = ClothTint * Dim;
	// T008 hands, sw-hand-5: in TOWN the skin is written from the skin base in linear light, times the tone ratio (see
	// SetTownSkin). The 0.96 cap of sw-hand-cold-4 is removed: it only hid the imported colour being too bright and blue.
	// The dungeon keeps the imported colour times HandBrightness, so the torchlit look there is unchanged.
	const FLinearColor SkinOut = bTownHand ? FLinearColor(FDDRules::Get().SkinBase()) * SkinTint : SkinWrite;
	UE_LOG(LogTemp, Log, TEXT("DDEVENT hand_tint %s mesh=%s names_before=[%s] skin_write=(%.3f %.3f %.3f) cloth_write=(%.3f %.3f %.3f) dim=%.3f skin_dim=%.3f town=%d"),
		*Part->GetName(), *Part->GetStaticMesh()->GetName(), *Seen,
		SkinOut.R, SkinOut.G, SkinOut.B, ClothWrite.R, ClothWrite.G, ClothWrite.B, HandBrightness, SkinDimValue, bTownHand ? 1 : 0);
	if (bTownHand)
	{
		SetSkinColour(Part, SkinOut);
	}
	else
	{
		DDAssets::Tint(Part, TArray<FName>{ FName(TEXT("skin")) }, SkinOut);
	}
	DDAssets::Tint(Part, TArray<FName>{ FName(TEXT("sleeve")) }, ClothWrite);
	// DDAssets::Tint matches by material name, so the loop reads each slot's material name.
	const TArray<FStaticMaterial>& Mats = Part->GetStaticMesh()->GetStaticMaterials();
	for (int32 Slot = 0; Slot < Mats.Num(); ++Slot)
	{
		const FName MatName = Mats[Slot].MaterialInterface ? Mats[Slot].MaterialInterface->GetFName() : NAME_None;
		if (MatName != NAME_None && MatName != FName(TEXT("skin")) && MatName != FName(TEXT("sleeve")))
		{
			DDAssets::Tint(Part, TArray<FName>{ MatName }, Dim);
			// T008 hands, sw-hand-5: the knife's metal is duller (less mirror, so no bright white line on the edge).
			if (MatName == FName(TEXT("metal")) || MatName == FName(TEXT("metal_edge")))
			{
				if (UMaterialInstanceDynamic* Blade = Cast<UMaterialInstanceDynamic>(Part->GetMaterial(Slot)))
				{
					Blade->SetScalarParameterValue(TEXT("MetallicFactor"), BladeMetallic);
					Blade->SetScalarParameterValue(TEXT("RoughnessFactor"), BladeRoughness);
				}
			}
		}
	}
}

void UDDViewArmsComponent::ApplyTints(const FDDCharacter& C)
{
	const FArmsTints T = ArmsTintsFor(C.Looks);
	SkinTint = T.Skin;
	ClothTint = T.Cloth;
	TintPart(RightHand.Get());
	TintPart(LeftHand.Get());
}

// The left part: hand_cast during Cast, then back to the shield's hand (hand_<Equipment.Shield.Id>), or nothing.
void UDDViewArmsComponent::ShowLeft()
{
	const FName Want = (CurrentClip == ClipCast) ? CastHandId : ShieldId;
	if (Want == ShownLeft)
	{
		return;
	}
	ShownLeft = Want;
	if (Want.IsNone())
	{
		LeftHand->SetVisibility(false);
		return;
	}
	SetHandModel(LeftHand.Get(), Want, false);
}

// Picks the right hand's model (hand_<Equipment.Weapon.Id>, or the bare fist when empty) and the left hand's shield.
// A new right model rises from below its place (RiseTime). The torch sits in the weapon slot, so its flame lights
// when the torch is the right hand's model. Body f scales both hands to 0.92.
void UDDViewArmsComponent::ApplyHeldModels(const FDDCharacter& C)
{
	bBodyFemale = (C.Looks.Body == BodyFemale);
	const float Scale = bBodyFemale ? 0.92f : 1.f;
	RightHand->SetRelativeScale3D(FVector(Scale));
	LeftHand->SetRelativeScale3D(FVector(Scale));

	const FName WeaponId = C.Equipment.Weapon.IsEmpty() ? FistId : C.Equipment.Weapon.Id;
	ShieldId = C.Equipment.Shield.IsEmpty() ? NAME_None : C.Equipment.Shield.Id;
	bTorchLit = (WeaponId == TorchId);
	HeldWeaponId = WeaponId;

	if (WeaponId != ShownRight)
	{
		if (bHasRight)
		{
			RiseStart = Clock;
		}
		ShownRight = WeaponId;
		SetHandModel(RightHand.Get(), WeaponId, true);
	}
	bHasRight = true;

	// Force ShowLeft to reconsider the shield, including the case where the shield is now gone.
	ShownLeft = NAME_None;
	if (ShieldId.IsNone() && CurrentClip != ClipCast)
	{
		LeftHand->SetVisibility(false);
	}
	ShowLeft();
}

// Called when the store changes (OnChanged) and at BeginPlay: reads the active character and shows its hands.
void UDDViewArmsComponent::Refresh()
{
	if (!RightHand || !LeftHand)
	{
		return; // BeginPlay has not built the parts yet; the next call after it will do the work
	}
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	FDDCharacter C;
	bHasBody = Store && Store->GetCharacter(Store->GetActiveCharacterId(), C);
	if (!bHasBody)
	{
		ShownRight = NAME_None;
		ShownLeft = NAME_None;
		ShieldId = NAME_None;
		bHasRight = false;
		bTorchLit = false;
		if (RightHand) RightHand->SetVisibility(false);
		if (LeftHand) LeftHand->SetVisibility(false);
		return;
	}
	ApplyTints(C);
	ApplyHeldModels(C);
}

bool UDDViewArmsComponent::PawnMoving() const
{
	const APawn* Pawn = Cast<APawn>(GetOwner());
	if (!Pawn)
	{
		return false;
	}
	const FVector V = Pawn->GetVelocity();
	return FVector2D(V.X, V.Y).SizeSquared() > FMath::Square(WalkSpeed);
}

// A wall nearer than WallRange along the view pulls both hands back: up to WallPullMax at contact, none at WallRange.
float UDDViewArmsComponent::WallPull() const
{
	const APawn* Pawn = Cast<APawn>(GetOwner());
	UWorld* World = GetWorld();
	if (!Pawn || !World)
	{
		return 0.f;
	}
	const UCameraComponent* Cam = Pawn->FindComponentByClass<UCameraComponent>();
	const FVector Start = Cam ? Cam->GetComponentLocation() : Pawn->GetActorLocation();
	const FVector Dir = Cam ? Cam->GetForwardVector() : Pawn->GetActorForwardVector();
	FHitResult Hit;
	FCollisionQueryParams Params(SCENE_QUERY_STAT(DDViewArmsWall), false, Pawn);
	if (!World->LineTraceSingleByChannel(Hit, Start, Start + Dir * WallRange, ECC_Visibility, Params))
	{
		return 0.f;
	}
	return WallPullMax * FMath::Clamp((WallRange - Hit.Distance) / WallRange, 0.f, 1.f);
}

// Length of a move in seconds: Idle is its cycle; one-shot moves run once. A Swing lasts the held weapon's own swing_s
// from the item data (the same value DDCombat.cpp uses for its blow timer), or SwingTime when the item has none.
// Heavy weapons (hatchet 0.9, staff 0.8 in items.json) are longer only through their own data.
float UDDViewArmsComponent::MoveDuration(FName Clip) const
{
	if (Clip == ClipIdle) return IdlePeriod;
	if (Clip == ClipSwing || Clip == ClipSwing2)
	{
		const FDDItem* Item = FDDRules::Get().FindItem(HeldWeaponId.IsNone() ? FistId : HeldWeaponId);
		// T008 fatigue: a Weary hero's arm swings as slowly as the blow timer does.
		UDDGameStore* FatStore = UDDGameStore::Get(GetWorld());
		const float Base = (Item && Item->SwingSeconds > 0.f) ? Item->SwingSeconds : SwingTime;
		return FatStore ? Base * FatStore->WearyTimerMult() : Base;
	}
	if (Clip == ClipCast) return CastTime;
	if (Clip == ClipBlock) return BlockTime;
	if (Clip == ClipHurt) return HurtTime;
	return 0.f;
}

float UDDViewArmsComponent::MoveLength(FName Clip) const
{
	return MoveDuration(Clip);
}

// Starts a move. Idle and Block hold (Block until the next move); the others play once and return to Idle.
// A left-hand change (Cast) is shown at once.
void UDDViewArmsComponent::PlayMove(FName Clip)
{
	CurrentClip = Clip;
	ClipStart = Clock;
	ClipEndTime = Clock + MoveDuration(Clip);
	bLooping = (Clip == ClipIdle);
	bHoldLast = (Clip == ClipBlock);
	ShowLeft();
}

// Puts every part where its move says this frame. Places and tilts come from the list at the top of this file.
void UDDViewArmsComponent::PoseParts(float DeltaTime)
{
	const float BlockTarget = (CurrentClip == ClipBlock) ? 1.f : 0.f;
	BlockBlend = FMath::FInterpConstantTo(BlockBlend, BlockTarget, DeltaTime, 1.f / BlockTime);
	WalkBlend = FMath::FInterpConstantTo(WalkBlend, (bLooping && PawnMoving()) ? 1.f : 0.f, DeltaTime, 1.f / WalkBlendTime);

	// Walk moves its phase by ground speed, so the figure of eight keeps in step with the walk.
	if (bLooping && PawnMoving())
	{
		const APawn* Pawn = Cast<APawn>(GetOwner());
		const float Speed = Pawn ? FVector2D(Pawn->GetVelocity().X, Pawn->GetVelocity().Y).Size() : 0.f;
		WalkPhase = FMath::Fmod(WalkPhase + 2.f * PI * Speed * DeltaTime / WalkStride, 2.f * PI);
	}

	// One-shot moves: T runs from the move's start, Dur is its length; the Arc (0 before and after) serves the Hurt push.
	const float T = Clock - ClipStart;
	const float Dur = MoveDuration(CurrentClip);
	const bool bOneShot = !bLooping && !bHoldLast && Dur > 0.f && T >= 0.f && T < Dur;
	const float Arc = bOneShot ? FMath::Sin(PI * T / Dur) : 0.f;

	// Idle breath (0.4 cm over IdlePeriod) and the figure-of-eight Walk, which fades in with WalkBlend.
	const float Breath = IdleBreath * 0.5f * (1.f - FMath::Cos(2.f * PI * Clock / IdlePeriod)) * (1.f - WalkBlend);
	const float WalkY = WalkHalfWidth * FMath::Sin(WalkPhase) * WalkBlend;
	const float WalkZ = WalkHalfHeight * FMath::Sin(2.f * WalkPhase) * WalkBlend;
	const float Pull = WallPull();
	const bool bSwing = (CurrentClip == ClipSwing) || (CurrentClip == ClipSwing2);
	const bool bHurt = (CurrentClip == ClipHurt);
	const bool bCast = (CurrentClip == ClipCast);
	const bool bHasShield = !ShieldId.IsNone();

	// Right hand: rise after a new weapon, then the swing or punch, the Block turn, the hurt push and the wall pull.
	FVector RightPlace = RightRestPlace;
	FRotator RExtra = FRotator::ZeroRotator;
	if (bSwing && bOneShot)
	{
		// The blow lands at Dur x BlowFraction, the same moment DDCombat.cpp lands it.
		const float Blow = Dur * BlowFraction;
		if (ShownRight == FistId)
		{
			// Bare fist: 24 cm straight forward, furthest on the blow, back to rest by the end of the move.
			const float P = (T < Blow) ? Smooth(T / Blow) : 1.f - Smooth((T - Blow) / FMath::Max(Dur - Blow, 0.01f));
			RightPlace.X += PunchReach * P;
		}
		else
		{
			// The through is centred on the blow, so its middle falls exactly on it.
			const float Side = (CurrentClip == ClipSwing2) ? -1.f : 1.f;
			const float TStart = Blow - ThroughTime * 0.5f;
			const float TEnd = Blow + ThroughTime * 0.5f;
			const FVector Wind(SwingWindPlace.X, Side * SwingWindPlace.Y, SwingWindPlace.Z);
			const FVector Finish(SwingEndPlace.X, Side * SwingEndPlace.Y, SwingEndPlace.Z);
			if (T < TStart)
			{
				// Wind-up: back and up to the right, the blade turned back.
				const float K = Smooth(T / TStart);
				RightPlace = FMath::Lerp(RightRestPlace, Wind, K);
				RExtra.Pitch = SwingWindPitch * K;
			}
			else if (T < TEnd)
			{
				// Through: across the view, blade leading.
				const float K = Smooth((T - TStart) / ThroughTime);
				RightPlace = FMath::Lerp(Wind, Finish, K);
				RExtra.Pitch = SwingWindPitch * (1.f - K);
				RExtra.Yaw = Side * SwingBlade * K;
			}
			else
			{
				// Recovery: back to rest.
				const float K = Smooth((T - TEnd) / FMath::Max(Dur - TEnd, 0.01f));
				RightPlace = FMath::Lerp(Finish, RightRestPlace, K);
				RExtra.Yaw = Side * SwingBlade * (1.f - K);
			}
		}
	}
	if (CurrentClip == ClipBlock && !bHasShield)
	{
		RExtra.Roll += BlockTurn * Smooth(BlockBlend);   // no shield: the weapon turns across the view
	}
	FVector RightLoc = RightPlace + FVector(0.f, WalkY, Breath + WalkZ);
	RightLoc.Z -= RiseDrop * (1.f - Smooth((Clock - RiseStart) / RiseTime));
	if (bHurt)
	{
		RightLoc.X -= HurtPush * Arc;
		RightLoc.Z -= HurtPush * Arc;
	}
	RightLoc.X -= Pull;

	// Left hand: the shield's Block place (only with a shield), the Cast motion, the hurt push and the wall pull.
	FVector LeftPlace = FMath::Lerp(LeftRestPlace, BlockPlace, Smooth(BlockBlend) * (bHasShield ? 1.f : 0.f));
	if (bCast)
	{
		const FVector Low = LeftRestPlace + FVector(0.f, 0.f, -CastDrop);
		if (T < CastRiseTime)
		{
			LeftPlace = FMath::Lerp(Low, CastPlace, Smooth(T / CastRiseTime));    // rises from below
		}
		else if (T < CastPushAt)
		{
			LeftPlace = CastPlace;                                               // holds, palm forward
		}
		else if (T < CastSinkAt)
		{
			LeftPlace = CastPlace + FVector(CastPush * Smooth((T - CastPushAt) / CastPushTime), 0.f, 0.f);
		}
		else
		{
			LeftPlace = FMath::Lerp(CastPlace + FVector(CastPush, 0.f, 0.f), LeftRestPlace,
				Smooth((T - CastSinkAt) / FMath::Max(CastTime - CastSinkAt, 0.01f)));
		}
	}
	FVector LeftLoc = LeftPlace + FVector(0.f, WalkY, Breath + WalkZ);
	if (bHurt)
	{
		LeftLoc.X -= HurtPush * Arc;
		LeftLoc.Z -= HurtPush * Arc;
	}
	LeftLoc.X -= Pull;

	RightHand->SetRelativeLocation(RightLoc);
	RightHand->SetRelativeRotation(HandRotation(RightTilt, RExtra));
	LeftHand->SetRelativeLocation(LeftLoc);
	LeftHand->SetRelativeRotation(HandRotation(LeftTilt, FRotator::ZeroRotator));
}

void UDDViewArmsComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	Clock += DeltaTime;

	if (!bLooping && !bHoldLast && Clock >= ClipEndTime)
	{
		PlayMove(ClipIdle);
	}
	if (RightHand && LeftHand)
	{
		PoseParts(DeltaTime);
	}
	DDUpdateTorchFlicker(TorchFlicker, Clock, bTorchLit && bHasBody, 1.0f);

	// T008 hands fault 2 mend. The one readout run showed the held torch's flame and light away from the stick top
	// (about 17 cm sideways) and the flame at about twice its set size (world scale about 1.0, not 0.507). So once the
	// flicker has set the flame's wobble, pin the flame to the stick top and the light to the hand's light place, and
	// give the flame its set size times the hand's scale, every tick the torch is lit.
	if (bTorchLit && bHasBody && RightHand && TorchFlicker.Num() > 0)
	{
		const float TorchFlameSizeK = 14.f / 27.6f; // the same value as FlameScale in BeginPlay
		USceneComponent* FlameRoot = TorchFlicker[0].GlowMesh.Get();
		if (FlameRoot)
		{
			const FTransform HandXf = RightHand->GetComponentTransform();
			FlameRoot->SetWorldLocation(HandXf.TransformPosition(FVector(0.f, 0.f, 27.f)));
			FlameRoot->SetWorldScale3D(FlameRoot->GetRelativeScale3D() * TorchFlameSizeK * HandXf.GetScale3D());
		}
		if (USceneComponent* LightComp = TorchFlicker[0].Light.Get())
		{
			LightComp->SetWorldLocation(RightHand->GetComponentTransform().TransformPosition(FVector(0.f, 0.f, 34.f)));
		}
	}
}

// The subsystem only finds or makes the hands component on the player's pawn. The hands are built when first asked for.
void UDDViewArmsSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
}

UDDViewArmsComponent* UDDViewArmsSubsystem::EnsureOnPlayer()
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return nullptr;
	}
	APlayerController* PC = World->GetFirstPlayerController();
	APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	if (!Pawn)
	{
		return nullptr;
	}
	if (UDDViewArmsComponent* Existing = Pawn->FindComponentByClass<UDDViewArmsComponent>())
	{
		return Existing;
	}
	UDDViewArmsComponent* Comp = NewObject<UDDViewArmsComponent>(Pawn, TEXT("DDViewArms"));
	Pawn->AddInstanceComponent(Comp);
	Comp->RegisterComponent();
	return Comp;
}

namespace DDViewArms
{
	UDDViewArmsComponent* Get(const UWorld* World)
	{
		if (!World)
		{
			return nullptr;
		}
		UDDViewArmsSubsystem* Sub = const_cast<UWorld*>(World)->GetSubsystem<UDDViewArmsSubsystem>();
		return Sub ? Sub->EnsureOnPlayer() : nullptr;
	}
}
