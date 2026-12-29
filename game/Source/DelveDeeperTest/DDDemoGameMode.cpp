#include "DDDemoGameMode.h"

#include "DDDemoCharacter.h"
#include "DDDemoDirector.h"
#include "DDDemoHUD.h"
#include "DDSceneCarry.h"
#include "DDBodies.h" // T008 after-death mend
#include "DDGameStore.h"
#include "DDGameTypes.h"
#include "DDMenu.h"
#include "DDTownFigure.h"
#include "DDSound.h" // T008 sound

#include "Components/AudioComponent.h" // T008 sound
#include "Components/DirectionalLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"

// T004 floor stone round 2 (style review M2, item 1). The level's template SkyLight (captures the blue
// SkyAtmosphere) is the even, bright, cool fill that lit the floor indoors. The style guide asks for warm torch
// light against cold dark stone, so at play start the SkyLight is dimmed and warmed. Values are authored starting
// points, tuned by eye in the QA picture; the torch PointLights (ddfloor_torches.cpp) are unchanged.
// T006: this dimming is dungeon-only. The town is in broad daylight and keeps its own lighting.
namespace DDLightTune
{
    constexpr float SkyLightIntensity = 0.6f;
    const FLinearColor SkyLightColour(1.0f, 0.85f, 0.7f);
}

// T006: dungeon-only fill for the corners the torches do not reach (those were pure black). One unbound post-process
// volume adds a faint cold blue-grey colour offset to the dungeon image, so floor, wall and ceiling can be told apart
// (aim: about 6 to 14 of 255 where no torch reaches). The torch PointLights are not changed. The town is a separate
// level (TownLevel) and does not get this volume. Values are starting points, tuned once from the T006 screenshots.
namespace DDFill
{
    const FVector4 ColorOffset(0.0025, 0.0033, 0.0045, 0.0);
    const TCHAR* VolumeTag = TEXT("DDDungeonFill");
    constexpr float VolumePriority = 100.0f;
}

// T006: arrival settings. The timer tries every 0.1 s and gives up after MaxTries.
namespace DDArrival
{
    constexpr int32 MaxTries = 60;
    constexpr const TCHAR* TownLevelName = TEXT("TownLevel");
    constexpr const TCHAR* TownDefaultSpawn = TEXT("town_square");
}

ADDDemoGameMode::ADDDemoGameMode()
{
    DefaultPawnClass = ADDDemoCharacter::StaticClass();
    HUDClass = ADDDemoHUD::StaticClass();
}

bool ADDDemoGameMode::IsTownWorld() const
{
    const UWorld* World = GetWorld();
    return World && World->GetMapName().Contains(DDArrival::TownLevelName);
}

void ADDDemoGameMode::BeginPlay()
{
    Super::BeginPlay();

    // T008 sound: one quiet loop per level, played for the player alone: daylight birdsong and wind in town, room tone below.
    AmbientLoop = DDSound::StartLoop(this, IsTownWorld() ? FName(TEXT("snd_town_loop")) : FName(TEXT("snd_dungeon_loop")),
                                     false, FVector::ZeroVector);

    if (!IsTownWorld())
    {
        for (TActorIterator<ASkyLight> It(GetWorld()); It; ++It)
        {
            USkyLightComponent* Sky = It->GetLightComponent();
            if (Sky)
            {
                UE_LOG(LogTemp, Log, TEXT("DD light tune: SkyLight %s intensity %.3f -> %.3f"),
                       *It->GetName(), Sky->Intensity, DDLightTune::SkyLightIntensity);
                Sky->SetIntensity(DDLightTune::SkyLightIntensity);
                Sky->SetLightColor(DDLightTune::SkyLightColour);
            }
        }
        // T004 sun round 1: the level's DirectionalLight is a sun, and the dungeon is underground, so at play start it is
        // turned off (hidden, and intensity zero) so that it does not light or brighten the stone.
        for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It)
        {
            UDirectionalLightComponent* Sun = Cast<UDirectionalLightComponent>(It->GetLightComponent());
            if (Sun)
            {
                UE_LOG(LogTemp, Log, TEXT("DD light tune: DirectionalLight %s intensity %.3f -> 0.000 (off at play start)"),
                       *It->GetName(), Sun->Intensity);
                Sun->SetIntensity(0.0f);
                Sun->SetVisibility(false);
            }
        }
        // T006: the dungeon-only fill (see DDFill above). Reuse the volume if the level already has one; otherwise spawn it.
        APostProcessVolume* Fill = nullptr;
        for (TActorIterator<APostProcessVolume> It(GetWorld()); It; ++It)
        {
            if (It->ActorHasTag(FName(DDFill::VolumeTag)))
            {
                Fill = *It;
                break;
            }
        }
        if (!Fill)
        {
            Fill = GetWorld()->SpawnActor<APostProcessVolume>(FVector::ZeroVector, FRotator::ZeroRotator);
            if (Fill)
            {
                Fill->Tags.AddUnique(FName(DDFill::VolumeTag));
            }
        }
        if (Fill)
        {
            Fill->bUnbound = true;
            Fill->Priority = DDFill::VolumePriority;
            Fill->Settings.bOverride_ColorOffset = true;
            Fill->Settings.ColorOffset = DDFill::ColorOffset;
            UE_LOG(LogTemp, Log, TEXT("DD light tune: dungeon fill volume %s colour offset (%.4f, %.4f, %.4f)"),
                   *Fill->GetName(), DDFill::ColorOffset.X, DDFill::ColorOffset.Y, DDFill::ColorOffset.Z);
        }
        // The dungeon's Director runs the floor. Spawn one only if the level does not already have one.
        bool bHasDirector = false;
        for (TActorIterator<ADDDemoDirector> It(GetWorld()); It; ++It)
        {
            bHasDirector = true;  // already placed in the level
            break;
        }
        if (!bHasDirector)
        {
            GetWorld()->SpawnActor<ADDDemoDirector>(FVector::ZeroVector, FRotator::ZeroRotator);
        }
    }

    // T006 town talk: the Mysterious Figure's press-E spot in front of his bars. Spawned only if the town has none.
    if (IsTownWorld())
    {
        bool bHasFigure = false;
        for (TActorIterator<ADDTownFigure> It(GetWorld()); It; ++It)
        {
            bHasFigure = true;  // already placed in the level
            break;
        }
        if (!bHasFigure)
        {
            GetWorld()->SpawnActor<ADDTownFigure>(FVector(-2990.f, -1960.f, 100.f), FRotator::ZeroRotator);
        }
    }

    // T008 body position: hear every hurt, so the death blow can save where the hero fell.
    if (UDDGameStore* HurtStore = UDDGameStore::Get(GetWorld()))
    {
        HurtStore->OnHurt.AddUniqueDynamic(this, &ADDDemoGameMode::HandleHurt);
    }

    // T006: place the player on arrival (town square, or the dungeon's arrival spawn), restoring dungeon progress.
    GetWorldTimerManager().SetTimer(ArrivalTimer, this, &ADDDemoGameMode::TryArrival, 0.1f, true, 0.25f);
}

// T008 load-place mend: true when a game is running and its active hero stands in the dungeon, not the town.
namespace
{
    bool ActiveHeroStandsInDungeon(UWorld* World)
    {
        UDDGameStore* Store = UDDGameStore::Get(World);
        const FString Id = Store ? Store->GetActiveCharacterId() : FString();
        FDDCharacter Hero;
        return Store && Store->HasGame() && !Id.IsEmpty() && Store->GetCharacter(Id, Hero) && Hero.Place == EDDPlace::Dungeon;
    }
}

void ADDDemoGameMode::TryArrival()
{
    ++ArrivalTries;
    UWorld* World = GetWorld();
    if (!World)
    {
        GetWorldTimerManager().ClearTimer(ArrivalTimer);
        return;
    }
    if (ArrivalTries > DDArrival::MaxTries)
    {
        UE_LOG(LogTemp, Error, TEXT("DD arrival: gave up after %d tries; the player was not placed."), ArrivalTries);
        GetWorldTimerManager().ClearTimer(ArrivalTimer);
        return;
    }

    APlayerController* PC = UGameplayStatics::GetPlayerController(World, 0);
    if (!PC || !PC->GetPawn())
    {
        return;  // the pawn is not spawned yet; the timer tries again
    }

    UDDSceneCarry* Carry = UDDSceneCarry::Get(World);
    if (!Carry)
    {
        UE_LOG(LogTemp, Error, TEXT("DD arrival: no UDDSceneCarry subsystem; the player was not placed."));
        GetWorldTimerManager().ClearTimer(ArrivalTimer);
        return;
    }

    if (IsTownWorld())
    {
        // T007: no Game yet: a start page opens once, at start.
        // T008 (Producer decision): with at least one saved game, Save & Load (where New Game and Load both are);
        // with none, the creation page.
        UDDGameStore* Store = UDDGameStore::Get(World);
        if (!bCreationOpened && Store && !Store->HasGame())
        {
            bCreationOpened = true;
            if (UDDMenu* Menu = UDDMenu::Get(World))
            {
                const TCHAR* StartPage = Store->ListGames().Num() > 0 ? TEXT("save") : TEXT("creation");
                Menu->Open(FName(StartPage));
            }
        }

        // T006: put the stashed quest (from the dungeon or an earlier town visit) back into the town's figure first.
        if (!Carry->RestoreTown(World))
        {
            return;  // the figure is not spawned yet; the timer tries again
        }
        ClaimLevelForRunningGame();  // T008 level-game mend: this level has restored its state for the running game

        // T007: a trip arrival uses its spawn; otherwise the store's place for the hero; else the town square.
        bool bPlaced = false;
        if (Carry->HasPendingSpawn())
        {
            bPlaced = Carry->TryPlaceArrival(World, Carry->GetPendingSpawn());
        }
        else if (ActiveHeroStandsInDungeon(World))
        {
            // T008 load-place mend: the town default spawn is never written over a hero who stands in the dungeon.
            // The travel that ApplyActiveCharacter started places them there; this stale arrival only stops.
            GetWorldTimerManager().ClearTimer(ArrivalTimer);
            return;
        }
        else
        {
            bPlaced = PlaceFromStore(World) || Carry->TryPlaceArrival(World, FString(DDArrival::TownDefaultSpawn));
        }
        if (bPlaced)
        {
            SaveHeroPlace(World);
            GetWorldTimerManager().ClearTimer(ArrivalTimer);
        }
        return;
    }

    // Dungeon: first put the stashed quest and puzzle state back into the Director (it may not exist yet; retry).
    if (!Carry->RestoreDungeon(World))
    {
        return;
    }
    ClaimLevelForRunningGame();  // T008 level-game mend: this level has restored its state for the running game
    if (!Carry->HasPendingSpawn())
    {
        // T007: opened directly or on a load: the store's place for the hero, when it is this level.
        PlaceFromStore(World);
        GetWorldTimerManager().ClearTimer(ArrivalTimer);  // opened directly, not through a doorway
        return;
    }
    if (Carry->TryPlaceArrival(World, Carry->GetPendingSpawn()))
    {
        SaveHeroPlace(World);
        GetWorldTimerManager().ClearTimer(ArrivalTimer);
    }
}

// T007: on quit or a level change the hero's place goes into the store and is autosaved. A trip already set its destination.
void ADDDemoGameMode::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    UWorld* World = GetWorld();
    UDDSceneCarry* Carry = World ? UDDSceneCarry::Get(World) : nullptr;
    if (World && !bLeavingForSwitch && !(Carry && Carry->HasPendingSpawn()))
    {
        SaveHeroPlace(World);
    }
    // T008 body position: stop listening when the level ends.
    if (UDDGameStore* HurtStore = World ? UDDGameStore::Get(World) : nullptr)
    {
        HurtStore->OnHurt.RemoveDynamic(this, &ADDDemoGameMode::HandleHurt);
    }
    // T008 sound: the level's ambient loop stops with the level.
    UAudioComponent* Loop = AmbientLoop;
    DDSound::StopLoop(Loop);
    AmbientLoop = nullptr;
    Super::EndPlay(EndPlayReason);
}

// T007: level names and travel timing for a switch to a character who stands on the other level.
namespace DDStoreTravel
{
    const TCHAR* TownMap = TEXT("/Game/Maps/TownLevel");
    const TCHAR* DungeonMap = TEXT("/Game/Maps/DemoLevel");
    constexpr float FadeOutSeconds = 0.5f;
    constexpr float HoldBeforeOpenSeconds = 0.6f;
}

// T007: after the store has made a new active character, puts that character where the store says they stand.
// Same level: the pawn is placed at once (PlaceFromStore). Other level: the current level is stashed, the fade runs,
// and the other level opens; its own arrival then places the pawn (no pending spawn, so PlaceFromStore is used).
void ADDDemoGameMode::ApplyActiveCharacter()
{
    UWorld* World = GetWorld();
    UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;
    if (!Store || !Store->HasGame())
    {
        return;
    }
    const FString Id = Store->GetActiveCharacterId();
    FDDCharacter Hero;
    const bool bHasHero = !Id.IsEmpty() && Store->GetCharacter(Id, Hero);
    // T008 after-death mend: the one clear point. A living active hero ends any fallen view first, and so does
    // no active hero at all (a New Game leaves none until Begin). New Game, New character, Load and Switch all reach here.
    // The placement below then puts the hero at the store's place, so it wins over the death position.
    if (!bHasHero || (!Hero.bDead && !Hero.bPermanentlyDead))
    {
        if (UDDBodiesSubsystem* Bodies = World->GetSubsystem<UDDBodiesSubsystem>())
        {
            Bodies->ClearFallenState();
        }
    }
    if (!bHasHero)
    {
        return;
    }
    const bool bTownHere = IsTownWorld();
    const EDDPlace Here = bTownHere ? EDDPlace::Town : EDDPlace::Dungeon;
    // T008 level-game mend: a level that started before any game (the creation page) takes this game now.
    ClaimLevelForRunningGame();
    if (Hero.Place == Here && LevelOwnedByRunningGame())
    {
        if (!PlaceFromStore(World))
        {
            UE_LOG(LogTemp, Warning, TEXT("ADDDemoGameMode: active character '%s' could not be placed here (no pawn)."), *Id);
        }
        return;
    }

    UDDSceneCarry* Carry = UDDSceneCarry::Get(World);
    if (!Carry)
    {
        UE_LOG(LogTemp, Error, TEXT("ADDDemoGameMode: no UDDSceneCarry subsystem; the switch cannot travel."));
        return;
    }
    if (Hero.Place == Here)
    {
        // T008 level-game mend: this level belongs to a game that is no longer running; open it afresh, same map.
        UE_LOG(LogTemp, Log, TEXT("ADDDemoGameMode: this level belongs to another game; reopening it for '%s'."), *Id);
    }
    // T008 load-place mend: this level is being left, so a stale arrival of it must not place the hero here meanwhile.
    GetWorldTimerManager().ClearTimer(ArrivalTimer);
    // Keep this level's state for the next visit, as a doorway does when the hero leaves (MayWriteRunningGame gates it).
    if (bTownHere)
    {
        Carry->StashTown(World);
    }
    else
    {
        Carry->StashDungeon(World);
    }
    // No pending spawn: the new level places the pawn from the store, not from a spawn id.
    Carry->ClearPendingSpawn();
    bLeavingForSwitch = true;
    StoreTravelLevel = FName(Hero.Place == EDDPlace::Town ? DDStoreTravel::TownMap : DDStoreTravel::DungeonMap);

    if (APlayerController* PC = UGameplayStatics::GetPlayerController(World, 0))
    {
        if (PC->PlayerCameraManager)
        {
            PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, DDStoreTravel::FadeOutSeconds, FLinearColor::Black, true, true);
        }
    }
    World->GetTimerManager().SetTimer(StoreTravelTimer, this, &ADDDemoGameMode::OpenStoreLevel, DDStoreTravel::HoldBeforeOpenSeconds, false);
    UE_LOG(LogTemp, Log, TEXT("ADDDemoGameMode: active character '%s' stands on another level; travelling to '%s'."), *Id, *StoreTravelLevel.ToString());
}

void ADDDemoGameMode::OpenStoreLevel()
{
    UGameplayStatics::OpenLevel(this, StoreTravelLevel);
}

// T008 test hook: forwards to ApplyActiveCharacter (the one placement path), for dd_moves.py after a store call.
void ADDDemoGameMode::DebugApplyActiveCharacter()
{
    ApplyActiveCharacter();
}

// T008 level-game mend: the level belongs to the running game when it was started or restored for that game's serial.
bool ADDDemoGameMode::LevelOwnedByRunningGame() const
{
    const UDDGameStore* Store = UDDGameStore::Get(GetWorld());
    return Store && Store->HasGame() && LevelGameSerial >= 0 && LevelGameSerial == Store->GetGameSerial();
}

void ADDDemoGameMode::ClaimLevelForRunningGame()
{
    UDDGameStore* Store = UDDGameStore::Get(GetWorld());
    if (Store && Store->HasGame() && LevelGameSerial < 0)
    {
        LevelGameSerial = Store->GetGameSerial();
        UE_LOG(LogTemp, Log, TEXT("ADDDemoGameMode: this level now belongs to the running game (serial %d)."), LevelGameSerial);
    }
}

bool ADDDemoGameMode::MayWriteRunningGame(const TCHAR* Who)
{
    if (LevelOwnedByRunningGame())
    {
        return true;
    }
    const UDDGameStore* Store = UDDGameStore::Get(GetWorld());
    UE_LOG(LogTemp, Log, TEXT("DD level game: %s writes nothing; this level (serial %d) is not the running game (serial %d)."),
        Who, LevelGameSerial, Store ? Store->GetGameSerial() : -1);
    return false;
}

// T007: puts the pawn where the store says the active character stands, when that place is this level.
bool ADDDemoGameMode::PlaceFromStore(UWorld* World)
{
    UDDGameStore* Store = UDDGameStore::Get(World);
    if (!Store || !Store->HasGame())
    {
        return false;
    }
    const FString Id = Store->GetActiveCharacterId();
    FDDCharacter Hero;
    if (Id.IsEmpty() || !Store->GetCharacter(Id, Hero))
    {
        return false;
    }
    const EDDPlace Here = IsTownWorld() ? EDDPlace::Town : EDDPlace::Dungeon;
    if (Hero.Place != Here)
    {
        return false;
    }
    APlayerController* PC = UGameplayStatics::GetPlayerController(World, 0);
    APawn* Pawn = PC ? PC->GetPawn() : nullptr;
    if (!Pawn)
    {
        return false;
    }
    const FRotator Rot(0.f, Hero.Yaw, 0.f);
    Pawn->TeleportTo(Hero.Position + FVector(0.f, 0.f, 100.f), Rot);
    PC->SetControlRotation(Rot);
    return true;
}

// T007: writes the pawn's place and facing for the active character, then autosaves.
void ADDDemoGameMode::SaveHeroPlace(UWorld* World)
{
    UDDGameStore* Store = UDDGameStore::Get(World);
    APlayerController* PC = UGameplayStatics::GetPlayerController(World, 0);
    APawn* Pawn = PC ? PC->GetPawn() : nullptr;
    if (!Store || !Store->HasGame() || !Pawn)
    {
        return;
    }
    if (!MayWriteRunningGame(TEXT("SaveHeroPlace")))
    {
        return;  // T008 level-game mend: this level belongs to another game; its place is not written
    }
    const FString Id = Store->GetActiveCharacterId();
    FDDCharacter Hero;
    if (Id.IsEmpty() || !Store->GetCharacter(Id, Hero))
    {
        return;
    }
    const EDDPlace Here = IsTownWorld() ? EDDPlace::Town : EDDPlace::Dungeon;
    // The store keeps the foot position; the pawn stands 100 above it (see PlaceFromStore and TryPlaceArrival).
    Store->MoveCharacter(Id, Here, Hero.SpotId, Pawn->GetActorLocation() - FVector(0.f, 0.f, 100.f), PC->GetControlRotation().Yaw);
    Store->AutosaveNow();
}

// T008 body position: the store broadcasts OnHurt before ApplyDeath, while the hero is still alive in the level and
// HitPoints already reads 0. On that death blow to the active hero, write the pawn's place so the body lies where they
// fell. No autosave here: ApplyDeath's own save writes the body and this place together.
void ADDDemoGameMode::HandleHurt(FString CharacterId, int32 Amount)
{
    UWorld* World = GetWorld();
    UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;
    APlayerController* PC = World ? UGameplayStatics::GetPlayerController(World, 0) : nullptr;
    APawn* Pawn = PC ? PC->GetPawn() : nullptr;
    if (!Store || !Store->HasGame() || !Pawn || CharacterId.IsEmpty() || CharacterId != Store->GetActiveCharacterId())
    {
        return;
    }
    FDDCharacter Hero;
    if (!Store->GetCharacter(CharacterId, Hero) || Hero.bDead || Hero.HitPoints > 0)
    {
        return;
    }
    const EDDPlace Here = IsTownWorld() ? EDDPlace::Town : EDDPlace::Dungeon;
    Store->MoveCharacter(CharacterId, Here, Hero.SpotId, Pawn->GetActorLocation() - FVector(0.f, 0.f, 100.f), PC->GetControlRotation().Yaw);
}
