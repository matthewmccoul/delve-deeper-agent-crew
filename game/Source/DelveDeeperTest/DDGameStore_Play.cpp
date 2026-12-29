// T007 sw-core (PROPOSAL, not yet compiled: Unreal missing).
// UDDGameStore, part "play": the characters, items and gold, stats, XP and levels, combat results (the monster kill
// included), and the private helpers for them. The other parts are DDGameStore.cpp and DDGameStore_World.cpp.
// Every roll and number comes from FDDRules::Get() with the store's Rng. Names: work/T007/design/api.md.
#include "DDGameStore.h"
#include "DDRules.h"
#include "DDGodsAct.h"
#include "DDWatchers.h"
#include "GameFramework/Pawn.h"           // T008 sw-drop-feet: DropItem reads the live pawn
#include "Kismet/GameplayStatics.h"

// ---------------------------------------------------------------------------------------------
// File-local helpers
// ---------------------------------------------------------------------------------------------

namespace
{
	// Town: the adventurers' hall (town_layout.json: pos -3000, 2600; its door is 600 out along yaw 270, so at x -2400).
	// A new character stands just outside that door, facing the hall (yaw 180). Not a named spot in the data yet: see ISSUES.
	// T007: a character carries three torches in all, the one lit in the Weapon slot included (the rule in UDDTorchBag::MaxCarried).
	const FName TorchStackId(TEXT("torch_dark"));
	constexpr int32 TorchCarryLimit = 3;
	const TCHAR* const HallSpotId = TEXT("adventurers_hall");
	const FVector HallFrontPosition(-2200.f, 2600.f, 0.f);
	const float HallFrontYaw = 180.f;

	// The item of a stack, or null for an empty stack or an unknown id.
	const FDDItem* ItemOf(const FDDItemStack& Stack)
	{
		if (Stack.IsEmpty()) return nullptr;
		return FDDRules::Get().FindItem(Stack.Id);
	}

	// The stat modifier of a stat key (str, dex, ...); 0 for no key.
	int32 StatModOf(const FDDCharacter& Character, FName StatKey)
	{
		if (StatKey.IsNone()) return 0;
		// T008: a god's stat_bonus (watchers.json boost_stat, +1/-1) is added to the modifier.
	return FDDRules::Mod(Character.Stats.Get(StatKey)) + DDWatchers::StatBonusFor(Character, StatKey);
	}

	// The highest value any of the character's classes gives in a class table, at each class's own level (table index 0 = level 1).
	int32 BestClassValue(const FDDCharacter& Character, const TArray<int32> FDDClass::* Table)
	{
		const FDDRules& R = FDDRules::Get();
		int32 Best = 0;
		for (const FDDClassProgress& Progress : Character.Classes)
		{
			const FDDClass* Cls = R.FindClass(Progress.ClassId);
			if (!Cls) continue;
			const TArray<int32>& Values = Cls->*Table;
			if (Values.Num() == 0) continue;
			const int32 Index = FMath::Clamp(Progress.Level - 1, 0, Values.Num() - 1);
			Best = FMath::Max(Best, Values[Index]);
		}
		return Best;
	}

	// The worn stack of an equipment slot, or null for a slot that is not equipment.
	FDDItemStack* SlotOf(FDDCharacter& Character, EDDSlot Slot)
	{
		switch (Slot)
		{
		case EDDSlot::Weapon: return &Character.Equipment.Weapon;
		case EDDSlot::Shield: return &Character.Equipment.Shield;
		case EDDSlot::Helmet: return &Character.Equipment.Helmet;
		case EDDSlot::Armor:  return &Character.Equipment.Armor;
		default: return nullptr;
		}
	}

	// Puts one stack back in the pack, keeping torch seconds (torches never stack). False, with the pack unchanged, when it does not fit.
	bool StackBack(FDDCharacter& Character, const FDDItemStack& Stack, const FDDRules& R)
	{
		if (Stack.IsEmpty()) return true;
		if (R.IsTorch(Stack.Id))
		{
			if (!R.CanAddToPack(Character.Pack, Stack.Id, 1)) return false;
			FDDItemStack One = Stack;
			One.Count = 1;
			Character.Pack.Add(One);
			return true;
		}
		if (!R.CanAddToPack(Character.Pack, Stack.Id, Stack.Count)) return false;
		const int32 StackMax = R.Tuning().PackStackMax;
		int32 Left = Stack.Count;
		for (FDDItemStack& Existing : Character.Pack)
		{
			if (Left <= 0) break;
			if (Existing.Id == Stack.Id && Existing.Count < StackMax)
			{
				const int32 Put = FMath::Min(StackMax - Existing.Count, Left);
				Existing.Count += Put;
				Left -= Put;
			}
		}
		while (Left > 0)
		{
			FDDItemStack NewStack;
			NewStack.Id = Stack.Id;
			NewStack.Count = FMath::Min(StackMax, Left);
			Left -= NewStack.Count;
			Character.Pack.Add(NewStack);
		}
		return true;
	}
}

// ---------------------------------------------------------------------------------------------
// Private lookups
// ---------------------------------------------------------------------------------------------

FDDCharacter* UDDGameStore::FindCharacter(const FString& CharacterId)
{
	if (!bHasGame) return nullptr;
	for (FDDCharacter& Character : Game.Characters)
	{
		if (Character.Id == CharacterId) return &Character;
	}
	return nullptr;
}

const FDDCharacter* UDDGameStore::FindCharacterConst(const FString& CharacterId) const
{
	if (!bHasGame) return nullptr;
	for (const FDDCharacter& Character : Game.Characters)
	{
		if (Character.Id == CharacterId) return &Character;
	}
	return nullptr;
}

int32 UDDGameStore::ActiveCharismaMod()
{
	const FDDCharacter* Active = ActiveCharacter();
	return Active ? StatModOf(*Active, FName(TEXT("cha"))) : 0;
}

FDDCharacter* UDDGameStore::ActiveCharacter()
{
	if (!bHasGame) return nullptr;
	return FindCharacter(Game.ActiveCharacterId);
}

// ---------------------------------------------------------------------------------------------
// Characters
// ---------------------------------------------------------------------------------------------

bool UDDGameStore::NewCharacter(const FString& Name, FName Gender, const FDDAppearance& Looks, EDDAlign Alignment, FName ClassId, FDDStats Stats, FName RaceId, FString& OutCharacterId)
{
	OutCharacterId.Empty();
	// T008 first start: no game yet is fine. The game is made below, only after the form is accepted.

	const FDDRules& R = FDDRules::Get();
	const FString CleanName = Name.TrimStartAndEnd();
	if (CleanName.IsEmpty()) return false;
	// Gender is m, f or o; every gender may take either body and any face, hair, beard or clothes that have files for that body.
	if (Gender != FName(TEXT("m")) && Gender != FName(TEXT("f")) && Gender != FName(TEXT("o"))) return false;

	const FDDClass* Cls = R.FindClass(ClassId);
	if (!Cls) return false;

	// Every part must be a looks.json entry of the right kind, with files for the chosen body; colour places must be in their lists.
	const FName Body = Looks.Body;
	auto PartFits = [&R, Body](FName Id, const TCHAR* Part)
	{
		const FDDLook* Look = R.FindLook(Id);
		return Look != nullptr && Look->Part == FName(Part) && R.LookFits(Id, Body);
	};
	if (!PartFits(Body, TEXT("body"))) return false;
	if (!PartFits(Looks.Face, TEXT("face"))) return false;
	if (!PartFits(Looks.Hair, TEXT("hair"))) return false;
	if (!PartFits(Looks.Clothes, TEXT("cloth"))) return false;
	if (Looks.Beard != NAME_None && !PartFits(Looks.Beard, TEXT("beard"))) return false;
	if (Looks.SkinTone < 0 || Looks.SkinTone >= R.SkinTones().Num()) return false;
	if (Looks.HairColour < 0 || Looks.HairColour >= R.HairColours().Num()) return false;
	if (Looks.ClothColour < 0 || Looks.ClothColour >= R.ClothColours().Num()) return false;

	// Point-buy within the chosen race's start range, the race must allow the class, and the class requirement with the alignment.
	int32 Spent = 0;
	if (!R.PointBuyLegal(Stats, RaceId, Spent)) return false;
	if (!R.RaceTakesClass(RaceId, ClassId)) return false;
	if (!R.CanTakeClass(ClassId, Stats, Alignment)) return false;

	// T008 first start: the form is accepted and there is no game yet, so make one first, the same way the New Game button does.
	// A refused form returns above and leaves nothing behind.
	if (!bHasGame)
	{
		FString NewGameId;
		if (!NewGame(FString::Printf(TEXT("Game %d"), ListGames().Num() + 1), NewGameId))
		{
			return false;
		}
	}

	FDDCharacter Character;
	Character.Id = FString::Printf(TEXT("c%d"), Game.NextCharacterNumber);
	Game.NextCharacterNumber++;
	Character.Name = CleanName;
	Character.Gender = Gender;
	Character.Looks = Looks;
	Character.Race = R.FindRace(RaceId) ? RaceId : FName(TEXT("human"));
	Character.Alignment = Alignment;
	Character.Stats = Stats;
	Character.SkillPoints = 0;
	Character.CreatedDay = Game.Day;

	FDDClassProgress Progress;
	Progress.ClassId = ClassId;
	Progress.Xp = 0;
	Progress.Level = 1;
	Character.Classes.Add(Progress);
	Character.SelectedClass = ClassId;
	if (Cls->StartSpell != NAME_None) Character.Spells.AddUnique(Cls->StartSpell);

	Character.Equipment = R.StartGear(ClassId);
	Character.Pack = R.StartPack();
	Character.Gold = R.Tuning().StartGold;

	Character.HitPoints = MaxHpOf(Character);
	Character.Mana = MaxManaOf(Character);

	Character.Place = EDDPlace::Town;
	Character.SpotId = FName(HallSpotId);
	Character.Position = HallFrontPosition;
	Character.Yaw = HallFrontYaw;

	Game.Characters.Add(Character);
	Game.ActiveCharacterId = Character.Id;
	OutCharacterId = Character.Id;

	MarkChanged(true);
	OnChanged.Broadcast();
	return true;
}

bool UDDGameStore::SwitchCharacter(const FString& CharacterId)
{
	const FDDCharacter* Character = FindCharacterConst(CharacterId);
	if (!Character || Character->bDead || Character->bPermanentlyDead) return false;
	Game.ActiveCharacterId = CharacterId;
	MarkChanged(true);
	OnChanged.Broadcast();
	return true;
}

FString UDDGameStore::GetActiveCharacterId() const
{
	if (!bHasGame) return FString();
	return Game.ActiveCharacterId;
}

// T008 day: the active hero is dead until Wait or Switch makes someone else (or this hero, once revived) active.
bool UDDGameStore::ActiveHeroIsDown() const
{
	if (!bHasGame) return false;
	const FDDCharacter* Hero = FindCharacterConst(Game.ActiveCharacterId);
	return Hero && Hero->bDead;
}

bool UDDGameStore::GetCharacter(const FString& CharacterId, FDDCharacter& OutCharacter) const
{
	const FDDCharacter* Character = FindCharacterConst(CharacterId);
	if (!Character) return false;
	OutCharacter = *Character;
	return true;
}

TArray<FDDCharacter> UDDGameStore::GetCharacters() const
{
	TArray<FDDCharacter> Copy;
	if (bHasGame) Copy = Game.Characters;
	return Copy;
}

bool UDDGameStore::MoveCharacter(const FString& CharacterId, EDDPlace Place, FName SpotId, FVector Position, float Yaw)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!Character) return false;
	Character->Place = Place;
	Character->SpotId = SpotId;
	Character->Position = Position;
	Character->Yaw = Yaw;
	MarkChanged(false);
	OnChanged.Broadcast();
	return true;
}

bool UDDGameStore::SetSelectedClass(const FString& CharacterId, FName ClassId)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!Character) return false;
	bool bHasClass = false;
	for (const FDDClassProgress& Progress : Character->Classes)
	{
		if (Progress.ClassId == ClassId) bHasClass = true;
	}
	if (!bHasClass) return false;
	Character->SelectedClass = ClassId;
	MarkChanged(false);
	OnChanged.Broadcast();
	return true;
}

// Adds a class the character does not hold yet: same race and requirement checks as creation; starts at level 1, 0 XP.
bool UDDGameStore::AddClass(const FString& CharacterId, FName ClassId)
{
	if (!bHasGame) return false;
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!Character) return false;
	const FDDRules& R = FDDRules::Get();
	const FDDClass* Cls = R.FindClass(ClassId);
	if (!Cls) return false;
	for (const FDDClassProgress& Progress : Character->Classes)
	{
		if (Progress.ClassId == ClassId) return false;
	}
	if (!R.RaceTakesClass(Character->Race, ClassId)) return false;
	if (!R.CanTakeClass(ClassId, Character->Stats, Character->Alignment)) return false;

	FDDClassProgress Progress;
	Progress.ClassId = ClassId;
	Progress.Xp = 0;
	Progress.Level = 1;
	Character->Classes.Add(Progress);
	if (Cls->StartSpell != NAME_None) Character->Spells.AddUnique(Cls->StartSpell);
	MarkChanged(false);
	OnChanged.Broadcast();
	return true;
}

bool UDDGameStore::ProficientInAnyClass(const FDDCharacter& Character, FName ItemId) const
{
	const FDDRules& R = FDDRules::Get();
	for (const FDDClassProgress& Progress : Character.Classes)
	{
		if (R.IsProficient(Progress.ClassId, ItemId)) return true;
	}
	return false;
}

// ---------------------------------------------------------------------------------------------
// Items and gold
// ---------------------------------------------------------------------------------------------

// Takes one item out of a pack stack (the stack goes when it empties).
static void TakeOne(TArray<FDDItemStack>& Pack, int32 Index)
{
	if (!Pack.IsValidIndex(Index)) return;
	if (Pack[Index].Count > 1)
	{
		Pack[Index].Count--;
	}
	else
	{
		Pack.RemoveAt(Index);
	}
}

bool UDDGameStore::AddItem(const FString& CharacterId, FName ItemId, int32 Count)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!Character || Count <= 0) return false;
	if (ItemId == TorchStackId)
	{
		// The torch in the Weapon slot is one of the three; it is counted here as the pack is.
		int32 Carried = Character->Equipment.Weapon.Id == TorchStackId ? 1 : 0;
		for (const FDDItemStack& Stack : Character->Pack)
		{
			if (Stack.Id == TorchStackId) Carried += Stack.Count;
		}
		if (Carried + Count > TorchCarryLimit) return false;
	}
	if (!PutInPack(*Character, ItemId, Count)) return false;
	MarkChanged(false);
	OnChanged.Broadcast();
	return true;
}

bool UDDGameStore::RemoveItem(const FString& CharacterId, FName ItemId, int32 Count)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!Character || Count <= 0) return false;

	int32 Have = 0;
	for (const FDDItemStack& Stack : Character->Pack)
	{
		if (Stack.Id == ItemId) Have += Stack.Count;
	}
	if (Have < Count) return false;

	int32 Left = Count;
	int32 Index = 0;
	while (Index < Character->Pack.Num() && Left > 0)
	{
		FDDItemStack& Stack = Character->Pack[Index];
		if (Stack.Id == ItemId)
		{
			const int32 Take = FMath::Min(Stack.Count, Left);
			Stack.Count -= Take;
			Left -= Take;
			if (Stack.Count <= 0)
			{
				Character->Pack.RemoveAt(Index);
				continue;
			}
		}
		++Index;
	}

	MarkChanged(false);
	OnChanged.Broadcast();
	return true;
}

bool UDDGameStore::EquipItem(const FString& CharacterId, int32 PackIndex)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!Character || !Character->Pack.IsValidIndex(PackIndex)) return false;

	const FDDRules& R = FDDRules::Get();
	const FDDItemStack Stack = Character->Pack[PackIndex];
	const FDDItem* Item = ItemOf(Stack);
	if (!Item) return false;

	// The slot: a torch is held in the weapon hand; other gear goes to its own slot; consumables cannot be worn.
	EDDSlot Target = EDDSlot::None;
	if (R.IsTorch(Stack.Id))
	{
		Target = EDDSlot::Weapon;
	}
	else if (Item->Slot == EDDSlot::Weapon || Item->Slot == EDDSlot::Shield || Item->Slot == EDDSlot::Helmet || Item->Slot == EDDSlot::Armor)
	{
		Target = Item->Slot;
	}
	if (Target == EDDSlot::None) return false;

	// Proficiency and the one class that may hold it. Torches need neither (see ISSUES).
	if (!R.IsTorch(Stack.Id))
	{
		// Any held class may be proficient; a Needs class must be one the character holds (GDD: best value over all classes).
		if (!ProficientInAnyClass(*Character, Stack.Id)) return false;
		bool bNeedsHeld = Item->Needs.IsNone();
		for (const FDDClassProgress& Progress : Character->Classes)
		{
			if (Progress.ClassId == Item->Needs) bNeedsHeld = true;
		}
		if (!bNeedsHeld) return false;
	}

	// Build the change on a copy: the worn item leaves the pack, the old one goes back in; nothing changes if the old one does not fit.
	FDDCharacter Trial = *Character;
	TakeOne(Trial.Pack, PackIndex);

	FDDItemStack* SlotPtr = SlotOf(Trial, Target);
	if (!SlotPtr) return false;
	const FDDItemStack Old = *SlotPtr;
	*SlotPtr = FDDItemStack();
	if (!StackBack(Trial, Old, R)) return false;

	FDDItemStack Worn = Stack;
	Worn.Count = 1;
	*SlotPtr = Worn;

	Trial.HitPoints = FMath::Min(Trial.HitPoints, MaxHpOf(Trial));
	Trial.Mana = FMath::Min(Trial.Mana, MaxManaOf(Trial));
	*Character = Trial;

	LogEvent(TEXT("equip"), FString::Printf(TEXT("%s equipped %s"), *Character->Name, *Stack.Id.ToString()));
	MarkChanged(true);
	OnChanged.Broadcast();
	return true;
}

bool UDDGameStore::UnequipItem(const FString& CharacterId, EDDSlot Slot)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!Character) return false;
	const FDDRules& R = FDDRules::Get();

	FDDCharacter Trial = *Character;
	FDDItemStack* SlotPtr = SlotOf(Trial, Slot);
	if (!SlotPtr || SlotPtr->IsEmpty()) return false;

	const FDDItemStack Worn = *SlotPtr;
	*SlotPtr = FDDItemStack();
	if (!StackBack(Trial, Worn, R)) return false;

	Trial.HitPoints = FMath::Min(Trial.HitPoints, MaxHpOf(Trial));
	Trial.Mana = FMath::Min(Trial.Mana, MaxManaOf(Trial));
	*Character = Trial;

	LogEvent(TEXT("unequip"), FString::Printf(TEXT("%s took off %s"), *Character->Name, *Worn.Id.ToString()));
	MarkChanged(true);
	OnChanged.Broadcast();
	return true;
}

bool UDDGameStore::UseItem(const FString& CharacterId, int32 PackIndex)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	// T008 fight-view: a dead character uses nothing.
	if (!Character || Character->bDead || !Character->Pack.IsValidIndex(PackIndex)) return false;

	const FDDRules& R = FDDRules::Get();
	const FDDItemStack Stack = Character->Pack[PackIndex];
	const FDDItem* Item = ItemOf(Stack);
	if (!Item || Item->Slot != EDDSlot::Consumable) return false;

	// Keys are used on doors, not here.
	if (Item->Effect == FName(TEXT("heal")))
	{
		HealCharacter(CharacterId, Item->Amount);
	}
	else if (Item->Effect == FName(TEXT("mana")))
	{
		RestoreMana(CharacterId, Item->Amount);
	}
	else
	{
		return false;
	}

	// The effect may have changed the character; find it again and take one item.
	Character = FindCharacter(CharacterId);
	if (!Character) return false;
	TakeOne(Character->Pack, PackIndex);

	LogEvent(TEXT("use"), FString::Printf(TEXT("%s used %s"), *Character->Name, *Stack.Id.ToString()));
	MarkChanged(false);
	OnChanged.Broadcast();
	return true;
}

bool UDDGameStore::AddGold(const FString& CharacterId, int32 Amount)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!Character) return false;
	if (Character->Gold + Amount < 0) return false;
	Character->Gold += Amount;
	MarkChanged(true);
	OnChanged.Broadcast();
	return true;
}

// T007 seer: keep the last three readings on the character, shown when the seer is talked to again.
void UDDGameStore::AddSeerHint(const FString& CharacterId, const FString& Line)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!Character) return;
	Character->SeerHints.Add(Line);
	while (Character->SeerHints.Num() > 3)
	{
		Character->SeerHints.RemoveAt(0);
	}
	MarkChanged(true);
}

// T007 seer: one paid reading per hero per day (the deed's LastDay is the game day).
void UDDGameStore::MarkSeerRead(const FString& CharacterId)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!Character) return;
	AddDeed(*Character, TEXT("seer_read"), 1);
	MarkChanged(true);
}

// Puts items in the character's pack on a copy: nothing changes unless all of them fit.
bool UDDGameStore::PutInPack(FDDCharacter& Character, FName ItemId, int32 Count)
{
	const FDDRules& R = FDDRules::Get();
	const FDDItem* Item = R.FindItem(ItemId);
	if (!Item || Count <= 0) return false;

	FDDCharacter Trial = Character;
	FDDItemStack Stack;
	Stack.Id = ItemId;
	if (R.IsTorch(ItemId))
	{
		// Torches never stack: one stack per torch, each with full seconds.
		Stack.Count = 1;
		Stack.Seconds = Item->TorchSeconds > 0.f ? Item->TorchSeconds : R.Tuning().TorchSeconds;
		for (int32 i = 0; i < Count; ++i)
		{
			if (!StackBack(Trial, Stack, R)) return false;
		}
	}
	else
	{
		Stack.Count = Count;
		if (!StackBack(Trial, Stack, R)) return false;
	}

	Character.Pack = Trial.Pack;
	return true;
}

// ---- Stats, XP and levels: private helpers ----

// The entry for the selected class, or null when the character has none.
FDDClassProgress* UDDGameStore::SelectedProgress(FDDCharacter& Character)
{
	for (FDDClassProgress& Progress : Character.Classes)
	{
		if (Progress.ClassId == Character.SelectedClass)
		{
			return &Progress;
		}
	}
	return nullptr;
}

// The level of the selected class; 1 when the character has no entry for it.
int32 UDDGameStore::SelectedLevel(const FDDCharacter& Character) const
{
	for (const FDDClassProgress& Progress : Character.Classes)
	{
		if (Progress.ClassId == Character.SelectedClass)
		{
			return Progress.Level;
		}
	}
	return 1;
}

// The highest level any of the character's held classes has (1 when none). The GDD's "highest value any of their
// classes provides at its current level", for formulas that take the hero's level (notice, negotiation, ambush).
int32 UDDGameStore::BestHeldLevel(const FDDCharacter& Character) const
{
	int32 Best = 1;
	for (const FDDClassProgress& Progress : Character.Classes)
	{
		Best = FMath::Max(Best, Progress.Level);
	}
	return Best;
}

// Maximum hit points: the highest value any of the character's classes gives at its own level, plus CON.
int32 UDDGameStore::MaxHpOf(const FDDCharacter& Character) const
{
	const FDDRules& R = FDDRules::Get();
	const int32 ConMod = StatModOf(Character, FName(TEXT("con")));
	int32 Best = 1;
	for (const FDDClassProgress& Progress : Character.Classes)
	{
		Best = FMath::Max(Best, R.MaxHitPoints(Progress.ClassId, Progress.Level, ConMod));
	}
	return Best;
}

// Maximum mana: the highest value any of the character's classes gives at its own level, plus that class's mana stat.
int32 UDDGameStore::MaxManaOf(const FDDCharacter& Character) const
{
	const FDDRules& R = FDDRules::Get();
	int32 Best = 0;
	for (const FDDClassProgress& Progress : Character.Classes)
	{
		const FDDClass* Class = R.FindClass(Progress.ClassId);
		const FName ManaStat = Class ? Class->MpStat : FName();
		Best = FMath::Max(Best, R.MaxMana(Progress.ClassId, Progress.Level, StatModOf(Character, ManaStat)));
	}
	return Best;
}

// Armour from helmet and body armour; a shield adds block, not armour.
int32 UDDGameStore::ArmourOf(const FDDCharacter& Character) const
{
	const FDDItem* Helmet = ItemOf(Character.Equipment.Helmet);
	const FDDItem* Body = ItemOf(Character.Equipment.Armor);
	return FDDRules::ArmorTotal(Helmet ? Helmet->Armor : 0, Body ? Body->Armor : 0);
}

// Shield block percent from the equipped shield; 0 with no shield.
int32 UDDGameStore::BlockOf(const FDDCharacter& Character) const
{
	const FDDItem* Shield = ItemOf(Character.Equipment.Shield);
	return Shield ? Shield->Block : 0;
}

// Adds to a deed counter (for example "kill:<MonsterId>"), stamped with the current day.
// T008: one record per (deed, area). A kill deed also keeps Pending kills for the next day advance (the suppression cuts).
void UDDGameStore::AddDeed(FDDCharacter& Character, const FString& DeedId, int32 Count, FName Area)
{
	if (Count <= 0 || DeedId.IsEmpty()) return;
	const FName Id(*DeedId);
	const bool bKill = DeedId.StartsWith(TEXT("kill:"));
	for (FDDDeed& Deed : Character.Deeds)
	{
		if (Deed.Id == Id && Deed.Area == Area)
		{
			Deed.Count += Count;
			Deed.LastDay = Game.Day;
			if (bKill) Deed.Pending += Count;
			return;
		}
	}
	FDDDeed NewDeed;
	NewDeed.Id = Id;
	NewDeed.Count = Count;
	NewDeed.LastDay = Game.Day;
	NewDeed.Area = Area;
	NewDeed.Pending = bKill ? Count : 0;
	Character.Deeds.Add(NewDeed);
}

// Applies the pending levels of the selected class (a rest calls this): one skill point per level, up to the table's maximum.
void UDDGameStore::ApplyPendingLevels(FDDCharacter& Character)
{
	FDDClassProgress* Progress = SelectedProgress(Character);
	if (!Progress) return;

	const FDDRules& R = FDDRules::Get();
	const int32 Pending = R.PendingLevels(Progress->Xp, Progress->Level);
	const int32 LevelBefore = Progress->Level;
	for (int32 i = 0; i < Pending && Progress->Level < R.Tuning().MaxLevel; ++i)
	{
		Progress->Level += 1;
		Character.SkillPoints += R.Tuning().SkillPointsPerLevel;
		LogEvent(TEXT("level"), FString::Printf(TEXT("%s %s level=%d"), *Character.Name, *Progress->ClassId.ToString(), Progress->Level));
		OnLevelled.Broadcast(Character.Id, Progress->ClassId, Progress->Level);
	}

	// Spells this class learns at the new level or below (spells.json "learn") are added once each, with a message.
	if (Progress->Level > LevelBefore)
	{
		bool bLearned = false;
		for (const TPair<FName, FDDSpell>& Pair : R.SpellMap())
		{
			for (const FDDLearn& Learn : Pair.Value.Learn)
			{
				if (Learn.ClassId != Progress->ClassId || Learn.Level > Progress->Level) continue;
				if (!Character.Spells.Contains(Pair.Key))
				{
					Character.Spells.Add(Pair.Key);
					bLearned = true;
					LogEvent(TEXT("spell"), FString::Printf(TEXT("%s %s level=%d"), *Character.Name, *Pair.Key.ToString(), Progress->Level));
					TMap<FString, FString> Blanks;
					Blanks.Add(TEXT("spell"), R.Word(FName(*(TEXT("spells.") + Pair.Key.ToString() + TEXT(".name")))));
					Say(FName(TEXT("spell_learned")), Blanks);
				}
				break;
			}
		}
		if (bLearned) MarkChanged(true);
	}
}

// Spends one skill point on a stat key, up to the final maximum of the character's race.
bool UDDGameStore::SpendSkillPoint(const FString& CharacterId, FName StatKey)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!bHasGame || !Character || Character->SkillPoints <= 0) return false;

	const FDDTuning& T = FDDRules::Get().Tuning();
	if (!T.StatKeys.Contains(StatKey)) return false;

	const int32 Current = Character->Stats.Get(StatKey);
	if (Current >= FDDRules::Get().Race(Character->Race).FinalMax) return false;

	Character->Stats.Set(StatKey, Current + 1);
	Character->SkillPoints -= 1;
	// A stat rise only raises the maximums; the clamp keeps the rule that hit points and mana never sit above their maximum.
	Character->HitPoints = FMath::Min(Character->HitPoints, MaxHpOf(*Character));
	Character->Mana = FMath::Min(Character->Mana, MaxManaOf(*Character));

	LogEvent(TEXT("skill"), FString::Printf(TEXT("%s %s %d"), *Character->Name, *StatKey.ToString(), Current + 1));
	MarkChanged(false);
	OnChanged.Broadcast();
	return true;
}

// Adds XP to the selected class, cut at its cap. Returns the XP actually granted.
int32 UDDGameStore::AddXp(const FString& CharacterId, int32 Amount)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!bHasGame || !Character || Amount <= 0) return 0;

	FDDClassProgress* Progress = SelectedProgress(*Character);
	if (!Progress) return 0;

	const FDDRules& R = FDDRules::Get();
	const int32 Before = Progress->Xp;
	// XpAfterGain returns the new total (cut at the cap; held XP is never reduced).
	const int32 After = R.XpAfterGain(Before, Progress->Level, Amount);
	const int32 Granted = FMath::Max(0, After - Before);
	if (Granted <= 0) return 0;

	Progress->Xp = Before + Granted;
	LogEvent(TEXT("xp"), FString::Printf(TEXT("%s %s +%d"), *Character->Name, *Progress->ClassId.ToString(), Granted));
	MarkChanged(false);
	OnChanged.Broadcast();
	return Granted;
}

// Awards the XP of a named event (rules.json xp_events) to the selected class.
int32 UDDGameStore::AwardEvent(const FString& CharacterId, FName EventId)
{
	return AddXp(CharacterId, FDDRules::Get().XpForEvent(EventId));
}

// Takes damage from hit points. When they reach zero the death rules run (ApplyDeath sets the dead flag itself).
bool UDDGameStore::DamageCharacter(const FString& CharacterId, int32 Amount)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!bHasGame || !Character || Character->bDead || Amount <= 0) return false;

	Character->HitPoints = FMath::Max(0, Character->HitPoints - Amount);
	LogEvent(TEXT("hurt"), FString::Printf(TEXT("%s took %d, %d left"), *Character->Name, Amount, Character->HitPoints));
	const bool bDied = Character->HitPoints <= 0;
	MarkChanged(false);
	OnChanged.Broadcast();
	OnHurt.Broadcast(CharacterId, Amount);

	if (!bDied) return false;

	// The pointer is not used after this call: ApplyDeath changes the record and the body list.
	// T007 mend 1: ApplyDeath raises OnDied itself, once; it is not raised a second time here.
	ApplyDeath(CharacterId);
	return true;
}

// Restores hit points up to the maximum. Returns the amount restored.
int32 UDDGameStore::HealCharacter(const FString& CharacterId, int32 Amount)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	// T008 fight-view: a dead character is not healed; revival (ReviveCharacter) is the only way back.
	if (!bHasGame || !Character || Character->bDead || Amount <= 0) return 0;

	const int32 Before = Character->HitPoints;
	const int32 After = FMath::Max(Before, FMath::Min(MaxHpOf(*Character), Before + Amount));
	const int32 Restored = After - Before;
	if (Restored <= 0) return 0;

	Character->HitPoints = After;
	MarkChanged(false);
	OnChanged.Broadcast();
	return Restored;
}

// Restores mana up to the maximum. Returns the amount restored.
int32 UDDGameStore::RestoreMana(const FString& CharacterId, int32 Amount)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!bHasGame || !Character || Amount <= 0) return 0;

	const int32 Before = Character->Mana;
	const int32 After = FMath::Max(Before, FMath::Min(MaxManaOf(*Character), Before + Amount));
	const int32 Restored = After - Before;
	if (Restored <= 0) return 0;

	Character->Mana = After;
	MarkChanged(false);
	OnChanged.Broadcast();
	return Restored;
}

// Spends mana (a cast). False when the character has less than Amount; nothing is spent then.
bool UDDGameStore::SpendMana(const FString& CharacterId, int32 Amount)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!bHasGame || !Character || Character->bDead || Amount < 0) return false;
	if (Amount == 0) return true;
	if (Character->Mana < Amount) return false;

	Character->Mana -= Amount;
	MarkChanged(false);
	OnChanged.Broadcast();
	return true;
}

// XP total at which the chosen class reaches its next level. -1 at the top level or for an unknown character.
int32 UDDGameStore::XpForNextLevel(const FString& CharacterId) const
{
	const FDDCharacter* Character = FindCharacterConst(CharacterId);
	if (!Character) return -1;

	const FDDTuning& T = FDDRules::Get().Tuning();
	const int32 Level = SelectedLevel(*Character);
	if (Level >= T.MaxLevel || !T.XpNeed.IsValidIndex(Level)) return -1;
	return T.XpNeed[Level];
}

// Takes Count of the pack stack at PackIndex and drops it as a pile at the character's feet.
// A stack that is also worn is refused. Returns false (and changes nothing) when it cannot drop.
bool UDDGameStore::DropItem(const FString& CharacterId, int32 PackIndex, int32 Count)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!bHasGame || !Character || Character->bDead) return false;
	if (Character->SpotId.IsNone() || !Character->Pack.IsValidIndex(PackIndex) || Count <= 0) return false;

	const FDDItemStack Stack = Character->Pack[PackIndex];
	if (Stack.IsEmpty()) return false;
	if (Stack.Id == Character->Equipment.Weapon.Id || Stack.Id == Character->Equipment.Shield.Id
		|| Stack.Id == Character->Equipment.Helmet.Id || Stack.Id == Character->Equipment.Armor.Id)
	{
		return false;
	}

	const int32 Take = FMath::Min(Count, Stack.Count);
	FDDItemStack Dropped = Stack;
	Dropped.Count = Take;

	// T008 sw-drop-feet: the pile lies at the active hero's feet where they stand now. Free movement does not
	// update Position, so the live pawn is read; the pawn stands 100 above the foot position (DDDemoGameMode.cpp).
	FVector DropAt = Character->Position;
	if (Character == ActiveCharacter())
	{
		if (UWorld* World = GetWorld())
		{
			if (const APawn* Pawn = UGameplayStatics::GetPlayerPawn(World, 0))
			{
				DropAt = Pawn->GetActorLocation() - FVector(0.f, 0.f, 100.f);
			}
		}
	}

	FString GroundId;
	DropOnGround(Character->SpotId, DropAt, Dropped, 0, GroundId);
	if (GroundId.IsEmpty()) return false;

	// Only after the pile exists is the item taken out of the pack, so nothing is lost on a failed drop.
	if (Take >= Stack.Count)
	{
		Character->Pack.RemoveAt(PackIndex);
	}
	else
	{
		Character->Pack[PackIndex].Count = Stack.Count - Take;
	}
	MarkChanged(false);
	OnChanged.Broadcast();
	return true;
}

// ---- Combat results ----

namespace
{
	// The weapon in the hand: its item, or null when the character fights unarmed (a torch is not a weapon).
	const FDDItem* WeaponOf(const FDDCharacter& Character)
	{
		if (Character.Equipment.Weapon.IsEmpty() || FDDRules::Get().IsTorch(Character.Equipment.Weapon.Id))
		{
			return nullptr;
		}
		return ItemOf(Character.Equipment.Weapon);
	}

	// GDD: a character uses the highest value any of their classes gives, each at its own level. Each held class
	// swings with its own attack stat: melee_stat_r2 (thief: dex), else the weapon's stat, else str. The best hit
	// chance is returned, and OutAttackMod is the attack modifier that goes with it. With no class held: the
	// weapon's stat at level 1. The fight and the Character page both use this, so they agree.
	int32 BestMeleeHitPct(const FDDCharacter& Character, int32 TargetDexMod, int32 TargetArmour, int32& OutAttackMod)
	{
		const FDDRules& R = FDDRules::Get();
		const FDDItem* Weapon = WeaponOf(Character);
		const FName WeaponStat = (Weapon && !Weapon->Stat.IsNone()) ? Weapon->Stat : FName(TEXT("str"));
		int32 AttackMod = 0;
		int32 HitPct = 0;
		int32 HeldCount = 0;
		for (const FDDClassProgress& Progress : Character.Classes)
		{
			const FDDClass* Cls = R.FindClass(Progress.ClassId);
			if (!Cls) continue;
			const int32 Mod = StatModOf(Character, Cls->MeleeStatR2.IsNone() ? WeaponStat : Cls->MeleeStatR2);
			const int32 Hit = R.HitChancePct(Mod, Progress.Level, TargetDexMod, TargetArmour);
			AttackMod = HeldCount == 0 ? Mod : FMath::Max(AttackMod, Mod);
			HitPct = HeldCount == 0 ? Hit : FMath::Max(HitPct, Hit);
			++HeldCount;
		}
		if (HeldCount == 0)
		{
			AttackMod = StatModOf(Character, WeaponStat);
			HitPct = R.HitChancePct(AttackMod, 1, TargetDexMod, TargetArmour);
		}
		OutAttackMod = AttackMod;
		return HitPct;
	}
}

// The Character page's miss chance: 100 minus the best melee hit chance against a target with no DEX bonus and no
// armour (the same best-class rule the fight uses).
int32 UDDGameStore::MeleeMissPctOf(const FDDCharacter& Character) const
{
	int32 AttackMod = 0;
	return 100 - BestMeleeHitPct(Character, 0, 0, AttackMod);
}

// T008 sw-gods-act-5: the hit chance (percent) a living hero's swing has against a monster kind now, by the same
// function ResolvePlayerSwing uses. 0 when there is no game, no hero, a dead hero or an unknown monster.
int32 UDDGameStore::MeleeHitPctAgainst(const FString& CharacterId, FName MonsterId) const
{
	const FDDCharacter* Character = FindCharacterConst(CharacterId);
	const FDDRules& R = FDDRules::Get();
	const FDDMonster* Monster = R.FindMonster(MonsterId);
	if (!bHasGame || !Character || Character->bDead || !Monster) return 0;
	int32 AttackMod = 0;
	return BestMeleeHitPct(*Character, FDDRules::Mod(Monster->Dex), Monster->Armor, AttackMod);
}

// One real-time swing of the weapon (or an unarmed blow) at a monster group. Logs DDEVENT hit or miss.
bool UDDGameStore::ResolvePlayerSwing(const FString& CharacterId, FName MonsterId, int32& OutDamage)
{
	OutDamage = 0;
	FDDCharacter* Character = FindCharacter(CharacterId);
	const FDDRules& R = FDDRules::Get();
	const FDDMonster* Monster = R.FindMonster(MonsterId);
	if (!bHasGame || !Character || Character->bDead || !Monster) return false;

	const FDDItem* Weapon = WeaponOf(*Character);
	// GDD: the best value over the held classes, each at its own level and attack stat (see BestMeleeHitPct).
	const int32 DexMod = FDDRules::Mod(Monster->Dex);
	int32 AttackMod = 0;
	const int32 HitPct = BestMeleeHitPct(*Character, DexMod, Monster->Armor, AttackMod);
	if (!FDDRules::Percent(Rng, HitPct))
	{
		LogEvent(TEXT("miss"), FString::Printf(TEXT("%s swings at %s"), *Character->Name, *MonsterId.ToString()));
		return false;
	}

	if (Weapon)
	{
		OutDamage = R.MeleeDamage(Rng, Weapon->DmgMin, Weapon->DmgMax, AttackMod, BestClassValue(*Character, &FDDClass::MeleeBonus), Monster->Armor);
	}
	else
	{
		// Unarmed: a 1-2 roll, then the Strength modifier.
		OutDamage = FMath::Max(1, FDDRules::Roll(Rng, 1, 2) + AttackMod);
	}
	LogEvent(TEXT("hit"), FString::Printf(TEXT("%s hits %s for %d"), *Character->Name, *MonsterId.ToString(), OutDamage));
	return true;
}

// One attack by a monster on the character: hit roll, armour, then a shield block. Damages the character.
bool UDDGameStore::ResolveMonsterAttack(const FString& CharacterId, FName MonsterId, int32& OutDamage, bool bPlayerBlocking)
{
	OutDamage = 0;
	FDDCharacter* Character = FindCharacter(CharacterId);
	const FDDRules& R = FDDRules::Get();
	const FDDMonster* Monster = R.FindMonster(MonsterId);
	if (!bHasGame || !Character || Character->bDead || !Monster) return false;

	// A monster counts as level 1.
	const int32 Armour = ArmourOf(*Character);
	const int32 DexMod = FDDRules::Mod(Character->Stats.Dex);
	const int32 HitPct = R.HitChancePct(FDDRules::Mod(Monster->Str), 1, DexMod, Armour);
	if (!FDDRules::Percent(Rng, HitPct))
	{
		LogEvent(TEXT("miss"), FString::Printf(TEXT("%s misses %s"), *MonsterId.ToString(), *Character->Name));
		return false;
	}

	int32 Damage = R.MonsterDamage(Rng, Monster->DmgMin, Monster->DmgMax, Armour);
	const int32 Shield = BlockOf(*Character);
	// rules.md line 44 (Block): blocked only when the player holds block, wears a shield and the block roll succeeds; a blocked blow does half, once, at least 1.
	const bool bBlocked = bPlayerBlocking && Shield > 0 && FDDRules::Percent(Rng, R.BlockChancePct(Shield, DexMod));
	if (bBlocked)
	{
		Damage = R.BlockedDamage(Damage);
	}

	OutDamage = Damage;
	LogEvent(TEXT("hit"), FString::Printf(TEXT("%s hits %s for %d%s"), *MonsterId.ToString(), *Character->Name, Damage, bBlocked ? TEXT(" (blocked)") : TEXT("")));
	DamageCharacter(CharacterId, Damage);

	// T008 afflictions (design/afflictions.md): a damaging blow from a monster with an affliction may stun or poison. Data-driven from monsters.json.
	const FDDCharacter* AfterHit = FindCharacterConst(CharacterId);
	if (Damage > 0 && Monster->AfflictKind != NAME_None && AfterHit && !AfterHit->bDead)
	{
		const int32 AfflictChance = AfflictChancePct(CharacterId, Monster->AfflictBasePct, Monster->AfflictMinPct, Monster->AfflictMaxPct, false);
		RollAffliction(CharacterId, Monster->AfflictKind, MonsterId, AfflictChance, Monster->AfflictSeconds);
	}
	return true;
}

// A bolt spell at a monster group: checks the spell is known, then a hit roll and a damage roll. Takes no mana (SpendMana does).
bool UDDGameStore::ResolveSpellBolt(const FString& CharacterId, FName SpellId, FName MonsterId, int32& OutDamage)
{
	OutDamage = 0;
	FDDCharacter* Character = FindCharacter(CharacterId);
	const FDDRules& R = FDDRules::Get();
	const FDDSpell* Spell = R.FindSpell(SpellId);
	const FDDMonster* Monster = R.FindMonster(MonsterId);
	if (!bHasGame || !Character || Character->bDead || !Spell || !Monster) return false;
	if (Spell->Kind != FName(TEXT("bolt")) || !Character->Spells.Contains(SpellId)) return false;

	// The mana is spent by the caller (SpendMana) when the bolt leaves the hand; this only rolls.
	const int32 HitPct = R.SpellHitChancePct(FDDRules::Mod(Character->Stats.Int), FDDRules::Mod(Monster->Dex), Monster->Armor);
	if (!FDDRules::Percent(Rng, HitPct))
	{
		LogEvent(TEXT("miss"), FString::Printf(TEXT("%s casts %s at %s"), *Character->Name, *(Spell->Name.IsEmpty() ? SpellId.ToString() : Spell->Name), *MonsterId.ToString()));
		return false;
	}

	const FDDItem* Staff = WeaponOf(*Character);
	const int32 StaffBonus = Staff ? Staff->SpellBonus : 0;
	OutDamage = R.SpellDamage(Rng, Spell->DmgMin, Spell->DmgMax, StatModOf(*Character, Spell->Stat), BestClassValue(*Character, &FDDClass::SpellBonus), StaffBonus);
	LogEvent(TEXT("hit"), FString::Printf(TEXT("%s's %s hits %s for %d"), *Character->Name, *(Spell->Name.IsEmpty() ? SpellId.ToString() : Spell->Name), *MonsterId.ToString(), OutDamage));
	return true;
}

// A self-heal spell: checks the spell is known and the mana is there, spends the mana, then heals by a roll.
bool UDDGameStore::CastSelfHeal(const FString& CharacterId, FName SpellId, int32& OutHealed)
{
	OutHealed = 0;
	FDDCharacter* Character = FindCharacter(CharacterId);
	const FDDSpell* Spell = FDDRules::Get().FindSpell(SpellId);
	if (!bHasGame || !Character || Character->bDead || !Spell) return false;
	if (Spell->Kind != FName(TEXT("self_heal")) || !Character->Spells.Contains(SpellId)) return false;
	if (Character->Mana < Spell->Mana) return false;

	Character->Mana -= Spell->Mana;
	const int32 Amount = FDDRules::Roll(Rng, Spell->HealMin, Spell->HealMax);
	OutHealed = HealCharacter(CharacterId, Amount);
	LogEvent(TEXT("cast"), FString::Printf(TEXT("%s casts %s, heals %d"), *Character->Name, *(Spell->Name.IsEmpty() ? SpellId.ToString() : Spell->Name), OutHealed));
	MarkChanged(false);
	OnChanged.Broadcast();
	return true;
}

// A monster group dies: XP, the kill deed, the death mark, the one drop roll, and the drop on the ground.
void UDDGameStore::ResolveMonsterKill(const FString& CharacterId, FName SpotId, FName MonsterId, FVector Position)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	const FDDRules& R = FDDRules::Get();
	const FDDMonster* Monster = R.FindMonster(MonsterId);
	if (!bHasGame || !Character || !Monster) return;

	AddXp(CharacterId, Monster->Xp);
	// T008: the kill is written once, in its deed record for this area; the same area goes with the death mark.
	const FName Area = AreaOfSpot(SpotId);
	AddDeed(*Character, FString::Printf(TEXT("kill:%s"), *MonsterId.ToString()), 1, Area);
	// T008 place_enemy: a god's placed creature has no spawn spot; its death clears the god's node and leaves no death mark.
	if (SpotId.ToString().StartsWith(TEXT("placed_")))
	{
		DDGodsAct::ClearPlacedFor(*Character, MonsterId);
	}
	else
	{
		MarkMonsterDead(SpotId, MonsterId, Position, Area);
	}

	// T008: a group that gave up its loot to this hero (TalkLootTaken) pays XP and leaves its deed and death mark, but drops nothing.
	const bool bLootGivenUp = TalkLootTaken(CharacterId, MonsterId);

	// The only place drops are rolled.
	int32 Gold = 0;
	FName ItemId = NAME_None;
	if (!bLootGivenUp)
	{
		// T008 god loot_bias: the hero's summed bias moves both drop chances (PROPOSAL, see design/gods-act-rules.md).
		const FDDMonster Tuned = DDGodsAct::BandedMonster(*Monster, *Character);
		R.RollDropsBiased(Rng, Tuned, DDWatchers::LootBiasFor(*Character), Gold, ItemId);
	}

	FDDItemStack Stack;
	if (!ItemId.IsNone())
	{
		const FDDItem* Item = R.FindItem(ItemId);
		Stack.Id = ItemId;
		Stack.Count = 1;
		Stack.Seconds = Item ? Item->TorchSeconds : 0.f;
	}
	if (Gold > 0 || !Stack.IsEmpty())
	{
		FString GroundId;
		DropOnGround(SpotId, Position, Stack, Gold, GroundId);
	}

	// T008 god gift: each gift out on this kind of creature drops its item as its own pile beside the usual loot, even when the loot was given up in talk. Each gift is spent.
	for (FDDWatcherState& Gift : Character->Watchers)
	{
		if (Gift.GiftItem.IsNone() || Gift.GiftMonster != MonsterId)
		{
			continue;
		}
		const FDDItem* GiftDef = R.FindItem(Gift.GiftItem);
		FDDItemStack GiftStack;
		GiftStack.Id = Gift.GiftItem;
		GiftStack.Count = 1;
		GiftStack.Seconds = GiftDef ? GiftDef->TorchSeconds : 0.f;
		FString GiftGroundId;
		DropOnGround(SpotId, Position, GiftStack, 0, GiftGroundId);
		// T008: the player sees the drop in the message log. Singular lower-case creature name; the item's name. No god is named.
			const FString GiftFoeName = R.Word(FName(*FString::Printf(TEXT("monsters.%s.name"), *MonsterId.ToString()))).ToLower();
			const FString GiftPileName = GiftDef ? GiftDef->Name : Gift.GiftItem.ToString();
			OnMessage.Broadcast(FString::Printf(TEXT("The %s drops something it had no business carrying: %s."), *GiftFoeName, *GiftPileName));
			LogEvent(TEXT("god gift"), FString::Printf(TEXT("%s found by %s: %s dropped on the ground (from %s)"), *MonsterId.ToString(), *Character->Name, *Gift.GiftItem.ToString(), *Gift.WatcherId.ToString()));
		Gift.GiftItem = NAME_None;
		Gift.GiftMonster = NAME_None;
	}

	LogEvent(TEXT("kill"), FString::Printf(TEXT("%s slain by %s: %d XP, %d gold%s%s"), *MonsterId.ToString(), *Character->Name, Monster->Xp, Gold, Stack.IsEmpty() ? TEXT("") : *FString::Printf(TEXT(", %s"), *ItemId.ToString()), bLootGivenUp ? TEXT(" (loot given up in talk: no drops)") : TEXT("")));
	MarkChanged(true);
	OnChanged.Broadcast();
}

// T007: the torch seconds of the worn torch. Seconds <= 0 on a torch takes it out of the hand. Marks the Game changed without a broadcast; the timed autosave writes it.
void UDDGameStore::SetWornSeconds(const FString& CharacterId, EDDSlot Slot, float Seconds)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!Character) return;
	FDDItemStack* Worn = SlotOf(*Character, Slot);
	if (!Worn || Worn->IsEmpty()) return;
	if (Seconds <= 0.f && FDDRules::Get().IsTorch(Worn->Id))
	{
		*Worn = FDDItemStack();
	}
	else
	{
		Worn->Seconds = FMath::Max(Seconds, 0.f);
	}
	bDirty = true;
}

// T007: the torch seconds of one torch in the pack. Seconds <= 0 takes that torch out of the pack. Not broadcast; the timed autosave writes it.
void UDDGameStore::SetPackSeconds(const FString& CharacterId, int32 PackIndex, float Seconds)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!Character || !Character->Pack.IsValidIndex(PackIndex)) return;
	if (!FDDRules::Get().IsTorch(Character->Pack[PackIndex].Id)) return;
	if (Seconds <= 0.f)
	{
		Character->Pack.RemoveAt(PackIndex);
	}
	else
	{
		Character->Pack[PackIndex].Seconds = Seconds;
	}
	bDirty = true;
}

// T007: the one torch rule. Torch in hand: it goes to the pack unlit and the weapon held before comes back (a full pack swaps them).
// Weapon or empty hand: the dark torch with the least time left is lit in the Weapon slot and the weapon goes to the pack.
// Returns false, with the character unchanged, when the swap cannot be made.
bool UDDGameStore::ToggleTorch(const FString& CharacterId)
{
	FDDCharacter* Character = FindCharacter(CharacterId);
	if (!Character) return false;
	const FDDRules& R = FDDRules::Get();
	FDDCharacter Trial = *Character;
	FDDItemStack& Weapon = Trial.Equipment.Weapon;

	if (!Weapon.IsEmpty() && R.IsTorch(Weapon.Id))
	{
		const FDDItemStack Torch = Weapon;
		FDDItemStack Back;
		if (!Trial.HandBeforeTorch.IsEmpty())
		{
			const FName RememberedId = Trial.HandBeforeTorch.Id;
			const int32 Index = Trial.Pack.IndexOfByPredicate([RememberedId](const FDDItemStack& S) { return S.Id == RememberedId; });
			if (Trial.Pack.IsValidIndex(Index))
			{
				Back = Trial.Pack[Index];
				Back.Count = 1;
				TakeOne(Trial.Pack, Index);
			}
		}
		Weapon = FDDItemStack();
		if (!StackBack(Trial, Torch, R)) return false;
		Weapon = Back;
		Trial.HandBeforeTorch = FDDItemStack();
	}
	else
	{
		int32 Lightest = INDEX_NONE;
		for (int32 i = 0; i < Trial.Pack.Num(); ++i)
		{
			const FDDItemStack& S = Trial.Pack[i];
			if (S.IsEmpty() || !R.IsTorch(S.Id)) continue;
			if (Lightest == INDEX_NONE || S.Seconds < Trial.Pack[Lightest].Seconds) Lightest = i;
		}
		if (Lightest == INDEX_NONE) return false;
		FDDItemStack Torch = Trial.Pack[Lightest];
		Torch.Count = 1;
		TakeOne(Trial.Pack, Lightest);
		const FDDItemStack Old = Weapon;
		Weapon = FDDItemStack();
		if (!StackBack(Trial, Old, R)) return false;
		Trial.HandBeforeTorch = Old;  // T007: remembered on the character (saved); empty when the hand was empty
		Weapon = Torch;
	}

	const bool bLit = R.IsTorch(Trial.Equipment.Weapon.Id);
	*Character = Trial;
	LogEvent(TEXT("torch"), FString::Printf(TEXT("%s: torch %s."), *Character->Name, bLit ? TEXT("lit") : TEXT("put away")));
	MarkChanged(true);
	OnChanged.Broadcast();
	return true;
}
