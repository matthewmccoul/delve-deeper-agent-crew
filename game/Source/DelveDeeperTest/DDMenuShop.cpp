// Delve Deeper | DDMenuShop.cpp | Version 0.1 | Task T007
// Author: development-software-engineer (sw-ui-shop)
// Status: written, NOT built, NOT tested | Evidence: STATIC
// Pages DDMenuPages::Shop, DDMenuPages::Inn and DDMenuPages::Death (design: work/T007/design/screens.md, sections 5, 6a, 6b).
// Buying, selling, resting and the death choices go through DDServiceTown and UDDGameStore; numbers and words come from FDDRules.
// Layout is approximate Slate (the screen's absolute coordinates are not reproduced); see the proposal notes in the report.
// Walls and ceilings are full height in the reference; nothing here depends on the 1/8th test walls.

#include "DDMenu.h"
#include "DDAmbush.h" // T008 dungeon rest: a broken rest starts the ambush
#include "DDChest.h" // T008 dungeon rest: UDDChestSubsystem::Say for the ambush line
#include "DDMenuStyle.h"
#include "DDGameStore.h"
#include "DDServiceTown.h"
#include "DDRules.h"
#include "DDDemoGameMode.h" // T008 fallen: after a Wait the revived hero is placed in town (ApplyActiveCharacter)
#include "DDGameTypes.h"
#include "DDDemoGameMode.h"
#include "Engine/World.h"
#include "GameFramework/GameModeBase.h"
#include "Widgets/SCompoundWidget.h"
#include "Framework/Application/SlateApplication.h" // T007 mend-4: keyboard focus for the death page's Switch button
#include "DDWatchers.h" // T008 watchers: the shopkeeper's greeting and the town-talks page lines
#include "DDMapLibrary.h" // T008 haggle Part 1: ReadDataFile for watcher_lines.json (the shopkeeper's won and lost lines)
#include "Dom/JsonObject.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	// Words from words.json, through the rules singleton.
	FText Words(FName Key)
	{
		return FText::FromString(FDDRules::Get().Word(Key));
	}

	FText WordsWith(FName Key, const FString& BlankName, const FString& BlankValue)
	{
		TMap<FString, FString> Blanks;
		Blanks.Add(BlankName, BlankValue);
		return FText::FromString(FDDRules::Get().Word(Key, Blanks));
	}

	// The active adventurer of the current Game, if there is one.
	bool ActiveCharacter(const UWorld* World, FDDCharacter& Out)
	{
		UDDGameStore* Store = UDDGameStore::Get(World);
		return Store && Store->GetCharacter(Store->GetActiveCharacterId(), Out);
	}

	// The item id worn in the slot an item of this kind goes to (NAME_None when empty).
	FName WornIdFor(const FDDCharacter& C, EDDSlot Slot)
	{
		switch (Slot)
		{
		case EDDSlot::Weapon: return C.Equipment.Weapon.Id;
		case EDDSlot::Shield: return C.Equipment.Shield.Id;
		case EDDSlot::Helmet: return C.Equipment.Helmet.Id;
		case EDDSlot::Armor:  return C.Equipment.Armor.Id;
		default:              return NAME_None;
		}
	}

	// True when the item is in one of the four worn slots.
	bool IsWorn(const FDDCharacter& C, FName ItemId)
	{
		return !ItemId.IsNone() && (C.Equipment.Weapon.Id == ItemId || C.Equipment.Shield.Id == ItemId
			|| C.Equipment.Helmet.Id == ItemId || C.Equipment.Armor.Id == ItemId);
	}

	FString ItemName(FName ItemId)
	{
		const FDDItem* Item = FDDRules::Get().FindItem(ItemId);
		return Item ? Item->Name : ItemId.ToString();
	}

	// The stat line of an item, from its own numbers only (no new rules).
	FString StatLine(const FDDItem& Item)
	{
		FString Line;
		auto Add = [&Line](const FString& Part) { Line += (Line.IsEmpty() ? TEXT("") : TEXT("  ")) + Part; };
		if (Item.DmgMax > 0) Add(FString::Printf(TEXT("Damage %d-%d"), Item.DmgMin, Item.DmgMax));
		if (Item.Armor > 0) Add(FString::Printf(TEXT("Armour +%d"), Item.Armor));
		if (Item.Block > 0) Add(FString::Printf(TEXT("Block %d%%"), Item.Block));
		if (Item.SpellBonus > 0) Add(FString::Printf(TEXT("Spells +%d"), Item.SpellBonus));
		return Line;
	}

	// Why a purchase failed, in the words of ui.shop.* (checked in the order the player would meet them).
	FText BuyReason(const UWorld* World, const FDDCharacter& C, FName ItemId)
	{
		UDDGameStore* Store = UDDGameStore::Get(World);
		const int32 Qty = Store ? Store->StockQuantityOf(ItemId) : 0;
		// Same price ShopBuy charges: the stock line's price, moved by the buyer's charisma (rules-2).
		int32 BasePrice = FDDRules::Get().BuyPrice(ItemId);
		if (Store)
		{
			for (const FDDStockLine& L : Store->GetStock())
			{
				if (L.Id == ItemId)
				{
					BasePrice = L.Price;
				}
			}
		}
		int32 Price = FDDRules::Get().BuyPriceFor(BasePrice, Store ? Store->ActiveCharismaMod() : 0);
		if (Store)
		{
			Price = Store->HagglePriceFor(Store->GetActiveCharacterId(), Price, false); // T008 haggle: as ShopBuy
		}
		if (Qty <= 0)
		{
			return Words(TEXT("ui.shop.no_stock"));
		}
		if (C.Gold < Price)
		{
			return WordsWith(TEXT("ui.shop.no_gold"), TEXT("n"), FString::FromInt(Price - C.Gold));
		}
		if (C.Pack.Num() >= FDDRules::Get().Tuning().PackSlots)
		{
			return Words(TEXT("ui.shop.pack_full"));
		}
		return Words(TEXT("ui.shop.no_buy"));
	}

	// Selection and reason line of the Shop page. Shared by the closures, so it survives a redraw.
	struct FShopSelection
	{
		FName Item = NAME_None;   // the item picked on either side
		bool bSell = false;       // true when the picked item is in the pack
		int32 PackIndex = -1;     // pack slot when bSell
		FText Reason;             // last failed action, empty when none
		bool bAsking = false;     // T008 haggle: the question box is open (E or Enter asks, Esc cancels)
	};

	// Signature of the store state a page shows. The page rebuilds when this changes.
	FString StoreSignature(const UWorld* World)
	{
		UDDGameStore* Store = UDDGameStore::Get(World);
		if (!Store)
		{
			return FString();
		}
		const FDDGame Game = Store->GetCurrentGame();
		FString Sig = FString::Printf(TEXT("%d|%s|%d|"), Game.Day, *Store->GetActiveCharacterId(), Game.Characters.Num());
		// The class that earns XP at the next rest is part of the page, so a change rebuilds it.
		for (const FDDCharacter& SigCh : Game.Characters)
		{
			if (SigCh.Id == Store->GetActiveCharacterId()) Sig += SigCh.SelectedClass.ToString() + TEXT("|");
		}
		for (const FDDStockLine& Line : Store->GetStock())
		{
			Sig += FString::Printf(TEXT("%s:%d:%d;"), *Line.Id.ToString(), Line.Qty, Line.Price);
		}
		FDDCharacter C;
		if (Store->GetCharacter(Store->GetActiveCharacterId(), C))
		{
			Sig += FString::Printf(TEXT("|%d|%d|%d|%d|%d"), C.Gold, C.Pack.Num(), C.HitPoints, C.Mana, C.bDead ? 1 : 0);
			Sig += FString::Printf(TEXT("|h%d|%d"), C.HaggleDay, C.bHaggleWon ? 1 : 0); // T008 haggle state
		}
		return Sig;
	}
}

// A page that rebuilds its content when the store changes.
// The store's OnChanged is a dynamic multicast delegate: it can only be bound to a UFUNCTION on a UObject,
// and this file cannot declare one. So the page compares StoreSignature every frame and rebuilds on a change.
// (Open item for sw-join: a UFUNCTION on UDDMenu bound to OnChanged would replace this polling.)
class SDDStorePage : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SDDStorePage) {}
		SLATE_ARGUMENT(TFunction<TSharedRef<SWidget>()>, Build)
		SLATE_ARGUMENT(TFunction<FString()>, Signature)
		// T007 mend-4: optional; called every frame until it returns true (e.g. gives keyboard focus once the button exists).
		SLATE_ARGUMENT(TFunction<bool()>, FocusOnce)
		// T008 haggle: keys for the page. Runs before the focused button, so E, Enter and Esc can be taken by a question.
		SLATE_ARGUMENT(TFunction<FReply(const FKeyEvent&)>, Key)
	SLATE_END_ARGS()

	void Construct(const FArguments& InArgs)
	{
		BuildFn = InArgs._Build;
		SignatureFn = InArgs._Signature;
		FocusFn = InArgs._FocusOnce;
		KeyFn = InArgs._Key;
		LastSignature = SignatureFn();
		ChildSlot
		[
			BuildFn()
		];
	}

	virtual void Tick(const FGeometry& AllottedGeometry, const double InCurrentTime, const float InDeltaTime) override
	{
		SCompoundWidget::Tick(AllottedGeometry, InCurrentTime, InDeltaTime);
		const FString Now = SignatureFn();
		if (Now != LastSignature)
		{
			LastSignature = Now;
			ReplaceContent();
		}
		if (KeyFn && !bKeyFocusGiven)
		{
			bKeyFocusGiven = true; // T008 haggle: the Shop takes its keys from the moment it opens
			FSlateApplication::Get().SetKeyboardFocus(SharedThis(this), EFocusCause::SetDirectly);
		}
		if (FocusFn && FocusFn())
		{
			FocusFn = nullptr; // T007 mend-4: done once; the player's own focus is not taken back
		}
	}

	// T007: asks for a rebuild on the next frame, from a click. The rebuild runs in an active timer, not inside the
	// click, so the button that was clicked is not destroyed while it handles the click.
	void RequestRebuild()
	{
		RegisterActiveTimer(0.0f, FWidgetActiveTimerDelegate::CreateSP(this, &SDDStorePage::RebuildTimer));
	}

	// T008 haggle: a page with keys (the Shop) can take the keyboard focus itself, so its preview key handler is on the path.
	virtual bool SupportsKeyboardFocus() const override
	{
		return static_cast<bool>(KeyFn);
	}

	// T008 haggle: the page sees the key first; a handled key asks for a rebuild so the reason line shows.
	virtual FReply OnPreviewKeyDown(const FGeometry& MyGeometry, const FKeyEvent& InKeyEvent) override
	{
		if (!KeyFn)
		{
			return FReply::Unhandled();
		}
		FReply Result = KeyFn(InKeyEvent);
		if (Result.IsEventHandled())
		{
			RequestRebuild();
		}
		return Result;
	}

private:
	EActiveTimerReturnType RebuildTimer(double InCurrentTime, float InDeltaTime)
	{
		LastSignature = SignatureFn();
		ReplaceContent();
		return EActiveTimerReturnType::Stop;
	}

	// Replaces the page body. A rebuild destroys the focused button, so if the focus was on this page, it is given
	// back to the page afterwards; the page then keeps taking its keys (T008 haggle: H after a win).
	void ReplaceContent()
	{
		const bool bHadFocus = HasKeyboardFocus() || HasFocusedDescendants();
		ChildSlot
		[
			BuildFn()
		];
		if (KeyFn && bHadFocus)
		{
			FSlateApplication::Get().SetKeyboardFocus(SharedThis(this), EFocusCause::SetDirectly);
		}
	}

	TFunction<TSharedRef<SWidget>()> BuildFn;
	TFunction<FString()> SignatureFn;
	TFunction<bool()> FocusFn; // T007 mend-4: null once done or when not asked for
	TFunction<FReply(const FKeyEvent&)> KeyFn; // T008 haggle: null when the page takes no keys
	bool bKeyFocusGiven = false; // T008 haggle: the page has taken the keyboard focus once, on opening
	FString LastSignature;
};

namespace
{
	// The Shop page body: for sale (left), your pack (right), item detail, Buy / Sell / Leave.
	// T008 haggle helpers, defined below.
	void StartHaggle(UWorld* World, TSharedRef<FShopSelection> Sel);
	FReply ShopKey(UWorld* World, TSharedRef<FShopSelection> Sel, const FKeyEvent& InKeyEvent);

	TSharedRef<SWidget> BuildShop(UWorld* World, TSharedRef<FShopSelection> Sel)
	{
		FDDCharacter C;
		UDDGameStore* Store = UDDGameStore::Get(World);
		if (!Store || !ActiveCharacter(World, C))
		{
			return DDMenuStyle::Panel(DDMenuStyle::Text(Words(TEXT("ui.shop.none"))));
		}

		// Shopkeeper strip and gold.
		TSharedRef<SWidget> Gold = DDMenuStyle::Text(
			FText::FromString(FString::Printf(TEXT("%s %d"), *Words(TEXT("ui.shop.gold")).ToString(), C.Gold)),
			DDMenuStyle::OldGold());

		// T008 haggle: a won haggle holds for today only; its marker shows beside the prices it changed.
		const bool bHaggledToday = Store->HaggleWonToday(Store->GetActiveCharacterId());
		const FString HaggledMark = bHaggledToday ? TEXT("   ") + Words(TEXT("ui.shop.price.haggled")).ToString() : FString();

		// For sale. Bought-out lines stay listed as sold out; they are not restocked by this page.
		TArray<TSharedRef<SWidget>> ForSale;
		ForSale.Add(DDMenuStyle::Title(Words(TEXT("ui.shop.for_sale"))));
		for (const FDDStockLine& Line : Store->GetStock())
		{
			const FName Id = Line.Id;
			const bool bGone = Line.Qty <= 0;
			const FString Label = bGone
				? FString::Printf(TEXT("%s   %s"), *ItemName(Id), *Words(TEXT("ui.shop.sold_out")).ToString())
				: FString::Printf(TEXT("%s   %d%s"), *ItemName(Id), Store->HagglePriceFor(Store->GetActiveCharacterId(), FDDRules::Get().BuyPriceFor(Line.Price, Store->ActiveCharismaMod()), false), *HaggledMark); // shown = paid (rules-2, T008 haggle)
			ForSale.Add(DDMenuStyle::Button(FText::FromString(Label), FOnClicked::CreateLambda([Sel, Id]()
			{
				Sel->Item = Id;
				Sel->bSell = false;
				Sel->PackIndex = -1;
				Sel->Reason = FText::GetEmpty();
				return FReply::Handled();
			})));
		}

		// Your pack. Worn items show "(worn)" and cannot be sold until taken off.
		TArray<TSharedRef<SWidget>> PackRows;
		PackRows.Add(DDMenuStyle::Title(Words(TEXT("ui.shop.your_pack"))));
		for (int32 Index = 0; Index < C.Pack.Num(); ++Index)
		{
			const FName Id = C.Pack[Index].Id;
			const bool bWorn = IsWorn(C, Id);
			FString Label = FString::Printf(TEXT("%s   %d%s"), *ItemName(Id), Store->HagglePriceFor(Store->GetActiveCharacterId(), FDDRules::Get().SellPriceFor(FDDRules::Get().SellPrice(Id), Store->ActiveCharismaMod()), true), *HaggledMark);
			if (bWorn)
			{
				Label += TEXT("   ") + Words(TEXT("ui.shop.worn_mark")).ToString();
			}
			PackRows.Add(DDMenuStyle::Button(FText::FromString(Label), FOnClicked::CreateLambda([Sel, Id, Index]()
			{
				Sel->Item = Id;
				Sel->bSell = true;
				Sel->PackIndex = Index;
				Sel->Reason = FText::GetEmpty();
				return FReply::Handled();
			})));
		}

		// Detail of the picked item, with the comparison against what is worn in its slot.
		TArray<TSharedRef<SWidget>> Detail;
		if (Sel->Item.IsNone())
		{
			Detail.Add(DDMenuStyle::Text(Words(TEXT("ui.shop.pick"))));
		}
		else if (const FDDItem* Picked = FDDRules::Get().FindItem(Sel->Item))
		{
			Detail.Add(DDMenuStyle::ItemPicture(Sel->Item, 160.f));
			Detail.Add(DDMenuStyle::Title(FText::FromString(ItemName(Sel->Item))));
			Detail.Add(DDMenuStyle::Text(FText::FromString(StatLine(*Picked))));
			const FName Worn = WornIdFor(C, Picked->Slot);
			Detail.Add(DDMenuStyle::Text(FText::FromString(FString::Printf(TEXT("%s %s"),
				*Words(TEXT("ui.shop.you_wear")).ToString(),
				Worn.IsNone() ? *Words(TEXT("ui.shop.nothing")).ToString() : *ItemName(Worn)))));
			Detail.Add(DDMenuStyle::Text(FText::FromString(FString::Printf(TEXT("%s %s"),
				*Words(TEXT("ui.shop.this")).ToString(), *StatLine(*Picked)))));
		}

		// Buy, Sell, Leave.
		TSharedRef<SWidget> BuyButton = DDMenuStyle::Button(Words(TEXT("ui.shop.buy")), FOnClicked::CreateLambda([World, Sel]()
		{
			FDDCharacter Now;
			if (Sel->Item.IsNone() || Sel->bSell || !ActiveCharacter(World, Now))
			{
				return FReply::Handled();
			}
			if (DDServiceTown::BuyItem(World, Sel->Item))
			{
				Sel->Reason = FText::GetEmpty();
			}
			else
			{
				Sel->Reason = BuyReason(World, Now, Sel->Item);
			}
			return FReply::Handled();
		}));
		TSharedRef<SWidget> SellButton = DDMenuStyle::Button(Words(TEXT("ui.shop.sell")), FOnClicked::CreateLambda([World, Sel]()
		{
			if (!Sel->bSell || Sel->PackIndex < 0)
			{
				return FReply::Handled();
			}
			FDDCharacter Now;
			const bool bWorn = ActiveCharacter(World, Now) && IsWorn(Now, Sel->Item);
			if (DDServiceTown::SellItem(World, Sel->PackIndex))
			{
				Sel->Reason = FText::GetEmpty();
				Sel->bSell = false;
				Sel->PackIndex = -1;
			}
			else
			{
				Sel->Reason = bWorn ? Words(TEXT("ui.shop.worn")) : Words(TEXT("ui.shop.no_buy"));
			}
			return FReply::Handled();
		}));
		// T008 haggle: once a day per hero; greyed (not offered) when the shopkeeper is hostile or today is used.
		const FString HaggleWho = Store->GetActiveCharacterId();
			const bool bHaggleOpen = Store->CanHaggle(HaggleWho);
			const bool bHaggleHostile = Store->ShopkeeperStage(HaggleWho) <= -2;
			// The reason stands beside the greyed button: why there is no haggling now.
			const FText HaggleWhy = bHaggleOpen ? FText::GetEmpty() : Words(bHaggleHostile ? TEXT("ui.shop.haggle.hostile") : TEXT("ui.shop.haggle.used"));
			TSharedRef<SWidget> HaggleButton = DDMenuStyle::GreyableButton(Words(TEXT("ui.shop.haggle")), FOnClicked::CreateLambda([World, Sel]()
		{
			StartHaggle(World, Sel);
			return FReply::Handled();
		}), !bHaggleOpen);
		TSharedRef<SWidget> LeaveButton = DDMenuStyle::Button(Words(TEXT("ui.shop.leave")), FOnClicked::CreateLambda([World]()
		{
			if (UDDMenu* Menu = UDDMenu::Get(World))
			{
				Menu->Close();
			}
			return FReply::Handled();
		}));

		TArray<TSharedRef<SWidget>> Lists;
		Lists.Add(DDMenuStyle::Column(ForSale));
		Lists.Add(DDMenuStyle::Column(PackRows));

		TArray<TSharedRef<SWidget>> Actions;
		Actions.Add(BuyButton);
		Actions.Add(SellButton);
		if (bHaggleOpen)
			{
				Actions.Add(HaggleButton);
			}
			else
			{
				// Greyed: the reason is written beside the button.
				TArray<TSharedRef<SWidget>> HaggleRowItems;
				HaggleRowItems.Add(HaggleButton);
				HaggleRowItems.Add(DDMenuStyle::Text(HaggleWhy));
				Actions.Add(DDMenuStyle::Row(HaggleRowItems));
			}
		Actions.Add(LeaveButton);

		TArray<TSharedRef<SWidget>> Body;
		Body.Add(Gold);
		// T008 watchers: the shopkeeper greets the hero by stage (empty when there is no usable line)
		FDDCharacter Greeter;
		if (ActiveCharacter(World, Greeter))
		{
			const FString Greeting = DDWatchers::ShopkeeperGreeting(Greeter);
			if (!Greeting.IsEmpty())
			{
				Body.Add(DDMenuStyle::Text(FText::FromString(Greeting)));
			}
		}
		Body.Add(DDMenuStyle::Row(Lists));
		Body.Add(DDMenuStyle::Column(Detail));
		Body.Add(DDMenuStyle::Row(Actions));
		Body.Add(DDMenuStyle::Text(Sel->Reason.IsEmpty() ? FText::GetEmpty() : Sel->Reason, DDMenuStyle::OldGold()));
		return DDMenuStyle::Panel(DDMenuStyle::Column(Body));
	}
}

namespace
{
	// T008 haggle (talk-rules.md section 6). Once a day per hero; the result is shown as a line in the reason text.
		void StartHaggle(UWorld* World, TSharedRef<FShopSelection> Sel)
		{
			UDDGameStore* Store = UDDGameStore::Get(World);
			FDDCharacter Now;
			if (!Store || !ActiveCharacter(World, Now))
			{
				return;
			}
			if (Sel->Item.IsNone())
			{
				Sel->Reason = Words(TEXT("ui.shop.haggle.pick"));
				return;
			}
			if (!Store->CanHaggle(Store->GetActiveCharacterId()))
			{
				const bool bHostile = Store->ShopkeeperStage(Store->GetActiveCharacterId()) <= -2;
				Sel->Reason = Words(bHostile ? TEXT("ui.shop.haggle.hostile") : TEXT("ui.shop.haggle.used"));
				return;
			}
			Sel->bAsking = true;
			Sel->Reason = Words(TEXT("ui.shop.haggle.ask"));
		}

		// T008 haggle Part 1: the price the shop list shows for an item, after any haggle (the same formulas as BuyReason and the list).
		int32 ShopPriceOf(UDDGameStore* Store, FName ItemId, bool bSell)
		{
			if (bSell)
			{
				return Store->HagglePriceFor(Store->GetActiveCharacterId(), FDDRules::Get().SellPriceFor(FDDRules::Get().SellPrice(ItemId), Store->ActiveCharismaMod()), true);
			}
			int32 BasePrice = FDDRules::Get().BuyPrice(ItemId);
			for (const FDDStockLine& L : Store->GetStock())
			{
				if (L.Id == ItemId)
				{
					BasePrice = L.Price;
				}
			}
			return Store->HagglePriceFor(Store->GetActiveCharacterId(), FDDRules::Get().BuyPriceFor(BasePrice, Store->ActiveCharismaMod()), false);
		}

		// T008 haggle Part 1: one of the shopkeeper's won or lost lines from watcher_lines.json, blanks filled.
		// Empty when the file or the line is missing; the caller then shows the generic words instead.
		FString ShopkeeperHaggleLine(bool bWon, const FString& Price, const FString& Item, const FString& Hero)
		{
			FString Text;
			FString Error;
			if (!UDDMapLibrary::ReadDataFile(TEXT("watcher_lines.json"), Text, Error))
			{
				return FString();
			}
			TSharedPtr<FJsonObject> Root;
			TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(Text);
			if (!FJsonSerializer::Deserialize(Reader, Root) || !Root.IsValid())
			{
				return FString();
			}
			const TSharedPtr<FJsonObject>* Shop = nullptr;
			if (!Root->TryGetObjectField(TEXT("shopkeeper"), Shop) || !Shop || !Shop->IsValid())
			{
				return FString();
			}
			const TArray<TSharedPtr<FJsonValue>>* Lines = nullptr;
			if (!(*Shop)->TryGetArrayField(bWon ? TEXT("haggle_won") : TEXT("haggle_lost"), Lines) || !Lines || Lines->Num() == 0)
			{
				return FString();
			}
			FString Pick;
			if (!(*Lines)[FMath::RandRange(0, Lines->Num() - 1)]->TryGetString(Pick))
			{
				return FString();
			}
			Pick.ReplaceInline(TEXT("{price}"), *Price);
			Pick.ReplaceInline(TEXT("{item}"), *Item);
			Pick.ReplaceInline(TEXT("{hero}"), *Hero);
			return Pick;
		}

		void RunHaggle(UWorld* World, TSharedRef<FShopSelection> Sel)
		{
			Sel->bAsking = false;
			UDDGameStore* Store = UDDGameStore::Get(World);
			if (!Store)
			{
				return;
			}
			const int32 Result = Store->ShopHaggle(Store->GetActiveCharacterId());
			if (Result < 0)
			{
				Sel->Reason = Words(TEXT("ui.shop.haggle.used"));
				return;
			}
			// The shopkeeper says one of his lines; {price} is the price now in force for this item (after a win, the haggled price).
			FDDCharacter Now;
			ActiveCharacter(World, Now);
			const FString Said = ShopkeeperHaggleLine(Result == 1, FString::FromInt(ShopPriceOf(Store, Sel->Item, Sel->bSell)), ItemName(Sel->Item), Now.Name);
			if (!Said.IsEmpty())
			{
				Sel->Reason = FText::FromString(Said);
				return;
			}
			Sel->Reason = Words(Result == 1 ? TEXT("ui.shop.haggle.won") : TEXT("ui.shop.haggle.lost"));
		}

		// Keys of the Shop page: H starts a haggle; while the question box is open E or Enter asks and Esc cancels.
		FReply ShopKey(UWorld* World, TSharedRef<FShopSelection> Sel, const FKeyEvent& InKeyEvent)
		{
			const FKey Key = InKeyEvent.GetKey();
			if (Sel->bAsking)
			{
				if (Key == EKeys::E || Key == EKeys::Enter)
				{
					RunHaggle(World, Sel);
					return FReply::Handled();
				}
				if (Key == EKeys::Escape)
				{
					Sel->bAsking = false;
					Sel->Reason = FText::GetEmpty();
					return FReply::Handled();
				}
				return FReply::Unhandled();
			}
			if (Key == EKeys::H)
			{
				StartHaggle(World, Sel);
				return FReply::Handled();
			}
			return FReply::Unhandled();
		}

		// T008 watchers: the morning page ("Day N - The town talks"). It shows the day, up to three lines the
	// town says, or one of three quiet lines when nobody changed. Lines come from DDWatchers::MorningLines.
	void AddTownTalks(TArray<TSharedRef<SWidget>>& Box, int32 Day)
	{
		Box.Add(DDMenuStyle::Title(FText::FromString(FString::Printf(TEXT("Day %d - The town talks"), Day))));
		const TArray<FString> Lines = DDWatchers::MorningLines();
		if (Lines.Num() == 0)
		{
			// T008 quiet morning (replaces the old empty-page line): one of three lines, rotated by the day.
				static const TCHAR* const QuietLines[3] = {
					TEXT("The town goes about its morning. If anyone marked what you did, they are keeping it to themselves."),
					TEXT("Smoke from the chimneys, carts at the mine mouth. Nobody has a word for you this morning. That is not the same as nobody watching."),
					TEXT("A quiet morning. The shop unbolts its door, Hobb counts his coins, and the drain says nothing. Whatever was seen is being kept."),
				};
				Box.Add(DDMenuStyle::Text(FText::FromString(FString(QuietLines[FMath::Abs(Day) % 3]))));
			return;
		}
		for (const FString& Line : Lines)
		{
			Box.Add(DDMenuStyle::Text(FText::FromString(Line)));
		}
	}

	// T008 watchers: E, Enter or Esc closes the morning page once it has been answered (same as Continue).
	FReply MorningKey(UWorld* World, bool bAnswered, const FKeyEvent& InKeyEvent)
	{
		const FKey Key = InKeyEvent.GetKey();
		if (!bAnswered || (Key != EKeys::E && Key != EKeys::Enter && Key != EKeys::Escape))
		{
			return FReply::Unhandled();
		}
		if (UDDMenu* Menu = UDDMenu::Get(World))
		{
			Menu->Close();
		}
		return FReply::Handled();
	}

	// T008: with more than one class, the player picks the class that earns XP at the next rest (GDD: "When resting...").
	// Same buttons as the dungeon rest; the store applies the choice in InnRest and DungeonRest.
	static void AddXpClassButtons(UWorld* World, TArray<TSharedRef<SWidget>>& Box)
	{
		UDDGameStore* ClassStore = UDDGameStore::Get(World);
		if (!ClassStore)
		{
			return;
		}
		const FString ActiveId = ClassStore->GetActiveCharacterId();
		for (const FDDCharacter& Ch : ClassStore->GetCharacters())
		{
			if (Ch.Id != ActiveId || Ch.Classes.Num() < 2) continue;
			for (const FDDClassProgress& P : Ch.Classes)
			{
				const FName PickId = P.ClassId;
				FString Name = PickId.ToString();
				if (Name.Len() > 0) Name[0] = FChar::ToUpper(Name[0]);
				const FText Label = FText::FromString(FString::Printf(TEXT("%sXP to %s"),
					PickId == Ch.SelectedClass ? TEXT("[now] ") : TEXT(""), *Name));
				Box.Add(DDMenuStyle::Button(Label, FOnClicked::CreateLambda([World, ActiveId, PickId]()
				{
					if (UDDGameStore* S = UDDGameStore::Get(World))
					{
						S->SetSelectedClass(ActiveId, PickId);
					}
					return FReply::Handled();
				})));
			}
		}
	}

	// Inn page: the question box, then the morning. The rest itself is DDServiceTown::RestAtInn.
	struct FInnSelection
	{
		bool bAnswered = false;   // the player chose Yes or No
		bool bRested = false;     // the rest went through
		int32 Day = 0;            // the day shown after the rest
	};

	TSharedRef<SWidget> BuildInn(UWorld* World, TSharedRef<FInnSelection> Sel)
	{
		if (!Sel->bAnswered)
		{
			TSharedRef<SWidget> Yes = DDMenuStyle::Button(Words(TEXT("ui.inn.yes")), FOnClicked::CreateLambda([World, Sel]()
			{
				Sel->bAnswered = true;
				Sel->bRested = DDServiceTown::RestAtInn(World);
					if (Sel->bRested) // T008 hid-lines: the message log records a successful rest, at the inn too (GDD, Message log)
					{
						UDDChestSubsystem::Say(World, TEXT("Info"), FDDRules::Get().Word(FName(TEXT("rest.wake"))));
					}
				if (UDDGameStore* Store = UDDGameStore::Get(World))
				{
					Sel->Day = Store->GetCurrentGame().Day;
				}
				return FReply::Handled();
			}));
			TSharedRef<SWidget> No = DDMenuStyle::Button(Words(TEXT("ui.inn.no")), FOnClicked::CreateLambda([World]()
			{
				if (UDDMenu* Menu = UDDMenu::Get(World))
				{
					Menu->Close();
				}
				return FReply::Handled();
			}));
			TArray<TSharedRef<SWidget>> Box;
			Box.Add(DDMenuStyle::Title(Words(TEXT("ui.inn.ask"))));
	AddXpClassButtons(World, Box);
			Box.Add(DDMenuStyle::Row({ Yes, No }));
			return DDMenuStyle::Panel(DDMenuStyle::Column(Box));
		}

		// After the answer: the town talks (day and lines), and Continue (which closes the page).
		TArray<TSharedRef<SWidget>> Morning;
		if (Sel->bRested)
		{
			AddTownTalks(Morning, Sel->Day);
		}
		else
		{
			Morning.Add(DDMenuStyle::Text(Words(TEXT("ui.inn.failed"))));
		}
		Morning.Add(DDMenuStyle::Button(Words(TEXT("ui.inn.continue")), FOnClicked::CreateLambda([World]()
		{
			if (UDDMenu* Menu = UDDMenu::Get(World))
			{
				Menu->Close();
			}
			return FReply::Handled();
		})));
		return DDMenuStyle::Panel(DDMenuStyle::Column(Morning));
	}

	// Death page: Wait or Switch for the active adventurer, who has just died.
	struct FDeathSelection
	{
		bool bSwitchOpen = false;  // the Switch list is showing
		bool bWaited = false;      // Wait was chosen
		int32 FoundDay = 0;        // the day the body is found (Wait)
		FText Reason;              // last failed Switch, empty when none
		TWeakPtr<SDDStorePage> Page; // T007: the page that shows this selection; clicks ask it to rebuild
		TWeakPtr<SWidget> SwitchButtonWidget; // T007 mend-4: the Switch button, so it can take keyboard focus
	};

	// T008: does this hero's body still lie where it fell?
	bool BodyLies(UDDGameStore* Store, const FString& Id)
	{
		const FDDGame Game = Store->GetCurrentGame(); // a copy: it must outlive the pointer into it
		const FDDBody* Found = Game.Bodies.FindByPredicate([&Id](const FDDBody& B) { return B.CharacterId == Id; });
		return Found && Found->State == EDDBodyState::Lying;
	}

	TSharedRef<SWidget> BuildDeath(UWorld* World, TSharedRef<FDeathSelection> Sel)
	{
		FDDCharacter Dead;
		UDDGameStore* Store = UDDGameStore::Get(World);
		// T008 fallen: after Wait the store may already have revived the hero, so the wait result still shows.
		if (!Store || !ActiveCharacter(World, Dead) || (!Dead.bDead && !Sel->bWaited))
		{
			return DDMenuStyle::Panel(DDMenuStyle::Text(Words(TEXT("ui.death.nothing"))));
		}

		TArray<TSharedRef<SWidget>> Body;
		if (Dead.bDead)
		{
			Body.Add(DDMenuStyle::Title(Words(TEXT("ui.death.title"))));
		}
		Body.Add(DDMenuStyle::Text(FText::FromString(Dead.Name)));
		if (Dead.bDead)
		{
			// T008: the body lies where it fell, or somebody has brought it to the healer and the fee is still owed.
			Body.Add(DDMenuStyle::Text(Words(BodyLies(Store, Dead.Id) ? TEXT("ui.death.summary") : TEXT("ui.death.at_healer"))));
		}

		if (Sel->bWaited)
		{
			// Wait was chosen: the found line, then Continue (closes the page).
			Body.Add(DDMenuStyle::Text(WordsWith(TEXT("ui.death.found"), TEXT("day"), FString::FromInt(Sel->FoundDay))));
			// T008 fallen: the one-line account of the wait (days passed; revived, waiting for gold, or gone).
			Body.Add(DDMenuStyle::Text(FText::FromString(Store->GetLastWaitNote())));
			Body.Add(DDMenuStyle::LightButton(Words(TEXT("ui.death.continue")), FOnClicked::CreateLambda([World, Sel]()
			{
				// T008: the fee could not be paid, so the body waits at the healer (the lead's ruling, December 24). This hero
				// cannot go on; the page stays and says the body waits at the healer's for the fee.
				FDDCharacter Still;
				if (ActiveCharacter(World, Still) && Still.bDead)
				{
					Sel->bWaited = false;
					Sel->bSwitchOpen = false; // T008 item 6: the body is at the healer's; nobody is sent for it
					if (TSharedPtr<SDDStorePage> P = Sel->Page.Pin())
					{
						P->RequestRebuild();
					}
					return FReply::Handled();
				}
				if (UDDMenu* Menu = UDDMenu::Get(World))
				{
					Menu->Close();
				}
				// T008 fallen: a revived hero is alive and in town now; place them there (the level changes to town).
				FDDCharacter Who;
				if (ActiveCharacter(World, Who) && !Who.bDead)
				{
					if (ADDDemoGameMode* Mode = World ? Cast<ADDDemoGameMode>(World->GetAuthGameMode()) : nullptr)
					{
						Mode->ApplyActiveCharacter();
					}
				}
				return FReply::Handled();
			})));
			return DDMenuStyle::Panel(DDMenuStyle::Column(Body));
		}

		// Wait: one daily update for the whole wait (the store runs it inside ChooseWait).
		const FString DeadId = Dead.Id;
		TSharedRef<SWidget> WaitButton = DDMenuStyle::LightButton(Words(TEXT("ui.death.wait_button")), FOnClicked::CreateLambda([World, Sel, DeadId]()
		{
			UDDGameStore* Now = UDDGameStore::Get(World);
			if (!Now)
			{
				return FReply::Handled();
			}
			const int32 DayBefore = Now->GetCurrentGame().Day;
			int32 Days = 0;
			if (Now->ChooseWait(DeadId, Days))
			{
				Sel->bWaited = true;
				Sel->FoundDay = DayBefore + Days;
					if (TSharedPtr<SDDStorePage> P = Sel->Page.Pin())
					{
						P->RequestRebuild();
					}
			}
			return FReply::Handled();
		}));
		// Waiting is for a body that still lies where it fell.
		if (BodyLies(Store, Dead.Id))
		{
			Body.Add(WaitButton);
			Body.Add(DDMenuStyle::Text(Words(TEXT("ui.death.wait"))));
		}

		// T008 sw-fetch-2: a body already at the healer's is not fetched. The page still offers the living heroes and New
		// character (so the player can go on), but no Switch button, and nobody is sent for the body.
		const bool bLies = BodyLies(Store, Dead.Id);

		// Switch: opens the list of living characters of this Game, plus New Character.
		TSharedRef<SWidget> SwitchButton = DDMenuStyle::LightButton(Words(TEXT("ui.death.switch_button")), FOnClicked::CreateLambda([Sel]()
		{
			Sel->bSwitchOpen = !Sel->bSwitchOpen;
			// T007 mend-4: route 1 is the mouse; route 2 is Enter on the focused button (the pointer is not over it).
			if (TSharedPtr<SDDStorePage> P = Sel->Page.Pin())
			{
				P->RequestRebuild();
			}
			return FReply::Handled();
		}));
		Sel->SwitchButtonWidget = SwitchButton; // T007 mend-4: for keyboard focus and the route probe
			if (bLies) Body.Add(SwitchButton); // T008 sw-fetch-2: no Switch button at the healer's
		// T008 sw-fetch-2: at the healer's, the line offers the living heroes and New character instead of Switch.
			Body.Add(DDMenuStyle::Text(Words(bLies ? TEXT("ui.death.switch") : TEXT("ui.death.at_healer_pick"))));

		if (Sel->bSwitchOpen || !bLies) // T008 sw-fetch-2: at the healer's the list is always open
		{
			TArray<TSharedRef<SWidget>> Living;
			for (const FDDCharacter& Other : Store->GetCharacters())
			{
				if (Other.bDead || Other.bPermanentlyDead || Other.Id == DeadId)
				{
					continue;
				}
				const FString RetrieverId = Other.Id;
				Living.Add(DDMenuStyle::LightButton(FText::FromString(Other.Name), FOnClicked::CreateLambda([World, Sel, DeadId, RetrieverId, bLies]()
				{
					UDDGameStore* Now = UDDGameStore::Get(World);
					bool bMarked = false;
						// T008: ChooseSwitch writes down who goes for the body, when there is one to fetch. It does not change who is
					// played, so SwitchCharacter does that; without it the dead hero stayed the active one.
					if (Now)
					{
						// T008 sw-fetch-2: a body still lying is marked for the retriever; a body at the healer's needs no marking.
							bMarked = bLies ? Now->ChooseSwitch(DeadId, RetrieverId) : true;
					}
					if (Now && bMarked && Now->SwitchCharacter(RetrieverId))
					{
						// T007: the retriever is now active; place their pawn (or travel to where they stand). The body stays.
						if (ADDDemoGameMode* Mode = World ? Cast<ADDDemoGameMode>(World->GetAuthGameMode()) : nullptr)
						{
							Mode->ApplyActiveCharacter();
						}
						if (UDDMenu* Menu = UDDMenu::Get(World))
						{
							Menu->Close();
						}
					}
					else
					{
						Sel->Reason = Words(TEXT("ui.death.none"));
					}
					return FReply::Handled();
				})));
			}
			Living.Add(DDMenuStyle::LightButton(Words(TEXT("ui.death.new_character")), FOnClicked::CreateLambda([World]()
			{
				if (UDDMenu* Menu = UDDMenu::Get(World))
				{
					Menu->PressNewCharacter();
				}
				return FReply::Handled();
			})));
			if (Living.Num() == 1)
			{
				// Only New Character can go: say so.
				Body.Add(DDMenuStyle::Text(Words(bLies ? TEXT("ui.death.none") : TEXT("ui.death.healer_none"))));
			}
			Body.Add(DDMenuStyle::Column(Living));
		}
		if (!Sel->Reason.IsEmpty())
		{
			Body.Add(DDMenuStyle::Text(Sel->Reason, DDMenuStyle::OldGold()));
		}
		return DDMenuStyle::Panel(DDMenuStyle::Column(Body));
	}
}

// ---------------------------------------------------------------------------------------------
// Public pages (declared in DDMenu.h, namespace DDMenuPages)
// ---------------------------------------------------------------------------------------------

TSharedRef<SWidget> DDMenuPages::Shop(UWorld* World)
{
	TSharedRef<FShopSelection> Sel = MakeShared<FShopSelection>();
	return SNew(SDDStorePage)
		.Build([World, Sel]() { return BuildShop(World, Sel); })
		.Key([World, Sel](const FKeyEvent& InKeyEvent) { return ShopKey(World, Sel, InKeyEvent); })
		.Signature([World]() { return StoreSignature(World); });
}

TSharedRef<SWidget> DDMenuPages::Inn(UWorld* World)
{
	TSharedRef<FInnSelection> Sel = MakeShared<FInnSelection>();
	return SNew(SDDStorePage)
		.Build([World, Sel]() { return BuildInn(World, Sel); })
		.Key([World, Sel](const FKeyEvent& InKeyEvent) { return MorningKey(World, Sel->bAnswered, InKeyEvent); })
		.Signature([World]() { return StoreSignature(World); });
}

// T008 dungeon rest page (Z key). The hunted check is made by the key before this page opens.
// Yes asks the store for a dungeon rest; an ambush closes the page, says the line and starts DDAmbush::Begin.
struct FRestSelection
{
	bool bAnswered = false;
	EDDRestOutcome Outcome = EDDRestOutcome::Refused;
	int32 Day = 0;
};

static TSharedRef<SWidget> BuildRest(UWorld* World, TSharedRef<FRestSelection> Sel)
{
	if (!Sel->bAnswered)
	{
		TArray<TSharedRef<SWidget>> Box;
		Box.Add(DDMenuStyle::Title(Words(TEXT("rest.ask"))));
			// With more than one class, the player picks the class that earns XP until the next rest (GDD: "When resting...").
			if (UDDGameStore* ClassStore = UDDGameStore::Get(World))
			{
				const FString ActiveId = ClassStore->GetActiveCharacterId();
				for (const FDDCharacter& Ch : ClassStore->GetCharacters())
				{
					if (Ch.Id != ActiveId || Ch.Classes.Num() < 2) continue;
					for (const FDDClassProgress& P : Ch.Classes)
					{
						const FName PickId = P.ClassId;
						FString Name = PickId.ToString();
						if (Name.Len() > 0) Name[0] = FChar::ToUpper(Name[0]);
						const FText Label = FText::FromString(FString::Printf(TEXT("%sXP to %s"),
							PickId == Ch.SelectedClass ? TEXT("[now] ") : TEXT(""), *Name));
						Box.Add(DDMenuStyle::Button(Label, FOnClicked::CreateLambda([World, ActiveId, PickId]()
						{
							if (UDDGameStore* S = UDDGameStore::Get(World))
							{
								S->SetSelectedClass(ActiveId, PickId);
							}
							return FReply::Handled();
						})));
					}
				}
			}
		Box.Add(DDMenuStyle::Row({
			DDMenuStyle::Button(Words(TEXT("ui.inn.yes")), FOnClicked::CreateLambda([World, Sel]()
			{
				Sel->bAnswered = true;
				UDDGameStore* Store = UDDGameStore::Get(World);
				if (!Store)
				{
					return FReply::Handled();
				}
				Sel->Outcome = Store->DungeonRest(Store->GetActiveCharacterId(), false);
				if (Sel->Outcome == EDDRestOutcome::Rested) // T008 hid-lines: a successful dungeon rest is logged too
				{
					UDDChestSubsystem::Say(World, TEXT("Info"), FDDRules::Get().Word(FName(TEXT("rest.wake"))));
				}
				Sel->Day = Store->GetCurrentGame().Day;
				if (Sel->Outcome == EDDRestOutcome::Ambushed)
				{
					UDDMenu::Get(World)->Close();
					UDDChestSubsystem::Say(World, TEXT("Info"), FDDRules::Get().Word(FName(TEXT("rest.ambush"))));
					DDAmbush::Begin(World);
				}
				return FReply::Handled();
			})),
			DDMenuStyle::Button(Words(TEXT("ui.inn.no")), FOnClicked::CreateLambda([World]()
			{
				UDDMenu::Get(World)->Close();
				return FReply::Handled();
			}))
		}));
		return DDMenuStyle::Panel(DDMenuStyle::Column(Box));
	}

	TArray<TSharedRef<SWidget>> Box;
	if (Sel->Outcome == EDDRestOutcome::Rested)
	{
		AddTownTalks(Box, Sel->Day);
	}
	else
	{
		Box.Add(DDMenuStyle::Text(Words(TEXT("rest.failed"))));
	}
	Box.Add(DDMenuStyle::Button(Words(TEXT("ui.inn.continue")), FOnClicked::CreateLambda([World]()
	{
		UDDMenu::Get(World)->Close();
		return FReply::Handled();
	})));
	return DDMenuStyle::Panel(DDMenuStyle::Column(Box));
}

TSharedRef<SWidget> DDMenuPages::Rest(UWorld* World)
{
	TSharedRef<FRestSelection> Sel = MakeShared<FRestSelection>();
	return SNew(SDDStorePage)
		.Build([World, Sel]() { return BuildRest(World, Sel); })
		.Key([World, Sel](const FKeyEvent& InKeyEvent) { return MorningKey(World, Sel->bAnswered, InKeyEvent); })
		.Signature([World]() { return StoreSignature(World); });
}

TSharedRef<SWidget> DDMenuPages::Death(UWorld* World)
{
	TSharedRef<FDeathSelection> Sel = MakeShared<FDeathSelection>();
	// T007: the page's own choices (Switch list open, Wait taken, a failed Switch reason) are part of the signature,
	// so a click on Switch rebuilds the page and draws the list. Before, only the store was compared: the list never showed.
	TSharedRef<SDDStorePage> Page = SNew(SDDStorePage)
		.Build([World, Sel]() { return BuildDeath(World, Sel); })
			// T007 mend-4: route 2. Gives the Switch button keyboard focus once it is on screen, so Enter presses it.
			.FocusOnce([Sel]()
			{
				const TSharedPtr<SWidget> Target = Sel->SwitchButtonWidget.Pin();
				if (!Target.IsValid())
				{
					return false; // not on screen yet; try again next frame
				}
				const bool bGot = FSlateApplication::Get().SetKeyboardFocus(Target, EFocusCause::SetDirectly);
				return bGot;
			})
		.Signature([World, Sel]()
		{
			return StoreSignature(World) + FString::Printf(TEXT("|death|%d|%d|%s"), Sel->bSwitchOpen ? 1 : 0,
				Sel->bWaited ? 1 : 0, *Sel->Reason.ToString());
		});
	Sel->Page = Page; // T007: so a click can ask this page to rebuild at once
	return Page;
}
