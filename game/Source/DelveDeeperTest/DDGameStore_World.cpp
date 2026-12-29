// T007 sw-store-world (PROPOSAL, not yet compiled: Unreal missing).
// UDDGameStore, part 3 of 3: ApplyDeath; the day (AdvanceDay, inn rest, Wait, Switch, body home, revive); the shop;
// the floor flags (doors, hidden spots, traps, dead monster groups) and the ground; FindBody and SetStock.
// Names: work/T007/design/api.md. Rules: DDRules.h (FDDRules). The rest of the store: DDGameStore.cpp and DDGameStore_Play.cpp.
#include "DDGameStore.h"
#include "DDRules.h"
#include "DDGodsAct.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "DDMapLibrary.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	// T008 judges: from this price on, a trade is one the shopkeeper remembers (PROPOSAL).
	constexpr int32 BigTradeGold = 14;

	int32 TableAt(const TArray<int32>& Table, int32 Level);

	// T008 second class: the best pick bonus any held class gives at that class's own level (GDD: "highest value any of their classes provides").
	int32 BestPickBonus(const FDDCharacter& Character)
	{
		const FDDRules& R = FDDRules::Get();
		int32 Best = 0;
		for (const FDDClassProgress& P : Character.Classes)
		{
			const FDDClass* Cls = R.FindClass(P.ClassId);
			if (Cls) Best = FMath::Max(Best, TableAt(Cls->PickBonus, P.Level));
		}
		return Best;
	}

	// T008 second class: true when any held class can pick locks (the Thief).
	bool AnyHeldClassCanPick(const FDDCharacter& Character)
	{
		const FDDRules& R = FDDRules::Get();
		for (const FDDClassProgress& P : Character.Classes)
		{
			const FDDClass* Cls = R.FindClass(P.ClassId);
			if (Cls && Cls->bCanPick) return true;
		}
		return false;
	}

	// T008 second class: the best search chance over the held classes, each at its own level and search bonus.
	int32 BestSearchChance(const FDDCharacter& Character, const FDDRules& R, int32 Difficulty)
	{
		int32 Best = 0;
		for (const FDDClassProgress& P : Character.Classes)
		{
			const FDDClass* Cls = R.FindClass(P.ClassId);
			if (!Cls) continue;
			Best = FMath::Max(Best, R.SearchChancePct(FDDRules::Mod(Character.Stats.Wis), FDDRules::Mod(Character.Stats.Int),
				P.Level, Cls->SearchBonus, Difficulty));
		}
		return Best;
	}

	// The table entry for a level (1 to 10), clamped to the table. 0 when the table is empty.
	int32 TableAt(const TArray<int32>& Table, int32 Level)
	{
		if (Table.Num() == 0)
		{
			return 0;
		}
		return Table[FMath::Clamp(Level - 1, 0, Table.Num() - 1)];
	}

	// T007 arms-color: the torch line for a shop refusal. Torches carried = the pack's torches plus the one lit in the Weapon slot.
	// The line is plain text here (no word-table row yet; see ISSUES in work/T007/tests/arms-show.md).
	const TCHAR* const TorchLimitLine = TEXT("You can carry no more than three torches, the one in your hand included.");

	// True when the item is a torch and the character already carries the most torches allowed, the lit one included.
	bool TorchLimitReached(const FDDCharacter& Character, FName ItemId)
	{
		const FDDRules& R = FDDRules::Get();
		if (!R.IsTorch(ItemId)) return false;
		int32 Carried = (!Character.Equipment.Weapon.IsEmpty() && R.IsTorch(Character.Equipment.Weapon.Id)) ? 1 : 0;
		for (const FDDItemStack& Stack : Character.Pack)
		{
			if (!Stack.IsEmpty() && R.IsTorch(Stack.Id))
			{
				Carried += Stack.Count;
			}
		}
		return Carried >= R.Tuning().TorchCarryMax;
	}

	// The stock line of an item, or null when the shop does not list it.
	FDDStockLine* StockLineOf(TArray<FDDStockLine>& Stock, FName ItemId)
	{
		for (FDDStockLine& Line : Stock)
		{
			if (Line.Id == ItemId)
			{
				return &Line;
			}
		}
		return nullptr;
	}

	// The designers' name of an item (words.json wins for display), or the id when unknown.
	FString ItemNameOf(FName ItemId)
	{
		const FDDItem* Item = FDDRules::Get().FindItem(ItemId);
		return Item ? Item->Name : ItemId.ToString();
	}

	// The hidden spot with this id in hidden.json, or null.
	const FDDHiddenSpot* HiddenSpotOf(const FString& HiddenId)
	{
		for (const FDDHiddenSpot& Spot : FDDRules::Get().Hidden())
		{
			if (Spot.Id == HiddenId)
			{
				return &Spot;
			}
		}
		return nullptr;
	}

	// The trap plate with this id in traps.json, or null.
	const FDDTrapSpot* TrapSpotOf(const FString& TrapId)
	{
		for (const FDDTrapSpot& Trap : FDDRules::Get().Traps())
		{
			if (Trap.Id == TrapId)
			{
				return &Trap;
			}
		}
		return nullptr;
	}

	// An empty blank list for Say.
	TMap<FString, FString> NoBlanks()
	{
		return TMap<FString, FString>();
	}
}

// ---------------------------------------------------------------------------------------------
// Death
// ---------------------------------------------------------------------------------------------

bool UDDGameStore::ApplyDeath(const FString& CharacterId)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!bHasGame || !Character || Character->bDead)
	{
		return false;
	}
	Character->bDead = true;
	Character->HitPoints = 0;
	// T008 afflictions: death ends poison and any stun (design/afflictions.md, test 9).
	Character->PoisonDaysLeft = 0;
	if (StunnedId == CharacterId)
	{
		ClearStun();
	}

	// The body lies where the character fell, with the gear and gold still on the record.
	FDDBody* Body = FindBody(CharacterId);
	if (!Body)
	{
		Game.Bodies.AddDefaulted();
		Body = &Game.Bodies.Last();
	}
	Body->CharacterId = CharacterId;
	Body->State = EDDBodyState::Lying;
	Body->Place = Character->Place;
	Body->SpotId = Character->SpotId;
	Body->Position = Character->Position;
	Body->DiedDay = Game.Day;
	Body->ReturnDay = -1;
	Body->RetrieverId.Empty();

	MarkChanged(true);
	OnChanged.Broadcast();
	LogEvent(TEXT("death"), FString::Printf(TEXT("%s day=%d spot=%s"), *CharacterId, Game.Day, *Body->SpotId.ToString()));
	Say(TEXT("you_died"), NoBlanks());
	OnDied.Broadcast(CharacterId);
	return true;
}

// ---------------------------------------------------------------------------------------------
// The day
// ---------------------------------------------------------------------------------------------

int32 UDDGameStore::GetDay() const
{
	return bHasGame ? Game.Day : 1;
}

namespace
{
	// T008 encounter rates: walks any JSON value and collects every object with kind "figure": figure id -> its room (node).
	void CollectFigureRooms(const TSharedPtr<FJsonValue>& Value, TMap<FString, FString>& OutFigureRoom)
	{
		if (!Value.IsValid())
		{
			return;
		}
		if (Value->Type == EJson::Object)
		{
			const TSharedPtr<FJsonObject>& Obj = Value->AsObject();
			if (!Obj.IsValid())
			{
				return;
			}
			FString Kind;
			FString Id;
			FString Node;
			if (Obj->TryGetStringField(TEXT("kind"), Kind) && Kind == TEXT("figure")
				&& Obj->TryGetStringField(TEXT("id"), Id) && Obj->TryGetStringField(TEXT("node"), Node))
			{
				OutFigureRoom.Add(Id, Node);
			}
			for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : Obj->Values)
			{
				CollectFigureRooms(Pair.Value, OutFigureRoom);
			}
		}
		else if (Value->Type == EJson::Array)
		{
			for (const TSharedPtr<FJsonValue>& Item : Value->AsArray())
			{
				CollectFigureRooms(Item, OutFigureRoom);
			}
		}
	}

	// T008 encounter rates: builds figure id -> area once. The figure's room comes from dungeon_layout.json; the room's area from the floor map's nodes.
	// A figure whose room or area is unknown is left out (its area reads as NAME_None).
	TMap<FString, FString> BuildSpotAreas()
	{
		TMap<FString, FString> FigureRoom;
		FString Text;
		FString Error;
		if (UDDMapLibrary::ReadDataFile(TEXT("dungeon_layout.json"), Text, Error))
		{
			TSharedPtr<FJsonObject> Root;
			if (FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) && Root.IsValid())
			{
				const TSharedPtr<FJsonValue> Wrapped = MakeShared<FJsonValueObject>(Root);
				CollectFigureRooms(Wrapped, FigureRoom);
			}
		}

		TMap<FString, FString> RoomArea;
		Text.Reset();
		if (UDDMapLibrary::ReadDataFile(TEXT("floor1_map_16.json"), Text, Error))
		{
			TSharedPtr<FJsonObject> Floor;
			if (FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Floor) && Floor.IsValid())
			{
				const TArray<TSharedPtr<FJsonValue>>* Nodes = nullptr;
				if (Floor->TryGetArrayField(TEXT("nodes"), Nodes) && Nodes)
				{
					for (const TSharedPtr<FJsonValue>& NodeValue : *Nodes)
					{
						const TSharedPtr<FJsonObject>* NodeObj = nullptr;
						FString NodeId;
						FString Area;
						if (NodeValue.IsValid() && NodeValue->TryGetObject(NodeObj) && NodeObj && NodeObj->IsValid()
							&& (*NodeObj)->TryGetStringField(TEXT("id"), NodeId) && (*NodeObj)->TryGetStringField(TEXT("area"), Area))
						{
							RoomArea.Add(NodeId, Area);
						}
					}
				}
			}
		}

		TMap<FString, FString> SpotArea;
		for (const TPair<FString, FString>& Pair : FigureRoom)
		{
			if (const FString* Area = RoomArea.Find(Pair.Value))
			{
				SpotArea.Add(Pair.Key, *Area);
			}
		}
		// T008 gods-act O-6: a god's placed creature (spot id placed_<god>_<node>) takes the area of its node's room,
		// so its kill counts toward the local encounter rate (GDD: kills lower local odds).
		static const TCHAR* const PlacedGods[] = { TEXT("god_good"), TEXT("god_neutral"), TEXT("god_evil") };
		for (const TCHAR* God : PlacedGods)
		{
			for (const TPair<FString, FString>& Node : RoomArea)
			{
				SpotArea.Add(FString::Printf(TEXT("placed_%s_%s"), God, *Node.Key), Node.Value);
			}
		}
		return SpotArea;
	}

	// The spot -> area table, built on first use.
	const TMap<FString, FString>& SpotAreaTable()
	{
		static const TMap<FString, FString> Table = BuildSpotAreas();
		return Table;
	}
}

int32 UDDGameStore::AdvanceDay(int32 Days, const FString& Reason)
{
	if (!bHasGame || Days <= 0)
	{
		return 0;
	}
	FDDRules& Rules = FDDRules::Get();
	const FDDTuning& Tuning = Rules.Tuning();
	Game.Day += Days;
	PoisonDaysPass(Days);

	// Each day entered: cuts recover first, then (on the first day of this advance) the kills since the last advance
	// take effect, then every dead monster group rolls to come back at its spot: respawn.pct_per_day, times
	// (1 - cut/100) for its kind and area (T008). Worked example in day-rules section 4: 20, then 16, then 12.8.
	LastRespawns.Reset();
	for (int32 DayIndex = 0; DayIndex < Days; ++DayIndex)
	{
		RecoverSuppression();
		if (DayIndex == 0)
		{
			ApplyKillCuts();
		}
		for (int32 i = Game.DeadMonsters.Num() - 1; i >= 0; --i)
		{
			const FDDDeadMonster& Dead = Game.DeadMonsters[i];
			const double Cut = GetSuppressionPct(Dead.MonsterId, Dead.Area);
			const double Chance = Tuning.RespawnPctPerDay * (1.0 - Cut / 100.0);
			if (Rng.FRand() * 100.0 < Chance)
			{
				LastRespawns.Add(Dead);
				Game.DeadMonsters.RemoveAt(i);
			}
		}
	}
	const int32 Came = LastRespawns.Num();

	FDDDayEntry Entry;
	Entry.Day = Game.Day;
	Entry.Days = Days;
	Entry.Reason = Reason;
	Entry.Respawned = Came;
	Game.DayLog.Add(Entry);
	LogEvent(TEXT("day"), FString::Printf(TEXT("day=%d +%d reason=%s respawned=%d"), Game.Day, Days, *Reason, Came));

	// Waiting bodies whose day has come are brought home.
	TArray<FString> Due;
	for (const FDDBody& Body : Game.Bodies)
	{
		if (Body.State == EDDBodyState::Waiting && Body.ReturnDay >= 0 && Body.ReturnDay <= Game.Day)
		{
			Due.Add(Body.CharacterId);
		}
	}
	for (const FString& Id : Due)
	{
		BringBodyHome(Id);
	}

	// T007: every watcher assesses the active hero once for this advance (GDD: Runtime AI, daily relationships).
	// T008 sw-wait-floor: the length of this advance (a Wait's whole length, or the rest's day) goes to the judges.
	// T008 errands: an errand idle for ten days is withdrawn for every hero (errand:dropped), before the assessments read the deeds.
	ErrandWithdrawIdleAll();
	if (FDDCharacter* Hero = ActiveCharacter())
	{
		// T008 place_enemy: a placed creature lasts until the next day advance; clear it before the new assessments.
			// T008 gods-act O-3: every hero's placed creatures end at the day advance, not only the active hero's.
			for (FDDCharacter& Other : Game.Characters)
			{
				DDGodsAct::ClearPlaced(Other);
			}
			// T008 sw-night-resume: the night is opened and saved before the first judgment, so a close mid-night
			// resumes it on load. Each judgment is saved as it finishes (RunNight); finished ones are not rerun.
			DDWatchers::ClearMorning();
			Game.bNightOpen = true;
			Game.NightDay = Game.Day;
			Game.NightDaysAdvanced = Days;
			Game.NightCharacterId = Hero->Id;
			AutosaveNow();
			RunNight(*Hero, Game.Day, Days);
	}

	MarkChanged(true);
	OnChanged.Broadcast();
	return Came;
}

TArray<FDDDeadMonster> UDDGameStore::GetLastRespawns() const
{
	return LastRespawns;
}

// T008 encounter rates: the area of a monster spot (its figure's room's area); NAME_None when unknown.
FName UDDGameStore::AreaOfSpot(FName SpotId) const
{
	if (SpotId.IsNone())
	{
		return NAME_None;
	}
	if (const FString* Area = SpotAreaTable().Find(SpotId.ToString()))
	{
		return FName(**Area);
	}
	return NAME_None;
}

// T008 encounter rates: the cut (percent points) on spawn odds of one kind in one area; 0 when none.
double UDDGameStore::GetSuppressionPct(FName Kind, FName Area) const
{
	for (const FDDSuppression& Cut : Game.Suppression)
	{
		if (Cut.Kind == Kind && Cut.Area == Area)
		{
			return Cut.Pct;
		}
	}
	return 0.0;
}

// T008 encounter rates: kills not yet applied (Deed Pending on each character's kill deeds) become cuts.
// Each kill adds suppression.per_kill_pct, capped at suppression.per_type_interval_cap_pct per kind and area per advance;
// the total per kind and area is capped at suppression.total_cap_pct. Pending is cleared on every deed.
void UDDGameStore::ApplyKillCuts()
{
	struct FKillTally
	{
		FName Kind;
		FName Area;
		int32 Kills = 0;
	};
	TArray<FKillTally> Tally;

	for (FDDCharacter& Character : Game.Characters)
	{
		for (FDDDeed& Deed : Character.Deeds)
		{
			const FString IdText = Deed.Id.ToString();
			if (Deed.Pending > 0 && IdText.StartsWith(TEXT("kill:")))
			{
				const FName Kind = FName(*IdText.Mid(5));
				FKillTally* Found = nullptr;
				for (FKillTally& Entry : Tally)
				{
					if (Entry.Kind == Kind && Entry.Area == Deed.Area)
					{
						Found = &Entry;
						break;
					}
				}
				if (!Found)
				{
					FKillTally NewEntry;
					NewEntry.Kind = Kind;
					NewEntry.Area = Deed.Area;
					Tally.Add(NewEntry);
					Found = &Tally.Last();
				}
				Found->Kills += Deed.Pending;
			}
			Deed.Pending = 0;
		}
	}

	const FDDTuning& Tuning = FDDRules::Get().Tuning();
	for (const FKillTally& Entry : Tally)
	{
		const double Added = FMath::Min<double>(static_cast<double>(Entry.Kills) * Tuning.SuppressPerKillPct, Tuning.SuppressIntervalCapPct);
		FDDSuppression* Cut = nullptr;
		for (FDDSuppression& Existing : Game.Suppression)
		{
			if (Existing.Kind == Entry.Kind && Existing.Area == Entry.Area)
			{
				Cut = &Existing;
				break;
			}
		}
		if (!Cut)
		{
			FDDSuppression NewCut;
			NewCut.Kind = Entry.Kind;
			NewCut.Area = Entry.Area;
			NewCut.Pct = 0.0;
			Game.Suppression.Add(NewCut);
			Cut = &Game.Suppression.Last();
		}
		Cut->Pct = FMath::Min<double>(Cut->Pct + Added, static_cast<double>(Tuning.SuppressTotalCapPct));
	}
}

// T008 encounter rates: each day of an advance, every cut keeps (1 - suppression.recovery_pct_of_remaining_per_day) of what remains.
void UDDGameStore::RecoverSuppression()
{
	const double Keep = 1.0 - static_cast<double>(FDDRules::Get().Tuning().SuppressRecoverPct) / 100.0;
	for (FDDSuppression& Cut : Game.Suppression)
	{
		Cut.Pct *= Keep;
	}
}

bool UDDGameStore::InnRest(const FString& CharacterId)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!bHasGame || !Character || Character->bDead || Character->Place != EDDPlace::Town)
	{
		return false;
	}
	const FDDTuning& Tune = FDDRules::Get().Tuning();
	if (Character->Gold < Tune.InnCostGold)
	{
		return false;
	}
	Character->Gold -= Tune.InnCostGold;

	// A successful rest: pending levels first (they raise the maximums and lift the XP cap), then full hit points and
	// mana at the new maximums (inn.heal "full"). Levels after the heal left HP one level behind until the next rest.
	ApplyPendingLevels(*Character);
	Character->HitPoints = MaxHpOf(*Character);
	Character->Mana = MaxManaOf(*Character);
	Character->Fatigue = 0;	// T008 fatigue: a successful inn rest clears it
	// The night's rest clears the sprung plates (TrapsSprung); disarmed ones stay disarmed.
	Game.TrapsSprung.Empty();

	AdvanceDay(Tune.InnDays, TEXT("inn rest"));

	MarkChanged(true);
	LogEvent(TEXT("rest"), FString::Printf(TEXT("inn %s day=%d"), *CharacterId, Game.Day));
	OnChanged.Broadcast();
	return true;
}

EDDRestOutcome UDDGameStore::DungeonRest(const FString& CharacterId, bool bHunted)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!bHasGame || !Character || Character->bDead || Character->Place != EDDPlace::Dungeon || bHunted)
	{
		return EDDRestOutcome::Refused;
	}
	const FDDRules& Rules = FDDRules::Get();
	const FDDTuning& Tune = Rules.Tuning();

	// T008 gods-act O-4: a dungeon rest uses where the active hero stands now (the live pawn), not where they arrived.
	if (Character == ActiveCharacter())
	{
		if (UWorld* World = GetWorld())
		{
			if (const APawn* Pawn = UGameplayStatics::GetPlayerPawn(World, 0))
			{
				Character->Position = Pawn->GetActorLocation();
			}
		}
	}
	AddDeed(*Character, TEXT("rest:dungeon"), 1);   // T008 judges: counted whether or not the rest is broken
	// The roll comes first: a broken rest gives nothing (no heal, no mana, no levels) but the day still passes.
	if (Rules.RollAmbush(Rng))
	{
		AdvanceDay(Tune.DungeonRestDays, TEXT("ambushed rest"));
		MarkChanged(true);
		LogEvent(TEXT("rest"), FString::Printf(TEXT("ambushed %s day=%d"), *CharacterId, Game.Day));
		OnChanged.Broadcast();
		return EDDRestOutcome::Ambushed;
	}

	// A safe rest: pending levels first, so the new maximums apply; then heal 10 + Constitution (the stat itself) up to
	// the new maximum hit points, and restore mana to the new maximum.
	ApplyPendingLevels(*Character);
	Character->HitPoints = FMath::Min(MaxHpOf(*Character), Character->HitPoints + Tune.DungeonHealBase + Character->Stats.Con);
	Character->Mana = MaxManaOf(*Character);
	Character->Fatigue = 0;	// T008 fatigue: a successful dungeon rest clears it; an ambush leaves it

	AdvanceDay(Tune.DungeonRestDays, TEXT("dungeon rest"));
	MarkChanged(true);
	LogEvent(TEXT("rest"), FString::Printf(TEXT("dungeon %s day=%d"), *CharacterId, Game.Day));
	OnChanged.Broadcast();
	return EDDRestOutcome::Rested;
}

bool UDDGameStore::ChooseWait(const FString& DeadCharacterId, int32& OutDays)
{
	OutDays = 0;
	const FDDCharacter* Dead = FindCharacterConst(DeadCharacterId);
	FDDBody* Body = FindBody(DeadCharacterId);
	if (!bHasGame || !Dead || !Dead->bDead || Dead->bPermanentlyDead || !Body || Body->State != EDDBodyState::Lying)
	{
		// T008 sw-fetch-3 diagnosis: say which check refused the Wait (log only; no rule changes).
		UE_LOG(LogTemp, Warning, TEXT("ChooseWait refused for '%s': hasGame=%d dead=%d permanent=%d body=%d state=%d"),
			*DeadCharacterId, bHasGame ? 1 : 0, (Dead && Dead->bDead) ? 1 : 0, (Dead && Dead->bPermanentlyDead) ? 1 : 0,
			Body ? 1 : 0, Body ? (int32)Body->State : -1);
		return false;
	}
	// T008 sw-wait-floor: the wait depends on the floor it is on (the demo has one floor, DDDemoDirector) and a roll.
	constexpr int32 DemoFloorNo = 1;
	OutDays = FDDRules::Get().WaitDays(Rng, DemoFloorNo);
	Body->State = EDDBodyState::Waiting;
	Body->ReturnDay = Game.Day + OutDays;
	LogEvent(TEXT("wait"), FString::Printf(TEXT("%s days=%d until=%d"), *DeadCharacterId, OutDays, Body->ReturnDay));
	// One day update for the whole wait; the body comes home in it when its day is reached.
	// T008 sw-night-resume-2: the marker is saved with the first judgment's autosave, so a close during the night still revives.
	Game.WaitCharacterId = DeadCharacterId;
	Game.WaitDays = OutDays;
	AdvanceDay(OutDays, TEXT("wait"));
		// T008 sw-night-resume-2: TEST cut night (or any open night): the Wait is finished by the load, not here.
		if (Game.bNightOpen)
		{
			return true;
		}
	FinishWait(DeadCharacterId, OutDays);
	return true;
}

// T008 sw-night-resume-2: the healer's part of a Wait. Also run on load when the game closed before it finished.
bool UDDGameStore::FinishWait(const FString& DeadCharacterId, int32 OutDays)
{
	if (!bHasGame)
	{
		return false;
	}

	// The body is home now (its return day has come). The healer revives it at once, paid from the dead character's own gold;
	// if that is short, the body waits at the healer (the user's ruling, 2026-12-24). The player is told in one line.
	FDDCharacter* DeadNow = FindCharacter(DeadCharacterId);
	const int32 ConBefore = DeadNow ? DeadNow->Stats.Con : 0;
	const int32 GoldBefore = DeadNow ? DeadNow->Gold : 0;
	FString ReviveResult;
	const FDDBody* Home = FindBody(DeadCharacterId);
	if (Home && Home->State == EDDBodyState::Home)
	{
		ReviveCharacter(DeadCharacterId, ReviveResult);
	}
	const FDDCharacter* After = FindCharacterConst(DeadCharacterId);
	const FDDTuning& Tune = FDDRules::Get().Tuning();
	TMap<FString, FString> NoteBlanks;
	NoteBlanks.Add(TEXT("name"), After ? After->Name : DeadCharacterId);
	NoteBlanks.Add(TEXT("days"), FString::FromInt(OutDays));
	NoteBlanks.Add(TEXT("fee"), FString::FromInt(Tune.ReviveFeeGold));
	FName NoteKey = TEXT("wait_no_gold");
	if (!After || After->bPermanentlyDead)
	{
		NoteKey = TEXT("wait_gone");
	}
	else if (!After->bDead)
	{
		NoteKey = TEXT("wait_woke");
		NoteBlanks.Add(TEXT("con_loss"), After->Stats.Con < ConBefore ? TEXT(" One point of Constitution was lost.") : TEXT(""));
	}
	LastWaitNote = FDDRules::Get().Word(NoteKey, NoteBlanks);
	LogEvent(TEXT("wait_end"), FString::Printf(TEXT("%s key=%s gold_before=%d"), *DeadCharacterId, *NoteKey.ToString(), GoldBefore));
	Say(NoteKey, NoteBlanks);
	// The healer has revived or refused: the marker is cleared and the save records it, so nothing is revived twice.
	Game.WaitCharacterId.Empty();
	Game.WaitDays = 0;
	AutosaveNow();
	OnChanged.Broadcast();
	return true;
}

FString UDDGameStore::GetLastWaitNote() const
{
	return LastWaitNote;
}

bool UDDGameStore::ChooseSwitch(const FString& DeadCharacterId, const FString& RetrieverId)
{
	const FDDCharacter* Dead = FindCharacterConst(DeadCharacterId);
	const FDDCharacter* Retriever = FindCharacterConst(RetrieverId);
	FDDBody* Body = FindBody(DeadCharacterId);
	if (!bHasGame || !Dead || !Dead->bDead || Dead->bPermanentlyDead || !Body || Body->State != EDDBodyState::Lying)
	{
		return false;
	}
	if (!Retriever || Retriever->bDead || RetrieverId == DeadCharacterId)
	{
		return false;
	}
	Body->State = EDDBodyState::Retrieving;
	Body->RetrieverId = RetrieverId;
	Body->ReturnDay = -1;
	// No day passes for a Switch.
	MarkChanged(true);
	LogEvent(TEXT("switch"), FString::Printf(TEXT("%s retrieves %s"), *RetrieverId, *DeadCharacterId));
	// One line on screen: where the body lies, so the player knows where to send the retriever.
	TMap<FString, FString> WhereBlanks;
	WhereBlanks.Add(TEXT("name"), Dead->Name);
	Say(Body->Place == EDDPlace::Town ? TEXT("switch_where_town") : TEXT("switch_where_dungeon"), WhereBlanks);
	OnChanged.Broadcast();
	return true;
}

bool UDDGameStore::BringBodyHome(const FString& DeadCharacterId)
{
	return BringBodyHomeWithLine(DeadCharacterId, TEXT("body_found"));
}

// T008 qa-look-3: a second hero carries the body home; the line names the dead hero (body_carried line, same effect as BringBodyHome).
bool UDDGameStore::BringBodyHomeCarried(const FString& DeadCharacterId)
{
	return BringBodyHomeWithLine(DeadCharacterId, TEXT("body_carried"));
}

bool UDDGameStore::BringBodyHomeWithLine(const FString& DeadCharacterId, const TCHAR* LineKey)
{
	FDDBody* Body = FindBody(DeadCharacterId);
	if (!bHasGame || !Body || Body->State == EDDBodyState::Home)
	{
		return false;
	}
	Body->State = EDDBodyState::Home;
	Body->Place = EDDPlace::Town;
	Body->ReturnDay = -1;
	Body->RetrieverId.Empty();
	MarkChanged(true);
	LogEvent(TEXT("body_home"), FString::Printf(TEXT("%s day=%d"), *DeadCharacterId, Game.Day));
	TMap<FString, FString> Blanks;
	Blanks.Add(TEXT("revive_cost"), FString::FromInt(FDDRules::Get().Tuning().ReviveFeeGold));
	FDDCharacter* CarriedDead = FindCharacter(DeadCharacterId);
	Blanks.Add(TEXT("name"), CarriedDead ? CarriedDead->Name : DeadCharacterId);
	Say(FName(LineKey), Blanks);
	OnChanged.Broadcast();
	return true;
}

// T008 paid healing (healer-rules.md section 4). The healer price is read once from talk_rules.json, healer.heal_all_afflictions_gold
// (base, per_level). Built-in fallback 5 and 3 if the file cannot be read. Price = base + per_level x highest held class level.
static int32 HealerPriceFor(int32 Level)
{
	static int32 BaseGold = 5;
	static int32 PerLevelGold = 3;
	static bool bPriceRead = false;
	if (!bPriceRead)
	{
		bPriceRead = true;
		FString PriceText;
		FString PriceError;
		TSharedPtr<FJsonObject> PriceRoot;
		if (UDDMapLibrary::ReadDataFile(TEXT("talk_rules.json"), PriceText, PriceError)
			&& FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(PriceText), PriceRoot) && PriceRoot.IsValid())
		{
			const TSharedPtr<FJsonObject>* HealerBlock = nullptr;
			const TSharedPtr<FJsonObject>* PriceBlock = nullptr;
			if (PriceRoot->TryGetObjectField(TEXT("healer"), HealerBlock) && HealerBlock && HealerBlock->IsValid()
				&& (*HealerBlock)->TryGetObjectField(TEXT("heal_all_afflictions_gold"), PriceBlock) && PriceBlock && PriceBlock->IsValid())
			{
				double BaseValue = BaseGold;
				double PerLevelValue = PerLevelGold;
				if ((*PriceBlock)->TryGetNumberField(TEXT("base"), BaseValue)) BaseGold = (int32)BaseValue;
				if ((*PriceBlock)->TryGetNumberField(TEXT("per_level"), PerLevelValue)) PerLevelGold = (int32)PerLevelValue;
			}
		}
		else
		{
			UE_LOG(LogTemp, Warning, TEXT("talk_rules.json could not be read for the healer price (%s); built-in 5 + 3 per level used"), *PriceError);
		}
	}
	return BaseGold + PerLevelGold * Level;
}

bool UDDGameStore::HealAtHealer(const FString& CharacterId, FString& OutResult)
{
	OutResult.Empty();
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!bHasGame || !Hero || Hero->bDead || Hero->bPermanentlyDead)
	{
		OutResult = FDDRules::Get().Word(TEXT("healer_refused"));
		return false;
	}

	const int32 Before = Hero->HitPoints;
	const int32 MaxHp = MaxHpOf(*Hero);
	// T008 afflictions (design/afflictions.md): poison and stun count as needing a cure, even at full HP.
	const bool bPoisoned = Hero->PoisonDaysLeft > 0;
	const bool bStunned = IsStunned(CharacterId);
	if (Before >= MaxHp && !bPoisoned && !bStunned)
	{
		OutResult = FDDRules::Get().Word(TEXT("healer_nothing"));
		UE_LOG(LogTemp, Log, TEXT("DDEVENT healer character=%s result=nothing_to_heal"), *CharacterId);
		return false;
	}

	const int32 Price = HealerPriceFor(BestHeldLevel(*Hero));
	if (Hero->Gold < Price)
	{
		TMap<FString, FString> ShortBlanks;
		ShortBlanks.Add(TEXT("price"), FString::FromInt(Price));
		ShortBlanks.Add(TEXT("gold"), FString::FromInt(Hero->Gold));
		OutResult = FDDRules::Get().Word(TEXT("healer_short"), ShortBlanks);
		UE_LOG(LogTemp, Log, TEXT("DDEVENT healer character=%s result=short gold=%d price=%d"), *CharacterId, Hero->Gold, Price);
		return false;
	}

	// Paid: hit points to the maximum, poison and stun cleared (ClearAfflictions). Mana, fatigue, pending levels and the XP cap are untouched; the day does not pass.
	Hero->Gold -= Price;
	ClearAfflictions(*Hero);
	MarkChanged(true);
	TMap<FString, FString> HealedBlanks;
	HealedBlanks.Add(TEXT("before"), FString::FromInt(Before));
	HealedBlanks.Add(TEXT("max"), FString::FromInt(MaxHp));
	HealedBlanks.Add(TEXT("price"), FString::FromInt(Price));
	// healer_cured when the healer drew out poison or a stun; healer_healed when only lost HP came back.
	OutResult = FDDRules::Get().Word((bPoisoned || bStunned) ? TEXT("healer_cured") : TEXT("healer_healed"), HealedBlanks);
	UE_LOG(LogTemp, Log, TEXT("DDEVENT healer character=%s result=healed hp=%d->%d poison=%d price=%d"), *CharacterId, Before, MaxHp, bPoisoned ? 1 : 0, Price);
	return true;
}

// T008 fatigue (design/fatigue-rules.md). Clamped 0..max; true when this add crosses the Weary line.
bool UDDGameStore::AddFatigue(FDDCharacter& C, int32 Amount)
{
	const FDDTuning& T = FDDRules::Get().Tuning();
	const int32 Before = C.Fatigue;
	C.Fatigue = FMath::Clamp(C.Fatigue + Amount, 0, T.FatigueMax);
	return Before < T.FatigueWearyAt && C.Fatigue >= T.FatigueWearyAt;
}

// T008 fatigue: the active character's fatigue, for callers outside the store (the fight-end add).
bool UDDGameStore::AddActiveFatigue(int32 Amount)
{
	FDDCharacter* C = ActiveCharacter();
	if (!C)
	{
		return false;
	}
	const bool bCrossed = AddFatigue(*C, Amount);
	MarkChanged(false);
	return bCrossed;
}

bool UDDGameStore::IsWeary(const FDDCharacter& C)
{
	return C.Fatigue >= FDDRules::Get().Tuning().FatigueWearyAt;
}

// Paused or a page open: the clock stands still (the partial second is kept). Not in the dungeon, or dead: it resets.
bool UDDGameStore::TickDungeonFatigue(float DeltaSeconds, bool bFree)
{
	FDDCharacter* C = ActiveCharacter();
	if (!C || C->bDead || C->Place != EDDPlace::Dungeon)
	{
		FatigueClockSec = 0.f;
		return false;
	}
	if (!bFree)
	{
		return false;
	}
	const float Per = (float)FMath::Max(1, FDDRules::Get().Tuning().FatiguePerSecondsInDungeon);
	FatigueClockSec += DeltaSeconds;
	bool bCrossed = false;
	while (FatigueClockSec >= Per)
	{
		FatigueClockSec -= Per;
		bCrossed |= AddFatigue(*C, 1);
	}
	return bCrossed;
}

float UDDGameStore::WearyTimerMult()
{
	const FDDCharacter* C = ActiveCharacter();
	const FDDTuning& T = FDDRules::Get().Tuning();
	return (C && C->Fatigue >= T.FatigueWearyAt) ? T.FatigueWearyTimerMult : 1.f;
}

bool UDDGameStore::ReviveCharacter(const FString& DeadCharacterId, FString& OutResult)
{
	OutResult.Empty();
	FDDCharacter* Dead = FindCharacter(DeadCharacterId);
	FDDBody* Body = FindBody(DeadCharacterId);
	if (!bHasGame || !Dead || !Dead->bDead || Dead->bPermanentlyDead || !Body)
	{
		OutResult = FDDRules::Get().Word(TEXT("revive_no_body"));
		return false;
	}
	// The body must already be at the healer (brought home by a day update or a retrieval).
	if (Body->State != EDDBodyState::Home)
	{
		OutResult = FDDRules::Get().Word(TEXT("revive_not_home"));
		return false;
	}

	const FDDTuning& Tune = FDDRules::Get().Tuning();
	const int32 Fee = Tune.ReviveFeeGold;

	// The fee comes from the dead character's own purse first, then from the active character's.
	FDDCharacter* Payer = nullptr;
	if (Dead->Gold >= Fee)
	{
		Payer = Dead;
	}
	else
	{
		FDDCharacter* Active = ActiveCharacter();
		if (Active && !Active->bDead && Active->Gold >= Fee)
		{
			Payer = Active;
		}
	}
	if (!Payer)
	{
		// Nothing is paid; the body stays at the healer until any character of this Game pays.
		TMap<FString, FString> WaitBlanks;
		WaitBlanks.Add(TEXT("name"), Dead->Name);
		WaitBlanks.Add(TEXT("fee"), FString::FromInt(Fee));
		OutResult = FDDRules::Get().Word(TEXT("revive_waits_for_gold"), WaitBlanks);
		LogEvent(TEXT("revive_waits"), FString::Printf(TEXT("%s fee=%d"), *DeadCharacterId, Fee));
		return false;
	}
	Payer->Gold -= Fee;

	// Two rolls on every revival: a Constitution point may be lost; a very slim chance of permanent death.
	const bool bLostCon = FDDRules::Get().RollConLoss(Rng);
	const bool bPermanent = FDDRules::Get().RollPermanentDeath(Rng);
	if (bLostCon)
	{
		Dead->Stats.Con = FMath::Max(1, Dead->Stats.Con - 1);
	}

	if (bPermanent)
	{
		// The character stays dead and the body stays at the healer; the record is kept.
		Dead->bPermanentlyDead = true;
		TMap<FString, FString> GoneBlanks;
		GoneBlanks.Add(TEXT("name"), Dead->Name);
		OutResult = FDDRules::Get().Word(TEXT("revive_gone_for_good"), GoneBlanks);
	}
	else
	{
		// Revived: the character walks again with full hit points and mana (PROPOSAL; the brief gives no revival HP).
		Dead->bDead = false;
		Dead->HitPoints = MaxHpOf(*Dead);
		Dead->Mana = MaxManaOf(*Dead);
		Dead->Fatigue = 0;	// T008 fatigue: revival clears it
		// The revived character wakes in town, at the healer's house (PROPOSAL: the healer stands at town_layout healer_npc, (-250, -2050)).
		Dead->Place = EDDPlace::Town;
		Dead->Position = FVector(0.f, -2050.f, 0.f);
		Dead->Yaw = -90.f;
		const int32 Index = Game.Bodies.IndexOfByPredicate([&DeadCharacterId](const FDDBody& B) { return B.CharacterId == DeadCharacterId; });
		if (Index != INDEX_NONE)
		{
			Game.Bodies.RemoveAt(Index);
		}
		TMap<FString, FString> DoneBlanks;
		DoneBlanks.Add(TEXT("name"), Dead->Name);
		DoneBlanks.Add(TEXT("con_loss"), bLostCon ? TEXT(", and has lost a point of Constitution") : TEXT(""));
		OutResult = FDDRules::Get().Word(TEXT("revive_done"), DoneBlanks);
	}

	LogEvent(TEXT("revive"), FString::Printf(TEXT("%s paid_by=%s fee=%d con_loss=%d permanent=%d"),
		*DeadCharacterId, *Payer->Id, Fee, bLostCon ? 1 : 0, bPermanent ? 1 : 0));
	MarkChanged(true);
	OnChanged.Broadcast();
	return !bPermanent;
}

// ---------------------------------------------------------------------------------------------
// Shop
// ---------------------------------------------------------------------------------------------

bool UDDGameStore::ShopBuy(const FString& CharacterId, FName ItemId)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!bHasGame || !Character || Character->bDead || Character->Place != EDDPlace::Town)
	{
		return false;
	}
	FDDStockLine* Line = StockLineOf(Game.Stock, ItemId);
	if (!Line || Line->Qty <= 0)
	{
		TMap<FString, FString> Blanks;
		Blanks.Add(TEXT("item"), ItemNameOf(ItemId));
		Say(TEXT("shop_nothing_left"), Blanks);
		return false;
	}
	// Brief T007: the charisma of the hero this purchase is for, not the active one. Shown = paid.
	const int32 Price = HagglePriceFor(CharacterId, FDDRules::Get().BuyPriceFor(Line->Price, FDDRules::Mod(Character->Stats.Get(FName(TEXT("cha"))))), false); // T008 haggle
	if (Character->Gold < Price)
	{
		TMap<FString, FString> Blanks;
		Blanks.Add(TEXT("price"), FString::FromInt(Price));
		Blanks.Add(TEXT("item"), ItemNameOf(ItemId));
		Say(TEXT("shop_not_enough_gold"), Blanks);
		return false;
	}
	// T007 arms-color: a fourth torch (the lit one counted) gets its own line; any other full pack is shop_pack_full.
		if (TorchLimitReached(*Character, ItemId))
		{
			OnMessage.Broadcast(FString(TorchLimitLine));
			return false;
		}
		if (!FDDRules::Get().CanAddToPack(Character->Pack, ItemId, 1))
	{
		Say(TEXT("shop_pack_full"), NoBlanks());
		return false;
	}

	// T007 sw-keys: the purchase goes through AddItem, which holds the torch carry limit (the lit torch in
	// the hand counts). The gold is taken only once AddItem has put the item in the pack.
	// A torch refused here is caught by TorchLimitReached above; the line is shop_pack_full.
	if (!AddItem(CharacterId, ItemId, 1))
	{
		Say(TEXT("shop_pack_full"), NoBlanks());
		return false;
	}

	Character->Gold -= Price;
	// Bought items do not come back to the shop: the line only goes down (no restock).
	Line->Qty -= 1;
	AddDeed(*Character, FString::Printf(TEXT("bought:%s"), *ItemId.ToString()), 1);
	// T008 judges: what the shopkeeper remembers of a purchase (watchers.json).
	if (!HaggleWonToday(CharacterId)) { AddDeed(*Character, TEXT("bought:high"), 1); }
	if (Price >= BigTradeGold) { AddDeed(*Character, TEXT("bought:big"), 1); }

	TMap<FString, FString> Blanks;
	Blanks.Add(TEXT("item"), ItemNameOf(ItemId));
	Blanks.Add(TEXT("price"), FString::FromInt(Price));
	Say(TEXT("shop_bought"), Blanks);
	LogEvent(TEXT("purchase"), FString::Printf(TEXT("%s bought %s for %d"), *CharacterId, *ItemId.ToString(), Price));
	MarkChanged(true);
	OnChanged.Broadcast();
	return true;
}

bool UDDGameStore::ShopSell(const FString& CharacterId, int32 PackIndex)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!bHasGame || !Character || Character->bDead || Character->Place != EDDPlace::Town)
	{
		return false;
	}
	if (!Character->Pack.IsValidIndex(PackIndex))
	{
		return false;
	}
	FDDRules& Rules = FDDRules::Get();
	const FName ItemId = Character->Pack[PackIndex].Id;
	// Brief T007: the seller's own charisma. Shown = paid.
	const int32 Price = HagglePriceFor(CharacterId, Rules.SellPriceFor(Rules.SellPrice(ItemId), Rules.Mod(Character->Stats.Get(FName(TEXT("cha"))))), true); // T008 haggle
	if (Price <= 0)
	{
		return false;
	}

	// One unit leaves the pack for the shopkeeper's gold.
	FDDItemStack& Stack = Character->Pack[PackIndex];
	if (Stack.Count > 1)
	{
		Stack.Count -= 1;
	}
	else
	{
		Character->Pack.RemoveAt(PackIndex);
	}
	Character->Gold += Price;
	AddDeed(*Character, FString::Printf(TEXT("sold:%s"), *ItemId.ToString()), 1);
	// T008 judges: a costly thing brought to the counter (watchers.json "sold:rare").
	if (Price >= BigTradeGold / 2) { AddDeed(*Character, TEXT("sold:rare"), 1); }
		// T008 judges: a sale below the item's base value, after any haggling (watchers.json "sold:low"; PROPOSAL).
		if (Price < Rules.BuyPrice(ItemId)) { AddDeed(*Character, TEXT("sold:low"), 1); }

	// A sold item stays in the shop at the capped sale price.
	const int32 ShopPrice = Rules.StockPriceAfterSale(ItemId);
	FDDStockLine* Line = StockLineOf(Game.Stock, ItemId);
	if (Line)
	{
		Line->Qty += 1;
		Line->Price = ShopPrice;
	}
	else
	{
		FDDStockLine NewLine;
		NewLine.Id = ItemId;
		NewLine.Qty = 1;
		NewLine.Price = ShopPrice;
		Game.Stock.Add(NewLine);
	}

	TMap<FString, FString> Blanks;
	Blanks.Add(TEXT("item"), ItemNameOf(ItemId));
	Blanks.Add(TEXT("price"), FString::FromInt(Price));
	Say(TEXT("shop_sold"), Blanks);
	LogEvent(TEXT("sale"), FString::Printf(TEXT("%s sold %s for %d"), *CharacterId, *ItemId.ToString(), Price));
	MarkChanged(true);
	OnChanged.Broadcast();
	return true;
}

int32 UDDGameStore::StockQuantityOf(FName ItemId) const
{
	for (const FDDStockLine& Line : Game.Stock)
	{
		if (Line.Id == ItemId)
		{
			return Line.Qty;
		}
	}
	return 0;
}

TArray<FDDStockLine> UDDGameStore::GetStock() const
{
	return Game.Stock;
}

// ---- Floor flags and the ground ----

// Doors: one roll by the method. Locked and stuck door types are not enforced yet (see unfinished.md).
bool UDDGameStore::AttemptDoor(const FString& CharacterId, const FString& DoorId, FName Method)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!Character || Character->bDead || DoorId.IsEmpty())
	{
		return false;
	}
	if (Game.OpenDoors.Contains(DoorId))
	{
		return true;
	}

	FDDRules& Rules = FDDRules::Get();
	// T008 second class: the best pick bonus and pick right over the held classes (each at its own level).
	const int32 ClassPickBonus = BestPickBonus(*Character);

	bool bOpened = false;
	bool bSpentMana = false;
	FString XpEvent;
	FString Word;

	if (Method == FName(TEXT("pick")))
	{
		// T008: only a class with can_pick (the Thief) picks. Others get one sentence, no roll, and may use the key, a spell or breaking.
			if (!AnyHeldClassCanPick(*Character))
			{
				Say(FName(TEXT("chest_cannot_pick")), NoBlanks());
				return false;
			}
			bOpened = FDDRules::Percent(Rng, Rules.PickChancePct(FDDRules::Mod(Character->Stats.Dex), ClassPickBonus));
		XpEvent = TEXT("door_picked");
		Word = bOpened ? TEXT("lock_picked") : TEXT("pick_failed");
	}
	else if (Method == FName(TEXT("break")))
	{
		bOpened = FDDRules::Percent(Rng, Rules.BreakChancePct(FDDRules::Mod(Character->Stats.Str)));
		XpEvent = TEXT("door_broken");
		Word = bOpened ? TEXT("door_broke") : TEXT("door_held");
	}
	else if (Method == FName(TEXT("magic")))
	{
		// A known spell of kind "door" casts the unlock; its mana is spent even when it fails.
		const FDDSpell* DoorSpell = nullptr;
		for (const FName& SpellId : Character->Spells)
		{
			const FDDSpell* Known = Rules.FindSpell(SpellId);
			if (Known && Known->Kind == FName(TEXT("door")))
			{
				DoorSpell = Known;
				break;
			}
		}
		if (!DoorSpell)
		{
			return false;
		}
		if (Character->Mana < DoorSpell->Mana)
		{
			Say(TEXT("out_of_mana"), NoBlanks());
			return false;
		}
		Character->Mana -= DoorSpell->Mana;
		bSpentMana = true;
		bOpened = FDDRules::Percent(Rng, Rules.MagicUnlockChancePct(FDDRules::Mod(Character->Stats.Int)));
		XpEvent = TEXT("door_magic");
		Word = bOpened ? TEXT("lock_magic_opened") : TEXT("");
	}
	else if (Method == FName(TEXT("key")))
	{
		// A magic key (effect open_lock_once) always opens one lock and is used up.
		int32 KeyIndex = INDEX_NONE;
		for (int32 Index = 0; Index < Character->Pack.Num(); ++Index)
		{
			const FDDItem* Item = Rules.FindItem(Character->Pack[Index].Id);
			if (Item && Item->Effect == FName(TEXT("open_lock_once")) && Character->Pack[Index].Count > 0)
			{
				KeyIndex = Index;
				break;
			}
		}
		if (KeyIndex == INDEX_NONE)
		{
			return false;
		}
		FDDItemStack& KeyStack = Character->Pack[KeyIndex];
		KeyStack.Count -= 1;
		if (KeyStack.Count <= 0)
		{
			Character->Pack.RemoveAt(KeyIndex);
		}
		bOpened = true;
		Word = TEXT("lock_key_opened");
	}
	else
	{
		return false;
	}

	if (!bOpened)
	{
		if (bSpentMana)
		{
			MarkChanged(false);
			OnChanged.Broadcast();
		}
		// T007 test aid: a failed attempt (pick, bash or spell) also writes its DDEVENT door line.
		LogEvent(TEXT("door"), FString::Printf(TEXT("character=%s door=%s method=%s result=failed"), *CharacterId, *DoorId, *Method.ToString()));
		if (!Word.IsEmpty())
		{
			Say(FName(*Word), NoBlanks());
		}
		return false;
	}

	Game.OpenDoors.Add(DoorId);
	if (!XpEvent.IsEmpty())
	{
		AwardEvent(CharacterId, FName(*XpEvent));
	}
	AddDeed(*Character, FString::Printf(TEXT("door:%s"), *Method.ToString()), 1);
	MarkChanged(true);
	OnChanged.Broadcast();
	LogEvent(TEXT("door"), FString::Printf(TEXT("character=%s door=%s method=%s result=opened"), *CharacterId, *DoorId, *Method.ToString()));
	if (!Word.IsEmpty())
	{
		Say(FName(*Word), NoBlanks());
	}
	return true;
}

bool UDDGameStore::IsDoorOpen(const FString& DoorId) const
{
	return Game.OpenDoors.Contains(DoorId);
}

// sw-doors (T007): a door opened by a non-roll route (the storeroom levers). No XP, no deed, no log line.
void UDDGameStore::MarkDoorOpen(const FString& DoorId)
{
	if (Game.OpenDoors.Contains(DoorId))
	{
		return;
	}
	Game.OpenDoors.Add(DoorId);
	MarkChanged(true);
	OnChanged.Broadcast();
}

// T008 minimap: the mine-map fog belongs to the Game (all characters share it). Writes only when the fog changed.
void UDDGameStore::SetMapFog(const TArray<FString>& Fog)
{
	if (Game.MapFog == Fog)
	{
		return;
	}
	Game.MapFog = Fog;
	MarkChanged(true);
}

// T007 chests: true when two saved chest states hold the same values.
static bool SameChestState(const FDDChestState& A, const FDDChestState& B)
{
	if (A.bOpened != B.bOpened || A.bUnlocked != B.bUnlocked || A.bKnown != B.bKnown || A.Gold != B.Gold || A.Contents.Num() != B.Contents.Num())
	{
		return false;
	}
	for (int32 i = 0; i < A.Contents.Num(); ++i)
	{
		if (A.Contents[i].Id != B.Contents[i].Id || A.Contents[i].Count != B.Contents[i].Count)
		{
			return false;
		}
	}
	return true;
}

// T007 chests: a chest's saved state. False when the chest has no entry yet (it is untouched).
bool UDDGameStore::GetChest(const FString& ChestId, FDDChestState& OutState) const
{
	for (const FDDChestState& C : Game.Chests)
	{
		if (C.Id == ChestId)
		{
			OutState = C;
			return true;
		}
	}
	return false;
}

// T007 chests: stores a chest's state, replacing the entry with the same id. Marks a change only when the values differ.
void UDDGameStore::SetChest(const FDDChestState& State)
{
	for (FDDChestState& C : Game.Chests)
	{
		if (C.Id == State.Id)
		{
			if (SameChestState(C, State))
			{
				return;
			}
			C = State;
			MarkChanged(true);
			OnChanged.Broadcast();
			return;
		}
	}
	Game.Chests.Add(State);
	MarkChanged(true);
	OnChanged.Broadcast();
}

// T007 chests: the pick bonus of the character's selected class at its current level. 0 for an unknown character or class.
int32 UDDGameStore::PickBonus(const FString& CharacterId) const
{
	const FDDCharacter* Character = FindCharacterConst(CharacterId);
	if (!Character)
	{
		return 0;
	}
	return BestPickBonus(*Character);
}

// T008: only a character whose selected class has can_pick true may pick a lock (the Thief). False for an unknown character.
bool UDDGameStore::CanPick(const FString& CharacterId) const
{
	const FDDCharacter* Character = FindCharacterConst(CharacterId);
	if (!Character)
	{
		return false;
	}
	return AnyHeldClassCanPick(*Character);
}

// Hidden spots: a found spot stays found; a miss changes nothing and may be searched again.
bool UDDGameStore::SearchHidden(const FString& CharacterId, const FString& HiddenId)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	const FDDHiddenSpot* Spot = HiddenSpotOf(HiddenId);
	if (!Character || Character->bDead || !Spot)
	{
		return false;
	}
	if (Game.HiddenFound.Contains(HiddenId))
	{
		return true;
	}

	FDDRules& Rules = FDDRules::Get();
	// T008 second class: the best search chance over the held classes.
	// T008 gods: the searching god bonus counts for hidden places as it does for traps (team decision, Dec 27).
	const int32 Chance = BestSearchChance(*Character, Rules, Spot->Difficulty)
		+ 5 * DDWatchers::CheckBonusFor(*Character, FName(TEXT("searching")));
	// A miss is not said here: the search subsystem says found_nothing once, when nothing at all was found.
	if (!RollHiddenPlace(CharacterId, HiddenId, Chance, TEXT("search")))
	{
		return false;
	}
	return FindHidden(CharacterId, HiddenId);
}

// T008 shared find path: the one place a hidden spot becomes found. The search and the walk-by notice both come here.
bool UDDGameStore::FindHidden(const FString& CharacterId, const FString& HiddenId)
{
	const FDDHiddenSpot* Spot = HiddenSpotOf(HiddenId);
	if (!Spot || Game.HiddenFound.Contains(HiddenId))
	{
		return false;
	}
	// The find marks the spot and gives the search XP once. Its gold and item come with TakeHidden.
	Game.HiddenFound.Add(HiddenId);
	AwardEvent(CharacterId, FName(TEXT("search_found")));
	MarkChanged(true);
	OnChanged.Broadcast();
	LogEvent(TEXT("search"), FString::Printf(TEXT("character=%s hidden=%s found=true"), *CharacterId, *HiddenId));
	// T008 hid-lines: a spot with its own found_line says that line; a spot without one keeps the general kind line.
	if (!Spot->FoundLine.IsEmpty())
	{
		OnMessage.Broadcast(Spot->FoundLine);
	}
	else
	{
		Say(FName(*(TEXT("hidden_") + Spot->Kind.ToString())), NoBlanks());
	}
	return true;
}

// T008 notice: a walk-by notice of a hidden place uses the notice formula; a hit is a find through FindHidden (same XP and line).
bool UDDGameStore::NoticeHidden(const FString& CharacterId, const FString& HiddenId)
{
	const FDDCharacter* Character = FindCharacterConst(CharacterId);
	const FDDHiddenSpot* Spot = HiddenSpotOf(HiddenId);
	if (!Character || Character->bDead || !Spot || Game.HiddenFound.Contains(HiddenId))
	{
		return false;
	}
	const int32 Chance = FDDRules::Get().NoticeChancePct(FDDRules::Mod(Character->Stats.Wis), BestHeldLevel(*Character), Spot->Difficulty);
	if (!RollHiddenPlace(CharacterId, HiddenId, Chance, TEXT("notice")))
	{
		return false;
	}
	return FindHidden(CharacterId, HiddenId);
}

// T008: one roll against a hidden place's chance (percent). Logged for tests only (DDEVENT, never on screen).
// Chance 0 or less makes no roll and misses; 100 or more always hits.
bool UDDGameStore::RollHiddenPlace(const FString& CharacterId, const FString& HiddenId, int32 Chance, const TCHAR* Via)
{
	const int32 HitPct = FMath::Clamp(Chance, 0, 100);
	int32 DieRoll = 0;
	if (HitPct > 0)
	{
		DieRoll = Rng.RandRange(1, 100);
	}
	const bool bDidHit = DieRoll >= 1 && DieRoll <= HitPct;
	LogEvent(TEXT("search"), FString::Printf(TEXT("hidden=%s chance=%d roll=%d via=%s character=%s"), *HiddenId, HitPct, DieRoll, Via, *CharacterId));
	return bDidHit;
}

// T007: gives what is in a found hidden spot, once per Game. A full pack says shop_pack_full and leaves the spot untaken.
bool UDDGameStore::TakeHidden(const FString& CharacterId, FName HiddenId)
{
	const FString Id = HiddenId.ToString();
	FDDCharacter* Character = FindCharacter(CharacterId);
	const FDDHiddenSpot* Spot = HiddenSpotOf(Id);
	if (!Character || Character->bDead || !Spot || !Game.HiddenFound.Contains(Id) || Game.HiddenTaken.Contains(Id))
	{
		return false;
	}

	FDDRules& Rules = FDDRules::Get();
	const bool bHasItem = !Spot->Item.IsNone();
	if (bHasItem && !Rules.CanAddToPack(Character->Pack, Spot->Item, 1))
	{
		Say(TEXT("shop_pack_full"), NoBlanks());
		return false;
	}

	Game.HiddenTaken.Add(Id);
	Character->Gold += Spot->Gold;
	if (bHasItem)
	{
		PutInPack(*Character, Spot->Item, 1);
	}
	MarkChanged(true);
	OnChanged.Broadcast();
	LogEvent(TEXT("search"), FString::Printf(TEXT("character=%s hidden=%s taken=true"), *CharacterId, *Id));

	TMap<FString, FString> Blanks = NoBlanks();
	Blanks.Add(TEXT("item"), bHasItem ? ItemNameOf(Spot->Item) : FString::Printf(TEXT("%d gold"), Spot->Gold));
	Say(TEXT("found_something"), Blanks);
	return true;
}

bool UDDGameStore::IsHiddenTaken(const FString& HiddenId) const
{
	return Game.HiddenTaken.Contains(HiddenId);
}

// T008 sw-purse-taken: the purse is world state (like HiddenTaken); taking it once keeps it taken across reloads.
bool UDDGameStore::IsPurseTaken(const FString& PurseId) const
{
	return Game.PursesTaken.Contains(PurseId);
}

void UDDGameStore::MarkPurseTaken(const FString& PurseId)
{
	if (!bHasGame || Game.PursesTaken.Contains(PurseId))
	{
		return;
	}
	Game.PursesTaken.Add(PurseId);
	MarkChanged(true);
	OnChanged.Broadcast();
}

// T007: a secret door found by searching; recorded once so a second search does not find it again.
bool UDDGameStore::MarkSecretDoorFound(const FString& CharacterId, const FString& DoorId)
{
	if (Game.SecretDoorsFound.Contains(DoorId))
	{
		return false;
	}
	Game.SecretDoorsFound.Add(DoorId);
	MarkChanged(true);
	OnChanged.Broadcast();
	// T008 sw-small-gaps: the finder earns secret_found XP once, on the first find only.
	AwardEvent(CharacterId, FName(TEXT("secret_found")));
	return true;
}

// T008 sw-small-gaps TEST ONLY (not in Shipping): sets one god's loot bias for one hero, so the chest test can read
// high and neutral favour. The nightly act sets the same field; this only skips the walk to the god. Changes no rule.
void UDDGameStore::DebugSetLootBias(const FString& CharacterId, FName WatcherId, int32 Bias)
{
#if !UE_BUILD_SHIPPING
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero)
	{
		return;
	}
	FDDWatcherState* State = DDWatchers::FindState(*Hero, WatcherId);
	if (!State)
	{
		const FDDWatcherConfig* Config = DDWatchers::FindWatcher(WatcherId);
		if (!Config)
		{
			return;
		}
		State = &DDWatchers::EnsureState(*Hero, *Config, GetDay());
	}
	State->LootBias = FMath::Clamp(Bias, -10, 10);
	UE_LOG(LogTemp, Log, TEXT("DDEVENT debug_loot_bias %s %s bias %d"), *WatcherId.ToString(), *CharacterId, State->LootBias);
	OnChanged.Broadcast();
#endif
}

// T007: difficulty of a secret door for the search roll. PROPOSAL: no rules.md value yet (TBD in balancing).
static constexpr int32 kSecretDoorSearchDifficulty = 1;

bool UDDGameStore::RollSecretDoor(const FString& CharacterId, const FString& DoorId)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!Character || Character->bDead || Game.SecretDoorsFound.Contains(DoorId))
	{
		return false;
	}
	FDDRules& Rules = FDDRules::Get();
	// T008 second class: the best search chance over the held classes.
	// T008 gods: the searching god bonus counts for secret doors as it does for traps (team decision, Dec 27).
	const int32 Chance = BestSearchChance(*Character, Rules, kSecretDoorSearchDifficulty)
		+ 5 * DDWatchers::CheckBonusFor(*Character, FName(TEXT("searching")));
	if (!FDDRules::Percent(Rng, Chance))
	{
		return false;
	}
	LogEvent(TEXT("search"), FString::Printf(TEXT("character=%s door=%s found=true"), *CharacterId, *DoorId));
	return MarkSecretDoorFound(CharacterId, DoorId);
}

bool UDDGameStore::IsSecretDoorFound(const FString& DoorId) const
{
	return Game.SecretDoorsFound.Contains(DoorId);
}

void UDDGameStore::SayLine(FName Key)
{
	Say(Key, NoBlanks());
}

bool UDDGameStore::IsHiddenFound(const FString& HiddenId) const
{
	return Game.HiddenFound.Contains(HiddenId);
}

// Passive notice: a roll only; no state changes.
bool UDDGameStore::RollNotice(const FString& CharacterId, int32 Difficulty)
{
	const FDDCharacter* Character = FindCharacterConst(CharacterId);
	if (!Character || Character->bDead)
	{
		return false;
	}
	// GDD: the highest value any held class gives, each at its own level.
	const int32 Chance = FDDRules::Get().NoticeChancePct(FDDRules::Mod(Character->Stats.Wis), BestHeldLevel(*Character), Difficulty);
	return FDDRules::Percent(Rng, Chance);
}

// T008: a search near a trap. The notice formula is for walking by; at difficulty 3 it gave a new hero 0 percent.
bool UDDGameStore::RollTrapSearch(const FString& CharacterId, int32 Difficulty)
{
	const FDDCharacter* Character = FindCharacterConst(CharacterId);
	if (!Character || Character->bDead)
	{
		return false;
	}
	return FDDRules::Percent(Rng, TrapSearchChancePct(CharacterId, Difficulty));
}

// T008 sw-gods-act-5: the search chance near a trap (percent): the best held-class search chance plus 5 per point of
// the searching god bonus. 0 when there is no living hero.
int32 UDDGameStore::TrapSearchChancePct(const FString& CharacterId, int32 Difficulty) const
{
	const FDDCharacter* Character = FindCharacterConst(CharacterId);
	if (!Character || Character->bDead)
	{
		return 0;
	}
	FDDRules& Rules = FDDRules::Get();
	return BestSearchChance(*Character, Rules, Difficulty)
		+ 5 * DDWatchers::CheckBonusFor(*Character, FName(TEXT("searching")));   // T008 gods
}

// Traps: a plate is either sprung or disarmed once; the caller springs it when a resist fails.
// Trap XP (resisting or disarming the same trap) is given once per character per trap per in-game day.
// The day is kept as a deed "trapxp:<trap id>" whose LastDay is the day of the award.
static bool TrapXpDoneToday(const FDDCharacter& Character, const FString& TrapId, int32 Day)
{
	const FName DeedId(*FString::Printf(TEXT("trapxp:%s"), *TrapId));
	for (const FDDDeed& Deed : Character.Deeds)
	{
		if (Deed.Id == DeedId && Deed.LastDay == Day)
		{
			return true;
		}
	}
	return false;
}

// T008: a trap's own line. The gust keeps the generic key (trap_sprung / disarm_failed); the others use
// <key>_<type>, e.g. trap_sprung_pit, disarm_failed_dart_volley (words.json lines).
static FName TrapLineKey(const TCHAR* Base, FName Type)
{
	if (Type == NAME_None || Type == FName(TEXT("gust")))
	{
		return FName(Base);
	}
	return FName(*FString::Printf(TEXT("%s_%s"), Base, *Type.ToString()));
}

// T008: a failed disarm already says its own line (disarm_failed_<type>), which says the trap went off.
// While TryDisarmTrap springs the plate, SpringTrap skips its trap_sprung line so the hero hears one line.
static bool bTrapLineQuiet = false;

bool UDDGameStore::TryDisarmTrap(const FString& CharacterId, const FString& TrapId)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	const FDDTrapSpot* Spot = TrapSpotOf(TrapId);
	if (!Character || Character->bDead || !Spot)
	{
		return false;
	}
	if (Game.TrapsSprung.Contains(TrapId) || Game.TrapsDisarmed.Contains(TrapId))
	{
		return false;
	}

	FDDRules& Rules = FDDRules::Get();
	// Each point of the trap's disarm difficulty lowers the chance by 5.
	const int32 DexMod = FDDRules::Mod(Character->Stats.Dex);
	const int32 Chance = FMath::Clamp(Rules.TrapDisarmChancePct(DexMod) - 5 * Spot->DisarmDifficulty, 0, 100);
	if (!FDDRules::Percent(Rng, Chance))
	{
		Say(TrapLineKey(TEXT("disarm_failed"), Spot->Type), NoBlanks());
		// T008: one row per failed try, with the chance and Dex mod it was rolled at.
		LogEvent(TEXT("trap"), FString::Printf(TEXT("character=%s trap=%s result=disarm_failed chance=%d dex_mod=%d difficulty=%d"), *CharacterId, *TrapId, Chance, DexMod, Spot->DisarmDifficulty));
		// A failed disarm sets the trap off (no resist roll here, so the hero is hurt as usual).
		bTrapLineQuiet = true;
		SpringTrap(CharacterId, TrapId, false);
		bTrapLineQuiet = false;
		return false;
	}

	Game.TrapsDisarmed.Add(TrapId);
	if (!TrapXpDoneToday(*Character, TrapId, Game.Day))
	{
		AwardEvent(CharacterId, FName(TEXT("trap_disarmed")));
		AddDeed(*Character, FString::Printf(TEXT("trapxp:%s"), *TrapId), 1);
	}
	MarkChanged(true);
	OnChanged.Broadcast();
	LogEvent(TEXT("trap"), FString::Printf(TEXT("character=%s trap=%s result=disarmed chance=%d dex_mod=%d difficulty=%d"), *CharacterId, *TrapId, Chance, DexMod, Spot->DisarmDifficulty));
	Say(TEXT("trap_disarmed"), NoBlanks());
	return true;
}

bool UDDGameStore::TryResistTrap(const FString& CharacterId, const FString& TrapId)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	const FDDTrapSpot* Spot = TrapSpotOf(TrapId);
	if (!Character || Character->bDead || !Spot)
	{
		return false;
	}
	if (Game.TrapsSprung.Contains(TrapId) || Game.TrapsDisarmed.Contains(TrapId))
	{
		return false;
	}

	FDDRules& Rules = FDDRules::Get();
	const int32 Chance = Rules.TrapResistChancePct(FDDRules::Mod(Character->Stats.Dex));
	if (!FDDRules::Percent(Rng, Chance))
	{
		return false;
	}

	Say(TEXT("resisted"), NoBlanks());
	if (!TrapXpDoneToday(*Character, TrapId, Game.Day))
	{
		AwardEvent(CharacterId, FName(TEXT("trap_avoided")));
		AddDeed(*Character, FString::Printf(TEXT("trapxp:%s"), *TrapId), 1);
		MarkChanged(true);
	}
	LogEvent(TEXT("trap"), FString::Printf(TEXT("character=%s trap=%s result=resisted"), *CharacterId, *TrapId));
	return true;
}

// T008: each trap kind names its own effect in the sprung log row. Only the gust puts out the torch.
static FString TrapEffectText(const FString& GustEffect, FName Type, bool bResisted)
{
	if (Type == FName(TEXT("pit")))
	{
		return bResisted ? TEXT("pit: hero catches the edge, no fall, no harm") : TEXT("pit: floor drops out, view dips, hero climbs out");
	}
	if (Type == FName(TEXT("dart_volley")))
	{
		return TEXT("dart_volley: two darts from the wall, each with its own resist roll");
	}
	return bResisted ? TEXT("gust: wind blows, torch stays lit") : GustEffect;
}

void UDDGameStore::SpringTrap(const FString& CharacterId, const FString& TrapId, bool bResisted)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!Character || Character->bDead || !TrapSpotOf(TrapId))
	{
		return;
	}
	if (Game.TrapsSprung.Contains(TrapId) || Game.TrapsDisarmed.Contains(TrapId))
	{
		return;
	}

	const FDDTuning& Tuning = FDDRules::Get().Tuning();
	const FDDTrapSpot* Spot = TrapSpotOf(TrapId);
	Game.TrapsSprung.Add(TrapId);

	// T008: per-kind damage from traps.json (rolls x sides). No rolls = flat gust damage from rules.json.
	int32 Damage = Tuning.TrapFailDamage;
	int32 LandedHits = 0; // T008 afflictions: darts that hit (poison is rolled per landed dart below)
	if (Spot && Spot->DamageRolls > 0 && Spot->DamageSides > 0)
	{
		Damage = 0;
		const int32 ResistPct = FDDRules::Get().TrapResistChancePct(FDDRules::Mod(Character->Stats.Dex));
		for (int32 Hit = 0; Hit < Spot->DamageRolls; ++Hit)
		{
			// Dart-style traps: each hit gets its own resist roll; a resisted hit does no damage.
			if (Spot->bResistEachHit && FDDRules::Percent(Rng, ResistPct))
			{
				continue;
			}
			++LandedHits;
			Damage += FDDRules::Roll(Rng, 1, Spot->DamageSides);
		}
	}
	// T008: a pit the hero resisted (caught the edge): no fall, no harm.
	if (bResisted && Spot && Spot->Type == FName(TEXT("pit")))
	{
		Damage = 0;
	}
	if (Damage > 0)
	{
		DamageCharacter(CharacterId, Damage);
	}
	// T008 afflictions (design/afflictions.md): a dart that hits and does damage may poison (per dart, Constitution roll);
	// a pit stuns whenever the hero falls and was not resisted (no Constitution roll, failed disarm included).
	const FDDCharacter* AfterTrap = FindCharacterConst(CharacterId);
	if (Spot && AfterTrap && !AfterTrap->bDead && Spot->AfflictKind != NAME_None)
	{
		if (Spot->bAfflictPerHit)
		{
			const int32 PoisonChance = AfflictChancePct(CharacterId, Spot->AfflictBasePct, Spot->AfflictMinPct, Spot->AfflictMaxPct, Spot->bAfflictNoConRoll);
			for (int32 Hit = 0; Hit < LandedHits; ++Hit)
			{
				RollAffliction(CharacterId, Spot->AfflictKind, FName(*TrapId), PoisonChance, Spot->AfflictSeconds);
			}
		}
		else if (!bResisted)
		{
			const int32 StunChance = AfflictChancePct(CharacterId, Spot->AfflictBasePct, Spot->AfflictMinPct, Spot->AfflictMaxPct, Spot->bAfflictNoConRoll);
			RollAffliction(CharacterId, Spot->AfflictKind, FName(*TrapId), StunChance, Spot->AfflictSeconds);
		}
	}
	// T008 sw-small-gaps: a hero the trap killed earns no trap_triggered XP.
	const FDDCharacter* AfterHit = FindCharacter(CharacterId);
	if (AfterHit && !AfterHit->bDead)
	{
		AwardEvent(CharacterId, FName(TEXT("trap_triggered")));
	}
	if (!bTrapLineQuiet)
	{
		Say(TrapLineKey(TEXT("trap_sprung"), Spot ? Spot->Type : NAME_None), NoBlanks());
	}
	MarkChanged(true);
	OnChanged.Broadcast();
	LogEvent(TEXT("trap"), FString::Printf(TEXT("character=%s trap=%s result=sprung damage=%d effect=%s"), *CharacterId, *TrapId, Damage, *TrapEffectText(Tuning.TrapEffect, Spot->Type, bResisted)));
}

bool UDDGameStore::IsTrapSprung(const FString& TrapId) const
{
	return Game.TrapsSprung.Contains(TrapId);
}

bool UDDGameStore::IsTrapDisarmed(const FString& TrapId) const
{
	return Game.TrapsDisarmed.Contains(TrapId);
}

// Monsters: a dead group is kept at its spot until the daily respawn roll brings it back.
void UDDGameStore::MarkMonsterDead(FName SpotId, FName MonsterId, FVector Position, FName Area)
{
	if (SpotId.IsNone() || IsMonsterDead(SpotId))
	{
		return;
	}

	FDDDeadMonster Dead;
	Dead.SpotId = SpotId;
	Dead.MonsterId = MonsterId;
	Dead.Position = Position;
	Dead.DiedDay = Game.Day;
	Dead.Area = Area;
	Game.DeadMonsters.Add(Dead);

	MarkChanged(false);
	OnChanged.Broadcast();
	LogEvent(TEXT("kill"), FString::Printf(TEXT("spot=%s monster=%s day=%d"), *SpotId.ToString(), *MonsterId.ToString(), Game.Day));
}

bool UDDGameStore::IsMonsterDead(FName SpotId) const
{
	for (const FDDDeadMonster& Dead : Game.DeadMonsters)
	{
		if (Dead.SpotId == SpotId)
		{
			return true;
		}
	}
	return false;
}

// Ground: loot dropped at a spot waits there until someone picks it up.
void UDDGameStore::DropOnGround(FName SpotId, FVector Position, const FDDItemStack& Item, int32 Gold, FString& OutGroundId)
{
	OutGroundId.Empty();
	const bool bHasItem = !Item.IsEmpty();
	if (SpotId.IsNone() || (!bHasItem && Gold <= 0))
	{
		return;
	}

	FDDGroundItem Pile;
	Pile.Id = FString::Printf(TEXT("g%d"), Game.NextGroundNumber);
	Game.NextGroundNumber += 1;
	Pile.SpotId = SpotId;
	Pile.Position = Position;
	Pile.Item = Item;
	Pile.Gold = FMath::Max(0, Gold);
	Game.Ground.Add(Pile);
	OutGroundId = Pile.Id;

	MarkChanged(true);
	OnChanged.Broadcast();
	LogEvent(TEXT("drop"), FString::Printf(TEXT("spot=%s ground=%s gold=%d item=%s"), *SpotId.ToString(), *Pile.Id, Pile.Gold, *Item.Id.ToString()));
}

bool UDDGameStore::PickUpGround(const FString& CharacterId, const FString& GroundId)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!Character || Character->bDead)
	{
		return false;
	}

	int32 PileIndex = INDEX_NONE;
	for (int32 Index = 0; Index < Game.Ground.Num(); ++Index)
	{
		if (Game.Ground[Index].Id == GroundId)
		{
			PileIndex = Index;
			break;
		}
	}
	if (PileIndex == INDEX_NONE)
	{
		return false;
	}

	// Copy the pile: the array changes below.
	const FDDGroundItem Pile = Game.Ground[PileIndex];
	FDDRules& Rules = FDDRules::Get();
	const bool bHasItem = !Pile.Item.IsEmpty();
	if (bHasItem && !Rules.CanAddToPack(Character->Pack, Pile.Item.Id, Pile.Item.Count))
	{
		// The pile stays where it lies.
		Say(TEXT("shop_pack_full"), NoBlanks());
		return false;
	}

	if (bHasItem)
	{
		if (Rules.IsTorch(Pile.Item.Id))
		{
			// Torches keep their burn time: PutInPack would drop Seconds.
			Character->Pack.Add(Pile.Item);
		}
		else
		{
			PutInPack(*Character, Pile.Item.Id, Pile.Item.Count);
		}
	}
	Character->Gold += Pile.Gold;
	Game.Ground.RemoveAt(PileIndex);

	MarkChanged(true);
	OnChanged.Broadcast();
	LogEvent(TEXT("pickup"), FString::Printf(TEXT("character=%s ground=%s gold=%d item=%s"), *CharacterId, *GroundId, Pile.Gold, *Pile.Item.Id.ToString()));

	if (bHasItem)
	{
		TMap<FString, FString> Blanks = NoBlanks();
		Blanks.Add(TEXT("item"), ItemNameOf(Pile.Item.Id));
		Say(TEXT("found_something"), Blanks);
	}
	return true;
}

TArray<FDDGroundItem> UDDGameStore::GroundAll() const
{
	return Game.Ground;
}

TArray<FDDGroundItem> UDDGameStore::GroundAt(FName SpotId) const
{
	TArray<FDDGroundItem> Piles;
	for (const FDDGroundItem& Pile : Game.Ground)
	{
		if (Pile.SpotId == SpotId)
		{
			Piles.Add(Pile);
		}
	}
	return Piles;
}

// ---- Private helpers ----

FDDBody* UDDGameStore::FindBody(const FString& CharacterId)
{
	for (FDDBody& Body : Game.Bodies)
	{
		if (Body.CharacterId == CharacterId)
		{
			return &Body;
		}
	}
	return nullptr;
}

// Sets a stock line's quantity and price; adds the line when the shop has never carried it.
void UDDGameStore::SetStock(FName ItemId, int32 Qty, int32 Price)
{
	if (FDDStockLine* Line = StockLineOf(Game.Stock, ItemId))
	{
		Line->Qty = Qty;
		Line->Price = Price;
		return;
	}

	FDDStockLine Line;
	Line.Id = ItemId;
	Line.Qty = Qty;
	Line.Price = Price;
	Game.Stock.Add(Line);
}
