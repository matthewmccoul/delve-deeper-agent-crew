// Version: 0.1 (PROPOSAL code, not built, not run)
// Task: T007-sw-chests
// Author role: development-software-engineer
// Status: written to parts_in; the Producer moves it into Source/DelveDeeperTest/ after review
// Inputs read: DDChest.h (this run); DDDemoInteractable.h; DDLoot.h; DDDoors.h; DDRules.h; DDAssets.h;
//   DDGameStore_World.cpp (lines 520-550); DDDemoDirector.cpp (action page, AddMessage use)
// Evidence label: STATIC (inspection only; NOT BUILT, NOT RUN)

#include "DDChest.h"

#include "DDAssets.h"
#include "DDDemoDirector.h"
#include "DDTownFigure.h" // T008 hid-lines: the town feed when there is no dungeon director
#include "DDGameStore.h"
#include "DDRules.h"
#include "DDWatchers.h" // T008 sw-small-gaps: god loot bias for chests, as for monster drops
#include "DDSound.h" // T008 sound

#include "Components/BoxComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	// Model scale: the import already turned metres into centimetres, so 1. (100 made the lid 90 m wide, 2026-12-25.)
	constexpr float kModelScale = 1.f;
	// The import puts the models' front at +Y and this file wants it at -Y, so each part is turned half round.
	// Without it the shut lid hung out behind the chest (picture chest_look_shut.png, 2026-12-25).
	const FRotator kModelTurn(0.f, 180.f, 0.f);
	// Hinge of the lid in the base frame, cm (from the curator register: glTF y 50.0, z -27.5 -> Unreal (x, -z, y)).
	const FVector kHingeLocal(0.f, 27.5f, 50.f);
	// Lid open angle: roll about X. PROPOSAL sign; verify in the editor (front edge must lift).
	constexpr float kLidOpenRoll = 105.f;
	constexpr float kLidSeconds = 0.8f;
	// The actor's front faces its data yaw: model front is -Y local, so actor yaw = data yaw + 90. PROPOSAL, verify.
	constexpr float kFrontYawOffset = 90.f;
	// Known to the minimap once seen from 6 m (600 cm).
	constexpr float kKnownRangeCm = 600.f;
	// Chance (percent) that a broken chest loses one item.
	constexpr int32 kBreakLosePct = 20;
	// Glint length after the lid goes up, seconds.
	constexpr float kGlintSeconds = 1.2f;
	// Hoard hold (T008, 2026-12-25): the gold heap stays visible this long after the lid goes up, then the chest shows empty.
	constexpr float kHoardHoldSeconds = 3.f;
	// Walking this far away cancels a pick or break job (cm).
	constexpr float kJobReachCm = 400.f;
	// Chest data file, relative to the project's Plugins folder. PROPOSAL: switch to the house data reader if one exists.
	const TCHAR* kChestDataRel = TEXT("DelveDeeperContent/Content/Data/chests.json");
	const FName kKeyItem(TEXT("con_key"));
}

// ---------------------------------------------------------------------------
// ADDChest
// ---------------------------------------------------------------------------

ADDChest::ADDChest()
{
	PrimaryActorTick.bCanEverTick = true;

	USceneComponent* Root = GetRootComponent();

	// Base: blocks the way. The box is the collision; the base mesh is visual only.
	BlockBox = CreateDefaultSubobject<UBoxComponent>(TEXT("ChestBlockBox"));
	BlockBox->SetupAttachment(Root);
	BlockBox->SetBoxExtent(FVector(35.f, 22.5f, 25.f)); // chests.json size [70, 45, 50]
	BlockBox->SetRelativeLocation(FVector(0.f, 0.f, 25.f));
	BlockBox->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	BlockBox->SetCollisionResponseToAllChannels(ECR_Block);

	BaseMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("ChestBase"));
	BaseMesh->SetupAttachment(Root);
	BaseMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	BaseMesh->SetRelativeScale3D(FVector(kModelScale));
	BaseMesh->SetRelativeRotation(kModelTurn);

	// Lid: a child of the hinge pivot, so it turns about the hinge line.
	HingePivot = CreateDefaultSubobject<USceneComponent>(TEXT("ChestHinge"));
	HingePivot->SetupAttachment(Root);
	HingePivot->SetRelativeLocation(kHingeLocal);

	LidMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("ChestLid"));
	LidMesh->SetupAttachment(HingePivot);
	LidMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	LidMesh->SetRelativeScale3D(FVector(kModelScale));
	LidMesh->SetRelativeRotation(kModelTurn);

	HoardMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("ChestHoard"));
	HoardMesh->SetupAttachment(Root);
	HoardMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	HoardMesh->SetRelativeScale3D(FVector(kModelScale));
	HoardMesh->SetRelativeRotation(kModelTurn);

	Glint = CreateDefaultSubobject<UPointLightComponent>(TEXT("ChestGlint"));
	Glint->SetupAttachment(Root);
	Glint->SetRelativeLocation(FVector(0.f, 0.f, 40.f));
	Glint->SetLightColor(FLinearColor(1.f, 0.75f, 0.4f));
	Glint->SetAttenuationRadius(150.f);
	Glint->SetIntensity(0.f);
}

void ADDChest::InitChest(const FDDChestPlace& InPlace, const FDDChestTable& InTable)
{
	Place = InPlace;
	Table = InTable;
	LockScale = InPlace.LockScale;

	// Base class fields the interactable uses for prompts and focus.
	Id = InPlace.Id;
	DisplayName = InPlace.Name;
	Kind = EDDDemoKind::Chest;
	HideStandIn();

	SetActorLocation(InPlace.Position);
	SetActorRotation(FRotator(0.f, InPlace.YawDeg + kFrontYawOffset, 0.f));

	// Models through DDAssets (fallback to _PLACEHOLDER is inside DDAssets::Mesh).
	BaseMesh->SetStaticMesh(DDAssets::Mesh(FName(TEXT("chest_base"))));
	LidMesh->SetStaticMesh(DDAssets::Mesh(FName(TEXT("chest_lid"))));
	HoardMesh->SetStaticMesh(DDAssets::Mesh(FName(TEXT("chest_hoard"))));

	RefreshFromStore(true);
}

void ADDChest::RefreshFromStore(bool bInstant)
{
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	FDDChestState State;
	if (!Store || !Store->GetChest(Place.Id, State))
	{
		SetLidTarget(false, true);
		UpdateHoardVisibility();
		return;
	}
	Place.bOpened = State.bOpened;
	Place.bUnlocked = State.bUnlocked || LockScale <= 0;
	Place.bKnown = State.bKnown;
	SetLidTarget(State.bOpened, bInstant);
	UpdateHoardVisibility();
}

void ADDChest::UpdateHoardVisibility()
{
	// The hoard shows while contents remain; an empty chest shows its lining (the base interior).
	// T008 (2026-12-25): while the hoard hold runs, the heap stays up even though the contents are already handed over.
	if (HoardHoldLeft > 0.f)
	{
		HoardMesh->SetVisibility(true);
		return;
	}
	bool bHasContents = false;
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	FDDChestState State;
	if (Store && Store->GetChest(Place.Id, State))
	{
		bHasContents = State.Contents.Num() > 0 || State.Gold > 0;
	}
	HoardMesh->SetVisibility(bHasContents);
}

void ADDChest::SetLidTarget(bool bUp, bool bInstant)
{
	LidFrom = LidAngle;
	LidTo = bUp ? kLidOpenRoll : 0.f;
	if (bInstant)
	{
		LidAngle = LidTo;
		LidElapsed = LidTime;
		HingePivot->SetRelativeRotation(FRotator(0.f, 0.f, LidAngle));
	}
	else
	{
		LidElapsed = 0.f;
	}
}

FString ADDChest::LockStateText() const
{
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	FDDChestState State;
	const bool bHave = Store && Store->GetChest(Place.Id, State);
	const bool bOpen = bHave && State.bOpened;
	const bool bUnlocked = (bHave && State.bUnlocked) || LockScale <= 0;
	if (bOpen)
	{
		return FDDRules::Get().Word(FName(TEXT("chest_state_open")));
	}
	if (!bUnlocked)
	{
		return FDDRules::Get().Word(FName(TEXT("chest_state_locked")));
	}
	return FString();
}

FString ADDChest::GetPrompt() const
{
	const FString State = LockStateText();
	const FString Head = State.IsEmpty() ? DisplayName : FString::Printf(TEXT("%s (%s)"), *DisplayName, *State);
	return Head + TEXT("      ") + BuildActionPrompt();
}

void ADDChest::GetActions(TArray<FDDDemoActionEntry>& Out) const
{
	Out.Reset();
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	FDDChestState State;
	const bool bHave = Store && Store->GetChest(Place.Id, State);
	const bool bOpened = bHave && State.bOpened;
	const bool bUnlocked = (bHave && State.bUnlocked) || LockScale <= 0;

	if (bOpened)
	{
		// Items that did not fit stay inside; Use tries again.
		if (State.Contents.Num() > 0)
		{
			Out.Add({EDDDemoAction::Use, FDDRules::Get().Word(FName(TEXT("chest_action_take")))});
		}
		return;
	}
	if (bUnlocked)
	{
		Out.Add({EDDDemoAction::Use, FDDRules::Get().Word(FName(TEXT("chest_action_open")))});
		return;
	}
	// Locked: the same page a locked door offers.
	Out.Add({EDDDemoAction::Pick, FDDRules::Get().Word(FName(TEXT("chest_action_pick")))});
	Out.Add({EDDDemoAction::Break, FDDRules::Get().Word(FName(TEXT("chest_action_break")))});
	if (ActiveHasMagicKeyHere())
	{
		Out.Add({EDDDemoAction::Magic, FDDRules::Get().Word(FName(TEXT("chest_action_magic")))});
	}
}

void ADDChest::Interact(bool bAlt)
{
	if (bAlt)
	{
		return;
	}
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	FDDChestState State;
	const bool bHave = Store && Store->GetChest(Place.Id, State);
	const bool bUnlocked = (bHave && State.bUnlocked) || LockScale <= 0;
	if (!bUnlocked)
	{
		UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), FDDRules::Get().Word(FName(TEXT("chest_locked"))));
		return;
	}
	OpenForHero(false);
}

void ADDChest::RunAction(EDDDemoAction Action)
{
	switch (Action)
	{
	case EDDDemoAction::Use:
		Interact(false);
		break;
	case EDDDemoAction::Pick:
		// T008: a non-picker hears one sentence and no job starts.
		if (UDDGameStore* PickStore = UDDGameStore::Get(GetWorld()))
		{
			if (!PickStore->CanPick(ActiveCharacterIdHere()))
			{
				UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), FDDRules::Get().Word(FName(TEXT("chest_cannot_pick"))));
				break;
			}
		}
		StartLockJob(FName(TEXT("pick")));
		break;
	case EDDDemoAction::Break:
		StartLockJob(FName(TEXT("break")));
		break;
	case EDDDemoAction::Magic:
		UseMagicKey();
		break;
	default:
		break;
	}
}

void ADDChest::StartLockJob(FName Method)
{
	if (!JobMethod.IsNone())
	{
		return; // one job at a time
	}
	const FDDRules& Rules = FDDRules::Get();
	JobMethod = Method;
	// Same seconds as the door jobs: pick 2 s of work; break one strike per roll.
	JobLeft = (Method == FName(TEXT("pick"))) ? Rules.Tuning().PickAttemptSeconds : Rules.Tuning().BreakStrikeSeconds;
}

void ADDChest::FinishLockJob()
{
	const FName Method = JobMethod;
	JobMethod = NAME_None;

	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	const FString CharId = ActiveCharacterIdHere();
	FDDCharacter Ch;
	if (!Store || CharId.IsEmpty() || !Store->GetCharacter(CharId, Ch))
	{
		UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), FDDRules::Get().Word(FName(TEXT("chest_no_hero"))));
		return;
	}

	FDDRules& Rules = FDDRules::Get();
	FRandomStream Rng(FMath::Rand());

	if (Method == FName(TEXT("pick")))
	{
		// T008: only a Thief (can_pick in rules.json) may pick. Others get one sentence and try the key, a spell or breaking.
			if (!Store->CanPick(CharId))
			{
				UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), Rules.Word(FName(TEXT("chest_cannot_pick"))));
				return;
			}
			const int32 Bonus = Store->PickBonus(CharId);
		const bool bOk = FDDRules::Percent(Rng, Rules.PickChancePct(FDDRules::Mod(Ch.Stats.Dex), Bonus));
		if (bOk)
		{
			FDDChestState State;
			Store->GetChest(Place.Id, State);
			State.Id = Place.Id;
			State.bUnlocked = true;
			Store->SetChest(State);
			Place.bUnlocked = true;
			UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), Rules.Word(FName(TEXT("chest_picked"))));
			DDSound::PlayAt(GetWorld(), FName(TEXT("snd_lock_click")), GetActorLocation()); // T008 sound
		}
		else
		{
			UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), Rules.Word(FName(TEXT("chest_pick_failed"))));
		}
	}
	else if (Method == FName(TEXT("break")))
	{
		const bool bOk = FDDRules::Percent(Rng, Rules.BreakChancePct(FDDRules::Mod(Ch.Stats.Str)));
		if (bOk)
		{
			OpenForHero(true); // a broken chest opens at once
		}
		else
		{
			UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), Rules.Word(FName(TEXT("chest_held"))));
		}
	}
}

void ADDChest::UseMagicKey()
{
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	const FString CharId = ActiveCharacterIdHere();
	if (!Store || CharId.IsEmpty() || !Store->RemoveItem(CharId, kKeyItem, 1))
	{
		UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), FDDRules::Get().Word(FName(TEXT("chest_magic_failed"))));
		return;
	}
	// A magic key opens one lock, once: the key is used up and the lock is open.
	FDDChestState State;
	Store->GetChest(Place.Id, State);
	State.Id = Place.Id;
	State.bUnlocked = true;
	Store->SetChest(State);
	Place.bUnlocked = true;
	UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), FDDRules::Get().Word(FName(TEXT("chest_magic_open"))));
	DDSound::PlayAt(GetWorld(), FName(TEXT("snd_lock_click")), GetActorLocation()); // T008 sound
}

bool ADDChest::ActiveHasMagicKeyHere() const
{
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	const FString CharId = ActiveCharacterIdHere();
	FDDCharacter Ch;
	if (!Store || CharId.IsEmpty() || !Store->GetCharacter(CharId, Ch))
	{
		return false;
	}
	for (const FDDItemStack& Stack : Ch.Pack)
	{
		if (Stack.Id == kKeyItem && Stack.Count > 0)
		{
			return true;
		}
	}
	return false;
}

FString ADDChest::ActiveCharacterIdHere() const
{
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	return Store ? Store->GetActiveCharacterId() : FString();
}

void ADDChest::OpenForHero(bool bBroken)
{
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	const FString CharId = ActiveCharacterIdHere();
	if (!Store || CharId.IsEmpty())
	{
		UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), FDDRules::Get().Word(FName(TEXT("chest_no_hero"))));
		return;
	}

	FDDChestState State;
	Store->GetChest(Place.Id, State);
	State.Id = Place.Id;
	State.bUnlocked = true;

	const bool bFirst = !State.bOpened;
	if (bFirst)
	{
		// Drawn once, at first opening, from the chest's table, with favor_mult.
		FDDRules& Rules = FDDRules::Get();
		FRandomStream Rng(FMath::Rand());
		// T008 sw-small-gaps: the same god loot bias that moves monster drops (LootBiasFor, points).
		// Gold scales by (100 + bias) / 100; a positive bias gives a bias% chance of one extra draw,
		// a negative bias a |bias|% chance of one lost draw. Bias 0 changes nothing and draws no extra roll.
		FDDCharacter BiasHero;
		const int32 LootBias = Store->GetCharacter(CharId, BiasHero) ? DDWatchers::LootBiasFor(BiasHero) : 0;
		const float Mult = Table.FavorMult;
		State.bOpened = true;
		const float GoldMult = Mult * (100.0f + static_cast<float>(LootBias)) / 100.0f;
		State.Gold = FMath::RoundToInt(static_cast<float>(FDDRules::Roll(Rng, Table.GoldMin, Table.GoldMax)) * GoldMult);
		int32 Draws = FMath::Max(0, FMath::RoundToInt(static_cast<float>(Table.Draws) * Mult));
		if (LootBias > 0 && FDDRules::Percent(Rng, FMath::Min(LootBias, 100)))
		{
			++Draws;
		}
		else if (LootBias < 0 && Draws > 0 && FDDRules::Percent(Rng, FMath::Min(-LootBias, 100)))
		{
			--Draws;
		}
		UE_LOG(LogTemp, Log, TEXT("DDEVENT chest_roll %s bias %d mult %.2f gold_min %d gold_max %d draws %d"), *Place.Id, LootBias, Mult, Table.GoldMin, Table.GoldMax, Draws);
			for (int32 i = 0; i < Draws; ++i)
		{
			const FName Item = FDDRules::PickWeighted(Rng, Table.Items);
			if (Item.IsNone())
			{
				continue;
			}
			bool bMerged = false;
			for (FDDItemStack& S : State.Contents)
			{
				if (S.Id == Item)
				{
					++S.Count;
					bMerged = true;
					break;
				}
			}
			if (!bMerged)
			{
				FDDItemStack S;
				S.Id = Item;
				S.Count = 1;
				State.Contents.Add(S);
			}
		}
		if (bBroken && State.Contents.Num() > 0 && FDDRules::Percent(Rng, kBreakLosePct))
		{
			const int32 Idx = Rng.RandRange(0, State.Contents.Num() - 1);
			FDDItemStack& Lost = State.Contents[Idx];
			const FName LostId = Lost.Id;
			if (--Lost.Count <= 0)
			{
				State.Contents.RemoveAt(Idx);
			}
			const FDDItem* Item = Rules.FindItem(LostId);
			UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), FDDRules::Get().Word(FName(TEXT("chest_broke_item"))));
			UE_LOG(LogTemp, Log, TEXT("DDEVENT chest_item_lost %s %s"), *Place.Id, Item ? *Item->Name : *LostId.ToString());
		}
		Store->SetChest(State);
		UE_LOG(LogTemp, Log, TEXT("DDEVENT chest_drawn %s gold %d items %d"), *Place.Id, State.Gold, State.Contents.Num());
	}
	else
	{
		Store->SetChest(State);
	}

	Place.bOpened = true;
	Place.bUnlocked = true;
	SetLidTarget(true, false);
	if (bFirst)
	{
		GlintLeft = kGlintSeconds;
		UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), FDDRules::Get().Word(FName(TEXT("chest_open"))));
		DDSound::PlayAt(GetWorld(), FName(TEXT("snd_chest_open")), GetActorLocation()); // T008 sound
	}
	// T008 (2026-12-25): the heap is held up after the lid goes up, so the player sees it before the chest is empty.
	if (State.Gold > 0 || State.Contents.Num() > 0)
	{
		HoardHoldLeft = kHoardHoldSeconds;
		UE_LOG(LogTemp, Log, TEXT("DDEVENT chest_hoard_hold %s seconds %.1f"), *Place.Id, kHoardHoldSeconds);
	}
	GiveContents();
	UpdateHoardVisibility();
}

void ADDChest::GiveContents()
{
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	const FString CharId = ActiveCharacterIdHere();
	FDDChestState State;
	if (!Store || CharId.IsEmpty() || !Store->GetChest(Place.Id, State))
	{
		return;
	}
	FDDRules& Rules = FDDRules::Get();

	if (State.Gold > 0 && Store->AddGold(CharId, State.Gold))
	{
		TMap<FString, FString> Blanks;
		Blanks.Add(TEXT("amount"), FString::FromInt(State.Gold));
		UDDChestSubsystem::Say(GetWorld(), TEXT("Gain"), Rules.Word(FName(TEXT("chest_gold")), Blanks));
		DDSound::PlayForPlayer(GetWorld(), FName(TEXT("snd_coin"))); // T008 sound
		State.Gold = 0;
	}

	// Items that do not fit in the pack stay in the chest.
	TArray<FDDItemStack> Left;
	for (const FDDItemStack& Stack : State.Contents)
	{
		int32 Got = 0;
		for (int32 i = 0; i < Stack.Count; ++i)
		{
			if (!Store->AddItem(CharId, Stack.Id, 1))
			{
				break;
			}
			++Got;
		}
		const FDDItem* Item = Rules.FindItem(Stack.Id);
		const FString ItemName = Item ? Item->Name : Stack.Id.ToString();
		for (int32 g = 0; g < Got; ++g)
		{
			TMap<FString, FString> Blanks;
			Blanks.Add(TEXT("item"), ItemName);
			UDDChestSubsystem::Say(GetWorld(), TEXT("Gain"), Rules.Word(FName(TEXT("chest_item")), Blanks));
		}
		if (Got < Stack.Count)
		{
			FDDItemStack Rest = Stack;
			Rest.Count = Stack.Count - Got;
			Left.Add(Rest);
		}
	}
	State.Contents = Left;
	if (Left.Num() > 0)
	{
		UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), Rules.Word(FName(TEXT("chest_pack_full"))));
	}
	Store->SetChest(State);
	UpdateHoardVisibility();
}

void ADDChest::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (LidElapsed < LidTime)
	{
		LidElapsed = FMath::Min(LidElapsed + DeltaSeconds, LidTime);
		const float A = LidElapsed / LidTime;
		const float Eased = A * A * (3.f - 2.f * A); // smoothstep
		LidAngle = FMath::Lerp(LidFrom, LidTo, Eased);
		HingePivot->SetRelativeRotation(FRotator(0.f, 0.f, LidAngle));
	}

	if (GlintLeft > 0.f)
	{
		GlintLeft = FMath::Max(0.f, GlintLeft - DeltaSeconds);
		Glint->SetIntensity(2000.f * GlintLeft / kGlintSeconds);
	}

	// T008 (2026-12-25): when the hoard hold ends, the heap goes if the chest is now empty.
	if (HoardHoldLeft > 0.f)
	{
		HoardHoldLeft = FMath::Max(0.f, HoardHoldLeft - DeltaSeconds);
		if (HoardHoldLeft <= 0.f)
		{
			UpdateHoardVisibility();
		}
	}

	if (!JobMethod.IsNone())
	{
		JobLeft -= DeltaSeconds;
		APawn* Pawn = UGameplayStatics::GetPlayerPawn(GetWorld(), 0);
		if (Pawn && FVector::Dist(Pawn->GetActorLocation(), GetActorLocation()) > kJobReachCm)
		{
			JobMethod = NAME_None; // walked away: the job stops
			UDDChestSubsystem::Say(GetWorld(), TEXT("Info"), FDDRules::Get().Word(FName(TEXT("chest_job_stopped"))));
		}
		else if (JobLeft <= 0.f)
		{
			FinishLockJob();
		}
	}
}

// ---------------------------------------------------------------------------
// World subsystem: spawns the floor's chests, runs the sight check, answers the
// minimap and the seer. Saved state lives in UDDGameStore (chests list).
// ---------------------------------------------------------------------------

void UDDChestSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);

	TArray<FDDChestPlace> Places;
	TMap<FString, FDDChestTable> Tables;
	if (!LoadData(Places, Tables))
	{
		UE_LOG(LogTemp, Warning, TEXT("DDEVENT chest_no_floor_chests"));
		return;
	}

	// The seer reads this list in town, so it is kept in every level. The chests themselves stand only in the dungeon.
	AllPlaces = Places;
	if (InWorld.GetMapName().Contains(TEXT("TownLevel")))
	{
		UE_LOG(LogTemp, Log, TEXT("DDEVENT chests_listed_only %d"), AllPlaces.Num());
		return;
	}

	for (FDDChestPlace& P : Places)
	{
		const FDDChestTable* T = Tables.Find(P.Table);
		if (!T)
		{
			UE_LOG(LogTemp, Warning, TEXT("DDEVENT chest_bad_table %s %s"), *P.Id, *P.Table);
			continue;
		}
		FActorSpawnParameters Params;
		Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		// InitChest sets the real position and yaw from the place.
		ADDChest* Chest = InWorld.SpawnActor<ADDChest>(ADDChest::StaticClass(), FVector::ZeroVector, FRotator::ZeroRotator, Params);
		if (!Chest)
		{
			continue;
		}
		Chest->InitChest(P, *T);
		Chests.Add(Chest);
	}

	UE_LOG(LogTemp, Log, TEXT("DDEVENT chests_spawned %d"), Chests.Num());
	InWorld.GetTimerManager().SetTimer(SightTimer, this, &UDDChestSubsystem::CheckSight, 0.5f, true);
}

void UDDChestSubsystem::Deinitialize()
{
	if (UWorld* W = GetWorld())
	{
		W->GetTimerManager().ClearTimer(SightTimer);
	}
	Chests.Reset();
	Super::Deinitialize();
}

TArray<FDDChestPlace> UDDChestSubsystem::ListPlaces() const
{
	TArray<FDDChestPlace> Out;
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	for (FDDChestPlace P : AllPlaces)
	{
		FDDChestState State;
		if (Store && Store->GetChest(P.Id, State))
		{
			P.bOpened = State.bOpened;
			P.bUnlocked = State.bUnlocked;
			P.bKnown = State.bKnown;
		}
		Out.Add(P);
	}
	return Out;
}

bool UDDChestSubsystem::IsChestKnown(const FString& Id) const
{
	UDDGameStore* Store = UDDGameStore::Get(GetWorld());
	FDDChestState State;
	return Store && Store->GetChest(Id, State) && State.bKnown;
}

ADDChest* UDDChestSubsystem::FindChest(const FString& Id) const
{
	for (const TObjectPtr<ADDChest>& C : Chests)
	{
		if (C && C->GetChestId() == Id)
		{
			return C.Get();
		}
	}
	return nullptr;
}

void UDDChestSubsystem::CheckSight()
{
	UWorld* W = GetWorld();
	if (!W)
	{
		return;
	}
	APlayerController* PC = W->GetFirstPlayerController();
	UDDGameStore* Store = UDDGameStore::Get(W);
	if (!PC || !Store)
	{
		return;
	}
	FVector Eye;
	FRotator ViewRot;
	PC->GetPlayerViewPoint(Eye, ViewRot);

	for (const TObjectPtr<ADDChest>& C : Chests)
	{
		if (!C)
		{
			continue;
		}
		FDDChestState State;
		Store->GetChest(C->GetChestId(), State);
		if (State.bKnown)
		{
			continue; // known stays known
		}
		// Aim at the middle of the block box, 25 cm above the actor origin.
		const FVector Target = C->GetActorLocation() + FVector(0.f, 0.f, 25.f);
		if (FVector::Dist(Eye, Target) > kKnownRangeCm)
		{
			continue;
		}
		// A wall or a closed door between eye and chest hides it: the trace must reach the chest first.
		FHitResult Hit;
		FCollisionQueryParams Params(SCENE_QUERY_STAT(DDChestSight), true);
		Params.AddIgnoredActor(PC->GetPawn());
		const bool bHit = W->LineTraceSingleByChannel(Hit, Eye, Target, ECC_Visibility, Params);
		if (bHit && Hit.GetActor() != C.Get())
		{
			continue;
		}
		State.Id = C->GetChestId();
		State.bKnown = true;
		Store->SetChest(State);
		UE_LOG(LogTemp, Log, TEXT("DDEVENT chest_known %s"), *State.Id);
	}
}

void UDDChestSubsystem::Say(const UWorld* World, const FString& Kind, const FString& Text)
{
	UE_LOG(LogTemp, Log, TEXT("DDEVENT chest_message %s %s"), *Kind, *Text);
	if (!World)
	{
		return;
	}
	for (TActorIterator<ADDDemoDirector> It(World); It; ++It)
	{
		It->AddMessage(Kind, Text);
		return;
	}
	// T008 hid-lines: the town has no dungeon director; its message panel is the town figure's feed.
	for (TActorIterator<ADDTownFigure> It(World); It; ++It)
	{
		It->PostTalk(Kind, Text);
		return;
	}
}

bool UDDChestSubsystem::LoadData(TArray<FDDChestPlace>& OutPlaces, TMap<FString, FDDChestTable>& OutTables) const
{
	// PROPOSAL path: the house data reader (UDDMapLibrary::ReadDataFile) replaces this when confirmed.
	const FString Path = FPaths::Combine(FPaths::ProjectPluginsDir(), kChestDataRel);
	FString Text;
	if (!FFileHelper::LoadFileToString(Text, *Path))
	{
		UE_LOG(LogTemp, Warning, TEXT("DDEVENT chest_data_missing %s"), *Path);
		return false;
	}
	TSharedPtr<FJsonObject> Root;
	const TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(Text);
	if (!FJsonSerializer::Deserialize(Reader, Root) || !Root.IsValid())
	{
		UE_LOG(LogTemp, Warning, TEXT("DDEVENT chest_data_bad %s"), *Path);
		return false;
	}

	// Tables: each has gold [min,max], draws, favor_mult and an items array of {id, weight}.
	const TSharedPtr<FJsonObject>* TablesObj = nullptr;
	if (Root->TryGetObjectField(TEXT("tables"), TablesObj) && TablesObj->IsValid())
	{
		for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : (*TablesObj)->Values)
		{
			const TSharedPtr<FJsonObject> TObj = Pair.Value.IsValid() ? Pair.Value->AsObject() : nullptr;
			if (!TObj.IsValid())
			{
				continue;
			}
			FDDChestTable Table;
			Table.Name = Pair.Key;
			const TArray<TSharedPtr<FJsonValue>>* GoldArr = nullptr;
			if (TObj->TryGetArrayField(TEXT("gold"), GoldArr) && GoldArr->Num() >= 2)
			{
				Table.GoldMin = static_cast<int32>((*GoldArr)[0]->AsNumber());
				Table.GoldMax = static_cast<int32>((*GoldArr)[1]->AsNumber());
			}
			double Draws = 1.0;
			if (TObj->TryGetNumberField(TEXT("draws"), Draws))
			{
				Table.Draws = static_cast<int32>(Draws);
			}
			double Mult = 1.0;
			if (TObj->TryGetNumberField(TEXT("favor_mult"), Mult))
			{
				Table.FavorMult = static_cast<float>(Mult);
			}
			const TArray<TSharedPtr<FJsonValue>>* ItemArr = nullptr;
			if (TObj->TryGetArrayField(TEXT("items"), ItemArr))
			{
				for (const TSharedPtr<FJsonValue>& V : *ItemArr)
				{
					const TSharedPtr<FJsonObject> IObj = V.IsValid() ? V->AsObject() : nullptr;
					if (!IObj.IsValid())
					{
						continue;
					}
					FDDWeighted Wt;
					Wt.Id = FName(*IObj->GetStringField(TEXT("id")));
					double Weight = 0.0;
					IObj->TryGetNumberField(TEXT("weight"), Weight);
					Wt.Weight = static_cast<int32>(Weight);
					Table.Items.Add(Wt);
				}
			}
			OutTables.Add(Pair.Key, Table);
		}
	}

	// Places: the chests array.
	const TArray<TSharedPtr<FJsonValue>>* ChestArr = nullptr;
	if (!Root->TryGetArrayField(TEXT("chests"), ChestArr))
	{
		return false;
	}
	for (const TSharedPtr<FJsonValue>& V : *ChestArr)
	{
		const TSharedPtr<FJsonObject> Obj = V.IsValid() ? V->AsObject() : nullptr;
		if (!Obj.IsValid())
		{
			continue;
		}
		FDDChestPlace P;
		P.Id = Obj->GetStringField(TEXT("id"));
		P.Name = Obj->GetStringField(TEXT("name"));
		P.Node = Obj->GetStringField(TEXT("node"));
		P.Place = Obj->GetStringField(TEXT("place"));
		P.Table = Obj->GetStringField(TEXT("table"));
		double Yaw = 0.0;
		double Lock = 0.0;
		Obj->TryGetNumberField(TEXT("yaw"), Yaw);
		Obj->TryGetNumberField(TEXT("lock"), Lock);
		P.YawDeg = static_cast<float>(Yaw);
		P.LockScale = static_cast<int32>(Lock);
		const TArray<TSharedPtr<FJsonValue>>* PosArr = nullptr;
		if (Obj->TryGetArrayField(TEXT("pos"), PosArr) && PosArr->Num() >= 3)
		{
			P.Position = FVector((*PosArr)[0]->AsNumber(), (*PosArr)[1]->AsNumber(), (*PosArr)[2]->AsNumber());
		}
		OutPlaces.Add(P);
	}
	return OutPlaces.Num() > 0;
}

namespace DDChest
{
	bool IsKnown(const UWorld* World, const FString& Id)
	{
		const UDDChestSubsystem* Sub = World ? World->GetSubsystem<UDDChestSubsystem>() : nullptr;
		return Sub && Sub->IsChestKnown(Id);
	}

	TArray<FDDChestPlace> List(const UWorld* World)
	{
		const UDDChestSubsystem* Sub = World ? World->GetSubsystem<UDDChestSubsystem>() : nullptr;
		return Sub ? Sub->ListPlaces() : TArray<FDDChestPlace>();
	}
}
