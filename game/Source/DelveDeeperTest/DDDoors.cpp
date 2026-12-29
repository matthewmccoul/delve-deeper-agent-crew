// DDDoors.cpp - sw-doors (T007). See DDDoors.h. Status: STATIC, not compiled, not run.
#include "DDDoors.h"

#include "DDDemoInteractable.h" // T011 reach: DDReachGapOf
#include "DDFloorDoor.h"
#include "DDSound.h" // T008 sound
#include "DDGameStore.h"
#include "DDRules.h"
#include "EngineUtils.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"

namespace
{
	// The director's PickRange: how close the adventurer must stand to work on a door (cm, to the nearest side of the door's box (T011)).
	constexpr float kReachCm = 280.f;
	// How often the timed job checks that the adventurer is still close.
	constexpr float kReachCheckSeconds = 0.1f;

	const FName kPick(TEXT("pick"));
	const FName kBreak(TEXT("break"));
	const FName kKey(TEXT("key"));
	const FName kMagic(TEXT("magic"));

	UDDDoorsSubsystem* DoorsOf(UWorld* World)
	{
		return World ? World->GetSubsystem<UDDDoorsSubsystem>() : nullptr;
	}
}

bool DDDoors::Pick(UWorld* World, const FString& DoorId)
{
	UDDDoorsSubsystem* Sub = DoorsOf(World);
	return Sub && Sub->StartTimed(DoorId, kPick, FDDRules::Get().Tuning().PickAttemptSeconds);
}

bool DDDoors::Break(UWorld* World, const FString& DoorId)
{
	UDDDoorsSubsystem* Sub = DoorsOf(World);
	return Sub && Sub->StartTimed(DoorId, kBreak, FDDRules::Get().Tuning().BreakStrikeSeconds);
}

bool DDDoors::Key(UWorld* World, const FString& DoorId)
{
	UDDDoorsSubsystem* Sub = DoorsOf(World);
	return Sub && Sub->UseAtOnce(DoorId, kKey);
}

bool DDDoors::Magic(UWorld* World, const FString& DoorId)
{
	UDDDoorsSubsystem* Sub = DoorsOf(World);
	return Sub && Sub->UseAtOnce(DoorId, kMagic);
}

// ---------------------------------------------------------------------------
// UDDDoorsSubsystem
// ---------------------------------------------------------------------------

void UDDDoorsSubsystem::Deinitialize()
{
	if (UWorld* World = GetWorld())
	{
		if (UDDGameStore* Store = UDDGameStore::Get(World))
		{
			Store->OnChanged.RemoveDynamic(this, &UDDDoorsSubsystem::SyncDoors);
		}
		World->GetTimerManager().ClearTimer(JobTimer);
		World->GetTimerManager().ClearTimer(ReachTimer);
	}
	bJobBusy = false;
	Super::Deinitialize();
}

void UDDDoorsSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	if (UDDGameStore* Store = UDDGameStore::Get(&InWorld))
	{
		// Loading or a restore can change the open doors; keep the level in step with the store.
		Store->OnChanged.AddUniqueDynamic(this, &UDDDoorsSubsystem::SyncDoors);
	}
	SyncDoors();
}

// A door the store says is open stays open: opened for good, so it does not close again on load.
void UDDDoorsSubsystem::SyncDoors()
{
	UWorld* World = GetWorld();
	UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;
	if (!Store)
	{
		return;
	}
	for (TActorIterator<ADDFloorDoor> It(World); It; ++It)
	{
		ADDFloorDoor* Door = *It;
		if (Door && !Door->IsTargetOpen() && Store->IsDoorOpen(Door->GetDoorId()))
		{
			Door->ForceOpen();
		}
	}
}

// Pick and break: the attempt takes its time; the roll is made when the time is up.
bool UDDDoorsSubsystem::StartTimed(const FString& DoorId, FName Method, float Seconds)
{
	UWorld* World = GetWorld();
	UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;
	if (!Store || bJobBusy || Store->IsDoorOpen(DoorId))
	{
		return false;
	}
	const FString CharacterId = Store->GetActiveCharacterId();
	if (CharacterId.IsEmpty() || !InReach(DoorId))
	{
		return false;
	}

	JobCharacterId = CharacterId;
	JobDoorId = DoorId;
	JobMethod = Method;
	bJobBusy = true;

	FTimerManager& Timers = World->GetTimerManager();
	Timers.SetTimer(JobTimer, FTimerDelegate::CreateUObject(this, &UDDDoorsSubsystem::FinishJob),
		FMath::Max(Seconds, 0.01f), false);
	Timers.SetTimer(ReachTimer, FTimerDelegate::CreateUObject(this, &UDDDoorsSubsystem::CheckReach),
		kReachCheckSeconds, true);
	return true;
}

// The time is up: roll once through the store. Success opens the door; a failed break shakes it.
void UDDDoorsSubsystem::FinishJob()
{
	UWorld* World = GetWorld();
	UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;
	const FString CharacterId = JobCharacterId;
	const FString DoorId = JobDoorId;
	const FName Method = JobMethod;

	bJobBusy = false;
	if (World)
	{
		World->GetTimerManager().ClearTimer(JobTimer);
		World->GetTimerManager().ClearTimer(ReachTimer);
	}

	ADDFloorDoor* Door = FindDoor(DoorId);
	if (!Store || !Door)
	{
		return;
	}
	if (!Store->AttemptDoor(CharacterId, DoorId, Method))
	{
		if (Method == kBreak)
		{
			Door->Shake();
		}
		return;
	}
	if (Method == kBreak)
	{
		Door->ForceOpen();
		DDSound::PlayAt(GetWorld(), FName(TEXT("snd_door_open")), Door->GetActorLocation()); // T008 sound
	}
	else
	{
		Door->OpenFromUnlock();
	DDSound::PlayAt(GetWorld(), FName(TEXT("snd_lock_click")), Door->GetActorLocation()); // T008 sound
	}
}

// Stops the timed job when the adventurer walks away from the door.
void UDDDoorsSubsystem::CheckReach()
{
	if (bJobBusy && !InReach(JobDoorId))
	{
		const FString Line = FDDRules::Get().Word(FName(TEXT("door_step_away")));
		CancelJob(*Line);
	}
}

void UDDDoorsSubsystem::CancelJob(const TCHAR* Reason)
{
	bJobBusy = false;
	if (UWorld* World = GetWorld())
	{
		World->GetTimerManager().ClearTimer(JobTimer);
		World->GetTimerManager().ClearTimer(ReachTimer);
	}
	if (Reason)
	{
		Say(Reason);
	}
}

// Key and magic: no time is spent here. The key is used up by the store; magic spends mana in the store.
bool UDDDoorsSubsystem::UseAtOnce(const FString& DoorId, FName Method)
{
	UWorld* World = GetWorld();
	UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;
	if (!Store || Store->IsDoorOpen(DoorId))
	{
		return false;
	}
	ADDFloorDoor* Door = FindDoor(DoorId);
	const FString CharacterId = Store->GetActiveCharacterId();
	if (!Door || CharacterId.IsEmpty())
	{
		return false;
	}
	// A key is used by hand, so the adventurer must be at the door. Magic: DDSpell already traced to the door.
	if (Method == kKey && !InReach(DoorId))
	{
		return false;
	}
	if (!Store->AttemptDoor(CharacterId, DoorId, Method))
	{
		if (Method == kMagic)
		{
			const FString Line = FDDRules::Get().Word(FName(TEXT("door_magic_failed")));
			Say(*Line);
		}
		return false;
	}
	Door->OpenFromUnlock();
	DDSound::PlayAt(GetWorld(), FName(TEXT("snd_lock_click")), Door->GetActorLocation()); // T008 sound
	return true;
}

bool UDDDoorsSubsystem::InReach(const FString& DoorId) const
{
	ADDFloorDoor* Door = FindDoor(DoorId);
	APawn* Pawn = UGameplayStatics::GetPlayerPawn(GetWorld(), 0);
	if (!Door || !Pawn)
	{
		return false;
	}
	// T011 reach: the nearest side of the door's box, not its middle.
	float Flat = 0.f;
	float Height = 0.f;
	DDReachGapOf(Door, Pawn->GetActorLocation(), Flat, Height);
	return Flat <= kReachCm;
}

ADDFloorDoor* UDDDoorsSubsystem::FindDoor(const FString& DoorId) const
{
	for (TActorIterator<ADDFloorDoor> It(GetWorld()); It; ++It)
	{
		if (It->GetDoorId() == DoorId)
		{
			return *It;
		}
	}
	return nullptr;
}

void UDDDoorsSubsystem::Say(const TCHAR* Line) const
{
	if (UDDGameStore* Store = UDDGameStore::Get(GetWorld()))
	{
		Store->OnMessage.Broadcast(FString(Line));
	}
}
