// Version 0.1 | Task T007 | sw-ui-pages | Software Engineer (development-software-engineer)
// Status: written, NOT built, NOT tested | Inputs read: work/T007/briefs/T007-sw-ui-pack.md, work/T007/design/parts.md,
//   work/T007/design/screens.md lines 105-150, DDMenu.h, DDMenuStyle.h, DDGameStore.h (Characters, Items and gold,
//   Stats XP and levels), and the declarations (not the bodies) of DDGameTypes.h and DDRules.h for field and accessor names
// Evidence: STATIC (inspection only)
//
// The Character, Pack and Spells pages. Each page is built from UDDGameStore and FDDRules on every call; the frame
// rebuilds the Character page when the store changes (UDDMenu::HandleStoreChanged, T008); the Pack and Spells pages
// are rebuilt only by the menu's own buttons. Numbers come from the store or the rules, never from this file.
// A button that cannot work now is drawn grey with its reason under it.

#include "DDMenu.h"
#include "DDMenuStyle.h"
#include "DDGameStore.h"
#include "DDRules.h"
#include "DDGameTypes.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"

namespace
{
	// A line from words.json, or the fallback when the key has no line yet (Word returns the key itself then).
	FString WordOr(const TCHAR* Key, const TCHAR* Fallback)
	{
		const FString Line = FDDRules::Get().Word(FName(Key));
		return Line == Key ? FString(Fallback) : Line;
	}

	FText Tx(const FString& Text)
	{
		return FText::FromString(Text);
	}

	FString Cap(FString Text)
	{
		if (Text.Len() > 0)
		{
			Text[0] = FChar::ToUpper(Text[0]);
		}
		return Text;
	}

	// An id as shown: "wpn_sword" -> "Wpn sword".
	FString Pretty(FName Id)
	{
		FString Text = Id.ToString();
		Text.ReplaceInline(TEXT("_"), TEXT(" "));
		return Cap(Text);
	}

	FString Signed(int32 Value)
	{
		return FString::Printf(TEXT("%s%d"), Value >= 0 ? TEXT("+") : TEXT(""), Value);
	}

	int32 StatValue(const FDDStats& S, FName Key)
	{
		if (Key == FName(TEXT("str"))) return S.Str;
		if (Key == FName(TEXT("dex"))) return S.Dex;
		if (Key == FName(TEXT("con"))) return S.Con;
		if (Key == FName(TEXT("int"))) return S.Int;
		if (Key == FName(TEXT("wis"))) return S.Wis;
		if (Key == FName(TEXT("cha"))) return S.Cha;
		return 10;
	}

	const TCHAR* GenderWord(FName Gender)
	{
		if (Gender == FName(TEXT("m"))) return TEXT("male");
		if (Gender == FName(TEXT("f"))) return TEXT("female");
		return TEXT("");
	}

	const TCHAR* AlignWord(EDDAlign Align)
	{
		switch (Align)
		{
		case EDDAlign::Good: return TEXT("Good");
		case EDDAlign::Evil: return TEXT("Evil");
		default: return TEXT("Neutral");
		}
	}

	// A button that cannot be used now: grey label, grey reason under it.
	TSharedRef<SWidget> Greyed(const FText& Label, const FText& Reason)
	{
		return DDMenuStyle::Column({
			DDMenuStyle::Panel(DDMenuStyle::Text(Label, DDMenuStyle::DungeonStone())),
			DDMenuStyle::Text(Reason, DDMenuStyle::DungeonStone())
		});
	}

	FOnClicked Click(const TWeakObjectPtr<UWorld>& WeakWorld, TFunction<void(UWorld*)> Work)
	{
		return FOnClicked::CreateLambda([WeakWorld, Work]() -> FReply
		{
			if (UWorld* Live = WeakWorld.Get())
			{
				Work(Live);
			}
			return FReply::Handled();
		});
	}

	// A working button when bOn, otherwise the grey version with its reason.
	TSharedRef<SWidget> Choice(bool bOn, const FText& Label, const FText& Reason, const TWeakObjectPtr<UWorld>& WeakWorld, TFunction<void(UWorld*)> Work)
	{
		if (bOn)
		{
			return DDMenuStyle::Button(Label, Click(WeakWorld, Work));
		}
		return Greyed(Label, Reason);
	}

	// Back: returns from the page to the tab column.
	TSharedRef<SWidget> BackButton(const TWeakObjectPtr<UWorld>& WeakWorld)
	{
		return Choice(true, Tx(TEXT("Back")), FText::GetEmpty(), WeakWorld, [](UWorld* W)
		{
			if (UDDMenu* Menu = UDDMenu::Get(W))
			{
				Menu->PressBack();
			}
		});
	}

	// Shows the open page again, so it redraws with the new selection (the store did not change).
	void ShowPageAgain(UWorld* W)
	{
		if (UDDMenu* Menu = UDDMenu::Get(W))
		{
			Menu->Open(Menu->CurrentPage());
		}
	}

	// The active character copied from the store; false when there is no store or no active character.
	bool ActiveCharacter(UWorld* World, FDDCharacter& Ch)
	{
		UDDGameStore* Store = UDDGameStore::Get(World);
		return Store && Store->GetCharacter(Store->GetActiveCharacterId(), Ch);
	}

	TSharedRef<SWidget> NoCharacter(const TWeakObjectPtr<UWorld>& WeakWorld)
	{
		return DDMenuStyle::Column({
			DDMenuStyle::Title(Tx(TEXT("No character is active."))),
			BackButton(WeakWorld)
		});
	}
}

// ---------------------------------------------------------------------------------------------------------------
// Character page (screens.md 3a)
// ---------------------------------------------------------------------------------------------------------------
TSharedRef<SWidget> DDMenuPages::Character(UWorld* World)
{
	const TWeakObjectPtr<UWorld> WeakWorld(World);
	FDDCharacter Ch;
	if (!ActiveCharacter(World, Ch))
	{
		return NoCharacter(WeakWorld);
	}

	const FDDRules& R = FDDRules::Get();

	// The selected class gives the level and the XP shown; the combined total counts every class.
	int32 SelLevel = 1;
	int32 SelXp = 0;
	int32 AllXp = 0;
	for (const FDDClassProgress& P : Ch.Classes)
	{
		AllXp += P.Xp;
		if (P.ClassId == Ch.SelectedClass)
		{
			SelLevel = P.Level;
			SelXp = P.Xp;
		}
	}

	// XpCap is one below the next level's threshold; -1 means there is no next level.
	const int32 XpCapValue = R.XpCap(SelLevel);
	// The XP needed for the next level comes from the store (-1 at the top level).
	UDDGameStore* XpStore = UDDGameStore::Get(World);
	const int32 NeedXp = XpStore ? XpStore->XpForNextLevel(Ch.Id) : -1;
	const FString NextLine = NeedXp >= 0
		? FString::Printf(TEXT("%d / %d for next level"), SelXp, NeedXp)
		: FString::Printf(TEXT("%d, top level"), SelXp);

	const FString Who = FString::Printf(TEXT("%s, %s, %s, %s, %s %d"),
		*Ch.Name, *Cap(Ch.Race.ToString()), GenderWord(Ch.Gender), AlignWord(Ch.Alignment),
		*Cap(Ch.SelectedClass.ToString()), SelLevel);

	TArray<TSharedRef<SWidget>> Rows;
	Rows.Add(DDMenuStyle::Title(Tx(Who)));
	Rows.Add(DDMenuStyle::Text(Tx(FString::Printf(TEXT("Level %d"), SelLevel))));
	Rows.Add(DDMenuStyle::Text(Tx(FString::Printf(TEXT("XP %s this class"), *NextLine))));
	Rows.Add(DDMenuStyle::Text(Tx(FString::Printf(TEXT("XP all classes %d"), AllXp))));
	if (XpCapValue >= 0 && SelXp >= XpCapValue)
	{
		Rows.Add(DDMenuStyle::Text(Tx(WordOr(TEXT("ui.char.xp_cap"), TEXT("XP paused. Rest to gain your next level."))),
			DDMenuStyle::TorchAmber()));
	}
	Rows.Add(DDMenuStyle::Text(Tx(FString::Printf(TEXT("Skill points: %d"), Ch.SkillPoints)), DDMenuStyle::OldGold()));

	// Classes: each class held, with its own level and XP. A class not held yet can be taken when race, stats and alignment allow it.
	Rows.Add(DDMenuStyle::Title(Tx(TEXT("Classes"))));
	for (const FDDClassProgress& P : Ch.Classes)
	{
		Rows.Add(DDMenuStyle::Text(Tx(FString::Printf(TEXT("%s, level %d, %d XP"), *Cap(P.ClassId.ToString()), P.Level, P.Xp))));
	}
	const FString CharId = Ch.Id;
#if !UE_BUILD_SHIPPING
	// DEV (test only): gives the class now earning XP as much XP as it can hold. The GDD cap (AddXp via XpAfterGain) stops it one point short of the next level; the level still comes from a successful rest.
	Rows.Add(Choice(!Ch.Classes.IsEmpty(), Tx(TEXT("DEV: max XP to earning class")), Tx(TEXT("No class held.")), WeakWorld, [CharId](UWorld* W)
	{
		if (UDDGameStore* Store = UDDGameStore::Get(W))
		{
			Store->AddXp(CharId, 100000);
		}
	}));
#endif
	for (const FName& TakeId : R.ClassIds())
	{
		bool bHeld = false;
		for (const FDDClassProgress& P : Ch.Classes)
		{
			if (P.ClassId == TakeId) bHeld = true;
		}
		if (bHeld) continue;
		const bool bCanTake = R.RaceTakesClass(Ch.Race, TakeId) && R.CanTakeClass(TakeId, Ch.Stats, Ch.Alignment);
		const FText TakeReason = Tx(TEXT("Race, stats or alignment do not meet this class's requirements."));
		Rows.Add(Choice(bCanTake, Tx(FString::Printf(TEXT("Take %s"), *Cap(TakeId.ToString()))), TakeReason, WeakWorld, [CharId, TakeId](UWorld* W)
		{
			if (UDDGameStore* Store = UDDGameStore::Get(W))
			{
				Store->AddClass(CharId, TakeId);
			}
		}));
	}

	// The six stats. The store checks the race maximum too; the button is grey here when it cannot work.
	static const TCHAR* const StatNames[6] = { TEXT("Strength"), TEXT("Dexterity"), TEXT("Constitution"),
		TEXT("Intelligence"), TEXT("Wisdom"), TEXT("Charisma") };
	static const TCHAR* const StatKeys[6] = { TEXT("str"), TEXT("dex"), TEXT("con"), TEXT("int"), TEXT("wis"), TEXT("cha") };
	const int32 StatMax = FDDRules::Get().Race(Ch.Race).FinalMax; // the final maximum of this character's race
	for (int32 i = 0; i < 6; ++i)
	{
		const FName Key(StatKeys[i]);
		const int32 Value = StatValue(Ch.Stats, Key);
		const bool bCanSpend = Ch.SkillPoints > 0 && Value < StatMax;
		const FText PlusReason = Tx(Ch.SkillPoints <= 0
			? WordOr(TEXT("ui.char.no_points"), TEXT("No skill points left."))
			: WordOr(TEXT("ui.char.at_max"), TEXT("At the race maximum.")));
		const FString Id = Ch.Id;
		Rows.Add(DDMenuStyle::Row({
			DDMenuStyle::Text(Tx(StatNames[i])),
			DDMenuStyle::Text(Tx(FString::FromInt(Value))),
				Choice(bCanSpend, Tx(TEXT("+")), PlusReason, WeakWorld, [Id, Key](UWorld* W)
			{
				if (UDDGameStore* Store = UDDGameStore::Get(W))
				{
					Store->SpendSkillPoint(Id, Key);
				}
			})
		}));
	}

	// Derived values: each class gives its own value at its level; the highest one counts.
	const int32 ConMod = FDDRules::Mod(Ch.Stats.Con);
	int32 MaxHp = 1;
	int32 MaxMp = 0;
	for (const FDDClassProgress& P : Ch.Classes)
	{
		MaxHp = FMath::Max(MaxHp, R.MaxHitPoints(P.ClassId, P.Level, ConMod));
		if (const FDDClass* Cls = R.FindClass(P.ClassId))
		{
			MaxMp = FMath::Max(MaxMp, R.MaxMana(P.ClassId, P.Level, FDDRules::Mod(StatValue(Ch.Stats, Cls->MpStat))));
		}
	}
	// T008: the miss chance is 100 minus the best held-class melee hit chance against a target with no
	// DEX bonus and no armour.
	const int32 MissPct = XpStore ? XpStore->MeleeMissPctOf(Ch) : 0; // T008: best held class, as the fight does
	Rows.Add(DDMenuStyle::Text(Tx(FString::Printf(TEXT("HP %d / %d"), Ch.HitPoints, MaxHp))));
	Rows.Add(DDMenuStyle::Text(Tx(FString::Printf(TEXT("Mana %d / %d"), Ch.Mana, MaxMp))));
	// T008 miss label (analyst decision sw-xp-button-3.1): the number is measured against an unarmoured foe with no DEX bonus.
	TMap<FString, FString> MissBlanks;
	MissBlanks.Add(TEXT("pct"), FString::FromInt(MissPct));
	Rows.Add(DDMenuStyle::Text(Tx(FDDRules::Get().Word(FName(TEXT("ui.char.miss_ref")), MissBlanks))));

	Rows.Add(BackButton(WeakWorld));
	// sw-create-tidy-1 item 3: the stat rows run past the panel, so the page scrolls inside it to its last row.
	// T008 sw-menu-tidy-2 item 1: no overscroll, so the scroll stops at the last row and that row sits inside the frame.
	return DDMenuStyle::Panel(
		SNew(SScrollBox)
		.AllowOverscroll(EAllowOverscroll::No)
		+ SScrollBox::Slot()
		[
			DDMenuStyle::Column(Rows)
		]);
}

// ---------------------------------------------------------------------------------------------------------------
// Pack & Equipment page (screens.md 3b)
// ---------------------------------------------------------------------------------------------------------------
namespace
{
	// What the player picked on this page: an equipment slot, or a pack index. Kept between redraws.
	struct FPackPick
	{
		bool bSlot = false;
		EDDSlot Slot = EDDSlot::None;
		int32 Index = -1;
	};
	FPackPick GPackPick;

	bool IsWearSlot(EDDSlot Slot)
	{
		return Slot == EDDSlot::Weapon || Slot == EDDSlot::Shield || Slot == EDDSlot::Helmet || Slot == EDDSlot::Armor;
		}

		// True when any class the character holds is proficient with the item (GDD: the best value over all classes).
		bool ProficientInAnyHeld(const FDDCharacter& Ch, FName ItemId)
		{
			const FDDRules& R = FDDRules::Get();
			for (const FDDClassProgress& Progress : Ch.Classes)
			{
				if (R.IsProficient(Progress.ClassId, ItemId)) return true;
			}
			return false;
	}

	const TCHAR* SlotName(EDDSlot Slot)
	{
		switch (Slot)
		{
		case EDDSlot::Weapon: return TEXT("Weapon");
		case EDDSlot::Shield: return TEXT("Shield");
		case EDDSlot::Helmet: return TEXT("Helmet");
		case EDDSlot::Armor: return TEXT("Armour");
		default: return TEXT("");
		}
	}

	FString StatLong(FName Key)
	{
		if (Key == FName(TEXT("str"))) return TEXT("Strength");
		if (Key == FName(TEXT("dex"))) return TEXT("Dexterity");
		if (Key == FName(TEXT("con"))) return TEXT("Constitution");
		if (Key == FName(TEXT("int"))) return TEXT("Intelligence");
		if (Key == FName(TEXT("wis"))) return TEXT("Wisdom");
		if (Key == FName(TEXT("cha"))) return TEXT("Charisma");
		return TEXT("");
	}

	FString ItemName(FName ItemId)
	{
		const FDDItem* Item = FDDRules::Get().FindItem(ItemId);
		return Item ? Item->Name : Pretty(ItemId);
	}

	// "What it does" and "When equipped" for one item, from the item's own fields.
	void AddItemLines(const FDDItem& It, TArray<TSharedRef<SWidget>>& Out)
	{
		TArray<FString> Does;
		if (It.DmgMax > 0)
		{
			Does.Add(FString::Printf(TEXT("Damage %d-%d"), It.DmgMin, It.DmgMax));
		}
		if (It.Block > 0)
		{
			Does.Add(FString::Printf(TEXT("Blocks %d"), It.Block));
		}
		if (It.Effect == FName(TEXT("heal")))
		{
			Does.Add(FString::Printf(TEXT("Heals %d"), It.Amount));
		}
		if (It.Effect == FName(TEXT("mana")))
		{
			Does.Add(FString::Printf(TEXT("Restores %d mana"), It.Amount));
		}
		if (It.Effect == FName(TEXT("open_lock_once")))
		{
			Does.Add(TEXT("Opens one lock, once"));
		}

		TArray<FString> Worn;
		if (It.Armor != 0)
		{
			Worn.Add(FString::Printf(TEXT("Armour %s"), *Signed(It.Armor)));
		}
		if (It.Stat != NAME_None)
		{
			// The stat's amount is not a field of FDDItem (see the report); only the stat is shown.
			Worn.Add(StatLong(It.Stat));
		}

		Out.Add(DDMenuStyle::Text(Tx(TEXT("What it does")), DDMenuStyle::OldGold()));
		Out.Add(DDMenuStyle::Text(Tx(Does.Num() > 0 ? FString::Join(Does, TEXT(", ")) : WordOr(TEXT("ui.pack.nothing_special"), TEXT("Nothing special.")))));
		Out.Add(DDMenuStyle::Text(Tx(TEXT("When equipped")), DDMenuStyle::OldGold()));
		Out.Add(DDMenuStyle::Text(Tx(Worn.Num() > 0 ? FString::Join(Worn, TEXT(", ")) : WordOr(TEXT("ui.pack.nothing_worn"), TEXT("Nothing extra.")))));
	}
}

TSharedRef<SWidget> DDMenuPages::Pack(UWorld* World)
{
	const TWeakObjectPtr<UWorld> WeakWorld(World);
	FDDCharacter Ch;
	if (!ActiveCharacter(World, Ch))
	{
		return NoCharacter(WeakWorld);
	}

	const FDDRules& R = FDDRules::Get();
	const FString CharId = Ch.Id;
	const int32 PackCount = Ch.Pack.Num();
	const int32 PackMax = R.Tuning().PackSlots;
	const bool bPackFull = PackCount >= PackMax;

	// A pick that no longer exists (after an equip, use or unequip) is cleared.
	if (!GPackPick.bSlot && (GPackPick.Index < 0 || GPackPick.Index >= PackCount))
	{
		GPackPick.Index = -1;
	}

	// The four equipment slots, in screen order.
	struct FSlotRow
	{
		EDDSlot Slot;
		const FDDItemStack* Stack;
	};
	const FSlotRow SlotRows[4] = {
		{ EDDSlot::Weapon, &Ch.Equipment.Weapon },
		{ EDDSlot::Shield, &Ch.Equipment.Shield },
		{ EDDSlot::Helmet, &Ch.Equipment.Helmet },
		{ EDDSlot::Armor, &Ch.Equipment.Armor } };

	TArray<TSharedRef<SWidget>> EquipRows;
	for (const FSlotRow& Row : SlotRows)
	{
		const EDDSlot Slot = Row.Slot;
		const bool bEmpty = Row.Stack->Id.IsNone();
		const bool bPicked = GPackPick.bSlot && GPackPick.Slot == Slot;
		const FString Shown = bEmpty ? WordOr(TEXT("ui.pack.empty_slot"), TEXT("Empty")) : ItemName(Row.Stack->Id);
		EquipRows.Add(DDMenuStyle::Row({
			DDMenuStyle::Text(Tx(SlotName(Slot))),
			bEmpty
				? DDMenuStyle::Text(Tx(Shown), DDMenuStyle::DungeonStone())
				: DDMenuStyle::Button(Tx(bPicked ? TEXT("> ") + Shown : Shown), Click(WeakWorld, [Slot](UWorld* W)
					{
						GPackPick = FPackPick{ true, Slot, -1 };
						ShowPageAgain(W);
					}))
		}));
	}

	// The pack list: one button per stack, scrollable.
	TSharedRef<SScrollBox> PackList = SNew(SScrollBox);
	for (int32 i = 0; i < PackCount; ++i)
	{
		const FDDItemStack& Stack = Ch.Pack[i];
		FString Label = ItemName(Stack.Id);
		if (Stack.Count > 1)
		{
			Label += FString::Printf(TEXT(" x%d"), Stack.Count);
		}
		if (!GPackPick.bSlot && GPackPick.Index == i)
		{
			Label = TEXT("> ") + Label;
		}
		const int32 Index = i;
		PackList->AddSlot()[
			DDMenuStyle::Button(Tx(Label), Click(WeakWorld, [Index](UWorld* W)
			{
				GPackPick = FPackPick{ false, EDDSlot::None, Index };
				ShowPageAgain(W);
			}))
		];
	}
	if (PackCount == 0)
	{
		PackList->AddSlot()[ DDMenuStyle::Text(Tx(WordOr(TEXT("ui.pack.empty"), TEXT("Your pack is empty.")))) ];
	}

	const FText PackLine = bPackFull
		? Tx(FString::Printf(TEXT("%s (%d of %d)"), *WordOr(TEXT("ui.pack.full"), TEXT("Pack full.")), PackCount, PackMax))
		: Tx(FString::Printf(TEXT("Pack: %d of %d"), PackCount, PackMax));

	// The detail of the pick, and which buttons can act now (each grey one says why).
	TArray<TSharedRef<SWidget>> Detail;
	const FText Nothing = Tx(TEXT("Pick an item or an equipment slot to see it here."));
	FText EquipReason = Tx(TEXT("Pick an item from the pack first."));
	FText UseReason = EquipReason;
	FText DropReason = EquipReason;
	FText UnequipReason = Tx(TEXT("Nothing is worn here."));
	bool bCanEquip = false;
	bool bCanUse = false;
	bool bCanDrop = false;
	bool bCanUnequip = false;
	TFunction<void(UWorld*)> DoEquip;
	TFunction<void(UWorld*)> DoUse;
	TFunction<void(UWorld*)> DoUnequip;
	TFunction<void(UWorld*)> DoDrop;

	if (GPackPick.bSlot)
	{
		for (const FSlotRow& Row : SlotRows)
		{
			if (Row.Slot != GPackPick.Slot)
			{
				continue;
			}
			if (Row.Stack->Id.IsNone())
			{
				Detail.Add(DDMenuStyle::Text(Tx(WordOr(TEXT("ui.pack.empty_slot"), TEXT("Empty")))));
				DropReason = Tx(TEXT("Nothing is worn here."));
				break;
			}
			const FDDItem* Item = R.FindItem(Row.Stack->Id);
			Detail.Add(DDMenuStyle::Title(Tx(ItemName(Row.Stack->Id))));
			Detail.Add(DDMenuStyle::ItemPicture(Row.Stack->Id, 192.0f));
			if (Item)
			{
				AddItemLines(*Item, Detail);
			}
			// Worn items cannot be dropped; the player takes them off first.
			DropReason = Tx(WordOr(TEXT("ui.shop.worn"), TEXT("Take it off first.")));
			EquipReason = Tx(TEXT("Already worn."));
			UseReason = Tx(WordOr(TEXT("ui.shop.worn"), TEXT("Take it off first.")));
			if (bPackFull)
			{
				UnequipReason = Tx(WordOr(TEXT("ui.pack.full"), TEXT("Pack full.")));
			}
			else
			{
				bCanUnequip = true;
				const EDDSlot Slot = Row.Slot;
				DoUnequip = [CharId, Slot](UWorld* W)
				{
					if (UDDGameStore* Store = UDDGameStore::Get(W))
					{
						Store->UnequipItem(CharId, Slot);
					}
					GPackPick = FPackPick{};
				};
			}
			break;
		}
	}
	else if (GPackPick.Index >= 0)
	{
		const int32 Index = GPackPick.Index;
		const FDDItemStack& Stack = Ch.Pack[Index];
		const FDDItem* Item = R.FindItem(Stack.Id);
		Detail.Add(DDMenuStyle::Title(Tx(ItemName(Stack.Id))));
		Detail.Add(DDMenuStyle::ItemPicture(Stack.Id, 192.0f));
		if (Item)
		{
			AddItemLines(*Item, Detail);
		}
		else
		{
			Detail.Add(DDMenuStyle::Text(Tx(TEXT("Unknown item."))));
		}

		// Equip: only worn items, and only ones the selected class is proficient with.
		UnequipReason = Tx(TEXT("Pick a worn item first."));
		if (Item && IsWearSlot(Item->Slot))
		{
			if (ProficientInAnyHeld(Ch, Stack.Id))
			{
				bCanEquip = true;
				DoEquip = [CharId, Index](UWorld* W)
				{
					if (UDDGameStore* Store = UDDGameStore::Get(W))
					{
						Store->EquipItem(CharId, Index);
					}
					GPackPick = FPackPick{};
				};
			}
			else
			{
				EquipReason = Tx(TEXT("Your class cannot use this."));
			}
		}
		else
		{
			EquipReason = Tx(TEXT("Only worn items can be equipped."));
		}

		// Use: potions heal, mana crystals restore mana. The key is used on a lock, not here.
		const FName Effect = Item ? Item->Effect : NAME_None;
		if (Effect == FName(TEXT("heal")) || Effect == FName(TEXT("mana")))
		{
			bCanUse = true;
			DoUse = [CharId, Index](UWorld* W)
			{
				if (UDDGameStore* Store = UDDGameStore::Get(W))
				{
					Store->UseItem(CharId, Index);
				}
				GPackPick = FPackPick{};
			};
		}
		else
		{
			UseReason = Tx(TEXT("Nothing to use it on here."));
		}

		// Drop: the whole stack goes to the floor at the character's feet (DDGameStore::DropItem).
		if (Ch.SpotId.IsNone())
		{
			DropReason = Tx(TEXT("There is no floor to drop it on here."));
		}
		else
		{
			bCanDrop = true;
			const int32 Count = Stack.Count;
			DoDrop = [CharId, Index, Count](UWorld* W)
			{
				if (UDDGameStore* Store = UDDGameStore::Get(W))
				{
					Store->DropItem(CharId, Index, Count);
				}
				GPackPick = FPackPick{};
			};
		}
	}
	else
	{
		Detail.Add(DDMenuStyle::Text(Nothing));
	}

	TArray<TSharedRef<SWidget>> Buttons;
	Buttons.Add(Choice(bCanEquip, Tx(TEXT("Equip")), EquipReason, WeakWorld, DoEquip));
	Buttons.Add(Choice(bCanUse, Tx(TEXT("Use")), UseReason, WeakWorld, DoUse));
	Buttons.Add(Choice(bCanDrop, Tx(TEXT("Drop")), DropReason, WeakWorld, DoDrop));
	Buttons.Add(Choice(bCanUnequip, Tx(TEXT("Unequip")), UnequipReason, WeakWorld, DoUnequip));

	const TSharedRef<SBox> ListBox = SNew(SBox).HeightOverride(240.0f)[ PackList ];

	TArray<TSharedRef<SWidget>> Page;
	Page.Add(DDMenuStyle::Title(Tx(TEXT("Pack & Equipment"))));
	Page.Add(DDMenuStyle::Text(Tx(TEXT("Equipment")), DDMenuStyle::OldGold()));
	Page.Append(EquipRows);
	Page.Add(DDMenuStyle::Text(PackLine, DDMenuStyle::OldGold()));
	Page.Add(ListBox);
	Page.Add(DDMenuStyle::Column(Detail));
	Page.Add(DDMenuStyle::Row(Buttons));
	Page.Add(BackButton(WeakWorld));
	// T008 sw-menu-tidy-2 item 2: the page scrolls inside its panel, so the notes and Back button stay within the frame.
	return DDMenuStyle::Panel(
		SNew(SScrollBox)
		+ SScrollBox::Slot()
		[
			DDMenuStyle::Column(Page)
		]);
}

// ---------------------------------------------------------------------------------------------------------------
// Spells page (screens.md 3c)
// ---------------------------------------------------------------------------------------------------------------
TSharedRef<SWidget> DDMenuPages::Spells(UWorld* World)
{
	const TWeakObjectPtr<UWorld> WeakWorld(World);
	FDDCharacter Ch;
	if (!ActiveCharacter(World, Ch))
	{
		return NoCharacter(WeakWorld);
	}

	const FDDRules& R = FDDRules::Get();
	TArray<TSharedRef<SWidget>> Page;
	Page.Add(DDMenuStyle::Title(Tx(TEXT("Spells"))));

	// Known spells: name, mana cost, and a short effect line from the spell's own numbers.
	if (Ch.Spells.Num() == 0)
	{
		Page.Add(DDMenuStyle::Text(Tx(WordOr(TEXT("ui.spells.none"), TEXT("You know no spells yet.")))));
	}
	for (const FName SpellId : Ch.Spells)
	{
		const FDDSpell* Spell = R.FindSpell(SpellId);
		if (!Spell)
		{
			continue;
		}
		TArray<FString> What;
		if (Spell->DmgMax > 0)
		{
			What.Add(FString::Printf(TEXT("Damage %d-%d"), Spell->DmgMin, Spell->DmgMax));
		}
		if (Spell->HealMax > 0)
		{
			What.Add(FString::Printf(TEXT("Heals %d-%d"), Spell->HealMin, Spell->HealMax));
		}
		if (Spell->SlowPct > 0)
		{
			What.Add(FString::Printf(TEXT("Slows %d%%"), Spell->SlowPct));
		}
		if (What.Num() == 0)
		{
			What.Add(Pretty(Spell->Effect));
		}
		Page.Add(DDMenuStyle::Row({
			DDMenuStyle::Text(Tx(Spell->Name.IsEmpty() ? Pretty(SpellId) : Spell->Name)),
			DDMenuStyle::Text(Tx(FString::Printf(TEXT("Mana %d"), Spell->Mana)), DDMenuStyle::ArcaneTeal()),
			DDMenuStyle::Text(Tx(FString::Join(What, TEXT(", "))), DDMenuStyle::ArcaneTeal())
		}));
	}

	// Grey rows: each spell that a class of this character learns at a later level (spells.json "learn").
	{
		struct FLaterSpell
		{
			int32 Level;
			FString Text;
		};
		TArray<FLaterSpell> Later;
		for (const TPair<FName, FDDSpell>& Pair : R.SpellMap())
		{
			if (Ch.Spells.Contains(Pair.Key))
			{
				continue;
			}
			int32 BestLevel = -1;
			for (const FDDLearn& L : Pair.Value.Learn)
			{
				for (const FDDClassProgress& P : Ch.Classes)
				{
					if (P.ClassId == L.ClassId && L.Level > P.Level && (BestLevel < 0 || L.Level < BestLevel))
					{
						BestLevel = L.Level;
					}
				}
			}
			if (BestLevel >= 0)
			{
				Later.Add(FLaterSpell{ BestLevel, Pair.Value.Name.IsEmpty() ? Pretty(Pair.Key) : Pair.Value.Name });
			}
		}
		Later.Sort([](const FLaterSpell& A, const FLaterSpell& B) { return A.Level < B.Level; });
		for (const FLaterSpell& S : Later)
		{
			Page.Add(DDMenuStyle::Row({
				DDMenuStyle::Text(Tx(S.Text), DDMenuStyle::DungeonStone()),
				DDMenuStyle::Text(Tx(FString::Printf(TEXT("Learn at level %d"), S.Level)), DDMenuStyle::DungeonStone())
			}));
		}
	}

	// Quick places fill by themselves: known spells first, then potions, crystals and keys from the pack.
	TArray<FString> QuickNames;
	for (const FName SpellId : Ch.Spells)
	{
		const FDDSpell* Spell = R.FindSpell(SpellId);
		if (Spell)
		{
			QuickNames.Add(Spell->Name.IsEmpty() ? Pretty(SpellId) : Spell->Name);
		}
	}
	static const FName QuickEffects[3] = { FName(TEXT("heal")), FName(TEXT("mana")), FName(TEXT("open_lock_once")) };
	for (const FName WantEffect : QuickEffects)
	{
		for (const FDDItemStack& Stack : Ch.Pack)
		{
			const FDDItem* Item = R.FindItem(Stack.Id);
			if (!Item || Item->Effect != WantEffect)
			{
				continue;
			}
			QuickNames.Add(Stack.Count > 1 ? FString::Printf(TEXT("%s x%d"), *ItemName(Stack.Id), Stack.Count) : ItemName(Stack.Id));
		}
	}

	// Hotbar: six places, filled from QuickNames. No buttons: the places fill by themselves.
	Page.Add(DDMenuStyle::Text(Tx(WordOr(TEXT("ui.spells.hotbar"), TEXT("Hotbar"))), DDMenuStyle::OldGold()));
	TArray<TSharedRef<SWidget>> Slots;
	for (int32 i = 0; i < 6; ++i)
	{
		Slots.Add(DDMenuStyle::Panel(DDMenuStyle::Text(Tx(i < QuickNames.Num() ? QuickNames[i] : FString::FromInt(i + 1)), DDMenuStyle::DungeonStone())));
	}
	Page.Add(DDMenuStyle::Row(Slots));

	Page.Add(BackButton(WeakWorld));
	return DDMenuStyle::Panel(DDMenuStyle::Column(Page));
}
