// T008 talk core: the rules of talking to a creature (design/talk-rules.md version 4, talk_rules.json).
// The five choices, the standing of each group with each hero, and saving it. No page and no creature here:
// the talk page and DDSceneCreature call these store functions. Written by the Producer, December 25, 2026.
#include "DDTalk.h"

#include "DDGameStore.h"
#include "DDMapLibrary.h"
#include "DDRules.h"
#include "DDSeer.h"
#include "DDWatchers.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

DEFINE_LOG_CATEGORY_STATIC(LogDDTalk, Log, All);

namespace
{
	const FName BanditGroup(TEXT("bandits"));

	// The numbers of talk_rules.json. The values here are the same ones, and stand in if the file cannot be read.
	struct FTalkNumbers
	{
		int32 Base = 35, PerCha = 5, PerWis = 3, PerInt = 2, PerLevel = 2, MinPct = 5, MaxPct = 85;
		int32 LootDifficulty = 15;
		int32 StageTerm[5] = { 0, -10, 0, 10, 20 };
		int32 GiftBar[5] = { 5, 15, 30, 45, 60 };
		int32 BuyPct[5] = { 0, 150, 125, 110, 100 };
		int32 StageXp[5] = { 0, 10, 20, 30, 40 };   // XP for reaching stage 1 to 4
		TMap<FName, TArray<FString>> Likes;
		TMap<FName, TArray<FString>> Dislikes;
			// negotiate v2 (talk_rules.json): inclinations, bad failures, trade.
			int32 InclineTerm = 10, BadMargin = 25, BadMult = 2, TradeXp = 5;
			int32 TradePay[5] = { 0, 60, 80, 90, 100 };
			int32 TradeLiked = 150, TradeDisliked = 50, TradeOther = 100;
			TMap<FName, TArray<FString>> Inclined;
			TMap<FName, TArray<FString>> Disinclined;
	};

	const TCHAR* const StageNames[5] = { TEXT("hostile"), TEXT("threatening"), TEXT("neutral"), TEXT("friendly"), TEXT("allied") };

	void ReadInt(const TSharedPtr<FJsonObject>& O, const TCHAR* Key, int32& Out)
	{
		double D = 0.0;
		if (O.IsValid() && O->TryGetNumberField(Key, D)) { Out = FMath::RoundToInt32(D); }
	}

	TSharedPtr<FJsonObject> Child(const TSharedPtr<FJsonObject>& O, const TCHAR* Key)
	{
		const TSharedPtr<FJsonObject>* Found = nullptr;
		return (O.IsValid() && O->TryGetObjectField(Key, Found) && Found) ? *Found : nullptr;
	}

	// A hint may only name a thing with a place, and only these kinds: a secret door, a monster area, the boss's room, a chest.
		// Standing kinds and bodies or the ore lift have no place for a hint, so they are not told.
		bool HintKindHasPlace(FName Kind)
		{
			return Kind == FName(TEXT("hidden")) || Kind == FName(TEXT("monster")) || Kind == FName(TEXT("boss")) || Kind == FName(TEXT("chest"));
		}

		// The readable place a hint names, in lower case, for the talk box (see talk-rules.md, "Ask about the dungeon").
		FString HintNameOf(const FDDSeerThing& Thing)
		{
			if (Thing.Kind == FName(TEXT("hidden"))) { return TEXT("a secret door"); }
			if (Thing.Kind == FName(TEXT("boss"))) { return TEXT("the boss's room"); }
			if (Thing.Kind == FName(TEXT("chest"))) { return TEXT("a chest"); }
			if (Thing.Kind == FName(TEXT("monster")))
			{
				const FName Group = DDTalk::GroupOf(FName(*Thing.Id));
				if (Group == FName(TEXT("mon_1"))) { return TEXT("a cave crawler area"); }
				if (Group == FName(TEXT("mon_2"))) { return TEXT("an ore golem area"); }
				if (Group == FName(TEXT("mon_3"))) { return TEXT("a mine wraith area"); }
				if (Group == BanditGroup) { return TEXT("a bandit area"); }
				return TEXT("a creature's area");
			}
			return TEXT("a place");
		}

		// Reads one "group name -> [choice, ...]" object of talk_rules.json (inclined or disinclined).
		void ReadChoiceLists(const TSharedPtr<FJsonObject>& Root, const TCHAR* Field, TMap<FName, TArray<FString>>& Out)
		{
			const TSharedPtr<FJsonObject> Obj = Child(Root, Field);
			if (!Obj.IsValid()) { return; }
			for (const TPair<FString, TSharedPtr<FJsonValue>>& P : Obj->Values)
			{
				FName Group = NAME_None;
				if (P.Key == TEXT("cave_crawler")) { Group = FName(TEXT("mon_1")); }
				else if (P.Key == TEXT("ore_golem")) { Group = FName(TEXT("mon_2")); }
				else if (P.Key == TEXT("mine_wraith")) { Group = FName(TEXT("mon_3")); }
				else if (P.Key == TEXT("bandit_faction")) { Group = BanditGroup; }
				const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
				if (Group.IsNone() || !P.Value.IsValid() || !P.Value->TryGetArray(List) || !List) { continue; }
				TArray<FString>& Choices = Out.FindOrAdd(Group);
				for (const TSharedPtr<FJsonValue>& V : *List) { if (V.IsValid()) { Choices.Add(V->AsString()); } }
			}
		}

		const FTalkNumbers& Numbers()
	{
		static FTalkNumbers N;
		static bool bRead = false;
		if (bRead) { return N; }
		bRead = true;
		FString Text;
		FString Error;
		TSharedPtr<FJsonObject> Root;
		if (!UDDMapLibrary::ReadDataFile(TEXT("talk_rules.json"), Text, Error)
			|| !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root.IsValid())
		{
			UE_LOG(LogDDTalk, Warning, TEXT("talk_rules.json could not be read (%s); the built-in numbers are used"), *Error);
			N.Likes.Add(BanditGroup, { TEXT("gold") });
			return N;
		}
		const TSharedPtr<FJsonObject> Roll = Child(Root, TEXT("talk_roll"));
		ReadInt(Roll, TEXT("base_pct"), N.Base);
		ReadInt(Roll, TEXT("cha_per_mod"), N.PerCha);
		ReadInt(Roll, TEXT("wis_per_mod"), N.PerWis);
		ReadInt(Roll, TEXT("int_per_mod"), N.PerInt);
		ReadInt(Roll, TEXT("per_level_above_1"), N.PerLevel);
		ReadInt(Roll, TEXT("min_pct"), N.MinPct);
		ReadInt(Roll, TEXT("max_pct"), N.MaxPct);
		ReadInt(Child(Roll, TEXT("difficulty")), TEXT("ask_for_loot"), N.LootDifficulty);
		for (int32 i = 0; i < 5; ++i)
		{
			ReadInt(Child(Roll, TEXT("stage_term")), StageNames[i], N.StageTerm[i]);
			ReadInt(Child(Root, TEXT("gift_bar_gold_by_stage")), StageNames[i], N.GiftBar[i]);
			ReadInt(Child(Child(Child(Root, TEXT("choices")), TEXT("buy")), TEXT("stage_factor_pct")), StageNames[i], N.BuyPct[i]);
			if (i > 0)
			{
				ReadInt(Child(Child(Root, TEXT("xp")), TEXT("stage_change_once_per_hero_per_group")),
					*FString::Printf(TEXT("%s_to_%s"), StageNames[i - 1], StageNames[i]), N.StageXp[i]);
			}
		}
		// negotiate v2 numbers and lists.
		ReadInt(Root, TEXT("incline_term"), N.InclineTerm);
		ReadInt(Root, TEXT("bad_margin"), N.BadMargin);
		ReadInt(Root, TEXT("bad_mult"), N.BadMult);
		ReadInt(Root, TEXT("trade_xp"), N.TradeXp);
		ReadInt(Child(Root, TEXT("trade_taste")), TEXT("liked"), N.TradeLiked);
		ReadInt(Child(Root, TEXT("trade_taste")), TEXT("disliked"), N.TradeDisliked);
		ReadInt(Child(Root, TEXT("trade_taste")), TEXT("other"), N.TradeOther);
		const TArray<TSharedPtr<FJsonValue>>* Pay = nullptr;
		if (Root->TryGetArrayField(TEXT("trade_stage_pay"), Pay) && Pay)
		{
			for (int32 i = 0; i < 5 && i < Pay->Num(); ++i)
			{
				double D = 0.0;
				if ((*Pay)[i].IsValid() && (*Pay)[i]->TryGetNumber(D)) { N.TradePay[i] = FMath::RoundToInt32(D); }
			}
		}
		ReadChoiceLists(Root, TEXT("inclined"), N.Inclined);
		ReadChoiceLists(Root, TEXT("disinclined"), N.Disinclined);
		const TPair<const TCHAR*, const TCHAR*> Names[] = { { TEXT("cave_crawler"), TEXT("mon_1") }, { TEXT("ore_golem"), TEXT("mon_2") },
			{ TEXT("mine_wraith"), TEXT("mon_3") }, { TEXT("bandit_faction"), TEXT("bandits") } };
		for (const TPair<const TCHAR*, const TCHAR*>& Pair : Names)
		{
			if (const TSharedPtr<FJsonObject> G = Child(Child(Root, TEXT("groups")), Pair.Key))
			{
				G->TryGetStringArrayField(TEXT("likes"), N.Likes.FindOrAdd(FName(Pair.Value)));
				G->TryGetStringArrayField(TEXT("dislikes"), N.Dislikes.FindOrAdd(FName(Pair.Value)));
			}
		}
		return N;
	}

	// +InclineTerm when the group is inclined to this choice, -InclineTerm when disinclined, else 0.
		int32 InclineOf(FName Group, FName Choice)
		{
			const FTalkNumbers& N = Numbers();
			const TArray<FString>* Yes = N.Inclined.Find(Group);
			const TArray<FString>* No = N.Disinclined.Find(Group);
			if (Yes && Yes->Contains(Choice.ToString())) { return N.InclineTerm; }
			if (No && No->Contains(Choice.ToString())) { return -N.InclineTerm; }
			return 0;
		}

		FName ChoiceName(EDDTalkChoice Choice)
	{
		switch (Choice)
		{
		case EDDTalkChoice::AskForPeace: return TEXT("peace");
		case EDDTalkChoice::GiveGift: return TEXT("gift");
		case EDDTalkChoice::AskDungeon: return TEXT("dungeon");
		case EDDTalkChoice::Buy: return TEXT("buy");
		case EDDTalkChoice::Trade: return TEXT("trade");
			default: return TEXT("loot");
		}
	}

	// gold, potion, weapon, armor, magic, key or other (a torch is a tool, and nobody's favourite).
	FString CategoryOf(const FDDItem* Item)
	{
		if (!Item) { return TEXT("gold"); }
		if (FDDRules::Get().IsTorch(Item->Id)) { return TEXT("other"); }
		if (Item->Slot == EDDSlot::Weapon) { return TEXT("weapon"); }
		if (Item->Slot == EDDSlot::Shield || Item->Slot == EDDSlot::Helmet || Item->Slot == EDDSlot::Armor) { return TEXT("armor"); }
		if (Item->Effect == TEXT("heal")) { return TEXT("potion"); }
		if (Item->Effect == TEXT("mana")) { return TEXT("magic"); }
		if (Item->Effect == TEXT("open_lock_once")) { return TEXT("key"); }
		return TEXT("other");
	}

	FDDTalkState& TalkOf(FDDCharacter& Hero, FName Group)
	{
		for (FDDTalkState& T : Hero.Talk)
		{
			if (T.GroupId == Group) { return T; }
		}
		FDDTalkState& T = Hero.Talk.AddDefaulted_GetRef();
		T.GroupId = Group;
		T.Score = DDTalk::MonsterStartScore;
		return T;
	}

	// The bandits' score is the crew's own, the one judged each night.
	int32 ScoreOf(FDDCharacter& Hero, FName Group, int32 Day)
	{
		if (Group == BanditGroup)
		{
			if (const FDDWatcherConfig* Config = DDWatchers::FindWatcher(BanditGroup))
			{
				return DDWatchers::EnsureState(Hero, *Config, Day - 1).Score;
			}
		}
		return TalkOf(Hero, Group).Score;
	}

	void SetScore(FDDCharacter& Hero, FName Group, int32 Score, int32 Day)
	{
		const int32 New = FMath::Clamp(Score, 0, 100);
		if (Group == BanditGroup)
		{
			if (const FDDWatcherConfig* Config = DDWatchers::FindWatcher(BanditGroup))
			{
				DDWatchers::EnsureState(Hero, *Config, Day - 1).Score = New;
				return;
			}
		}
		TalkOf(Hero, Group).Score = New;
	}

	// 2b: the first talk of the day fixes how high talk and gifts can take the score today.
	void OpenDay(FDDTalkState& T, int32 Score, int32 Day)
	{
		if (T.CapDay != Day)
		{
			T.CapDay = Day;
			T.CapScore = FMath::Min(100, 20 * (DDWatchers::BandOf(Score) + 2) - 1);
		}
	}

	bool PayOnce(FDDTalkState& T, const FString& Key)
	{
		if (T.XpPaid.Contains(FName(*Key))) { return false; }
		T.XpPaid.Add(FName(*Key));
		return true;
	}

	// 2d: closed until the score is back where it was before the failure.
	bool IsClosed(FDDTalkState& T, FName Choice, int32 Score)
	{
		T.Closed.RemoveAll([Score](const FDDTalkClosure& C) { return Score >= C.AtScore; });
		return T.Closed.ContainsByPredicate([Choice](const FDDTalkClosure& C) { return C.Choice == Choice; });
	}
}

namespace DDTalk
{
	FName GroupOf(FName MonsterId)
	{
		return MonsterId.ToString().StartsWith(TEXT("bandit")) ? BanditGroup : MonsterId;
	}

	TArray<TSharedPtr<FJsonValue>> TalkToJson(const TArray<FDDTalkState>& Talk)
	{
		TArray<TSharedPtr<FJsonValue>> Out;
		for (const FDDTalkState& T : Talk)
		{
			TSharedPtr<FJsonObject> O = MakeShared<FJsonObject>();
			O->SetStringField(TEXT("group"), T.GroupId.ToString());
			O->SetNumberField(TEXT("score"), T.Score);
			O->SetNumberField(TEXT("cap_day"), T.CapDay);
			O->SetNumberField(TEXT("cap_score"), T.CapScore);
			O->SetNumberField(TEXT("gift_day"), T.GiftDay);
			O->SetNumberField(TEXT("gift_term"), T.GiftTerm);
			O->SetBoolField(TEXT("loot_taken"), T.bLootTaken);
			TArray<TSharedPtr<FJsonValue>> Closed;
			for (const FDDTalkClosure& C : T.Closed)
			{
				TSharedPtr<FJsonObject> CO = MakeShared<FJsonObject>();
				CO->SetStringField(TEXT("choice"), C.Choice.ToString());
				CO->SetNumberField(TEXT("at"), C.AtScore);
				Closed.Add(MakeShared<FJsonValueObject>(CO));
			}
			O->SetArrayField(TEXT("closed"), Closed);
			TArray<TSharedPtr<FJsonValue>> Paid;
			for (const FName& P : T.XpPaid) { Paid.Add(MakeShared<FJsonValueString>(P.ToString())); }
			O->SetArrayField(TEXT("xp_paid"), Paid);
			TArray<TSharedPtr<FJsonValue>> Hints;
			for (const FName& H : T.HintsTold) { Hints.Add(MakeShared<FJsonValueString>(H.ToString())); }
			O->SetArrayField(TEXT("hints"), Hints);
			Out.Add(MakeShared<FJsonValueObject>(O));
		}
		return Out;
	}

	void TalkFromJson(const TArray<TSharedPtr<FJsonValue>>& Arr, TArray<FDDTalkState>& Talk)
	{
		Talk.Reset();
		for (const TSharedPtr<FJsonValue>& V : Arr)
		{
			const TSharedPtr<FJsonObject>* Ptr = nullptr;
			if (!V.IsValid() || !V->TryGetObject(Ptr) || !Ptr) { continue; }
			const TSharedPtr<FJsonObject>& O = *Ptr;
			FString Group;
			if (!O->TryGetStringField(TEXT("group"), Group) || Group.IsEmpty()) { continue; }
			FDDTalkState T;
			T.GroupId = FName(*Group);
			ReadInt(O, TEXT("score"), T.Score);
			ReadInt(O, TEXT("cap_day"), T.CapDay);
			ReadInt(O, TEXT("cap_score"), T.CapScore);
			ReadInt(O, TEXT("gift_day"), T.GiftDay);
			ReadInt(O, TEXT("gift_term"), T.GiftTerm);
			O->TryGetBoolField(TEXT("loot_taken"), T.bLootTaken);
			const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
			if (O->TryGetArrayField(TEXT("closed"), List) && List)
			{
				for (const TSharedPtr<FJsonValue>& CV : *List)
				{
					const TSharedPtr<FJsonObject>* CO = nullptr;
					FString Choice;
					if (CV.IsValid() && CV->TryGetObject(CO) && CO && (*CO)->TryGetStringField(TEXT("choice"), Choice))
					{
						FDDTalkClosure C;
						C.Choice = FName(*Choice);
						ReadInt(*CO, TEXT("at"), C.AtScore);
						T.Closed.Add(C);
					}
				}
			}
			TArray<FString> Words;
			if (O->TryGetStringArrayField(TEXT("xp_paid"), Words)) { for (const FString& W : Words) { T.XpPaid.Add(FName(*W)); } }
			Words.Reset();
			if (O->TryGetStringArrayField(TEXT("hints"), Words)) { for (const FString& W : Words) { T.HintsTold.Add(FName(*W)); } }
			Talk.Add(T);
		}
	}
}

// -------------------------------------------------------------------------------------------------
// The store's talk functions (declared in DDGameStore.h)
// -------------------------------------------------------------------------------------------------

int32 UDDGameStore::TalkScore(const FString& CharacterId, FName Group)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	return Hero ? ScoreOf(*Hero, DDTalk::GroupOf(Group), GetDay()) : DDTalk::MonsterStartScore;
}

int32 UDDGameStore::TalkStage(const FString& CharacterId, FName Group)
{
	return DDWatchers::BandOf(TalkScore(CharacterId, Group));
}

// What a group would sell today, and for how much. The thing changes with the day; it comes from what they carry.
// True when the hero has killed a creature of the group (kill deeds, counted as for loot).
static bool KilledByHero(const FDDCharacter& Hero, FName Group)
{
	for (const FDDDeed& D : Hero.Deeds)
	{
		FString Kind;
		FString Who;
		if (D.Count > 0 && D.Id.ToString().Split(TEXT(":"), &Kind, &Who) && Kind == TEXT("kill") && DDTalk::GroupOf(FName(*Who)) == Group) { return true; }
	}
	return false;
}

// True when the pack holds something to trade. Equipped gear is not in the pack, and gold is not a stack.
static bool HasTradeItem(const FDDCharacter& Hero)
{
	for (const FDDItemStack& S : Hero.Pack) { if (!S.IsEmpty()) { return true; } }
	return false;
}

bool UDDGameStore::TalkOffer(const FString& CharacterId, FName Group, FName& OutItem, int32& OutPrice)
{
	OutItem = NAME_None;
	OutPrice = 0;
	const FName Id = DDTalk::GroupOf(Group);
	const FDDRules& R = FDDRules::Get();
	const FDDMonster* Monster = R.FindMonster(Id == BanditGroup ? FName(TEXT("bandit")) : Id);
	FDDCharacter* Hero = FindCharacter(CharacterId);
	const int32 Stage = TalkStage(CharacterId, Id);
	if (!Hero || !Monster || Monster->Items.Num() == 0 || Stage < 1) { return false; }
	OutItem = Monster->Items[GetDay() % Monster->Items.Num()].Id;
	const int32 Sell = R.SellPrice(OutItem);
	const int32 ShopPays = HagglePriceFor(CharacterId, R.SellPriceFor(Sell, FDDRules::Mod(Hero->Stats.Get(FName(TEXT("cha"))))), true);
	OutPrice = FMath::Max3(1, ShopPays, FMath::DivideAndRoundUp(Sell * (Numbers().BuyPct[Stage] - InclineOf(Id, TEXT("buy"))), 100));
	return true;
}

// T008 pick list: the gold a gift must reach for the group's current stage.
int32 UDDGameStore::TalkGiftBar(const FString& CharacterId, FName Group)
{
	const int32 Stage = FMath::Clamp(TalkStage(CharacterId, DDTalk::GroupOf(Group)), 0, 4);
	return Numbers().GiftBar[Stage];
}

// Whether a choice can be made now, why not, and its chance. Changes nothing the player can see.
FDDTalkResult UDDGameStore::TalkCan(const FString& CharacterId, FName Group, EDDTalkChoice Choice)
{
	FDDTalkResult Out;
	Out.GroupId = DDTalk::GroupOf(Group);
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!bHasGame || !Hero || Hero->bDead)
	{
		Out.Why = TEXT("no_hero");
		return Out;
	}
	const FTalkNumbers& N = Numbers();
	const int32 Day = GetDay();
	const int32 Score = ScoreOf(*Hero, Out.GroupId, Day);
	const int32 Stage = DDWatchers::BandOf(Score);
	FDDTalkState& T = TalkOf(*Hero, Out.GroupId);
	Out.ScoreBefore = Out.ScoreAfter = Score;

	const int32 Needs = Choice == EDDTalkChoice::GiveGift ? 0 : Choice == EDDTalkChoice::AskDungeon ? 2 : Choice == EDDTalkChoice::AskForLoot ? 3 : 1;
	if (Stage < Needs)
	{
		Out.Why = TEXT("not_in_stage");
		return Out;
	}
	if (Choice == EDDTalkChoice::GiveGift && T.GiftDay == Day)
	{
		Out.Why = TEXT("gift_used");
		return Out;
	}
	if (Choice == EDDTalkChoice::Buy)
	{
		FName Item;
		int32 Price = 0;
		if (!TalkOffer(CharacterId, Out.GroupId, Item, Price)) { Out.Why = TEXT("nothing_to_sell"); return Out; }
		if (Hero->Gold < Price) { Out.Why = TEXT("no_gold"); return Out; }
	}
	if (Choice == EDDTalkChoice::AskForLoot)
	{
		// Once for each hero and group, by talk or by kill, whichever comes first.
		bool bKilled = false;
		for (const FDDDeed& D : Hero->Deeds)
		{
			FString Kind;
			FString Who;
			if (D.Count > 0 && D.Id.ToString().Split(TEXT(":"), &Kind, &Who) && Kind == TEXT("kill") && DDTalk::GroupOf(FName(*Who)) == Out.GroupId) { bKilled = true; }
		}
		if (T.bLootTaken || bKilled) { Out.Why = TEXT("loot_taken"); return Out; }
	}
	if (IsClosed(T, ChoiceName(Choice), Score))
	{
		Out.Why = TEXT("closed");
		return Out;
	}
	if (Choice == EDDTalkChoice::Trade)
	{
		// Trade: a group the hero has killed will not trade; the hero needs something in the pack and a standing to offer.
		// The bandits are the exception: the GDD says killing a few of the crew is not necessarily permanent, so they trade again at threatening or better (Needs above).
			if (Out.GroupId != BanditGroup && KilledByHero(*Hero, Out.GroupId)) { Out.Why = TEXT("killed_by_you"); return Out; }
		if (!HasTradeItem(*Hero)) { Out.Why = TEXT("nothing_to_trade"); return Out; }
		FName Item;
		int32 Price = 0;
		if (!TalkOffer(CharacterId, Out.GroupId, Item, Price)) { Out.Why = TEXT("nothing_to_sell"); return Out; }
	}
	Out.bPossible = true;
	if (Choice == EDDTalkChoice::AskForPeace || Choice == EDDTalkChoice::AskDungeon || Choice == EDDTalkChoice::AskForLoot)
	{
		const int32 Cha = FDDRules::Mod(Hero->Stats.Get(FName(TEXT("cha")))) + DDWatchers::CheckBonusFor(*Hero, FName(TEXT("negotiation")));
		Out.bRolled = true;
		Out.Chance = FMath::Clamp(N.Base + N.PerCha * Cha + N.PerWis * FDDRules::Mod(Hero->Stats.Wis) + N.PerInt * FDDRules::Mod(Hero->Stats.Int)
			+ N.PerLevel * (BestHeldLevel(*Hero) - 1) + N.StageTerm[Stage] - (Choice == EDDTalkChoice::AskForLoot ? N.LootDifficulty : 0)
			+ (T.GiftDay == Day ? T.GiftTerm : 0) + InclineOf(Out.GroupId, ChoiceName(Choice)), N.MinPct, N.MaxPct);
	}
	return Out;
}

// Makes a choice. For a gift: GiftItem from the pack, or none and GiftGold. LineKind says what the creature answers with.
FDDTalkResult UDDGameStore::TalkDo(const FString& CharacterId, FName Group, EDDTalkChoice Choice, FName GiftItem, int32 GiftGold)
{
	if (Choice == EDDTalkChoice::Trade) { return TalkTrade(CharacterId, Group, GiftItem); }
	FDDTalkResult Out = TalkCan(CharacterId, Group, Choice);
	if (!Out.bPossible) { return Out; }
	const FTalkNumbers& N = Numbers();
	const FDDRules& R = FDDRules::Get();
	const int32 Day = GetDay();
	const FName Id = Out.GroupId;
	const int32 Before = Out.ScoreBefore;
	const int32 Stage = DDWatchers::BandOf(Before);
	const FName ChoiceId = ChoiceName(Choice);
	int32 Change = 0;

	if (Out.bRolled)
	{
		Out.Roll = Rng.RandRange(1, 100);
		Out.bSuccess = Out.Roll <= Out.Chance;
	}

	// The pack and the purse first: these calls may move the character list's memory, so it is looked up after.
	const FDDItem* Gift = nullptr;
	if (Choice == EDDTalkChoice::GiveGift)
	{
		const bool bItem = !GiftItem.IsNone();
		Gift = bItem ? R.FindItem(GiftItem) : nullptr;
		if ((bItem && (!Gift || !RemoveItem(CharacterId, GiftItem, 1))) || (!bItem && (GiftGold <= 0 || !AddGold(CharacterId, -GiftGold))))
		{
			Out.bPossible = false;
			Out.Why = TEXT("nothing_to_give");
			return Out;
		}
	}
	if (Choice == EDDTalkChoice::Buy)
	{
		FName Item;
		int32 Price = 0;
		if (!TalkOffer(CharacterId, Id, Item, Price) || !AddItem(CharacterId, Item, 1))
		{
			Out.bPossible = false;
			Out.Why = TEXT("pack_full");
			return Out;
		}
		AddGold(CharacterId, -Price);
		Out.bSuccess = true;
		Out.ItemId = Item;
		Out.Gold = -Price;
		Out.LineKind = TEXT("sell");
	}

	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero) { return Out; }
	FDDTalkState* T = &TalkOf(*Hero, Id);
	OpenDay(*T, Before, Day);
	if (Choice == EDDTalkChoice::Buy && Out.bSuccess && PayOnce(*T, TEXT("trade"))) { Out.Xp += N.TradeXp; }   // trade XP: once per hero per group, for the first buy or trade

	if (Choice == EDDTalkChoice::GiveGift)
	{
		const FString Category = CategoryOf(Gift);
		const TArray<FString>* Likes = N.Likes.Find(Id);
		const TArray<FString>* Dislikes = N.Dislikes.Find(Id);
		const bool bLiked = Likes && Likes->Contains(Category);
		const bool bDisliked = Dislikes && Dislikes->Contains(Category);
		// A thing they like always counts: a potion is worth 3 gold, below every bar. Gold must still reach the bar.
		const bool bCounts = (Gift && bLiked) || (Gift ? Gift->Price : GiftGold) >= N.GiftBar[Stage];   // gold is never "liked" by itself: it must reach the bar
		T->GiftDay = Day;
		T->GiftTerm = !bCounts ? 0 : bLiked ? 10 : bDisliked ? -5 : 5;
		Change = !bCounts ? 0 : bLiked ? 15 : bDisliked ? -5 : 5;
		Out.bSuccess = bCounts && !bDisliked;
		Out.ItemId = GiftItem;
		Out.LineKind = !bCounts ? TEXT("gift_trifle") : bLiked ? TEXT("gift_liked") : bDisliked ? TEXT("gift_disliked") : TEXT("gift_neutral");
	}
	else if (Out.bRolled && !Out.bSuccess)
	{
		// Severity: a roll that missed the Chance by more than BadMargin is a bad failure, which costs BadMult times as much.
		const bool bBad = (Out.Roll - Out.Chance) > N.BadMargin;
		Out.bBadFail = bBad;
		const int32 Mild = Choice == EDDTalkChoice::AskForLoot ? -10 : -5;
		Change = bBad ? Mild * N.BadMult : Mild;
		FDDTalkClosure C;
		C.Choice = ChoiceId;
		C.AtScore = Before;
		T->Closed.Add(C);
		Out.LineKind = FName(*FString::Printf(TEXT("%s_%s"), *ChoiceId.ToString(), bBad ? TEXT("no_bad") : TEXT("no")));
	}
	else if (Out.bRolled)
	{
		Out.LineKind = FName(*FString::Printf(TEXT("%s_yes"), *ChoiceId.ToString()));
		if (Choice == EDDTalkChoice::AskForPeace)
		{
			Change = 10;
			if (PayOnce(*T, FString::Printf(TEXT("peace_%d"), Stage))) { Out.Xp += 5; }
		}
		else if (Choice == EDDTalkChoice::AskDungeon)
		{
			TArray<FDDSeerThing> Known = DDSeer::Pool(GetWorld(), CharacterId);
			Known.RemoveAll([T](const FDDSeerThing& Thing) { return T->HintsTold.Contains(FName(*Thing.Id)) || !Thing.bHasPlace || !HintKindHasPlace(Thing.Kind); });
			if (Known.Num() > 0)
			{
				const FDDSeerThing Thing = Known[Rng.RandRange(0, Known.Num() - 1)];
				const FDDHint Hint = DDSeer::MakeHint(GetWorld(), Thing, 0, Thing.Kind.ToString());
				Out.HintId = Thing.Id;
				Out.HintKind = Thing.Kind;
				Out.HintDirection = Hint.Direction;
				Out.HintDistance = Hint.Distance;
					Out.HintName = HintNameOf(Thing);
				T->HintsTold.Add(FName(*Thing.Id));
				if (PayOnce(*T, FString::Printf(TEXT("hint_%d_%s"), Stage, *Thing.Id))) { Out.Xp += 10; }
			}
			else
			{
				Out.LineKind = TEXT("dungeon_nothing_new");
			}
		}
		else if (Choice == EDDTalkChoice::AskForLoot)
		{
			Change = -10;
			T->bLootTaken = true;
			if (PayOnce(*T, TEXT("loot"))) { Out.Xp += 10; }
			if (const FDDMonster* Monster = R.FindMonster(Id == BanditGroup ? FName(TEXT("bandit")) : Id))
			{
				Out.Gold = Rng.RandRange(Monster->GoldMin, FMath::Max(Monster->GoldMin, Monster->GoldMax));
				Out.ItemId = FDDRules::PickWeighted(Rng, Monster->Items);
			}
		}
	}

	// The score. A gain stops at today's cap; a fall does not. Bandit falls and gains are the crew's own score.
	int32 After = Before + Change;
	if (Change > 0) { After = FMath::Min(After, FMath::Max(Before, T->CapScore)); }
	SetScore(*Hero, Id, After, Day);
	T = &TalkOf(*Hero, Id);
	Out.ScoreAfter = FMath::Clamp(After, 0, 100);
	for (int32 S = Stage + 1; S <= DDWatchers::BandOf(Out.ScoreAfter); ++S)
	{
		if (PayOnce(*T, FString::Printf(TEXT("stage_%d"), S))) { Out.Xp += N.StageXp[S]; }
	}
	if (Id == BanditGroup)
	{
		if (Choice == EDDTalkChoice::GiveGift && Out.bSuccess) { AddDeed(*Hero, TEXT("gave:gift"), 1); }
		if (Out.bBadFail) { AddDeed(*Hero, TEXT("offended:bandit"), 1); }   // bad failures only, per negotiate-rules section 3
		if (Stage < 3 && DDWatchers::BandOf(Out.ScoreAfter) >= 3) { AddDeed(*Hero, TEXT("befriended:bandit"), 1); }
	}

	// Rewards last, through the store's own functions.
	if (Out.Xp > 0) { AddXp(CharacterId, Out.Xp); }
	if (Choice == EDDTalkChoice::AskForLoot && Out.bSuccess)
	{
		if (!Out.ItemId.IsNone() && !AddItem(CharacterId, Out.ItemId, 1))
		{
			Out.Gold += R.SellPrice(Out.ItemId);   // no room in the pack: its worth in coin
			Out.ItemId = NAME_None;
		}
		if (Out.Gold > 0) { AddGold(CharacterId, Out.Gold); }
	}
	UE_LOG(LogDDTalk, Log, TEXT("DDEVENT talk %s %s: %s roll %d of %d, score %d -> %d, xp %d, gold %d, item %s, %s"), *Id.ToString(), *ChoiceId.ToString(),
		Out.bSuccess ? TEXT("yes") : TEXT("no"), Out.Roll, Out.Chance, Before, Out.ScoreAfter, Out.Xp, Out.Gold, *Out.ItemId.ToString(), *Out.LineKind.ToString());
	MarkChanged(true);
	OnChanged.Broadcast();
	return Out;
}

// Trade (negotiate-rules section 4). The group's price P is TalkOffer's OutPrice. The worth W of the hero's item is
// Sell x StagePay% x Taste%, rounded to the nearest gold and never below 1. W >= P: a straight swap, no gold back.
// W < P: the hero pays P - W. Not enough gold: refused, and nothing changes. The score does not move.
FDDTalkResult UDDGameStore::TalkTrade(const FString& CharacterId, FName Group, FName PackItem)
{
	FDDTalkResult Out = TalkCan(CharacterId, Group, EDDTalkChoice::Trade);
	if (!Out.bPossible) { return Out; }
	const FTalkNumbers& N = Numbers();
	const FDDRules& R = FDDRules::Get();
	const int32 Day = GetDay();
	const FName Id = Out.GroupId;
	const int32 Stage = DDWatchers::BandOf(Out.ScoreBefore);

	FName Offer;
	int32 Price = 0;
	if (!TalkOffer(CharacterId, Id, Offer, Price)) { Out.bPossible = false; Out.Why = TEXT("nothing_to_sell"); return Out; }

	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero) { Out.bPossible = false; Out.Why = TEXT("no_hero"); return Out; }
	const FDDItem* Given = R.FindItem(PackItem);
	bool bHeld = false;
	for (const FDDItemStack& S : Hero->Pack)
	{
		if (S.Id == PackItem && S.Count > 0) { bHeld = true; }
	}
	if (!Given || !bHeld) { Out.bPossible = false; Out.Why = TEXT("nothing_to_trade"); return Out; }

	// Worth: the item's sell price, times the stage's pay share (the group's incline adds or takes points), times the taste.
	const int32 Sell = R.SellPrice(PackItem);
	const FString Category = CategoryOf(Given);
	const TArray<FString>* Likes = N.Likes.Find(Id);
	const TArray<FString>* Dislikes = N.Dislikes.Find(Id);
	const int32 Taste = (Likes && Likes->Contains(Category)) ? N.TradeLiked : (Dislikes && Dislikes->Contains(Category)) ? N.TradeDisliked : N.TradeOther;
	const int32 PayPct = FMath::Max(0, N.TradePay[Stage] + InclineOf(Id, TEXT("trade")));
	const int32 Worth = FMath::Max(1, FMath::RoundToInt(double(Sell) * PayPct * Taste / 10000.0));
	const int32 Owed = FMath::Max(0, Price - Worth);
	if (Owed > Hero->Gold)
	{
		Out.bPossible = false;
		Out.Why = TEXT("trade_short");
		Out.LineKind = TEXT("trade_short");
		Out.GoldNeed = Owed - Hero->Gold;
		return Out;
	}

	// The swap. If the pack has no room for the offer, the item goes back and nothing has changed.
	if (!RemoveItem(CharacterId, PackItem, 1))
	{
		Out.bPossible = false;
		Out.Why = TEXT("nothing_to_trade");
		return Out;
	}
	if (!AddItem(CharacterId, Offer, 1))
	{
		AddItem(CharacterId, PackItem, 1);
		Out.bPossible = false;
		Out.Why = TEXT("pack_full");
		return Out;
	}
	if (Owed > 0) { AddGold(CharacterId, -Owed); }

	// The hero may have moved in memory after the store calls: look up again.
	Hero = FindCharacter(CharacterId);
	if (!Hero) { return Out; }
	FDDTalkState* T = &TalkOf(*Hero, Id);
	OpenDay(*T, Out.ScoreBefore, Day);
	if (PayOnce(*T, TEXT("trade"))) { Out.Xp += N.TradeXp; }

	Out.bSuccess = true;
	Out.ItemId = Offer;
	Out.GivenItemId = PackItem;
	Out.GoldPaid = Owed;
	Out.Gold = -Owed;
	Out.ScoreAfter = Out.ScoreBefore;
	Out.LineKind = TEXT("trade");
	if (Out.Xp > 0) { AddXp(CharacterId, Out.Xp); }
	UE_LOG(LogDDTalk, Log, TEXT("DDEVENT talk %s trade: yes, gave %s for %s, worth %d, price %d, paid %d, xp %d"), *Id.ToString(),
		*PackItem.ToString(), *Offer.ToString(), Worth, Price, Owed, Out.Xp);
	MarkChanged(true);
	OnChanged.Broadcast();
	return Out;
}

// One of them was struck. A monster kind is hostile again at once. The crew hears of it by the deed, at night.
void UDDGameStore::TalkStruck(const FString& CharacterId, FName Group)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	const FName Id = DDTalk::GroupOf(Group);
	if (!Hero || Id == BanditGroup) { return; }
	FDDTalkState& T = TalkOf(*Hero, Id);
	T.Score = FMath::Min(T.Score, DDTalk::MonsterStartScore);
}

// True once this hero was given the group's loot by asking: later kills pay XP and drop nothing.
bool UDDGameStore::TalkLootTaken(const FString& CharacterId, FName Group)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	return Hero && TalkOf(*Hero, DDTalk::GroupOf(Group)).bLootTaken;
}

// TEST ONLY (T008 trade test): sets one monster group's standing for one hero, the way the nightly judgment would leave it.
// Changes no rule; the player never sees this call.
void UDDGameStore::DebugSetTalkScore(const FString& CharacterId, FName Group, int32 Score)
{
#if !UE_BUILD_SHIPPING
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero) { return; }
	const FName Id = DDTalk::GroupOf(Group);
	const int32 New = FMath::Clamp(Score, 0, 100);
	SetScore(*Hero, Id, New, GetDay());
	UE_LOG(LogTemp, Log, TEXT("DDEVENT talk debug_set %s %s score %d"), *Id.ToString(), *CharacterId, New);
	OnChanged.Broadcast();
#endif
}
