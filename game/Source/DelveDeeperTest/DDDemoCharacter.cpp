#include "DDDemoCharacter.h"

#include "DDDemoInteractable.h"
#include "DDDemoDirector.h"
#include "DDSceneCreature.h"
#include "DDTraps.h"
#include "DDTorchBag.h"
#include "DDTorchHolder.h"
#include "DDChest.h"
#include "DDCombat.h"
#include "DDDemoHUD.h"
#include "DDGameStore.h"
#include "DDGameTypes.h"
#include "DDMenu.h"
#include "DDRules.h"
#include "DDSearch.h"
#include "DDSpell.h" // T008 sw-secret-magic
#include "DDViewArms.h"
#include "DDSound.h" // T008 sound
#include "Components/AudioComponent.h" // T008 sound

#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "UObject/ConstructorHelpers.h"
#include "HAL/IConsoleManager.h"

// T008 look (PROPOSAL, look-rules.md section 2): console variables, changeable without a rebuild.
// dd.Look.Angle: the window in degrees around the dot where a thing can be focused.
static TAutoConsoleVariable<float> CVarLookAngle(TEXT("dd.Look.Angle"), 11.f, TEXT("T008 look: focus window in degrees around the view line (pitch included)."));
// T008 look-2 (Proposal B keep-band): a current focus stays while inside this wider window. Starting value 13; the team decides.
static TAutoConsoleVariable<float> CVarLookKeep(TEXT("dd.Look.Keep"), 13.f, TEXT("T008 look: keep-band in degrees; a current focus stays until it leaves this window."));
// dd.Look.MaxRadius: the widest sideways spread (cm) a thing can gain from its size when judged by the dot.
static TAutoConsoleVariable<float> CVarLookMaxRadius(TEXT("dd.Look.MaxRadius"), 50.f, TEXT("T008 look: cap in cm on the sideways spread a big thing gains. 0 = plain aim point."));
// dd.Look.Hold: seconds a new best thing must stay best before a valid focus gives way to it.
static TAutoConsoleVariable<float> CVarLookHold(TEXT("dd.Look.Hold"), 0.15f, TEXT("T008 look: seconds a new best must stay best before a valid focus changes."));
// dd.Look.Legacy: 1 = the old 35-degree flat cone with the nearest fallback, kept for comparison.
static TAutoConsoleVariable<int32> CVarLookLegacy(TEXT("dd.Look.Legacy"), 0, TEXT("T008 look: 1 = old focus scoring (35 degree flat cone, nearest fallback). 0 = new aim rule."));

namespace
{
    // T006 torch carry: the hand torch sits this far from the camera (brief: about 45, 22, -28).
    const FVector HandBase(45.f, 22.f, -28.f);
    // T006 torch carry: the flame base is 27.1 cm above the hand mesh origin.
    const FVector HandFlameOffset(0.f, 0.f, 27.1f);
    // T006 torch carry: how far the hand sways at full walking speed, in cm.
    constexpr float HandBobAmount = 1.5f;
    constexpr float HandSwayAmount = 1.0f;
    // T006 hand-light: the dungeon hand light, in candelas. A wall torch is 14; the hand sits at the camera and lights
    // the front of creatures 1.5 to 4 m away too strongly at 14, so the hand light alone is lower. Starting value, to be
    // checked in the pictures. Wall and holder torches keep 14.
    constexpr float HandDungeonLightIntensity = 5.0f;
    // T006 hand-light: in town (broad daylight) the hand light hardly colours anything, so it is near zero.
    constexpr float HandTownLightIntensity = 0.5f;
    // T006 hand-light: in town the flame reads as a flame by day: orange and yellow, a little over 1.0 so it shows.
    const FLinearColor HandTownFlameTint(1.4f, 0.95f, 0.4f);
    // T006 hand-light: the town level's map name (same name the game mode uses).
    constexpr const TCHAR* TownMapNamePart = TEXT("TownLevel");
}

ADDDemoCharacter::ADDDemoCharacter()
{
    PrimaryActorTick.bCanEverTick = true;
    GetCapsuleComponent()->InitCapsuleSize(34.f, 88.f);
    Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
    Camera->SetupAttachment(GetCapsuleComponent());
    Camera->SetRelativeLocation(FVector(0.f, 0.f, 64.f));
    Camera->bUsePawnControlRotation = true;

    // T006 torch carry: the hand torch. No collision, no shadow; shown only while a torch is lit in the hand.
    HandMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("TorchHand"));
    HandMesh->SetupAttachment(Camera);
    HandMesh->SetRelativeLocation(HandBase);
    HandMesh->SetRelativeRotation(FRotator(0.f, 0.f, 8.f));   // lean inward; the roll sign is not yet checked in the editor
    HandMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    HandMesh->SetCastShadow(false);
    HandMesh->SetVisibility(false);
    static ConstructorHelpers::FObjectFinder<UStaticMesh> HandModel(TEXT("/Game/T006/torch_hand/torch_hand/StaticMeshes/torch_hand"));
    if (HandModel.Succeeded())
    {
        HandMesh->SetStaticMesh(HandModel.Object);
    }

    bUseControllerRotationYaw = true;
    GetCharacterMovement()->MaxWalkSpeed = 450.f;
    GetCharacterMovement()->JumpZVelocity = 520.f;
    GetCharacterMovement()->AirControl = 0.5f;
}

void ADDDemoCharacter::EnsureInput()
{
    if (Context)
    {
        return;
    }
    auto MakeAction = [this](EInputActionValueType Type) {
        UInputAction* A = NewObject<UInputAction>(this);
        A->ValueType = Type;
        return A;
    };
    MoveAction = MakeAction(EInputActionValueType::Axis2D);
    LookAction = MakeAction(EInputActionValueType::Axis2D);
    JumpAction = MakeAction(EInputActionValueType::Boolean);
    InteractAction = MakeAction(EInputActionValueType::Boolean);
    AltAction = MakeAction(EInputActionValueType::Boolean);
    MagicAction = MakeAction(EInputActionValueType::Boolean);
    ThemeAction = MakeAction(EInputActionValueType::Boolean);
    CycleActionInput = MakeAction(EInputActionValueType::Boolean);
    TorchAction = MakeAction(EInputActionValueType::Boolean);
    // T007 keys
    SwingAction = MakeAction(EInputActionValueType::Boolean);
    BlockAction = MakeAction(EInputActionValueType::Boolean);
    SearchAction = MakeAction(EInputActionValueType::Boolean);
    PackAction = MakeAction(EInputActionValueType::Boolean);
    EscapeAction = MakeAction(EInputActionValueType::Boolean);
    MapAction = MakeAction(EInputActionValueType::Boolean);
    RestAction = MakeAction(EInputActionValueType::Boolean);
    FleeAction = MakeAction(EInputActionValueType::Boolean); // T008 flee: X
    for (int32 Slot = 0; Slot < 6; ++Slot)
    {
        QuickActions.Add(MakeAction(EInputActionValueType::Boolean));
    }

    Context = NewObject<UInputMappingContext>(this);
    auto MapMove = [this](FKey Key, bool bSwizzle, bool bNegate) {
        FEnhancedActionKeyMapping& M = Context->MapKey(MoveAction, Key);
        if (bSwizzle)
        {
            UInputModifierSwizzleAxis* S = NewObject<UInputModifierSwizzleAxis>(this);
            S->Order = EInputAxisSwizzle::YXZ;
            M.Modifiers.Add(S);
        }
        if (bNegate)
        {
            M.Modifiers.Add(NewObject<UInputModifierNegate>(this));
        }
    };
    MapMove(EKeys::W, true, false);
    MapMove(EKeys::S, true, true);
    MapMove(EKeys::D, false, false);
    MapMove(EKeys::A, false, true);

    FEnhancedActionKeyMapping& LookMap = Context->MapKey(LookAction, EKeys::Mouse2D);
    UInputModifierNegate* NegY = NewObject<UInputModifierNegate>(this);
    NegY->bX = false;
    NegY->bY = true;
    NegY->bZ = false;
    LookMap.Modifiers.Add(NegY);

    Context->MapKey(JumpAction, EKeys::SpaceBar);
    Context->MapKey(InteractAction, EKeys::E);
    Context->MapKey(AltAction, EKeys::Q);
    Context->MapKey(MagicAction, EKeys::M);
    Context->MapKey(ThemeAction, EKeys::F7);
    Context->MapKey(CycleActionInput, EKeys::R);
    Context->MapKey(TorchAction, EKeys::T);
    // T007 keys: left mouse swing, right mouse block, F search, Tab pack, Esc pause, keys 1 to 6 quick slots.
    Context->MapKey(SwingAction, EKeys::LeftMouseButton);
    Context->MapKey(BlockAction, EKeys::RightMouseButton);
    Context->MapKey(SearchAction, EKeys::F);
    Context->MapKey(PackAction, EKeys::Tab);
    Context->MapKey(EscapeAction, EKeys::Escape);
    Context->MapKey(MapAction, EKeys::N);
    Context->MapKey(RestAction, EKeys::Z);
    Context->MapKey(FleeAction, EKeys::X); // T008 flee
    const FKey QuickKeys[6] = {EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six};
    for (int32 Slot = 0; Slot < 6; ++Slot)
    {
        Context->MapKey(QuickActions[Slot], QuickKeys[Slot]);
    }
}

void ADDDemoCharacter::PawnClientRestart()
{
    Super::PawnClientRestart();
    EnsureInput();
    // T007 arms: the view arms are found once the pawn is possessed (UpdateHand hides the hand torch while they are there).
    Arms = DDViewArms::Get(GetWorld());
    if (APlayerController* PC = Cast<APlayerController>(GetController()))
    {
        if (UEnhancedInputLocalPlayerSubsystem* Sub =
                ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer()))
        {
            Sub->ClearAllMappings();
            Sub->AddMappingContext(Context, 0);
        }
    }
}

void ADDDemoCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);
    EnsureInput();
    if (UEnhancedInputComponent* Input = Cast<UEnhancedInputComponent>(PlayerInputComponent))
    {
        Input->BindAction(MoveAction, ETriggerEvent::Triggered, this, &ADDDemoCharacter::Move);
        Input->BindAction(LookAction, ETriggerEvent::Triggered, this, &ADDDemoCharacter::Look);
        // T008 day: a dead hero does not jump.
        Input->BindActionValueLambda(JumpAction, ETriggerEvent::Started,
            [this](const FInputActionValue&) { if (CanAct() && !bFightOn) { Jump(); } });
        Input->BindAction(JumpAction, ETriggerEvent::Completed, this, &ACharacter::StopJumping);
        Input->BindAction(InteractAction, ETriggerEvent::Started, this, &ADDDemoCharacter::Interact);
        Input->BindAction(AltAction, ETriggerEvent::Started, this, &ADDDemoCharacter::AltInteract);
        Input->BindAction(MagicAction, ETriggerEvent::Started, this, &ADDDemoCharacter::MagicInteract);
        Input->BindAction(ThemeAction, ETriggerEvent::Started, this, &ADDDemoCharacter::ToggleTheme);
        Input->BindAction(CycleActionInput, ETriggerEvent::Started, this, &ADDDemoCharacter::CycleAction);
        Input->BindAction(TorchAction, ETriggerEvent::Started, this, &ADDDemoCharacter::ToggleHand);
        // T007 keys
        Input->BindAction(SwingAction, ETriggerEvent::Started, this, &ADDDemoCharacter::SwingKey);
        Input->BindAction(BlockAction, ETriggerEvent::Started, this, &ADDDemoCharacter::BlockKeyDown);
        Input->BindAction(BlockAction, ETriggerEvent::Completed, this, &ADDDemoCharacter::BlockKeyUp);
        Input->BindAction(SearchAction, ETriggerEvent::Started, this, &ADDDemoCharacter::SearchKey);
        Input->BindAction(PackAction, ETriggerEvent::Started, this, &ADDDemoCharacter::PackKey);
        Input->BindAction(EscapeAction, ETriggerEvent::Started, this, &ADDDemoCharacter::EscapeKey);
        Input->BindAction(MapAction, ETriggerEvent::Started, this, &ADDDemoCharacter::MapKey);
        Input->BindAction(RestAction, ETriggerEvent::Started, this, &ADDDemoCharacter::RestKey);
        Input->BindAction(FleeAction, ETriggerEvent::Started, this, &ADDDemoCharacter::FleeKey); // T008 flee
        for (int32 Slot = 0; Slot < QuickActions.Num(); ++Slot)
        {
            Input->BindActionValueLambda(QuickActions[Slot], ETriggerEvent::Started,
                [this, Slot](const FInputActionValue&) { QuickKey(Slot); });
        }
    }
    else
    {
        UE_LOG(LogTemp, Error, TEXT("[Demo] Input component is not an EnhancedInputComponent; check Config/DefaultInput.ini"));
    }
}

void ADDDemoCharacter::Move(const FInputActionValue& Value)
{
    // T007: walking does nothing while a page is open.
    // T008 fight (flee-rules section 1): walking does nothing while a fight is on. Mouse look still works.
    // T008 afflictions: a stunned hero cannot move.
    if (!NoPageOpen() || bFightOn || !CanAct())
    {
        return;
    }
    const FVector2D V = Value.Get<FVector2D>();
    AddMovementInput(GetActorForwardVector(), V.Y);
    AddMovementInput(GetActorRightVector(), V.X);
}

void ADDDemoCharacter::Look(const FInputActionValue& Value)
{
    // T007: mouse look does nothing while a page is open.
    if (!NoPageOpen())
    {
        return;
    }
    const FVector2D V = Value.Get<FVector2D>();
    AddControllerYawInput(V.X);
    AddControllerPitchInput(V.Y);
}

void ADDDemoCharacter::Interact()
{
    // T008 day: a dead hero opens nothing, takes nothing and disarms nothing. T008 afflictions: nor does a stunned one.
    if (!CanAct())
    {
        return;
    }
    ADDDemoInteractable* Target = Focus.Get();
    if (!Target)
    {
        // sw-doors (T007): with nothing in focus, E disarms a noticed pressure plate next to the adventurer.
        FString TrapId;
        if (DDTraps::NoticedPlateNear(GetWorld(), TrapId))
        {
            DDTraps::TryDisarm(GetWorld(), TrapId);
        }
        return;
    }
    // T006 point 4: E performs the action R has chosen. The first entry (or none) is the plain E action.
    FDDDemoActionEntry Entry;
    if (!Target->GetCurrentAction(Entry) || Entry.Action == EDDDemoAction::Use)
    {
        Target->Interact(false);
    }
    else if (Entry.Action == EDDDemoAction::Alt)
    {
        Target->Interact(true);
    }
    else
    {
        Target->RunAction(Entry.Action);
    }
}

// sw-doors (T007): F searches a hidden secret door that is in focus.
void ADDDemoCharacter::CycleAction()
{
    if (!CanAct())
    {
        return;
    }
    if (ADDDemoInteractable* Target = Focus.Get())
    {
        Target->CycleAction();
    }
}

void ADDDemoCharacter::AltInteract()
{
    if (!CanAct())
    {
        return;
    }
    if (ADDDemoInteractable* Target = Focus.Get())
    {
        Target->Interact(true);
    }
}

void ADDDemoCharacter::MagicInteract()
{
    if (!CanAct())
    {
        return;
    }
    if (ADDDemoInteractable* Target = Focus.Get())
    {
        Target->InteractMagic();
        return;
    }
    // T008 sw-secret-magic: with nothing in focus, a known door spell (Unlock) is cast ahead, so an unfound
    // secret door in reach can be found. With no door spell, M at a bare wall still does nothing.
    const FName DoorSpell = DDSpell::KnownDoorSpell(GetWorld());
    if (DoorSpell != NAME_None)
    {
        if (UDDCombatComponent* Combat = DDCombat::Get(GetWorld()))
        {
            Combat->CastSpell(DoorSpell);
        }
    }
}

void ADDDemoCharacter::ToggleTheme()
{
    // Only the director owns the floor; one press reaches it once.
    for (TActorIterator<ADDDemoDirector> It(GetWorld()); It; ++It)
    {
        It->ToggleSurfaceTheme();
        break;
    }
}

void ADDDemoCharacter::ToggleHand()
{
    // T006 torch carry: T takes one torch into the hand, or puts the lit one away. The bag holds the rules.
    // T007: T does nothing while a page is open.
    if (!NoPageOpen())
    {
        return;
    }
    if (UDDTorchBag* Bag = UDDTorchBag::Get(GetWorld()))
    {
        Bag->ToggleHand();
    }
}

void ADDDemoCharacter::EnsureHandFire()
{
    // Components are named, so the flame and light are made once only.
    if (bHandFireMade)
    {
        return;
    }
    bHandFireMade = true;
    if (!HandMesh)
    {
        return;
    }
    FDDTorchFlicker Record;
    if (DDAttachTorchFire(this, HandMesh, HandFlameOffset, Record))
    {
        // T006 hand-light: the hand light has its own intensity; the wall and holder torches keep 14 (shared constants,
        // not changed here). The radius stays 900 as for a wall torch. The colour is already the torch colour.
        const bool bTown = GetWorld() && GetWorld()->GetMapName().Contains(TownMapNamePart);
        Record.BaseIntensity = bTown ? HandTownLightIntensity : HandDungeonLightIntensity;
        if (UPointLightComponent* HandLight = Record.Light.Get())
        {
            HandLight->SetAttenuationRadius(900.0f);
        }
        // T006 hand-light: the flame tint is set once here (UpdateHand only changes its Flicker). Town only; the dungeon
        // flame keeps the tint from M_TorchFlame.
        if (bTown)
        {
            if (UMaterialInstanceDynamic* Glow = Record.Glow.Get())
            {
                Glow->SetVectorParameterValue(TEXT("FlameTint"), HandTownFlameTint);
            }
        }
        HandFlicker.Add(Record);
    }
}

void ADDDemoCharacter::UpdateHand(float DeltaSeconds, bool bLit)
{
    // T008 sound: the crackle plays while the torch is lit and stops when it is put away.
    if (bLit && !TorchLoop)
    {
        TorchLoop = DDSound::StartLoop(this, FName(TEXT("snd_torch_crackle_loop")), false, FVector::ZeroVector);
    }
    else if (!bLit && TorchLoop)
    {
        UAudioComponent* Loop = TorchLoop;
        DDSound::StopLoop(Loop);
        TorchLoop = nullptr;
    }
    HandClock += DeltaSeconds;
    EnsureHandFire();
    // T007 arms: the view arms show what is in the hands, so the hand torch and its flame stay hidden while they are there.
    if (!Arms.IsValid())
    {
        Arms = DDViewArms::Get(GetWorld());
    }
    const bool bShowHand = bLit && !Arms.IsValid();
    if (HandMesh)
    {
        HandMesh->SetVisibility(bShowHand);
        // Sway with walking: a fraction of full walking speed, zero when standing still.
        float Walk = 0.f;
        if (UCharacterMovementComponent* Move = GetCharacterMovement())
        {
            if (Move->MaxWalkSpeed > 0.f)
            {
                Walk = FMath::Clamp(GetVelocity().Size2D() / Move->MaxWalkSpeed, 0.f, 1.f);
            }
        }
        const float Bob = FMath::Sin(HandClock * 9.f) * HandBobAmount * Walk;
        const float Sway = FMath::Cos(HandClock * 4.5f) * HandSwayAmount * Walk;
        HandMesh->SetRelativeLocation(HandBase + FVector(0.f, Sway, Bob));
    }
    // The flame, light and glow are hidden by the flicker when bLit is false.
    DDUpdateTorchFlicker(HandFlicker, HandClock, bShowHand, 1.0f);
}

// T007 keys: play keys act only while no page is open. Esc and the page keys are handled below.
bool ADDDemoCharacter::NoPageOpen() const
{
    // T008 day: a dead hero does nothing in play (no walk, look, blow, spell, key, search or pack) until Wait or Switch.
    if (const UDDGameStore* Store = UDDGameStore::Get(GetWorld()))
    {
        if (Store->ActiveHeroIsDown())
        {
            return false;
        }
    }
    UDDMenu* Menu = UDDMenu::Get(GetWorld());
    return !(Menu && Menu->IsOpen());
}

// T008 day: true while the active hero is dead. Focus, interaction and jump all check this.
bool ADDDemoCharacter::HeroDown() const
{
    const UDDGameStore* Store = UDDGameStore::Get(GetWorld());
    return Store && Store->ActiveHeroIsDown();
}

// T008 fight (flee-rules section 1): a fight is on while any live creature is hunting the hero (IsHunting).
bool ADDDemoCharacter::InFight() const
{
    for (TActorIterator<ADDSceneCreature> It(GetWorld()); It; ++It)
    {
        if (It->IsHunting())
        {
            return true;
        }
    }
    return false;
}

// T008 fight: the fight starts when a creature is hunting; it ends when none is, or when the hero is down.
// Log lines: "A fight! You stand your ground." and "The fight is over."
// Fail-safe (fight.no_reach_failsafe_s = 15): while the fight is on and no hunting creature is within its melee reach
// for 15 seconds, every hunting creature goes home (Return), so the fight ends.
void ADDDemoCharacter::UpdateFight(float DeltaSeconds)
{
    // T008 fight: rules.json fight.no_reach_failsafe_s (default 15) via the tuning struct.
    const float NoReachLimitSec = FDDRules::Get().Tuning().NoReachFailsafeSeconds;
    const bool bNow = !HeroDown() && InFight();
    if (bNow && !bFightOn)
    {
        bFightOn = true;
        NoReachSec = 0.f;
        UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), TEXT("A fight! You stand your ground."));
        // T008 fight view (brief item 1): once, at fight start, tilt the view down to the nearest hunting creature
        // so it is seen whole above the hotbar. Pitch only (the player keeps yaw); reach, timers, rolls, damage and flee are unchanged.
        if (APlayerController* ViewPC = Cast<APlayerController>(GetController()))
        {
            ADDSceneCreature* Near = nullptr;
            float NearD = TNumericLimits<float>::Max();
            for (TActorIterator<ADDSceneCreature> It(GetWorld()); It; ++It)
            {
                if (It->IsHunting())
                {
                    const float D = FVector::Dist2D(It->GetActorLocation(), GetActorLocation());
                    if (D < NearD)
                    {
                        NearD = D;
                        Near = *It;
                    }
                }
            }
            if (Near && Camera)
            {
                const FVector Eye = Camera->GetComponentLocation();
                // T008 fight view (sw-fight-view-2, mend 3): aim at the middle of the creature's posed body, not its origin.
                const FVector Aim = Near->PosedBodyBox().GetCenter();
                const FVector Horiz(Aim.X - Eye.X, Aim.Y - Eye.Y, 0.f);
                const float HorizLen = Horiz.Size();
                const FRotator Look = ViewPC->GetControlRotation();
                const FVector Fwd = FRotator(0.f, Look.Yaw, 0.f).Vector();
                // Creatures behind the hero are left alone (yaw is not changed here).
                if (HorizLen > KINDA_SMALL_NUMBER && FVector::DotProduct(Horiz / HorizLen, Fwd) > 0.f)
                {
                    const float AimPitch = FMath::RadiansToDegrees(FMath::Atan2(Aim.Z - Eye.Z, HorizLen));
                    FRotator NewLook = Look;
                    NewLook.Pitch = AimPitch; // UE pitch: negative looks down; tilts up as well as down (mend 3)
                    ViewPC->SetControlRotation(NewLook);
                }
            }
        }
        return;
    }
    if (!bNow)
    {
        if (bFightOn)
        {
            bFightOn = false;
            UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), TEXT("The fight is over."));
            // T008 fatigue: a fight that ends with the adventurer alive (won or fled) adds per_fight_end.
            UDDGameStore* FatStore = UDDGameStore::Get(GetWorld());
            if (!HeroDown() && FatStore && FatStore->AddActiveFatigue(FDDRules::Get().Tuning().FatiguePerFightEnd))
            {
                UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), TEXT("You are growing weary. Your blows come slower."));
            }
        }
        NoReachSec = 0.f;
        return;
    }
    const FVector Me = GetActorLocation();
    bool bInReach = false;
    for (TActorIterator<ADDSceneCreature> It(GetWorld()); It; ++It)
    {
        if (It->IsHunting() && FVector::Dist2D(It->GetActorLocation(), Me) <= It->ReachCm())
        {
            bInReach = true;
            break;
        }
    }
    if (bInReach)
    {
        NoReachSec = 0.f;
        return;
    }
    NoReachSec += DeltaSeconds;
    if (NoReachSec < NoReachLimitSec)
    {
        return;
    }
    NoReachSec = 0.f;
    for (TActorIterator<ADDSceneCreature> It(GetWorld()); It; ++It)
    {
        if (It->IsHunting())
        {
            It->SendHome();
        }
    }
}

void ADDDemoCharacter::SwingKey()
{
    if (!NoPageOpen() || !CanAct())
    {
        return;
    }
    if (UDDCombatComponent* Combat = DDCombat::Get(GetWorld()))
    {
        Combat->Swing();
    }
}

void ADDDemoCharacter::BlockKeyDown()
{
    if (!NoPageOpen() || !CanAct())
    {
        return;
    }
    if (UDDCombatComponent* Combat = DDCombat::Get(GetWorld()))
    {
        Combat->BlockStart();
    }
}

void ADDDemoCharacter::BlockKeyUp()
{
    // Not gated: a block that was started must always end when the button is let go.
    if (UDDCombatComponent* Combat = DDCombat::Get(GetWorld()))
    {
        Combat->BlockEnd();
    }
}

void ADDDemoCharacter::SearchKey()
{
    if (!NoPageOpen() || !CanAct())
    {
        return;
    }
    DDSearch::SearchHere(GetWorld());
}

void ADDDemoCharacter::PackKey()
{
    if (!NoPageOpen() || !CanAct())
    {
        return;
    }
    if (UDDMenu* Menu = UDDMenu::Get(GetWorld()))
    {
        Menu->Open(FName(TEXT("pack")));
    }
}

void ADDDemoCharacter::EscapeKey()
{
    // T008 mine map: Esc closes the large map first.
    APlayerController* MapPC = Cast<APlayerController>(GetController());
    if (ADDDemoHUD* H = MapPC ? Cast<ADDDemoHUD>(MapPC->GetHUD()) : nullptr)
    {
        if (H->bLargeMapOpen)
        {
            H->bLargeMapOpen = false;
            return;
        }
    }
    // T007: one press of Esc does one thing. The menu's PressEscape decides: it opens the pause menu when
    // nothing is open. While a page is open, the page's key handler takes Esc instead (DDMenu.cpp), so the
    // press is never handled twice.
    if (UDDMenu* Menu = UDDMenu::Get(GetWorld()))
    {
        Menu->PressEscape();
    }
}

// T008 flee (flee-rules section 2): X during a fight. Fleeing fails only when the hero cannot act (CanAct).
// On a successful flee every hunting creature makes one free attack (no block) from where it stands, in list order.
// If the blows kill the hero, the death flow has run and nothing more happens. Otherwise the fight ends, every creature that
// was in it goes home and ignores the hero for 10 s (flee.ignore_after_s), and flee XP is awarded once.
// The 10 s and the key mirror flee-rules part 2; rules.json has no flee object yet, so they are constants here (ISSUE).
void ADDDemoCharacter::FleeKey()
{
    if (!NoPageOpen())
    {
        return;
    }
    if (!bFightOn)
    {
        return;
    }
    UDDGameStore* Store = UDDGameStore::Get(GetWorld());
    if (!Store)
    {
        return;
    }
    if (!CanAct())
    {
        // T008 afflictions: a stun says so, and gives no free blow and no flee XP (the flee never starts).
        const UDDGameStore* StunStore = UDDGameStore::Get(GetWorld());
        const bool bStunnedNow = StunStore && StunStore->IsStunned(StunStore->GetActiveCharacterId());
        UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), bStunnedNow ? TEXT("You are stunned and cannot flee!") : TEXT("You cannot move to flee!"));
        return;
    }

    // T008 flee: rules.json flee.ignore_after_s (default 10) and flee.free_attack_blockable (default false).
    const float FleeIgnoreSec = FDDRules::Get().Tuning().FleeIgnoreSeconds;
    const bool bFreeAttackBlockable = FDDRules::Get().Tuning().bFleeFreeAttackBlockable;
    const UDDCombatComponent* HeroCombat = DDCombat::Get(GetWorld());
    const bool bHeroBlocking = HeroCombat && HeroCombat->IsBlocking();
    const FString CharId = Store->GetActiveCharacterId();

    // Gather the hunters first, so the list is fixed while the free attacks land.
    TArray<ADDSceneCreature*> Hunters;
    for (TActorIterator<ADDSceneCreature> It(GetWorld()); It; ++It)
    {
        if (It->IsHunting())
        {
            Hunters.Add(*It);
        }
    }

    int32 Attacks = 0;
    int32 Hits = 0;
    int32 TotalDamage = 0;
    for (ADDSceneCreature* Creature : Hunters)
    {
        if (HeroDown())
        {
            break;
        }
        if (!IsValid(Creature) || !Creature->IsHunting())
        {
            continue;
        }
        int32 Damage = 0;
        const bool bResolved = Store->ResolveMonsterAttack(CharId, Creature->GetMonsterId(), Damage, bFreeAttackBlockable && bHeroBlocking);
        if (bResolved)
        {
            ++Attacks;
            if (Damage > 0)
            {
                ++Hits;
                TotalDamage += Damage;
            }
        }
    }

    if (HeroDown())
    {
        // The blows killed the hero: the death flow has already run. No flee XP, no summary, no ignore.
        bFightOn = false;
        return;
    }

    // The hero gets away. Every creature that was in the fight goes home and ignores the hero for a while.
    for (ADDSceneCreature* Creature : Hunters)
    {
        if (IsValid(Creature))
        {
            Creature->FleeHome(FleeIgnoreSec);
        }
    }
    Store->AwardEvent(CharId, FName(TEXT("flee")));
    bFightOn = false;

    const FString Summary = FString::Printf(TEXT("You flee! %d free attack%s: %d %s, %d damage."),
        Attacks, Attacks == 1 ? TEXT("") : TEXT("s"), Hits, Hits == 1 ? TEXT("hit") : TEXT("hits"), TotalDamage);
    UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), Summary);
    UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), TEXT("The fight is over."));
}

// T008 afflictions (design/afflictions.md): the hero can act unless dead or stunned. A stunned hero cannot act at all
// (move, swing, block, cast, potions, talk, flee, rest, search, disarm); the stun clock is in UDDGameStore::TickStun.
bool ADDDemoCharacter::CanAct() const
{
    const UDDGameStore* Store = UDDGameStore::Get(GetWorld());
    return !HeroDown() && !(Store && Store->IsStunned(Store->GetActiveCharacterId()));
}

// T008 mine map: N toggles the large map. In town the map is not shown and the line minimap.town_no_map is said.
// T008 dungeon rest: Z opens the rest question. A hunted adventurer is refused and the store is not called.
// Town rest is the inn (a separate page), so Z does nothing in town.
void ADDDemoCharacter::RestKey()
{
    if (!NoPageOpen() || !CanAct())
    {
        return;
    }
    if (GetWorld()->GetMapName().Contains(TownMapNamePart))
    {
        return;
    }
    for (TActorIterator<ADDSceneCreature> It(GetWorld()); It; ++It)
    {
        if (It->IsHunting())
        {
            UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), FDDRules::Get().Word(FName(TEXT("rest.hunted"))));
            return;
        }
    }
    UDDMenu* Menu = UDDMenu::Get(GetWorld());
    if (Menu)
    {
        Menu->Open(TEXT("rest"));
    }
}

void ADDDemoCharacter::MapKey()
{
    if (!NoPageOpen())
    {
        return;
    }
    const bool bTown = GetWorld() && GetWorld()->GetMapName().Contains(TownMapNamePart);
    APlayerController* MapPC = Cast<APlayerController>(GetController());
    ADDDemoHUD* H = MapPC ? Cast<ADDDemoHUD>(MapPC->GetHUD()) : nullptr;
    if (!H)
    {
        return;
    }
    if (bTown)
    {
        UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), FDDRules::Get().Word(FName(TEXT("minimap.town_no_map"))));
        return;
    }
    H->bLargeMapOpen = !H->bLargeMapOpen;
}

void ADDDemoCharacter::QuickKey(int32 Slot)
{
    if (!NoPageOpen() || !CanAct())
    {
        return;
    }
    UDDGameStore* Store = UDDGameStore::Get(GetWorld());
    if (!Store)
    {
        return;
    }
    // Same order as the hotbar (DDDemoHUD DrawQuickBar): spells first, then consumables in pack order.
    const FString CharId = Store->GetActiveCharacterId();
    FDDCharacter Hero;
    if (!Store->GetCharacter(CharId, Hero))
    {
        return;
    }
    int32 Index = 0;
    for (const FName& Spell : Hero.Spells)
    {
        if (Index == Slot)
        {
            if (UDDCombatComponent* Combat = DDCombat::Get(GetWorld()))
            {
                Combat->CastSpell(Spell);
            }
            return;
        }
        ++Index;
    }
    for (int32 PackIndex = 0; PackIndex < Hero.Pack.Num(); ++PackIndex)
    {
        const FDDItem* Item = FDDRules::Get().FindItem(Hero.Pack[PackIndex].Id);
        if (!Item || Item->Slot != EDDSlot::Consumable)
        {
            continue;
        }
        if (Index == Slot)
        {
            Store->UseItem(CharId, PackIndex);
            return;
        }
        ++Index;
    }
}

void ADDDemoCharacter::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    // T008 fight: start and end of a fight, and the no-reach fail-safe (flee-rules section 1).
    UpdateFight(DeltaSeconds);
    // T008 fatigue: the dungeon clock (+1 per per_seconds_in_dungeon while free to act); the Weary line is logged once.
    if (UDDGameStore* FatStore = UDDGameStore::Get(GetWorld()))
    {
        if (FatStore->TickDungeonFatigue(DeltaSeconds, NoPageOpen()))
        {
            UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), TEXT("You are growing weary. Your blows come slower."));
        }
    }
    // T008 afflictions: the stun clock and the poison clock. The stun runs in unpaused seconds with no page open; the
    // poison ticks only in the dungeon while free (TickPoison checks that itself). A stun also drops an active block.
    if (UDDGameStore* AffStore = UDDGameStore::Get(GetWorld()))
    {
        if (NoPageOpen())
        {
            AffStore->TickStun(DeltaSeconds);
        }
        AffStore->TickPoison(DeltaSeconds, NoPageOpen());
        if (UDDCombatComponent* StunCombat = DDCombat::Get(GetWorld()))
        {
            if (!CanAct() && StunCombat->IsBlocking())
            {
                StunCombat->BlockEnd();
            }
        }
    }
    // T006 torch carry: the lit torches burn down by the real frame time, in town and dungeon alike.
    UDDTorchBag* Bag = UDDTorchBag::Get(GetWorld());
    if (Bag)
    {
        Bag->Advance(DeltaSeconds);
    }
    UpdateHand(DeltaSeconds, Bag && Bag->HasLitHand());
    // T008 look: the focus is the thing the camera's dot rests on (dd.Look.Legacy 0). dd.Look.Legacy 1 keeps the old scoring.
    if (CVarLookLegacy.GetValueOnGameThread() != 0)
    {
        UpdateFocusLegacy();
    }
    else
    {
        UpdateFocusLook(DeltaSeconds);
    }
}

// T008 look, legacy (dd.Look.Legacy 1): the old scoring, moved here unchanged. T006 focus cone: things within 35 degrees
// of the view direction (flat, seen from above) come first, and of these the one nearest the middle of the view. If none
// is in the cone, the nearest in reach wins, as before. T006 torch walls: within each group a torch holder gives way to
// anything that is not one.
void ADDDemoCharacter::UpdateFocusLegacy()
{
    constexpr float FocusConeDegrees = 35.f;
    const FVector ViewDir = FRotator(0.f, GetControlRotation().Yaw, 0.f).Vector();
    ADDDemoInteractable* Best = nullptr;
    bool bBestIsHolder = false;
    bool bBestInCone = false;
    float BestDist = 0.f;
    float BestAngle = 0.f;
    const FVector Me = GetActorLocation();
    // T008 day: a dead hero has no focus, so no prompt shows and no key finds a target.
    const bool bHeroDead = HeroDown();
    for (TActorIterator<ADDDemoInteractable> It(GetWorld()); It && !bHeroDead; ++It)
    {
        ADDDemoInteractable* Cand = *It;
        const FVector CandLoc = Cand->GetActorLocation();
        const float D = FVector::Dist2D(Me, CandLoc);
        if (D >= Cand->FocusReach() || FMath::Abs(Me.Z - CandLoc.Z) >= 250.f || Cand->GetPrompt().IsEmpty())
        {
            continue;
        }
        // T008 outline and sight: behind a wall (or behind anything solid that is not the target) there is no focus, no
        // prompt and no outline; one trace from the eye decides.
        if (!DDTargetInSight(GetWorld(), this, Cand))
        {
            continue;
        }
        float Angle = 0.f;
        if (D >= 1.f)
        {
            const FVector ToCand = FVector(CandLoc.X - Me.X, CandLoc.Y - Me.Y, 0.f).GetSafeNormal();
            const float Dot = FMath::Clamp(FVector::DotProduct(ViewDir, ToCand), -1.f, 1.f);
            Angle = FMath::RadiansToDegrees(FMath::Acos(Dot));
        }
        const bool bCandInCone = Angle <= FocusConeDegrees;
        const bool bCandIsHolder = Cast<ADDTorchHolder>(Cand) != nullptr;
        bool bBetter = (Best == nullptr);
        if (!bBetter && bCandInCone != bBestInCone)
        {
            bBetter = bCandInCone;
        }
        else if (!bBetter && bCandIsHolder != bBestIsHolder)
        {
            bBetter = !bCandIsHolder;
        }
        else if (!bBetter)
        {
            bBetter = bCandInCone ? (Angle < BestAngle) : (D < BestDist);
        }
        if (!bBetter)
        {
            continue;
        }
        Best = Cand;
        bBestIsHolder = bCandIsHolder;
        bBestInCone = bCandInCone;
        BestDist = D;
        BestAngle = Angle;
    }
    // T006 point 2: a new thing in focus starts at its first action.
    if (Best && Best != Focus.Get())
    {
        Best->ActionIndex = 0;
    }
    Focus = Best;
}

// T008 look (PROPOSAL, look-rules.md section 2): the focus is the thing the camera's dot rests on. The eye is the view
// point and the line carries the pitch. Each thing is judged by the angle from that line to its one aim point (the same
// point DDTargetInSight uses), less the angle its sideways spread covers. The smallest angle inside dd.Look.Angle wins.
// No qualifying thing means no focus at all: there is no nearest-thing fallback.
// T011 reach: reach is measured to the nearest side of the thing's box, and the dot counts when it rests on the box
// (dd.Look.Angle forgiveness kept, measured from the box's nearest point). Torch holders and size-less things keep the
// old aim-point rule.
void ADDDemoCharacter::UpdateFocusLook(float DeltaSeconds)
{
    const float AngleLimit = FMath::Max(0.f, CVarLookAngle.GetValueOnGameThread());
    const float KeepLimit = FMath::Max(AngleLimit, CVarLookKeep.GetValueOnGameThread());
    // T008 fight-view (sw-fight-view-5): the wide keep-window for a creature that is fighting the hero (see the gate below).
    const float FightKeepLimit = 35.f;
    float CurrentAngle = 0.f;
    TArray<ADDDemoInteractable*> PoolCand;
    TArray<float> PoolAngle;
    TArray<float> PoolDist;
    const float MaxRadius = FMath::Max(0.f, CVarLookMaxRadius.GetValueOnGameThread());
    const float HoldSeconds = FMath::Max(0.f, CVarLookHold.GetValueOnGameThread());

    FVector Eye = GetPawnViewLocation();
    FRotator ViewRot = GetControlRotation();
    if (APlayerController* PC = Cast<APlayerController>(GetController()))
    {
        PC->GetPlayerViewPoint(Eye, ViewRot);
    }
    const FVector Line = ViewRot.Vector();

    const FVector Me = GetActorLocation();
    // T008 day: a dead hero has no focus, so no prompt shows and no key finds a target.
    const bool bHeroDead = HeroDown();
    ADDDemoInteractable* Current = Focus.Get();
    ADDDemoInteractable* Best = nullptr;
    bool bBestIsHolder = false;
    bool bCurrentQualifies = false;
    float BestAngle = 0.f;
    float BestDist = 0.f;

    for (TActorIterator<ADDDemoInteractable> It(GetWorld()); It && !bHeroDead; ++It)
    {
        ADDDemoInteractable* Cand = *It;
        // T011 reach: D is the flat gap to the nearest side of the thing's box, H the vertical gap (the old centre measure
        // when the thing has no box).
        float D = 0.f;
        float H = 0.f;
        DDReachGapOf(Cand, Me, D, H);
        // The same filters as before: reach, height and prompt. T011 reach: D and H are the box gaps.
        if (D >= Cand->FocusReach() || H >= 250.f || Cand->GetPrompt().IsEmpty())
        {
            continue;
        }
        // T011 reach: a thing with a solid box is judged by its box; torch holders and size-less things keep the aim point.
        FBox Box;
        const bool bBox = DDReachBoxOf(Cand, Box);
        float Angle = 0.f;
        if (bBox)
        {
            FVector LookPoint = FVector::ZeroVector;
            FVector Hit = FVector::ZeroVector;
            if (DDRayHitsBox(Box, Eye, Line, 100000.f, Hit))
            {
                // T011 reach: the dot rests on the box, so the angle is 0.
                Angle = 0.f;
                LookPoint = Hit;
            }
            else
            {
                // T011 reach: the box point nearest the line ahead of the eye; its angle is the forgiveness window's measure.
                const float Along = FMath::Max(0.f, FVector::DotProduct(Box.GetCenter() - Eye, Line));
                const FVector P = Eye + Line * Along;
                const FVector Q = Box.GetClosestPointTo(P);
                LookPoint = Q;
                const FVector ToQ = Q - Eye;
                if (ToQ.Size() >= 1.f)
                {
                    const float Dot = FMath::Clamp(FVector::DotProduct(Line, ToQ.GetSafeNormal()), -1.f, 1.f);
                    Angle = FMath::RadiansToDegrees(FMath::Acos(Dot));
                }
            }
            // T011 reach: sight from the camera to the point on the box (no MaxRadius or spread: the box replaces them).
            if (!DDPointInSight(GetWorld(), this, Cand, LookPoint))
            {
                continue;
            }
        }
        else
        {
            if (!DDTargetInSight(GetWorld(), this, Cand))
            {
                continue;
            }
            FVector Aim = FVector::ZeroVector;
            float Spread = 0.f;
            if (!DDLookAimOf(DDSightTargetOf(Cand), Aim, Spread))
            {
                continue;
            }
            // Effective angle: the 3D angle to the aim point, less the angle the thing's sideways spread covers at that range.
            const FVector ToAim = Aim - Eye;
            const float Dist = ToAim.Size();
            if (Dist >= 1.f)
            {
                const float Dot = FMath::Clamp(FVector::DotProduct(Line, ToAim / Dist), -1.f, 1.f);
                const float Raw = FMath::RadiansToDegrees(FMath::Acos(Dot));
                const float Covered = FMath::RadiansToDegrees(FMath::Atan(FMath::Min(Spread, MaxRadius) / Dist));
                Angle = FMath::Max(0.f, Raw - Covered);
            }
        }
        // The gate: a thing outside the window does not qualify, and so cannot be focused.
        // Gate (T008 look-2, Proposal B): a new focus must be inside the window; the current focus may stay inside the keep-band.
        const bool bIsCurrent = (Cand == Current);
        // T008 fight-view (sw-fight-view-5, analyst proposal 1): during a fight, a focus that is a live creature hunting the
        // hero keeps a wide 35-degree window, so the drift of its swinging pose does not drop the prompts. Everything else
        // about the look rule is unchanged: a new candidate still needs the narrow window, and a turn away still lets go.
        const ADDSceneCreature* FightFoe = bIsCurrent ? Cast<ADDSceneCreature>(Cand->GetAttachParentActor()) : nullptr;
        const bool bFightKeep = FightFoe != nullptr && FightOn() && FightFoe->IsHunting();
        const float CurrentLimit = bFightKeep ? FightKeepLimit : KeepLimit;
        // T008 fight-view (sw-fight-view-5): log-only readout of the current focus angle during a fight (no rule change).
        if (bIsCurrent && FightOn())
        {
            UE_LOG(LogTemp, Log, TEXT("T008 fight-view-5 angle=%.2f limit=%.1f fightkeep=%d"), Angle, CurrentLimit, bFightKeep ? 1 : 0);
        }
        if (Angle > (bIsCurrent ? CurrentLimit : AngleLimit))
        {
            continue;
        }
        if (bIsCurrent)
        {
            bCurrentQualifies = true;
            CurrentAngle = Angle;
        }
        if (Angle > AngleLimit)
        {
            continue;
        }
        PoolCand.Add(Cand);
        PoolAngle.Add(Angle);
        PoolDist.Add(D);
    }

    // Pick (T008 look-2): find the true smallest angle first; a non-holder beats a torch holder;
    // within 0.5 degrees of that smallest angle the nearer thing wins.
    bool bAnyNonHolder = false;
    for (ADDDemoInteractable* P : PoolCand)
    {
        if (!Cast<ADDTorchHolder>(P))
        {
            bAnyNonHolder = true;
            break;
        }
    }
    float MinAngle = 0.f;
    bool bFirstMin = true;
    for (int32 i = 0; i < PoolCand.Num(); ++i)
    {
        if (bAnyNonHolder && Cast<ADDTorchHolder>(PoolCand[i]))
        {
            continue;
        }
        if (bFirstMin || PoolAngle[i] < MinAngle)
        {
            MinAngle = PoolAngle[i];
            bFirstMin = false;
        }
    }
    int32 PickIdx = INDEX_NONE;
    for (int32 i = 0; i < PoolCand.Num(); ++i)
    {
        if (bAnyNonHolder && Cast<ADDTorchHolder>(PoolCand[i]))
        {
            continue;
        }
        if (PoolAngle[i] > MinAngle + 0.5f)
        {
            continue;
        }
        if (PickIdx == INDEX_NONE || PoolDist[i] < PoolDist[PickIdx])
        {
            PickIdx = i;
        }
    }
    if (PickIdx != INDEX_NONE)
    {
        Best = PoolCand[PickIdx];
        bBestIsHolder = Cast<ADDTorchHolder>(Best) != nullptr;
        BestAngle = PoolAngle[PickIdx];
        BestDist = PoolDist[PickIdx];
    }
    // Keep-band: the current focus stays while it is inside the keep window and nothing new qualifies.
    if (!Best && bCurrentQualifies && Current)
    {
        Best = Current;
        bBestIsHolder = Cast<ADDTorchHolder>(Current) != nullptr;
        BestAngle = CurrentAngle;
        // T011 reach: the keep-band uses the gap to the current thing's box, like the candidate loop.
        float CurD = 0.f;
        float CurH = 0.f;
        DDReachGapOf(Current, Me, CurD, CurH);
        BestDist = CurD;
    }

    // Hold: a focus that still qualifies gives way to a new best only after that best has stayed best for HoldSeconds.
    // From no focus, or from a focus that no longer qualifies, the change is at once.
    ADDDemoInteractable* Chosen = Best;
    if (Current && bCurrentQualifies && Best && Best != Current)
    {
        if (LookHoldCandidate.Get() == Best)
        {
            LookHoldTime += DeltaSeconds;
        }
        else
        {
            LookHoldCandidate = Best;
            LookHoldTime = DeltaSeconds;
        }
        if (LookHoldTime < HoldSeconds)
        {
            Chosen = Current;
        }
    }
    else
    {
        LookHoldCandidate = nullptr;
        LookHoldTime = 0.f;
    }

    // T006 point 2: a new thing in focus starts at its first action.
    if (Chosen && Chosen != Current)
    {
        Chosen->ActionIndex = 0;
    }
    Focus = Chosen;
}

// T008 look: the aim point a test or a tool can use for a thing (the same point the focus judges). Zero for none.
FVector ADDDemoCharacter::GetLookAimPoint(AActor* Target) const
{
    FVector Aim = FVector::ZeroVector;
    float Spread = 0.f;
    if (!DDLookAimOf(DDSightTargetOf(Target), Aim, Spread))
    {
        return FVector::ZeroVector;
    }
    return Aim;
}
