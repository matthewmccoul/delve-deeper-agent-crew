// DDBodies.cpp
// T007 (sw-body): the player dies. The death sequence, and the dead character's body on the dungeon floor.
// Version 0.1 | task T007 | author development-software-engineer (sw-body) | status: written, not built
// Inputs read: work/T007/design/parts.md, work/T007/briefs/T007-sw-body.md, DDGameStore.h, DDGameTypes.h,
//              DDDemoInteractable.h, DDDemoDirector.cpp, DDBodies.h (this task).
// Evidence: STATIC (inspection only; not built, not run).

#include "DDBodies.h"

#include "Camera/PlayerCameraManager.h"
#include "DDAssets.h"
#include "DDDemoDirector.h"
#include "DDGameStore.h"
#include "DDMenu.h"
#include "DDRules.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "EngineUtils.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"

namespace
{
	// Timings of the death sequence, in seconds and centimetres. Chosen by the engineer; QA confirms in game.
	constexpr float DeathTurnSeconds = 1.5f;   // the view sinks and turns to its side over this time
	constexpr float DeathFadeSeconds = 0.6f;   // the screen darkens over this time, starting when the turn ends
	constexpr float DeathMenuSeconds = 2.1f;   // the death menu opens once the fade is done
	constexpr float DeathSinkCm = 90.f;        // the pawn drops this far (eye at +110 goes to about +20)
	constexpr float DeathRollDeg = 90.f;       // the control rotation rolls this far, to the side
	constexpr float BodyLiftCm = 12.f;         // lifts the lying body off the floor
	const TCHAR* const PlainShapePath = TEXT("/Engine/BasicShapes/Cube.Cube");

	// Loads one part by name from the body's folder (/Game/T007/<body_m|body_f>). A part that is not set (NAME_None)
	// or not there yet gives nullptr. DDAssets finds the importer's real folders.
	USkeletalMesh* LoadPart(const FString& BodyKey, FName Part)
	{
		return DDAssets::Skeletal(FDDRules::Get().BodyFolder(FName(*BodyKey)), Part);
	}
}

void DDBodies::PlaceBodies(UWorld* World)
{
	if (!World)
	{
		return;
	}
	if (UDDBodiesSubsystem* Sub = World->GetSubsystem<UDDBodiesSubsystem>())
	{
		Sub->PlaceNow();
	}
}

// ---------------------------------------------------------------------------------------------
// ADDBodyInteractable: one body on the floor.
// ---------------------------------------------------------------------------------------------

namespace
{
	// A colour as a multiplier: the value divided by the base, per channel (looks.json: "tone/base_hex per channel").
	// The same rule as DDCreatePreview.cpp (T008 sw-preview-7): both colours in linear light, since the material multiplies in linear light.
		// A shared helper can replace both copies later.
	FLinearColor TintRatio(const FColor& Value, const FColor& Base)
	{
		const FLinearColor ValLin = FLinearColor::FromSRGBColor(Value);
		const FLinearColor BaseLin = FLinearColor::FromSRGBColor(Base);
		return FLinearColor(
			BaseLin.R > 0.0f ? ValLin.R / BaseLin.R : 1.0f,
			BaseLin.G > 0.0f ? ValLin.G / BaseLin.G : 1.0f,
			BaseLin.B > 0.0f ? ValLin.B / BaseLin.B : 1.0f,
			1.0f);
	}

	// The colour list entry, or white when the list is empty or the place is out of range.
	FColor TintPick(const TArray<FColor>& List, int32 Place)
	{
		if (List.Num() == 0)
		{
			return FColor::White;
		}
		return List.IsValidIndex(Place) ? List[Place] : List[0];
	}

}

void ADDBodyInteractable::Build(ADDDemoDirector* InDirector, const FString& InCharacterId, const FString& InName,
	const FDDAppearance& Looks, FName Gender)
{
	BodyName = InName;
	FDDRules& Rules = FDDRules::Get();
	const FLinearColor SkinTint = TintRatio(TintPick(Rules.SkinTones(), Looks.SkinTone), Rules.SkinBase());
	const FLinearColor HairTint = TintRatio(TintPick(Rules.HairColours(), Looks.HairColour), Rules.HairBase());
	const FLinearColor ClothTint = TintRatio(TintPick(Rules.ClothColours(), Looks.ClothColour), FColor::White);
	// T007 sw-tints: the imported materials each part's colour goes to (see DDAssets::Tint).
	const TArray<FName> SkinMaterials = { FName(TEXT("skin")) };
	const TArray<FName> HairMaterials = { FName(TEXT("hair")), FName(TEXT("cloth")) };
	const TArray<FName> ClothMaterials = { FName(TEXT("cloth")) };

	const FString BodyKey = Looks.Body.IsNone()
		? FString(Gender == FName(TEXT("f")) ? TEXT("body_f") : TEXT("body_m"))
		: Looks.Body.ToString();

	// Adds one part, lying on its back (pitch -90: the front faces up). Parts other than the body follow its pose.
	auto AddPart = [this](USkeletalMesh* PartMesh, USkeletalMeshComponent* Leader, const TArray<FName>& Materials, const FLinearColor& Tint) -> USkeletalMeshComponent*
	{
		USkeletalMeshComponent* Comp = NewObject<USkeletalMeshComponent>(this);
		Comp->SetupAttachment(GetRootComponent());
		Comp->RegisterComponent();
		Comp->SetRelativeLocation(FVector(0.f, 0.f, BodyLiftCm));
		Comp->SetRelativeRotation(FRotator(-90.f, 0.f, 0.f));
		Comp->SetSkeletalMesh(PartMesh);
		DDAssets::Tint(Comp, Materials, Tint);
		// As the markers do (T006): a body on the floor does not stop the pawn in a doorway.
		Comp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		// Each part has its own skeleton with the same bone names as the body's, so a layer follows the body's pose.
		if (Leader && PartMesh)
		{
			Comp->SetLeaderPoseComponent(Leader);
		}
		PartMeshes.Add(Comp);
		return Comp;
	};

	// The body itself first. Without it the body shows as a plain dark box. A missing face, hair, beard or clothes
	// part is simply left off.
	USkeletalMeshComponent* BodyComp = nullptr;
	if (USkeletalMesh* BodyMesh = LoadPart(BodyKey, FName(TEXT("body"))))
	{
		BodyComp = AddPart(BodyMesh, nullptr, SkinMaterials, SkinTint);
		// Face takes the skin tint on its skin; hair and beard the hair tint on hair and cloth; clothes the cloth tint on cloth.
		const struct { FName Key; TArray<FName> Materials; FLinearColor Tint; } LayerParts[] = {
			{ Looks.Face, SkinMaterials, SkinTint }, { Looks.Hair, HairMaterials, HairTint },
			{ Looks.Beard, HairMaterials, HairTint }, { Looks.Clothes, ClothMaterials, ClothTint } };
		for (const auto& Layer : LayerParts)
		{
			if (USkeletalMesh* LayerMesh = LoadPart(BodyKey, Layer.Key))
			{
				AddPart(LayerMesh, BodyComp, Layer.Materials, Layer.Tint);
			}
		}
	}

	if (BodyComp)
	{
		// The model is shown, so the stand-in cube is hidden. Setup with no mesh only sets the id, name and label.
		Setup(InDirector, EDDDemoKind::Control, InCharacterId, InName, nullptr, FVector(1.f), FLinearColor::White);
		HideStandIn();
	}
	else
	{
		// The model is not there yet: a plain dark box about the length of a body.
		UStaticMesh* PlainShape = LoadObject<UStaticMesh>(nullptr, PlainShapePath);
		Setup(InDirector, EDDDemoKind::Control, InCharacterId, InName, PlainShape,
			FVector(1.8f, 0.6f, 0.3f), FLinearColor(0.12f, 0.10f, 0.08f));
	}
}

FString ADDBodyInteractable::GetPrompt() const
{
	return FString::Printf(TEXT("E  Carry %s home"), *BodyName);
}

void ADDBodyInteractable::Interact(bool bAlt)
{
	if (!bAlt)
	{
		CarryHome();
	}
}

void ADDBodyInteractable::GetActions(TArray<FDDDemoActionEntry>& Out) const
{
	FDDDemoActionEntry Entry;
	Entry.Action = EDDDemoAction::Use;
	Entry.Label = TEXT("Carry home");
	Out.Add(Entry);
}

void ADDBodyInteractable::RunAction(EDDDemoAction Action)
{
	if (Action == EDDDemoAction::Use)
	{
		CarryHome();
	}
}

void ADDBodyInteractable::CarryHome()
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}
	if (UDDGameStore* Store = UDDGameStore::Get(World))
	{
		Store->BringBodyHomeCarried(Id);
	}
	// The store's OnChanged places the bodies again. This call does it at once, in case that signal is late.
	if (UDDBodiesSubsystem* Sub = World->GetSubsystem<UDDBodiesSubsystem>())
	{
		Sub->PlaceNow();
	}
}

// ---------------------------------------------------------------------------------------------
// UDDBodiesSubsystem: places the bodies of this place, and runs the death sequence.
// ---------------------------------------------------------------------------------------------

TStatId UDDBodiesSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UDDBodiesSubsystem, STATGROUP_Tickables);
}

void UDDBodiesSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);

	UDDGameStore* Store = UDDGameStore::Get(&InWorld);
	BoundStore = Store;
	if (Store)
	{
		Store->OnDied.AddDynamic(this, &UDDBodiesSubsystem::HandleDied);
		Store->OnChanged.AddDynamic(this, &UDDBodiesSubsystem::HandleChanged);
	}
	PlaceNow();
}

void UDDBodiesSubsystem::Deinitialize()
{
	if (UDDGameStore* Store = BoundStore.Get())
	{
		Store->OnDied.RemoveAll(this);
		Store->OnChanged.RemoveAll(this);
	}
	BoundStore.Reset();

	for (const TWeakObjectPtr<ADDBodyInteractable>& Item : Placed)
	{
		if (ADDBodyInteractable* Body = Item.Get())
		{
			Body->Destroy();
		}
	}
	Placed.Reset();

	bDying = false;
	Super::Deinitialize();
}

void UDDBodiesSubsystem::Tick(float DeltaTime)
{
	if (!bDying)
	{
		return;
	}
	DyingElapsed += DeltaTime;
	const float Turn = FMath::Clamp(DyingElapsed / DeathTurnSeconds, 0.f, 1.f);

	// The view sinks and turns to its side over the first 1.5 seconds.
	if (APawn* Pawn = DyingPawn.Get())
	{
		Pawn->SetActorLocation(DyingStart - FVector(0.f, 0.f, DeathSinkCm * Turn),
			false, nullptr, ETeleportType::TeleportPhysics);
	}
	if (APlayerController* PC = DyingController.Get())
	{
		PC->SetControlRotation(FRotator(DyingRotation.Pitch, DyingRotation.Yaw, DyingRotation.Roll + DeathRollDeg * Turn));
	}

	// The screen darkens after the turn. It stays dark (bHoldWhenFinished).
	if (!bFadeStarted && DyingElapsed >= DeathTurnSeconds)
	{
		bFadeStarted = true;
		if (APlayerController* PC = DyingController.Get())
		{
			if (APlayerCameraManager* Cam = PC->PlayerCameraManager)
			{
				Cam->StartCameraFade(0.f, 1.f, DeathFadeSeconds, FLinearColor::Black, false, true);
			}
		}
	}

	// Then the death menu opens, once. T007 mend 1: a page already open is closed first.
	if (!bMenuOpened && DyingElapsed >= DeathMenuSeconds)
	{
		UDDMenu* Menu = UDDMenu::Get(GetWorld());
		if (Menu)
		{
			if (Menu->IsOpen())
			{
				Menu->Close();
			}
			Menu->Open(TEXT("death"));
		}
		bMenuOpened = true;
		bDying = false;
		bHeldAfterDeath = true;
		if (!Menu || !Menu->IsOpen())
		{
			UE_LOG(LogTemp, Warning, TEXT("T007 death page did not open"));
		}
	}
}

void UDDBodiesSubsystem::PlaceNow()
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}
	UDDGameStore* Store = BoundStore.Get();
	if (!Store)
	{
		Store = UDDGameStore::Get(World);
		BoundStore = Store;
	}
	if (!Store)
	{
		return;
	}

	// "Lying in this place": the place the active adventurer is in now.
	EDDPlace CurrentPlace = EDDPlace::Town;
	FDDCharacter Active;
	if (Store->GetCharacter(Store->GetActiveCharacterId(), Active))
	{
		CurrentPlace = Active.Place;
	}

	const FDDGame Game = Store->GetCurrentGame();

	// Skip the work when nothing that shows on the floor has changed.
	FString Signature = FString::Printf(TEXT("%d|"), static_cast<int32>(CurrentPlace));
	for (const FDDBody& Body : Game.Bodies)
	{
		Signature += FString::Printf(TEXT("%s:%d:%d:%s;"), *Body.CharacterId, static_cast<int32>(Body.State),
			static_cast<int32>(Body.Place), *Body.Position.ToString());
	}
	if (Signature == LastSignature)
	{
		return;
	}
	LastSignature = Signature;

	for (const TWeakObjectPtr<ADDBodyInteractable>& Item : Placed)
	{
		if (ADDBodyInteractable* Old = Item.Get())
		{
			Old->Destroy();
		}
	}
	Placed.Reset();

	ADDDemoDirector* Director = nullptr;
	for (TActorIterator<ADDDemoDirector> It(World); It; ++It)
	{
		Director = *It;
		break;
	}

	for (const FDDBody& Body : Game.Bodies)
	{
		if (Body.State == EDDBodyState::Home || Body.Place != CurrentPlace)
		{
			continue;
		}

		FString Name = Body.CharacterId;
		FName Gender = NAME_None;
		FDDAppearance Looks;
		FDDCharacter Dead;
		if (Store->GetCharacter(Body.CharacterId, Dead))
		{
			Name = Dead.Name;
			Gender = Dead.Gender;
			Looks = Dead.Looks;
		}

		ADDBodyInteractable* Item = World->SpawnActor<ADDBodyInteractable>(Body.Position, FRotator::ZeroRotator);
		if (!Item)
		{
			continue;
		}
		Item->Build(Director, Body.CharacterId, Name, Looks, Gender);
		Placed.Add(Item);
	}
}

void UDDBodiesSubsystem::HandleDied(FString CharacterId)
{
	// The store raises OnDied only for the active adventurer, so the id is not needed here.
	DyingCharacterId = CharacterId;
	StartDeathSequence();
}

void UDDBodiesSubsystem::HandleChanged()
{
	// T007 mend 1: once another hero is active (a Switch or a new hero), the dead view stands up again.
	if (bHeldAfterDeath)
	{
		UDDGameStore* Store = BoundStore.Get();
		if (!Store)
		{
			Store = UDDGameStore::Get(GetWorld());
		}
		if (Store && Store->GetActiveCharacterId() != DyingCharacterId)
		{
			RestoreAfterDeath();
		}
	}
	PlaceNow();
}

void UDDBodiesSubsystem::RestoreAfterDeath()
{
	bHeldAfterDeath = false;
	APlayerController* PC = UGameplayStatics::GetPlayerController(GetWorld(), 0);
	if (!PC)
	{
		return;
	}
	// The pawn returns to the height it had before the sink, if it is still the same pawn.
	if (APawn* Pawn = PC->GetPawn())
	{
		if (Pawn == DyingPawn.Get())
		{
			Pawn->SetActorLocation(DyingStart, false, nullptr, ETeleportType::TeleportPhysics);
		}
	}
	// Upright: the roll of the turn is removed, pitch and yaw are kept.
	FRotator Upright = PC->GetControlRotation();
	Upright.Roll = 0.f;
	PC->SetControlRotation(Upright);
	// The black fade from the death is faded back out.
	if (APlayerCameraManager* Cam = PC->PlayerCameraManager)
	{
		Cam->StartCameraFade(1.f, 0.f, 1.f, FLinearColor::Black, false, false);
	}
	UE_LOG(LogTemp, Display, TEXT("T007 death view restored: upright, pawn at height, fade cleared"));
}

// T008 after-death mend: the one clear point for New Game, New character and Load. A save made before the death
// keeps the same hero active, so HandleChanged never sees a change; this clears the held view for that case too.
void UDDBodiesSubsystem::ClearFallenState()
{
	// The death page belongs to the fallen hero: it is closed here, which also lifts the pause it made, so the
	// placement that follows (and its store travel timer) runs in a world that is not stood still.
	// This runs before the flag check: RestoreAfterDeath may already have cleared the held flags (run 3 of T008),
	// and the page and its pause must still go. Any other page (creation, a load's save page) is left alone.
	if (UDDMenu* Menu = UDDMenu::Get(GetWorld()))
	{
		if (Menu->IsOpen() && Menu->CurrentPage() == FName(TEXT("death")))
		{
			Menu->Close();
			UE_LOG(LogTemp, Display, TEXT("T008 death page closed for a living active hero"));
		}
	}
	if (!bHeldAfterDeath && !bDying)
	{
		return;
	}
	bDying = false;
	bFadeStarted = false;
	bMenuOpened = false;
	RestoreAfterDeath();
	UE_LOG(LogTemp, Display, TEXT("T008 fallen state cleared for a living active hero"));
}

void UDDBodiesSubsystem::StartDeathSequence()
{
	// One death, one sequence: a second OnDied while the sequence runs or its page is held is ignored.
	if (bDying || bHeldAfterDeath)
	{
		return;
	}
	APlayerController* PC = UGameplayStatics::GetPlayerController(GetWorld(), 0);
	APawn* Pawn = PC ? PC->GetPawn() : nullptr;

	DyingController = PC;
	DyingPawn = Pawn;
	DyingStart = Pawn ? Pawn->GetActorLocation() : FVector::ZeroVector;
	DyingRotation = PC ? PC->GetControlRotation() : FRotator::ZeroRotator;
	DyingElapsed = 0.f;
	bFadeStarted = false;
	bMenuOpened = false;
	bDying = true;
}
