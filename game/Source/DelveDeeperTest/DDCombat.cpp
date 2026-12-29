// DDCombat.cpp
// Version: T007 sw-fight draft 1. Task: T007. Author: development-software-engineer.
// Status: STATIC (written, not built). Header: DDCombat.h in this folder.
// Proposed numbers are marked PROPOSAL; they are not approved rules.

#include "DDCombat.h"

#include "Camera/CameraComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h" // T008 sw-float-1: project a float into the view
#include "Kismet/GameplayStatics.h"
#include "Stats/Stats.h"
#include "Styling/CoreStyle.h"
#include "DDSound.h" // T008 sound
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SSpacer.h"
#include "Widgets/SOverlay.h"

#include "DDGameStore.h"
#include "DDGameTypes.h"
#include "DDRules.h"
#include "DDSceneCreature.h"
#include "DDSpell.h"      // PROPOSAL include name: sw-spells file. Check at join.
#include "DDViewArms.h"   // PROPOSAL include name: sw-arms file. Check at join.
#include "DDChest.h"      // T008 sw-no-mana: UDDChestSubsystem::Say, the refusal line route.

namespace
{
    // The blow lands at this share of the swing time (PROPOSAL).
    constexpr float kBlowFraction = 0.5f;
    // Radius of the sphere sweep in front of the camera, in cm (PROPOSAL).
    constexpr float kSweepRadiusCm = 40.f;
    // Walking speed factor while blocking (PROPOSAL; the brief says only "lowers walking speed").
    constexpr float kBlockSpeedFactor = 0.5f;
    // Floating text: seconds alive, cm risen, world size of the letters (PROPOSAL).
    constexpr float kFloatSeconds = 1.2f;
    constexpr float kFloatRiseCm = 60.f;
    constexpr float kTextWorldSizeCm = 24.f;
    // T008 sw-talk-names: the letters and the rise are scaled by camera distance, so the on-screen size stays steady.
    // kTextRefDistCm is the camera distance at which the numbers above apply (PROPOSAL).
    constexpr float kTextRefDistCm = 300.f;
    constexpr float kTextMinCm = 6.f;
    constexpr float kTextMaxCm = 60.f;
    // T008 fight view (sw-fight-view-2): the dark edge is eight black copies, offset by this fraction of the letter size (PROPOSAL).
    constexpr float kEdgeFrac = 0.08f;
    constexpr float kEdgeDy[8] = {1.f, 1.f, 0.f, -1.f, -1.f, -1.f, 0.f, 1.f};
    constexpr float kEdgeDz[8] = {0.f, 1.f, 1.f, 1.f, 0.f, -1.f, -1.f, -1.f};
    // Red screen-edge flash after a hit on the player: seconds and band width in pixels (PROPOSAL).
    constexpr float kEdgeFlashSeconds = 0.4f;
    constexpr float kEdgeWidthPx = 36.f;
    // View shake: seconds, and the strength used when the player is hurt (PROPOSAL).
    constexpr float kShakeSeconds = 0.35f;
    constexpr float kHurtShakeCm = 6.f;
    // Effect sizes and durations in cm and seconds (PROPOSAL).
    constexpr float kFxSwingCm = 120.f;
    constexpr float kFxHitCm = 60.f;
    constexpr float kFxBloodCm = 80.f;
    constexpr float kFxBlockCm = 80.f;
    constexpr float kFxSeconds = 0.4f;
    // The sweep starts this far in front of the camera (PROPOSAL).
    constexpr float kSwingFrontCm = 60.f;

    const FName kClipSwing(TEXT("Swing"));
    const FName kClipSwing2(TEXT("Swing2"));
    const FName kClipCast(TEXT("Cast"));
    const FName kClipBlock(TEXT("Block"));
    const FName kClipHurt(TEXT("Hurt"));

    const FName kFxSwing(TEXT("fx_swing"));
    const FName kFxHit(TEXT("fx_hit"));
    const FName kFxBlood(TEXT("fx_blood"));
    const FName kFxBlock(TEXT("fx_block"));

    // With no weapon worn, the swing uses the bare hand's timing and reach from items.json (wpn_fist).
    const FName kUnarmedItem(TEXT("wpn_fist"));

    const FLinearColor kColorHit(1.f, 0.85f, 0.3f, 1.f);
    const FLinearColor kColorMiss(0.75f, 0.75f, 0.75f, 1.f);

    // T008 sw-float-1: a float is never drawn closer than this to the screen edge, in pixels (PROPOSAL).
    constexpr float kFloatEdgeMarginPx = 24.f;
    // The lowest pixel of the HUD boxes at the top (set by the HUD each frame through DDCombat::SetFloatTopBand).
    float GFloatTopBandPx = 0.f;

    // Moves a float that would sit above the top band, under the screen edge, or off the view, back into the view.
    // It keeps its side of the screen where it can, and its depth from the camera, so its size stays steady.
    FVector KeepFloatInView(UWorld* World, const FVector& Pos)
    {
        APlayerController* PC = UGameplayStatics::GetPlayerController(World, 0);
        APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(World, 0);
        UGameViewportClient* Viewport = World->GetGameViewport();
        if (!PC || !Cam || !Viewport)
        {
            return Pos;
        }
        FVector2D ViewSize = FVector2D::ZeroVector;
        Viewport->GetViewportSize(ViewSize);
        const FVector CamLoc = Cam->GetCameraLocation();
        const FVector CamFwd = Cam->GetCameraRotation().Vector();
        const float Depth = FVector::DotProduct(Pos - CamLoc, CamFwd);
        FVector2D Screen = FVector2D::ZeroVector;
        if (Depth <= 1.f || ViewSize.X <= 0.f || !PC->ProjectWorldLocationToScreen(Pos, Screen, false))
        {
            return Pos;
        }

        const float MinX = kFloatEdgeMarginPx;
        const float MaxX = ViewSize.X - kFloatEdgeMarginPx;
        const float MinY = FMath::Max(GFloatTopBandPx, kFloatEdgeMarginPx);
        const float MaxY = FMath::Max(MinY, ViewSize.Y - kFloatEdgeMarginPx);
        if (Screen.X >= MinX && Screen.X <= MaxX && Screen.Y >= MinY && Screen.Y <= MaxY)
        {
            return Pos;
        }

        // Pull the point to the nearest free pixel, then deproject it at the same depth as before.
        const float ClampX = FMath::Clamp(Screen.X, MinX, MaxX);
        const float ClampY = FMath::Clamp(Screen.Y, MinY, MaxY);
        FVector Origin = FVector::ZeroVector;
        FVector Dir = FVector::ZeroVector;
        if (!PC->DeprojectScreenPositionToWorld(ClampX, ClampY, Origin, Dir))
        {
            return Pos;
        }
        const float Forward = FVector::DotProduct(Dir, CamFwd);
        if (Forward <= KINDA_SMALL_NUMBER)
        {
            return Pos;
        }
        const float Along = (Depth - FVector::DotProduct(Origin - CamLoc, CamFwd)) / Forward;
        return Origin + Dir * Along;
    }
}

// ---------------------------------------------------------------------------
// UDDCombatSubsystem
// ---------------------------------------------------------------------------

TStatId UDDCombatSubsystem::GetStatId() const
{
    RETURN_QUICK_DECLARE_CYCLE_STAT(UDDCombatSubsystem, STATGROUP_Tickables);
}

void UDDCombatSubsystem::Deinitialize()
{
    if (EdgeWidget.IsValid())
    {
        if (UWorld* World = GetWorld())
        {
            if (UGameViewportClient* Viewport = World->GetGameViewport())
            {
                Viewport->RemoveViewportWidgetContent(EdgeWidget.ToSharedRef());
            }
        }
        EdgeWidget.Reset();
    }
    Texts.Reset();
    CombatComp.Reset();
    Super::Deinitialize();
}

void UDDCombatSubsystem::EnsureAttached()
{
    UWorld* World = GetWorld();
    APawn* Pawn = World ? UGameplayStatics::GetPlayerPawn(World, 0) : nullptr;
    if (!Pawn)
    {
        return;
    }
    UDDCombatComponent* Comp = Pawn->FindComponentByClass<UDDCombatComponent>();
    if (!Comp)
    {
        Comp = NewObject<UDDCombatComponent>(Pawn);
        Pawn->AddInstanceComponent(Comp);
        Comp->RegisterComponent();
    }
    CombatComp = Comp;
}

UDDCombatComponent* UDDCombatSubsystem::Combat()
{
    EnsureAttached();
    return CombatComp.Get();
}

void UDDCombatSubsystem::Tick(float DeltaTime)
{
    EnsureAttached();

    if (EdgeLeft > 0.f)
    {
        EdgeLeft = FMath::Max(0.f, EdgeLeft - DeltaTime);
    }

    for (int32 i = Texts.Num() - 1; i >= 0; --i)
    {
        FFloatText& Entry = Texts[i];
        AActor* Holder = Entry.Actor.Get();
        UTextRenderComponent* Tx = Entry.Text.Get();
        Entry.Age += DeltaTime;
        const float Alpha = Entry.Age / kFloatSeconds;
        if (!Holder || !Tx || Alpha >= 1.f)
        {
            if (Holder)
            {
                Holder->Destroy();
            }
            Texts.RemoveAtSwap(i);
            continue;
        }
        // T008 sw-talk-names: scale by camera distance, so up close the words stay the same size on screen and inside the view.
        float Scale = 1.f;
        if (APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(GetWorld(), 0))
        {
            Scale = FVector::Dist(Cam->GetCameraLocation(), Entry.Start) / kTextRefDistCm;
        }
        const float LetterSize = FMath::Clamp(kTextWorldSizeCm * Scale, kTextMinCm, kTextMaxCm);
        Tx->SetWorldSize(LetterSize);
        // T008 sw-float-1: a float is always inside the view, below the top boxes (KeepFloatInView).
        const FVector RisePos = Entry.Start + FVector(0.f, 0.f, kFloatRiseCm * Scale * Alpha);
        Holder->SetActorLocation(KeepFloatInView(GetWorld(), RisePos));
        // T008 fight view (sw-fight-view-2): full strength for the first half of the life, then fading to nothing at the end.
        const float Strength = Alpha <= 0.5f ? 1.f : FMath::Clamp((1.f - Alpha) / 0.5f, 0.f, 1.f);
        FColor Shown = Entry.Color.ToFColor(true);
        Shown.A = static_cast<uint8>(255.f * Strength);
        Tx->SetTextRenderColor(Shown);
        // The dark edge: the same letters in black, a hair behind the word and round it.
        const float EdgeOff = LetterSize * kEdgeFrac;
        for (int32 k = 0; k < Entry.Edges.Num(); ++k)
        {
            UTextRenderComponent* EdgeTx = Entry.Edges[k].Get();
            if (!EdgeTx)
            {
                continue;
            }
            EdgeTx->SetWorldSize(LetterSize);
            EdgeTx->SetRelativeLocation(FVector(-1.f, kEdgeDy[k] * EdgeOff, kEdgeDz[k] * EdgeOff));
            EdgeTx->SetTextRenderColor(FColor(0, 0, 0, Shown.A));
        }
    }
}

void UDDCombatSubsystem::AddFloatText(const FVector& Place, const FString& Text, FLinearColor Color)
{
    UWorld* World = GetWorld();
    if (!World)
    {
        return;
    }
    AActor* Holder = World->SpawnActor<AActor>(AActor::StaticClass(), Place, FRotator::ZeroRotator);
    if (!Holder)
    {
        return;
    }
    UTextRenderComponent* Tx = NewObject<UTextRenderComponent>(Holder);
    Holder->SetRootComponent(Tx);
    Holder->AddInstanceComponent(Tx);
    Tx->RegisterComponent();
    Tx->SetText(FText::FromString(Text));
    Tx->SetWorldSize(kTextWorldSizeCm);
    Tx->SetHorizontalAlignment(EHTA_Center);
    Tx->SetCastShadow(false);
    Tx->SetTextRenderColor(Color.ToFColor(true));

    // Turn the text toward the camera.
    if (APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(World, 0))
    {
        Holder->SetActorRotation((Cam->GetCameraLocation() - Place).Rotation());
    }

    FFloatText Entry;
    Entry.Actor = Holder;
    Entry.Text = Tx;
    Entry.Start = Place;
    Entry.Color = Color;
    // T008 fight view (sw-fight-view-2): the dark edge, eight black copies that are children of the word.
    for (int32 k = 0; k < 8; ++k)
    {
        UTextRenderComponent* EdgeTx = NewObject<UTextRenderComponent>(Holder);
        EdgeTx->SetupAttachment(Tx);
        Holder->AddInstanceComponent(EdgeTx);
        EdgeTx->RegisterComponent();
        EdgeTx->SetText(FText::FromString(Text));
        EdgeTx->SetWorldSize(kTextWorldSizeCm);
        EdgeTx->SetHorizontalAlignment(EHTA_Center);
        EdgeTx->SetCastShadow(false);
        EdgeTx->SetTextRenderColor(FColor::Black);
        Entry.Edges.Add(EdgeTx);
    }
    Texts.Add(Entry);
}

void UDDCombatSubsystem::FlashEdge()
{
    EdgeLeft = kEdgeFlashSeconds;
    if (!EdgeWidget.IsValid())
    {
        BuildEdgeWidget();
    }
}

void UDDCombatSubsystem::BuildEdgeWidget()
{
    UWorld* World = GetWorld();
    UGameViewportClient* Viewport = World ? World->GetGameViewport() : nullptr;
    if (!Viewport)
    {
        return;
    }

    const FSlateBrush* White = FCoreStyle::Get().GetBrush(TEXT("WhiteBrush"));
    TAttribute<FSlateColor> Tint = TAttribute<FSlateColor>::CreateLambda([this]()
    {
        const float A = 0.6f * FMath::Clamp(EdgeLeft / kEdgeFlashSeconds, 0.f, 1.f);
        return FSlateColor(FLinearColor(0.8f, 0.05f, 0.05f, A));
    });

    // Four thin bands along the screen edges, fading out together.
    TSharedRef<SWidget> Edge = SNew(SOverlay)
        .Visibility(EVisibility::HitTestInvisible)
        + SOverlay::Slot().VAlign(VAlign_Top).HAlign(HAlign_Fill)
        [
            SNew(SBorder).BorderImage(White).BorderBackgroundColor(Tint)
            [
                SNew(SSpacer).Size(FVector2D(1.f, kEdgeWidthPx))
            ]
        ]
        + SOverlay::Slot().VAlign(VAlign_Bottom).HAlign(HAlign_Fill)
        [
            SNew(SBorder).BorderImage(White).BorderBackgroundColor(Tint)
            [
                SNew(SSpacer).Size(FVector2D(1.f, kEdgeWidthPx))
            ]
        ]
        + SOverlay::Slot().VAlign(VAlign_Fill).HAlign(HAlign_Left)
        [
            SNew(SBorder).BorderImage(White).BorderBackgroundColor(Tint)
            [
                SNew(SSpacer).Size(FVector2D(kEdgeWidthPx, 1.f))
            ]
        ]
        + SOverlay::Slot().VAlign(VAlign_Fill).HAlign(HAlign_Right)
        [
            SNew(SBorder).BorderImage(White).BorderBackgroundColor(Tint)
            [
                SNew(SSpacer).Size(FVector2D(kEdgeWidthPx, 1.f))
            ]
        ];

    EdgeWidget = Edge;
    Viewport->AddViewportWidgetContent(Edge, 50);
}

// ---------------------------------------------------------------------------
// Free functions
// ---------------------------------------------------------------------------

UDDCombatComponent* DDCombat::Get(const UWorld* World)
{
    UDDCombatSubsystem* Sub = World ? World->GetSubsystem<UDDCombatSubsystem>() : nullptr;
    return Sub ? Sub->Combat() : nullptr;
}

void DDCombat::ShowText(const UWorld* World, const FVector& Place, const FString& Text, FLinearColor Color)
{
    if (UDDCombatSubsystem* Sub = World ? World->GetSubsystem<UDDCombatSubsystem>() : nullptr)
    {
        Sub->AddFloatText(Place, Text, Color);
    }
}

void DDCombat::ShakeView(const UWorld* World, float Strength)
{
    if (UDDCombatComponent* Comp = Get(World))
    {
        Comp->Shake(Strength);
    }
}

// T008 sw-float-1: the HUD reports the lowest pixel of its top boxes; floats are never drawn above it.
void DDCombat::SetFloatTopBand(float BottomPx)
{
    GFloatTopBandPx = FMath::Max(0.f, BottomPx);
}

// ---------------------------------------------------------------------------
// UDDCombatComponent: setup and the swing
// ---------------------------------------------------------------------------

UDDCombatComponent::UDDCombatComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.bStartWithTickEnabled = false;
}

void UDDCombatComponent::BeginPlay()
{
    Super::BeginPlay();
    if (UDDGameStore* Store = UDDGameStore::Get(GetWorld()))
    {
        Store->OnHurt.AddDynamic(this, &UDDCombatComponent::HandleHurt);
    }
}

void UDDCombatComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    if (UDDGameStore* Store = UDDGameStore::Get(GetWorld()))
    {
        Store->OnHurt.RemoveDynamic(this, &UDDCombatComponent::HandleHurt);
    }
    GetWorld()->GetTimerManager().ClearAllTimersForObject(this);
    Super::EndPlay(EndPlayReason);
}

FString UDDCombatComponent::ActiveId() const
{
    const UDDGameStore* Store = UDDGameStore::Get(GetWorld());
    return Store ? Store->GetActiveCharacterId() : FString();
}

UCameraComponent* UDDCombatComponent::ViewCamera() const
{
    const AActor* Owner = GetOwner();
    return Owner ? Owner->FindComponentByClass<UCameraComponent>() : nullptr;
}

void UDDCombatComponent::SetSpeedFactor(float Factor)
{
    ACharacter* Hero = Cast<ACharacter>(GetOwner());
    UCharacterMovementComponent* Move = Hero ? Hero->GetCharacterMovement() : nullptr;
    if (!Move)
    {
        return;
    }
    if (!bSpeedSaved)
    {
        BaseWalkSpeed = Move->MaxWalkSpeed;
        bSpeedSaved = true;
    }
    Move->MaxWalkSpeed = BaseWalkSpeed * Factor;
}

void UDDCombatComponent::Swing()
{
    if (bSwinging)
    {
        return;
    }
    UWorld* World = GetWorld();
    UDDGameStore* Store = UDDGameStore::Get(World);
    if (!World || !Store)
    {
        return;
    }
    const FString Id = Store->GetActiveCharacterId();
    FDDCharacter Hero;
    if (!Store->GetCharacter(Id, Hero))
    {
        return;
    }

    const FDDRules& Rules = FDDRules::Get();
    const FDDItem* Weapon = Hero.Equipment.Weapon.Id.IsNone() ? nullptr : Rules.FindItem(Hero.Equipment.Weapon.Id);
    if (!Weapon)
    {
        Weapon = Rules.FindItem(kUnarmedItem);
    }
    if (!Weapon)
    {
        return;
    }

    bSwinging = true;
    SwingSeconds = Weapon->SwingSeconds * Store->WearyTimerMult(); // T008 fatigue: Weary swings are slower
    const FName Clip = bSecondSwing ? kClipSwing2 : kClipSwing;
    bSecondSwing = !bSecondSwing;

    UDDViewArmsComponent* Arms = DDViewArms::Get(World);
    if (Arms)
    {
        Arms->PlayMove(Clip);
    }

    // The swing visual starts in front of the camera.
    if (UCameraComponent* Cam = ViewCamera())
    {
        DDSpell::PlayEffect(World, kFxSwing, Cam->GetComponentLocation() + Cam->GetForwardVector() * kSwingFrontCm,
                            kFxSwingCm, kFxSeconds);
    }

    World->GetTimerManager().SetTimer(BlowTimer, FTimerDelegate::CreateUObject(this, &UDDCombatComponent::DoBlow),
                                      FMath::Max(0.01f, SwingSeconds * kBlowFraction), false);
    World->GetTimerManager().SetTimer(SwingTimer, FTimerDelegate::CreateUObject(this, &UDDCombatComponent::FinishSwing),
                                      FMath::Max(0.01f, SwingSeconds), false);
}

void UDDCombatComponent::FinishSwing()
{
    bSwinging = false;
}

// The blow: a sphere sweep in front of the camera, as long as the weapon's reach.
// Only a creature that is not dead can be struck.
void UDDCombatComponent::DoBlow()
{
    UWorld* World = GetWorld();
    UDDGameStore* Store = UDDGameStore::Get(World);
    UCameraComponent* Cam = ViewCamera();
    if (!World || !Store || !Cam)
    {
        return;
    }
    const FString Id = Store->GetActiveCharacterId();
    FDDCharacter Hero;
    if (!Store->GetCharacter(Id, Hero))
    {
        return;
    }
    const FDDRules& Rules = FDDRules::Get();
    const FDDItem* Weapon = Hero.Equipment.Weapon.Id.IsNone() ? nullptr : Rules.FindItem(Hero.Equipment.Weapon.Id);
    if (!Weapon)
    {
        Weapon = Rules.FindItem(kUnarmedItem);
    }
    if (!Weapon)
    {
        return;
    }

    const FVector From = Cam->GetComponentLocation();
    const FVector Dir = Cam->GetForwardVector();
    const FVector To = From + Dir * static_cast<float>(Weapon->ReachCm);

    TArray<FHitResult> Hits;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(DDCombatSweep), false, GetOwner());
    World->SweepMultiByChannel(Hits, From, To, FQuat::Identity, ECC_Pawn,
                               FCollisionShape::MakeSphere(kSweepRadiusCm), Params);

    ADDSceneCreature* Target = nullptr;
    for (const FHitResult& Hit : Hits)
    {
        ADDSceneCreature* Found = Cast<ADDSceneCreature>(Hit.GetActor());
        if (Found && !Found->IsDead())
        {
            Target = Found;
            break;
        }
    }

    // No creature in reach: only the swing.
    if (!Target)
    {
        return;
    }
    LastTargetCreature = Target;

    // T008 float fix (brief item 2): start the text over the struck creature's body (its origin is feet + 90 cm),
    // not a full body-height above it (the old feet + 180 cm put "hit" over the Debug Notes box).
    const FVector Place = Target->GetActorLocation();
    // T008 fight view (sw-fight-view-2, mend 2): the word sits just in front of the struck creature, on the hero's side,
    // at the middle of its posed body. The sounds stay at Place.
    FVector TextPlace = Target->PosedBodyBox().GetCenter();
    if (APlayerCameraManager* FightCam = UGameplayStatics::GetPlayerCameraManager(World, 0))
    {
        FVector ToHero = FightCam->GetCameraLocation() - TextPlace;
        ToHero.Z = 0.f;
        if (ToHero.Normalize())
        {
            const FBox Body = Target->PosedBodyBox();
            const FVector Ext = Body.GetExtent();
            TextPlace += ToHero * (FMath::Max(Ext.X, Ext.Y) + 25.f);
        }
    }
    int32 Damage = 0;
    const bool bHit = Store->ResolvePlayerSwing(Id, Target->GetMonsterId(), Damage);
    if (bHit)
    {
        Target->TakeBlow(Id, Damage, false);
        DDSpell::PlayEffect(World, kFxHit, Target->GetActorLocation(), kFxHitCm, kFxSeconds);
        DDSound::PlayAt(World, FName(TEXT("snd_hit")), Target->GetActorLocation()); // T008 sound
        DDSpell::PlayEffect(World, kFxBlood, Target->GetActorLocation(), kFxBloodCm, kFxSeconds);
        // T008 sw-float-1: one text, "hit N", in the hit colour (not a number and a second word).
        DDCombat::ShowText(World, TextPlace, FString::Printf(TEXT("hit %d"), Damage), kColorHit);
    }
    else
    {
        DDCombat::ShowText(World, TextPlace, TEXT("miss"), kColorMiss);
        DDSound::PlayAt(World, FName(TEXT("snd_miss")), Place); // T008 sound
    }
}

// ---------------------------------------------------------------------------
// UDDCombatComponent: block, cast, shake, hurt
// ---------------------------------------------------------------------------

void UDDCombatComponent::BlockStart()
{
    if (bBlocking)
    {
        return;
    }
    UWorld* World = GetWorld();
    UDDGameStore* Store = UDDGameStore::Get(World);
    if (!World || !Store)
    {
        return;
    }
    FDDCharacter Hero;
    if (!Store->GetCharacter(Store->GetActiveCharacterId(), Hero))
    {
        return;
    }
    // Block works only with a shield worn.
    const FDDRules& Rules = FDDRules::Get();
    if (Hero.Equipment.Shield.Id.IsNone() || !Rules.FindItem(Hero.Equipment.Shield.Id))
    {
        return;
    }

    bBlocking = true;
    SetSpeedFactor(kBlockSpeedFactor);
    if (UDDViewArmsComponent* Arms = DDViewArms::Get(World))
    {
        Arms->PlayMove(kClipBlock);
    }
}

void UDDCombatComponent::BlockEnd()
{
    if (!bBlocking)
    {
        return;
    }
    bBlocking = false;
    SetSpeedFactor(1.f);
}

void UDDCombatComponent::CastSpell(FName SpellId)
{
    if (bCasting)
    {
        return;
    }
    UWorld* World = GetWorld();
    UDDGameStore* Store = UDDGameStore::Get(World);
    if (!World || !Store)
    {
        return;
    }
    FDDCharacter Hero;
    if (!Store->GetCharacter(Store->GetActiveCharacterId(), Hero) || !Hero.Spells.Contains(SpellId))
    {
        return;
    }
    const FDDSpell* Spell = FDDRules::Get().FindSpell(SpellId);
    if (!Spell)
    {
        return;
    }
    // Cooldown check.
    const double Now = World->GetTimeSeconds();
    if (const double* Ready = SpellReadyAt.Find(SpellId))
    {
        if (Now < *Ready)
        {
            return;
        }
    }
    // Mana check only; DDSpell::Cast spends it on release (see ISSUES).
    if (Hero.Mana < Spell->Mana)
    {
        // T008 sw-no-mana: say why nothing happened (the same line the door magic gives).
        SayNoMana(World);
        return;
    }

    bCasting = true;
    PendingSpell = SpellId;
    // Remember the hero who pressed the key: release casts for them, not for whoever is active then.
    PendingCasterId = Store->GetActiveCharacterId();
    const double* PrevReady = SpellReadyAt.Find(SpellId);
    PendingPrevReadyAt = PrevReady ? *PrevReady : -1.0;
    SpellReadyAt.Add(SpellId, Now + static_cast<double>(Spell->CooldownSeconds) * static_cast<double>(Store->WearyTimerMult())); // T008 fatigue
    if (UDDViewArmsComponent* Arms = DDViewArms::Get(World))
    {
        Arms->PlayMove(kClipCast);
    }
    DDSound::PlayForPlayer(World, FName(TEXT("snd_spell_cast"))); // T008 sound
    World->GetTimerManager().SetTimer(CastTimer, FTimerDelegate::CreateUObject(this, &UDDCombatComponent::ReleaseSpell),
                                      FMath::Max(0.01f, Spell->CastSeconds), false);
}

void UDDCombatComponent::ReleaseSpell()
{
    bCasting = false;
    const FName SpellId = PendingSpell;
    const FString CasterId = PendingCasterId;
    const double PrevReadyAt = PendingPrevReadyAt;
    PendingSpell = NAME_None;
    PendingCasterId.Reset();
    PendingPrevReadyAt = -1.0;
    UWorld* World = GetWorld();
    UCameraComponent* Cam = ViewCamera();
    bool bCast = false;
    if (!SpellId.IsNone() && World && Cam)
    {
        // The caster is the hero who pressed the key (part 2 of T007).
        bCast = DDSpell::Cast(World, CasterId, SpellId, Cam->GetComponentLocation(), Cam->GetForwardVector());
    }
    if (bCast || SpellId.IsNone())
    {
        return;
    }
    // T008 sw-no-mana: a release refused for want of mana says so, as the key press does.
    UDDGameStore* Store = UDDGameStore::Get(World);
    FDDCharacter Caster;
    const FDDSpell* Spell = FDDRules::Get().FindSpell(SpellId);
    if (World && Store && Spell && Store->GetCharacter(CasterId, Caster) && Caster.Mana < Spell->Mana)
    {
        SayNoMana(World);
    }
    // The cast failed: give the cooldown back. DDSpell::Cast spends mana only after it succeeds,
    // so a failed cast has spent none; nothing to refund.
    if (PrevReadyAt < 0.0)
    {
        SpellReadyAt.Remove(SpellId);
    }
    else
    {
        SpellReadyAt.Add(SpellId, PrevReadyAt);
    }
    UE_LOG(LogTemp, Warning, TEXT("T007 spell cast failed, cooldown returned: %s"), *SpellId.ToString());
}

// T008 sw-no-mana: the out_of_mana line through the same route as the other refusals (UDDChestSubsystem::Say:
// the dungeon message panel, or the town feed). Shown at most once every few seconds, so holding the key
// does not fill the log.
void UDDCombatComponent::SayNoMana(UWorld* World)
{
    if (!World)
    {
        return;
    }
    constexpr double RepeatSeconds = 4.0;
    const double Now = World->GetTimeSeconds();
    if (Now - LastNoManaShownAt < RepeatSeconds)
    {
        return;
    }
    LastNoManaShownAt = Now;
    UDDChestSubsystem::Say(World, TEXT("Info"), FDDRules::Get().Word(FName(TEXT("out_of_mana"))));
}

void UDDCombatComponent::Shake(float Strength)
{
    UCameraComponent* Cam = ViewCamera();
    if (!Cam)
    {
        return;
    }
    if (!bShaking)
    {
        ShakeBase = Cam->GetRelativeLocation();
        bShaking = true;
    }
    ShakeCam = Cam;
    ShakeStrength = Strength;
    ShakeTotal = kShakeSeconds;
    ShakeLeft = kShakeSeconds;
    SetComponentTickEnabled(true);
}

void UDDCombatComponent::TickComponent(float DeltaTime, ELevelTick TickType,
                                       FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    if (!bShaking)
    {
        SetComponentTickEnabled(false);
        return;
    }

    ShakeLeft -= DeltaTime;
    UCameraComponent* Cam = ShakeCam.Get();
    if (!Cam || ShakeLeft <= 0.f)
    {
        if (Cam)
        {
            Cam->SetRelativeLocation(ShakeBase);
        }
        bShaking = false;
        SetComponentTickEnabled(false);
        return;
    }

    // The shake fades out over its length.
    const float Fade = FMath::Clamp(ShakeLeft / ShakeTotal, 0.f, 1.f);
    const FVector Offset(FMath::FRandRange(-1.f, 1.f), FMath::FRandRange(-1.f, 1.f), FMath::FRandRange(-1.f, 1.f));
    Cam->SetRelativeLocation(ShakeBase + Offset * ShakeStrength * Fade);
}

void UDDCombatComponent::HandleHurt(FString CharacterId, int32 Amount)
{
    // Only the character this pawn is playing reacts.
    if (CharacterId != ActiveId())
    {
        return;
    }
    UWorld* World = GetWorld();
    if (!World)
    {
        return;
    }
    Shake(kHurtShakeCm);
    // A blow taken while the shield is up shows the block effect in front of the camera.
    if (bBlocking)
    {
        if (UCameraComponent* Cam = ViewCamera())
        {
            DDSpell::PlayEffect(World, kFxBlock, Cam->GetComponentLocation() + Cam->GetForwardVector() * kSwingFrontCm,
                                kFxBlockCm, kFxSeconds);
        }
    }
    if (UDDViewArmsComponent* Arms = DDViewArms::Get(World))
    {
        Arms->PlayMove(kClipHurt);
    }
    DDSound::PlayForPlayer(World, FName(TEXT("snd_hurt"))); // T008 sound
    if (UDDCombatSubsystem* Sub = World->GetSubsystem<UDDCombatSubsystem>())
    {
        Sub->FlashEdge();
    }
}
