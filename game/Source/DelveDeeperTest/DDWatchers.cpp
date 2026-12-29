// T007 watchers: daily assessment, stand-in mind, Hobb Teague's talk, walk-past count, save/load.
// Version 0.1 | task T007 | author development-software-engineer (sub-brief T007-sw-hobb)
// Status: written, NOT BUILT, NOT TESTED. Evidence: STATIC.
// Companion: DDWatchers.h (this folder). Join lines: JOIN_hobb.md (this folder).
#include "DDWatchers.h"
#include "DDWatchersAll.h"
#include "DDGameStore.h"
#include "DDRules.h"
#include "DDGodsAct.h"
#include "DDMapLibrary.h"
#include "DDSeer.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

DEFINE_LOG_CATEGORY_STATIC(LogDDWatchers, Log, All);

namespace
{
	// Data loaded once per session.
	TArray<FDDWatcherConfig> GWatchers;
	FString GMindSetting = TEXT("stand_in");
	bool GLoaded = false;
	FString GLoadError;

	struct FHobbRumour
	{
		FString Tier;   // none | vague | useful
		FString Text;
	};

	struct FHobbBand
	{
		TArray<FString> Greeting;
		TArray<FString> CoinGiven;
		TArray<FString> Refused;
		TArray<FString> Farewell;
		TArray<FString> MorningUp;
		TArray<FString> MorningDown;
		TArray<FHobbRumour> Rumours;
	};

	TMap<FString, FHobbBand> GHobb;   // keyed by band name: hostile, threatening, neutral, friendly, allied

	TArray<FString> StringsOf(const TSharedPtr<FJsonObject>& Obj, const TCHAR* Key)
	{
		TArray<FString> Out;
		const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
		if (Obj.IsValid() && Obj->TryGetArrayField(Key, Arr) && Arr)
		{
			for (const TSharedPtr<FJsonValue>& V : *Arr)
			{
				FString S;
				if (V.IsValid() && V->TryGetString(S))
				{
					Out.Add(S);
				}
			}
		}
		return Out;
	}

	int32 IntOf(const TSharedPtr<FJsonObject>& Obj, const TCHAR* Key, int32 Default)
	{
		return (Obj.IsValid() && Obj->HasField(Key)) ? Obj->GetIntegerField(Key) : Default;
	}

	FString StrOf(const TSharedPtr<FJsonObject>& Obj, const TCHAR* Key, const FString& Default)
	{
		return (Obj.IsValid() && Obj->HasField(Key)) ? Obj->GetStringField(Key) : Default;
	}

	bool ParseJson(const FString& Text, TSharedPtr<FJsonObject>& OutObj, FString& OutError)
	{
		TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(Text);
		if (!FJsonSerializer::Deserialize(Reader, OutObj) || !OutObj.IsValid())
		{
			OutError = TEXT("JSON did not parse");
			return false;
		}
		return true;
	}

	bool ReadJsonFile(const TCHAR* FileName, TSharedPtr<FJsonObject>& OutObj, FString& OutError)
	{
		FString Text;
		FString Error;
		if (!UDDMapLibrary::ReadDataFile(FileName, Text, Error))
		{
			OutError = FString::Printf(TEXT("%s: %s"), FileName, *Error);
			return false;
		}
		return ParseJson(Text, OutObj, OutError);
	}

	// Reads watchers.json: the watchers, their deed rules and the mind setting.
	bool ReadWatchers(FString& OutError)
	{
		TSharedPtr<FJsonObject> Root;
		if (!ReadJsonFile(TEXT("watchers.json"), Root, OutError))
		{
			return false;
		}
		GMindSetting = StrOf(Root, TEXT("mind_setting"), TEXT("stand_in"));

		const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
		if (!Root->TryGetArrayField(TEXT("watchers"), List) || !List)
		{
			OutError = TEXT("watchers.json has no watchers array");
			return false;
		}
		for (const TSharedPtr<FJsonValue>& V : *List)
		{
			const TSharedPtr<FJsonObject>* ObjPtr = nullptr;
			if (!V.IsValid() || !V->TryGetObject(ObjPtr) || !ObjPtr)
			{
				continue;
			}
			const TSharedPtr<FJsonObject>& Obj = *ObjPtr;
			FDDWatcherConfig C;
			C.Id = FName(*StrOf(Obj, TEXT("id"), TEXT("")));
			C.Name = StrOf(Obj, TEXT("name"), TEXT(""));
			C.Profile = StrOf(Obj, TEXT("profile"), TEXT(""));
			C.TownPlacementId = FName(*StrOf(Obj, TEXT("town_placement_id"), TEXT("")));
			C.StartScore = IntOf(Obj, TEXT("start_score"), 45);
			C.ScoreMin = IntOf(Obj, TEXT("score_min"), 0);
			C.ScoreMax = IntOf(Obj, TEXT("score_max"), 100);
			C.MaxMovePerNight = IntOf(Obj, TEXT("max_move_per_night"), 15);
			C.LinkedNpc = StrOf(Obj, TEXT("linked_npc"), TEXT(""));

			const TArray<TSharedPtr<FJsonValue>>* Deeds = nullptr;
			if (Obj->TryGetArrayField(TEXT("deeds"), Deeds) && Deeds)
			{
				for (const TSharedPtr<FJsonValue>& DV : *Deeds)
				{
					const TSharedPtr<FJsonObject>* DeedPtr = nullptr;
					if (!DV.IsValid() || !DV->TryGetObject(DeedPtr) || !DeedPtr)
					{
						continue;
					}
					FDDWatcherDeedRule R;
					R.Id = FName(*StrOf(*DeedPtr, TEXT("id"), TEXT("")));
					R.Points = IntOf(*DeedPtr, TEXT("points"), 0);
					R.Per = StrOf(*DeedPtr, TEXT("per"), TEXT("count"));
					R.EveryDays = FMath::Max(1, IntOf(*DeedPtr, TEXT("every_days"), 1));
					R.MaxPerNight = FMath::Max(0, IntOf(*DeedPtr, TEXT("max_per_night"), 1));
					C.Deeds.Add(R);
				}
			}
			// T008 god gift lists (watchers.json "gift"; PROPOSAL). Absent = the god gives no gift.
			const TSharedPtr<FJsonObject>* GiftPtr = nullptr;
			if (Obj->TryGetObjectField(TEXT("gift"), GiftPtr) && GiftPtr)
			{
				const TArray<TSharedPtr<FJsonValue>>* ItemVals = nullptr;
				if ((*GiftPtr)->TryGetArrayField(TEXT("items"), ItemVals) && ItemVals)
				{
					for (const TSharedPtr<FJsonValue>& IV : *ItemVals)
					{
						FString S;
						if (IV.IsValid() && IV->TryGetString(S) && !S.IsEmpty())
						{
							C.GiftItems.Add(FName(*S));
						}
					}
				}
				const TArray<TSharedPtr<FJsonValue>>* MonVals = nullptr;
				if ((*GiftPtr)->TryGetArrayField(TEXT("monsters"), MonVals) && MonVals)
				{
					for (const TSharedPtr<FJsonValue>& MV : *MonVals)
					{
						FString S;
						if (MV.IsValid() && MV->TryGetString(S) && !S.IsEmpty())
						{
							C.GiftMonsters.Add(FName(*S));
						}
					}
				}
			}
			// T008 god stat_bonus: the stat key this god moves (str, int or dex in the demo; PROPOSAL).
				C.BoostStat = FName(*StrOf(Obj, TEXT("boost_stat"), TEXT("")));
				GWatchers.Add(C);
		}
		return true;
	}

	// Reads Hobb's lines for each band from watcher_lines.json, hobb_teague.hobb_bands (T008: the brief's source;
	// hobb_lines.json is no longer read).
	bool ReadHobbLines(FString& OutError)
	{
		TSharedPtr<FJsonObject> Root;
		if (!ReadJsonFile(TEXT("watcher_lines.json"), Root, OutError))
		{
			return false;
		}
		const TSharedPtr<FJsonObject>* HobbPtr = nullptr;
		const TSharedPtr<FJsonObject>* BandsPtr = nullptr;
		if (!Root->TryGetObjectField(TEXT("hobb_teague"), HobbPtr) || !HobbPtr
			|| !(*HobbPtr)->TryGetObjectField(TEXT("hobb_bands"), BandsPtr) || !BandsPtr)
		{
			OutError = TEXT("watcher_lines.json has no hobb_teague.hobb_bands object");
			return false;
		}
		const TArray<FString> Keys = { TEXT("hostile"), TEXT("threatening"), TEXT("neutral"), TEXT("friendly"), TEXT("allied") };
		for (const FString& Key : Keys)
		{
			const TSharedPtr<FJsonObject>* BandPtr = nullptr;
			if (!(*BandsPtr)->TryGetObjectField(Key, BandPtr) || !BandPtr)
			{
				continue;
			}
			FHobbBand B;
			B.Greeting = StringsOf(*BandPtr, TEXT("greeting"));
			B.CoinGiven = StringsOf(*BandPtr, TEXT("coin_given"));
			B.Refused = StringsOf(*BandPtr, TEXT("refused"));
			B.Farewell = StringsOf(*BandPtr, TEXT("farewell"));

			const TArray<TSharedPtr<FJsonValue>>* Rumours = nullptr;
			if ((*BandPtr)->TryGetArrayField(TEXT("rumor"), Rumours) && Rumours)
			{
				for (const TSharedPtr<FJsonValue>& RV : *Rumours)
				{
					const TSharedPtr<FJsonObject>* RPtr = nullptr;
					if (RV.IsValid() && RV->TryGetObject(RPtr) && RPtr)
					{
						FHobbRumour R;
						R.Tier = StrOf(*RPtr, TEXT("tier"), TEXT("none"));
						R.Text = StrOf(*RPtr, TEXT("text"), TEXT(""));
						B.Rumours.Add(R);
					}
				}
			}

			const TSharedPtr<FJsonObject>* MorningPtr = nullptr;
			if ((*BandPtr)->TryGetObjectField(TEXT("morning_after"), MorningPtr) && MorningPtr)
			{
				B.MorningUp = StringsOf(*MorningPtr, TEXT("up"));
				B.MorningDown = StringsOf(*MorningPtr, TEXT("down"));
			}
			GHobb.Add(Key, B);
		}
		return true;
	}

	const FHobbBand* HobbBandFor(int32 Band)
	{
		return GHobb.Find(DDWatchers::BandKey(Band));
	}

	// Picks one line by day, so the same day gives the same line. Lines that still have blanks are skipped.
	FString PickLine(const TArray<FString>& Lines, int32 Day)
	{
		TArray<FString> Usable;
		for (const FString& L : Lines)
		{
			if (!L.Contains(TEXT("{")))
			{
				Usable.Add(L);
			}
		}
		if (Usable.Num() == 0)
		{
			return FString();
		}
		return Usable[FMath::Abs(Day) % Usable.Num()];
	}

	// T008: true if any record with this id (one per area for kill deeds) was counted on the given day.
	bool DeedCountedToday(const FDDCharacter& Hero, FName DeedId, int32 Day)
	{
		for (const FDDDeed& D : Hero.Deeds)
		{
			if (D.Id == DeedId && D.LastDay == Day)
			{
				return true;
			}
		}
		return false;
	}

	// T008: kill deeds are kept one record per (id, area), so the count is the sum over every record with this id.
	int32 CountOf(const FDDCharacter& Hero, FName DeedId)
	{
		int32 Total = 0;
		for (const FDDDeed& D : Hero.Deeds)
		{
			if (D.Id == DeedId)
			{
				Total += D.Count;
			}
		}
		return Total;
	}

	int32 SnapshotCountOf(const FDDWatcherState& State, FName DeedId)
	{
		for (const FDDDeed& D : State.Snapshot)
		{
			if (D.Id == DeedId)
			{
				return D.Count;
			}
		}
		return 0;
	}
}

// ---------------------------------------------------------------------------------------------
// T008 morning-after lines. One record per watcher whose band moved on the last night. Held in memory and saved
// with the game (FDDGame::Morning), so a loaded game still shows them. A new night replaces them.
namespace
{
	using FMorningRecord = FDDMorningLine;

	TArray<FMorningRecord> GMorning;
	TSharedPtr<FJsonObject> GLinesRoot;
	bool GLinesTried = false;

	// The root of watcher_lines.json, read once.
	TSharedPtr<FJsonObject> LinesRoot()
	{
		if (!GLinesTried)
		{
			GLinesTried = true;
			FString Error;
			if (!ReadJsonFile(TEXT("watcher_lines.json"), GLinesRoot, Error))
			{
				UE_LOG(LogDDWatchers, Warning, TEXT("DDEVENT watcher_lines.json not read: %s"), *Error);
				GLinesRoot.Reset();
			}
		}
		return GLinesRoot;
	}

	// Walks a dotted path such as "gods.good.morning_after". Null when a step is missing.
	TSharedPtr<FJsonObject> ObjectAt(const FString& DottedPath)
	{
		TSharedPtr<FJsonObject> Cur = LinesRoot();
		TArray<FString> Parts;
		DottedPath.ParseIntoArray(Parts, TEXT("."), true);
		for (const FString& Part : Parts)
		{
			if (!Cur.IsValid())
			{
				return nullptr;
			}
			const TSharedPtr<FJsonObject>* Next = nullptr;
			if (!Cur->TryGetObjectField(Part, Next) || Next == nullptr)
			{
				return nullptr;
			}
			Cur = *Next;
		}
		return Cur;
	}

	// The phrase for a deed, from deed_phrases. Empty when there is none.
	FString DeedPhrase(FName DeedId)
	{
		const TSharedPtr<FJsonObject> Phrases = ObjectAt(TEXT("deed_phrases"));
		if (!Phrases.IsValid())
		{
			return FString();
		}
		return StrOf(Phrases, *DeedId.ToString(), FString());
	}

	// Puts the phrase in place of each {deed}. A phrase that opens a sentence gets a capital letter.
	FString FillDeed(const FString& Line, const FString& Phrase)
	{
		FString Out = Line;
		int32 At = Out.Find(TEXT("{deed}"), ESearchCase::CaseSensitive, ESearchDir::FromStart, 0);
		while (At != INDEX_NONE)
		{
			int32 Back = At - 1;
			while (Back >= 0 && (Out[Back] == TEXT(' ') || Out[Back] == TEXT('"')))
			{
				--Back;
			}
			const bool bOpens = Back < 0 || Out[Back] == TEXT('.') || Out[Back] == TEXT('!') || Out[Back] == TEXT('?');
			FString Use = Phrase;
			if (bOpens && !Use.IsEmpty())
			{
				Use[0] = FChar::ToUpper(Use[0]);
			}
			Out = Out.Left(At) + Use + Out.Mid(At + 6);
			At = Out.Find(TEXT("{deed}"), ESearchCase::CaseSensitive, ESearchDir::FromStart, At + Use.Len());
		}
		return Out;
	}

	// With a deed, a line may use {deed} and no other blank. Without one, only a line with no blank at all.
	FString PickMorningLine(const TArray<FString>& Lines, bool bHasDeed, int32 Day)
	{
		TArray<FString> Usable;
		for (const FString& L : Lines)
		{
			FString Rest = L;
			Rest.ReplaceInline(TEXT("{deed}"), TEXT(""));
			const bool bOtherBlank = Rest.Contains(TEXT("{"));
			const bool bUsesDeed = L.Contains(TEXT("{deed}"));
			if (!bOtherBlank && (bHasDeed || !bUsesDeed))
			{
				Usable.Add(L);
			}
		}
		if (Usable.Num() == 0)
		{
			return FString();
		}
		return Usable[FMath::Abs(Day) % Usable.Num()];
	}

	// Where a watcher's morning-after lines are in watcher_lines.json, for the band its score ended in.
	FString MorningPath(FName Watcher, int32 NewBand)
	{
		const FString Id = Watcher.ToString();
		if (Id == TEXT("hobb"))
		{
			return FString::Printf(TEXT("hobb_teague.hobb_bands.%s.morning_after"), *DDWatchers::BandKey(NewBand));
		}
		if (Id == TEXT("shopkeeper"))        return TEXT("shopkeeper.morning_after");
		if (Id == TEXT("mysterious_figure")) return TEXT("mysterious_figure.morning_after");
		if (Id == TEXT("god_good"))          return TEXT("gods.good.morning_after");
		if (Id == TEXT("god_neutral"))       return TEXT("gods.neutral.morning_after");
		if (Id == TEXT("god_evil"))          return TEXT("gods.evil.morning_after");
		if (Id == TEXT("bandits"))           return TEXT("bandits.morning_after");
		return FString();
	}

	// Records the morning-after line of one watcher whose band moved tonight. Must run before the snapshot is reset.
	void NoteMorning(const FDDWatcherConfig& Config, const FDDCharacter& Hero, const FDDWatcherState& State,
		int32 OldBand, int32 NewBand, int32 Day)
	{
		if (NewBand == OldBand)
		{
			return;
		}
		const bool bUp = NewBand > OldBand;

		// The deed on the side of the move that moved the score most (the points are in watchers.json).
		FName BestId = NAME_None;
		int32 BestMagnitude = 0;
		for (const FDDWatcherDeedRule& Rule : Config.Deeds)
		{
			if (Rule.Per == TEXT("days_since_greet") || Rule.Points == 0 || (Rule.Points > 0) != bUp)
			{
				continue;
			}
			const int32 Delta = FMath::Max(0, CountOf(Hero, Rule.Id) - SnapshotCountOf(State, Rule.Id));
			const int32 Counted = Rule.MaxPerNight > 0 ? FMath::Min(Delta, Rule.MaxPerNight) : Delta;
			const int32 Magnitude = FMath::Abs(Rule.Points) * Counted;
			if (Magnitude > BestMagnitude)
			{
				BestMagnitude = Magnitude;
				BestId = Rule.Id;
			}
		}

		const TSharedPtr<FJsonObject> Morning = ObjectAt(MorningPath(Config.Id, NewBand));
		if (!Morning.IsValid())
		{
			return;
		}
		const FString Phrase = BestMagnitude > 0 ? DeedPhrase(BestId) : FString();
		const bool bHasDeed = !Phrase.IsEmpty();
		const FString Picked = PickMorningLine(StringsOf(Morning, bUp ? TEXT("up") : TEXT("down")), bHasDeed, Day);
		if (Picked.IsEmpty())
		{
			return;   // no line for this stage and side: say nothing
		}

		FMorningRecord R;
		R.Watcher = Config.Id;
		R.Magnitude = bHasDeed ? BestMagnitude : 0;
		R.Text = bHasDeed ? FillDeed(Picked, Phrase) : Picked;
		GMorning.Add(R);
	}
}

// -------------------------------------------------------------------------------------------------
// Config and lookups
// ---------------------------------------------------------------------------------------------

namespace DDWatchers
{
	bool LoadConfig(FString& OutError)
	{
		if (!GLoaded)
		{
			GLoaded = true;
			GLoadError.Reset();
			FString Err;
			if (!ReadWatchers(Err))
			{
				GLoadError = Err;
			}
			else if (!ReadHobbLines(Err))
			{
				GLoadError = Err;
			}
			if (!GLoadError.IsEmpty())
			{
				UE_LOG(LogDDWatchers, Warning, TEXT("DDEVENT watcher config failed: %s"), *GLoadError);
			}
		}
		OutError = GLoadError;
		return GLoadError.IsEmpty();
	}

	const FDDWatcherConfig* FindWatcher(FName Id)
	{
		FString Err;
		LoadConfig(Err);
		for (const FDDWatcherConfig& C : GWatchers)
		{
			if (C.Id == Id)
			{
				return &C;
			}
		}
		return nullptr;
	}

	int32 BandOf(int32 Score)
	{
		const int32 Clamped = FMath::Clamp(Score, 0, 100);
		return FMath::Min(4, Clamped / 20);
	}

	FString BandKey(int32 Band)
	{
		static const TCHAR* const Keys[] = { TEXT("hostile"), TEXT("threatening"), TEXT("neutral"), TEXT("friendly"), TEXT("allied") };
		return Keys[FMath::Clamp(Band, 0, 4)];
	}

	FString ChoiceOf(int32 Band)
	{
		static const TCHAR* const Choices[] = { TEXT("wary"), TEXT("cool"), TEXT("neutral"), TEXT("warm"), TEXT("warm") };
		return Choices[FMath::Clamp(Band, 0, 4)];
	}

	FDDWatcherState* FindState(FDDCharacter& Hero, FName WatcherId)
	{
		for (FDDWatcherState& S : Hero.Watchers)
		{
			if (S.WatcherId == WatcherId)
			{
				return &S;
			}
		}
		return nullptr;
	}

	FDDWatcherState& EnsureState(FDDCharacter& Hero, const FDDWatcherConfig& Config, int32 Day)
	{
		if (FDDWatcherState* Found = FindState(Hero, Config.Id))
		{
			return *Found;
		}
		FDDWatcherState S;
		S.WatcherId = Config.Id;
		S.Score = FMath::Clamp(Config.StartScore, Config.ScoreMin, Config.ScoreMax);
		S.LastDay = Day;
		S.GreetDay = Day;
		S.LastChoice = ChoiceOf(BandOf(S.Score));
		// T008: the snapshot starts empty, so deeds done before the first judgment still count at it (each
		// deed's own nightly limit holds). Before, the first day of a new hero was never judged.
		Hero.Watchers.Add(S);
		return Hero.Watchers.Last();
	}

	// ---------------------------------------------------------------------------------------------
	// Validation and the stand-in rule
	// ---------------------------------------------------------------------------------------------

	bool ValidateAnswer(const FDDWatcherAnswer& Answer, const FDDWatcherRequest& Request, const FDDWatcherState& State, FString& OutError)
	{
		if (!Answer.bOk)
		{
			OutError = Answer.Error.IsEmpty() ? TEXT("no answer") : Answer.Error;
			return false;
		}
		if (Answer.Entity != Request.Entity)
		{
			OutError = TEXT("entity does not match the request");
			return false;
		}
		if (Answer.Day != Request.Day)
		{
			OutError = TEXT("day does not match the request");
			return false;
		}
		if (Answer.Score < 0 || Answer.Score > 100)
		{
			OutError = TEXT("score outside 0-100");
			return false;
		}
		if (Answer.Choice != TEXT("warm") && Answer.Choice != TEXT("neutral") && Answer.Choice != TEXT("cool") && Answer.Choice != TEXT("wary"))
		{
			OutError = TEXT("choice not one of warm, neutral, cool, wary");
			return false;
		}
		if (Answer.Reason.Len() > 120)
		{
			OutError = TEXT("reason longer than 120 characters");
			return false;
		}
		if (State.LastDay == Request.Day)
		{
			OutError = TEXT("this watcher was already assessed for this day");
			return false;
		}
		return true;
	}

	FDDWatcherAnswer StandInAnswer(const FDDWatcherRequest& Request, const FDDWatcherConfig& Config)
	{
		FDDWatcherAnswer A;
		A.bOk = true;
		A.Entity = Request.Entity;
		A.Day = Request.Day;
		A.Source = TEXT("stand_in");

		int32 Sum = 0;
		TArray<FString> Terms;
		for (const FDDWatcherDeedRule& Rule : Config.Deeds)
		{
			int32 Units = 0;
			if (Rule.Per == TEXT("days_since_greet"))
			{
				// e.g. absent: -1 x min(3, days_since_greet / 3)
				Units = FMath::Min(Rule.MaxPerNight, Request.DaysSinceGreet / FMath::Max(1, Rule.EveryDays));
			}
			else
			{
				// Request deeds are deltas since the last accepted update; the rule caps the units counted.
				for (const FDDDeed& D : Request.TodaysDeeds)
				{
					if (D.Id == Rule.Id)
					{
						Units = FMath::Min(FMath::Max(0, D.Count), Rule.MaxPerNight);
						break;
					}
				}
			}
			if (Units > 0)
			{
				const int32 Points = Rule.Points * Units;
				Sum += Points;
				Terms.Add(FString::Printf(TEXT("%s x%d %+d"), *Rule.Id.ToString(), Units, Points));
			}
		}

		const int32 Move = FMath::Clamp(Sum, -Config.MaxMovePerNight, Config.MaxMovePerNight);
		A.Score = FMath::Clamp(Request.YesterdayScore + Move, Config.ScoreMin, Config.ScoreMax);
		A.Choice = ChoiceOf(BandOf(A.Score));

		FString Reason = Terms.Num() > 0
			? FString::Printf(TEXT("Stand-in: %s."), *FString::Join(Terms, TEXT(", ")))
			: TEXT("Stand-in: no change.");
		if (Reason.Len() > 120)
		{
			Reason = Reason.Left(117) + TEXT("...");
		}
		A.Reason = Reason;
		return A;
	}

	// ---------------------------------------------------------------------------------------------
	// The minds. A mind is picked by watchers.json "mind_setting": "anthropic" picks the empty slot,
	// anything else picks the stand-in. The stand-in is TEMPORARY, for testing only.
	// ---------------------------------------------------------------------------------------------

	FDDStandInMind GStandInMind;
	FDDAnthropicMind GAnthropicMind;

	IDDWatcherMind* MindFor(const FString& Setting)
	{
		return Setting == TEXT("anthropic") ? static_cast<IDDWatcherMind*>(&GAnthropicMind) : static_cast<IDDWatcherMind*>(&GStandInMind);
	}

	// ---------------------------------------------------------------------------------------------
	// The daily update
	// ---------------------------------------------------------------------------------------------

	void AssessOne(FDDCharacter& Hero, const FDDWatcherConfig& Config, int32 Day, int32 DaysAdvanced)
	{
		FDDWatcherState& State = EnsureState(Hero, Config, Day);
		if (State.LastDay == Day)
		{
			return;   // already assessed for this day: completed assessments are never rerun
		}

		FDDWatcherRequest Req;
		Req.Entity = Config.Id.ToString();
		Req.Day = Day;
		Req.Profile = Config.Profile;
		Req.YesterdayScore = State.Score;
		Req.YesterdayDay = State.LastDay;
		Req.DaysSinceGreet = FMath::Max(0, Day - State.GreetDay);
		Req.DaysAdvanced = FMath::Max(1, DaysAdvanced);
		for (const FDDWatcherDeedRule& Rule : Config.Deeds)
		{
			if (Rule.Per == TEXT("days_since_greet"))
			{
				continue;
			}
			const int32 Delta = FMath::Max(0, CountOf(Hero, Rule.Id) - SnapshotCountOf(State, Rule.Id));
			if (Delta > 0)
			{
				FDDDeed D;
				D.Id = Rule.Id;
				D.Count = Delta;
				D.LastDay = Day;
				Req.TodaysDeeds.Add(D);
			}
		}

		// The mind answers through a callback. The stand-in answers at once. If a real mind ever answers later,
		// Answer is still unset here and the stand-in covers the day (see the note in FDDAnthropicMind).
		FDDWatcherAnswer Answer;
		IDDWatcherMind* Mind = MindFor(GMindSetting);
		Mind->Assess(Req, [&Answer](FDDWatcherAnswer A) { Answer = A; });

		FString Why;
		if (!ValidateAnswer(Answer, Req, State, Why))
		{
			UE_LOG(LogDDWatchers, Log, TEXT("DDEVENT watcher %s mind %s gave no usable answer (%s); stand-in answers"),
				*Config.Id.ToString(), *Mind->Name(), *Why);
			Answer = StandInAnswer(Req, Config);
		}

		const int32 Old = State.Score;
		const int32 Move = FMath::Clamp(Answer.Score - Old, -Config.MaxMovePerNight, Config.MaxMovePerNight);
		const int32 New = FMath::Clamp(Old + Move, Config.ScoreMin, Config.ScoreMax);

		// Morning-after line: set once when the score moves into another band; the next talk says it.
		const int32 OldBand = BandOf(Old);
		const int32 NewBand = BandOf(New);
		if (NewBand != OldBand)
		{
			State.PendingMorning = NewBand > OldBand ? 1 : -1;
		}

		State.Score = New;
		State.LastDay = Day;
		State.LastReason = Answer.Reason;
		State.LastChoice = ChoiceOf(NewBand);
		NoteMorning(Config, Hero, State, OldBand, NewBand, Day);
		State.Snapshot.Reset();
		for (const FDDWatcherDeedRule& Rule : Config.Deeds)
		{
			if (Rule.Per != TEXT("days_since_greet"))
			{
				FDDDeed D;
				D.Id = Rule.Id;
				D.Count = CountOf(Hero, Rule.Id);
				D.LastDay = Day;
				State.Snapshot.Add(D);
			}
		}

		UE_LOG(LogDDWatchers, Log, TEXT("DDEVENT watcher %s %d -> %d (%s)"), *Config.Id.ToString(), Old, New, *State.LastReason);
	}
}

namespace DDWatchers
{
	// T008: loads the judge's rules (DDWatchersAll) from the same watchers.json, once.
	static bool JudgeReady()
	{
		static bool bTried = false;
		if (!bTried)
		{
			bTried = true;
			FString Text;
			FString Error;
			if (!UDDMapLibrary::ReadDataFile(TEXT("watchers.json"), Text, Error) || !DDJudge::LoadConfig(Text, Error))
			{
				UE_LOG(LogDDWatchers, Warning, TEXT("DDEVENT judge rules failed to load: %s"), *Error);
			}
		}
		return DDJudge::IsLoaded();
	}

	// T008 god gift: the morning line for a gift placed this night. It names the creature kind ({monsters} = its lower-case
// name plus "s") and never the item. The god id picks the line.
static FString GiftMorningLine(const FDDWatcherConfig& Config, FName GiftMonster)
{
	FString Monster = FDDRules::Get().Word(FName(*FString::Printf(TEXT("monsters.%s.name"), *GiftMonster.ToString()))).ToLower();
	Monster += TEXT("s");
	FString Line;
	if (Config.Id == FName(TEXT("god_good")))
	{
		Line = TEXT("A lamp in the square is left burning past dawn, as if for someone still out. One of the {monsters} below is carrying something meant for you.");
	}
	else if (Config.Id == FName(TEXT("god_evil")))
	{
		Line = TEXT("The grate hums low this morning, pleased with itself. One of the {monsters} below has been given something for you, and will not part with it alive.");
	}
	else
	{
		Line = TEXT("A sum is entered on the credit side of an unseen ledger. One of the {monsters} below is holding what is owed to you.");
	}
	Line.ReplaceInline(TEXT("{monsters}"), *Monster);
	return Line;
}

// T008 god gift: picks one item and one creature kind for this god. The pick is seeded by the day and the god,
		// so the same day gives the same pick (as the stand-in does). Kept on the hero's watcher state until
		// ResolveMonsterKill spends it. False = nothing usable in the lists (logged).
		static bool PlaceGift(const FDDWatcherConfig& Config, FDDWatcherState& State, int32 Day)
		{
			const FDDRules& R = FDDRules::Get();
			TArray<FName> Items;
			for (const FName& I : Config.GiftItems)
			{
				if (I != FName(TEXT("wpn_fist")) && R.FindItem(I))
				{
					Items.Add(I);
				}
			}
			TArray<FName> Kinds;
			for (const FName& M : Config.GiftMonsters)
			{
				// Never a bandit or the boss: the faction is not a gift kind (GDD: boss never gets one).
				if (M != FName(TEXT("bandit")) && M != FName(TEXT("bandit_boss")) && R.FindMonster(M))
				{
					Kinds.Add(M);
				}
			}
			if (Items.Num() == 0 || Kinds.Num() == 0)
			{
				UE_LOG(LogDDWatchers, Warning, TEXT("DDEVENT god gift skipped: %s on day %d has no usable items or creature kinds"),
					*Config.Id.ToString(), Day);
				return false;
			}
			FRandomStream Pick(Day * 7919 + static_cast<int32>(GetTypeHash(Config.Id)));
			State.GiftItem = Items[Pick.RandRange(0, Items.Num() - 1)];
			State.GiftMonster = Kinds[Pick.RandRange(0, Kinds.Num() - 1)];
			UE_LOG(LogDDWatchers, Log, TEXT("DDEVENT god gift placed: %s gives %s to %s on day %d"),
				*Config.Id.ToString(), *State.GiftItem.ToString(), *State.GiftMonster.ToString(), Day);
				// The morning page shows the gift line first (huge magnitude sorts it first in MorningLines). It names the kind, not the item.
				FMorningRecord Morning;
				Morning.Watcher = Config.Id;
				Morning.Magnitude = 1000000;
				Morning.Text = GiftMorningLine(Config, State.GiftMonster);
				GMorning.Add(Morning);
			return true;
		}

		// T008 sw-gods-act-3: applies one act of a god's list to the hero's state. False = the act cannot be done tonight
// (no free node, no gift, no stat named, or the band does not allow it); the caller then takes the next act, once.
// OutDetail is a short log note for a done act. Nothing is changed on False.
static bool ApplyAct(FDDCharacter& Hero, const FDDWatcherConfig& Config, FDDWatcherState& State, const DDJudge::FActionPick& Act,
	int32 NewBand, int32 Day, FName HeroNode, FString& OutDetail)
{
	if (Act.Kind == TEXT("give_item"))
	{
		// Friendly or allied only. A gift from this god that is still out is not replaced: that counts as done.
		if (NewBand < 3) { return false; }
		if (!State.GiftItem.IsNone())
		{
			OutDetail = TEXT("gift already out; none new");
			return true;
		}
		if (!PlaceGift(Config, State, Day)) { return false; }
		OutDetail = FString::Printf(TEXT("gift %s for %s"), *State.GiftItem.ToString(), *State.GiftMonster.ToString());
		return true;
	}
	if (Act.Kind == TEXT("place_enemy"))
	{
		// Hostile or threatening only. The hero's own room (D-5) and nodes other gods hold are skipped in PickPlaceNode.
		if (NewBand > 1) { return false; }
		const FName Node = DDGodsAct::PickPlaceNode(Hero, Day, Config.Id, HeroNode);
		if (Node.IsNone()) { return false; }
		State.PlacedNode = Node;
		OutDetail = FString::Printf(TEXT("place_enemy at %s"), *Node.ToString());
		return true;
	}
	if (Act.Kind == TEXT("loot_bias"))
	{
		// T008 god loot_bias_up / loot_bias_down: percentage points (allowed_actions min/max -10..10).
		State.LootBias = FMath::Clamp(Act.Amount, -10, 10);
		OutDetail = FString::Printf(TEXT("loot %+d"), State.LootBias);
		return true;
	}
	if (Act.Kind == TEXT("stat_bonus"))
	{
		// T008 god stat_bonus: +1/-1 on the god's own stat modifier (its boost_stat key), until the next night.
		// No boost_stat named: the act cannot be done (it was silently skipped before).
		if (Config.BoostStat.IsNone()) { return false; }
		State.StatKey = Config.BoostStat;
		State.StatBonus = FMath::Clamp(Act.Amount, -1, 1);
		OutDetail = FString::Printf(TEXT("stat %s %+d"), *State.StatKey.ToString(), State.StatBonus);
		return true;
	}
	if (Act.Kind == TEXT("check_bonus"))
	{
		static const TCHAR* const Checks[] = { TEXT("haggling"), TEXT("negotiation"), TEXT("searching") };
		State.CheckBonus = FMath::Clamp(Act.Amount, -1, 1);
		// T008 fix: the judge names the check (stand-in or LLM, "check" blank). If it names none, rotate by day
		// over three-day blocks, so the check is not tied to the day's action slot (it was Day % 3 before).
		FName Pick = NAME_None;
		for (const TCHAR* Name : Checks)
		{
			if (Act.Target.Equals(Name, ESearchCase::IgnoreCase)) { Pick = FName(Name); }
		}
		// T008 gods-act O-5: the fallback follows the Systems Designer's rule checks[(Day / 4 + god_index) % 3]
		// (god_good 0, god_neutral 1, god_evil 2), the same rule as the god's own check in gods_act.json.
		const int32 FallbackGodIdx = Config.Id == FName(TEXT("god_neutral")) ? 1 : (Config.Id == FName(TEXT("god_evil")) ? 2 : 0);
		State.CheckName = Pick.IsNone() ? FName(Checks[(Day / 4 + FallbackGodIdx) % 3]) : Pick;
		OutDetail = FString::Printf(TEXT("check %s %+d"), *State.CheckName.ToString(), State.CheckBonus);
		return true;
	}
	return false;
}

// T008: one watcher's night, through DDJudge::Judge. False = no usable answer (the older rule then answers).
	static bool JudgeOne(FDDCharacter& Hero, const FDDWatcherConfig& Config, const FString& LinkedNpc, int32 Day, int32 DaysAdvanced, FName HeroNode)
	{
		FDDWatcherState& State = EnsureState(Hero, Config, Day - 1);   // new watcher: it heard of today, too
		if (State.LastDay >= Day)
		{
			return true;   // already judged for this day
		}

		DDJudge::FReport Report;
		Report.Entity = Config.Id.ToString();
		Report.Day = Day;
		Report.YesterdayScore = State.Score;
		Report.YesterdayDay = State.LastDay;
		int32 LastSeen = State.GreetDay;
		bool bHeardSinceLastNight = false;
		for (const FDDWatcherDeedRule& Rule : Config.Deeds)
		{
			const int32 Delta = FMath::Max(0, CountOf(Hero, Rule.Id) - SnapshotCountOf(State, Rule.Id));
			if (Delta > 0)
			{
				Report.Deeds.Add(Rule.Id.ToString(), Delta);
				bHeardSinceLastNight = true;   // it heard of the hero since the last night
			}
		}
		if (bHeardSinceLastNight)
		{
			// T008 sw-wait-floor: the deed came before this advance. For a Wait, the last sighting is the first day of the
			// wait, not the day after it (so the absence counts). For a one-day rest this is Day, as before. Never moved back.
			LastSeen = FMath::Max(State.GreetDay, Day - FMath::Max(1, DaysAdvanced) + 1);
		}
		Report.DaysSinceSeen = FMath::Max(0, Day - LastSeen);
		Report.DaysAdvanced = FMath::Max(1, DaysAdvanced);
		Report.StartScore = Config.StartScore;
		Report.HeroAlignment = Hero.Alignment == EDDAlign::Good ? TEXT("Good") : (Hero.Alignment == EDDAlign::Evil ? TEXT("Evil") : TEXT("Neutral"));
		Report.bHasAlignment = true;
		if (!LinkedNpc.IsEmpty())
		{
			if (const FDDWatcherState* Linked = FindState(Hero, FName(*LinkedNpc)))
			{
				Report.LinkedScore = Linked->Score;   // the people come first in watchers.json, so this is tonight's score
				Report.bHasLinked = true;
			}
		}

		const DDJudge::FAnswer Answer = DDJudge::Judge(Report);
		if (!Answer.bOk)
		{
			return false;
		}

		const int32 OldBand = BandOf(State.Score);
		const int32 NewBand = BandOf(Answer.Score);
		if (NewBand != OldBand)
		{
			State.PendingMorning = NewBand > OldBand ? 1 : -1;
		}
		State.Score = Answer.Score;
		State.LastDay = Day;
		State.GreetDay = LastSeen;
		State.LastReason = Answer.Reason;
		State.LastChoice = ChoiceOf(NewBand);
		NoteMorning(Config, Hero, State, OldBand, NewBand, Day);
		State.Snapshot.Reset();
		for (const FDDWatcherDeedRule& Rule : Config.Deeds)
		{
			FDDDeed D;
			D.Id = Rule.Id;
			D.Count = CountOf(Hero, Rule.Id);
			D.LastDay = Day;
			State.Snapshot.Add(D);
		}

		// T008 god gift: a give_item night while friendly or allied places one gift, if no gift from this god is out.
			// T008 sw-gods-act-3: the god's act for tonight. A god's act lasts until the next night: last night's is cleared first.
		// The judge's pick runs; if it cannot be done (no free node, no gift, no stat named), the next act on the list runs
		// once (gods-act-rules line 33). If that cannot be done either, the god does nothing tonight.
		State.ActionId = FString();
		State.CheckBonus = 0;
		State.CheckName = NAME_None;
		State.LootBias = 0;
		State.StatBonus = 0;
		State.StatKey = NAME_None;
		{
			const TArray<DDJudge::FActionPick> Offered = DDJudge::OfferedActions(Report.Entity, NewBand, Day);
			FString Detail;
			bool bDone = false;
			if (Answer.Action.Kind != TEXT("none") && ApplyAct(Hero, Config, State, Answer.Action, NewBand, Day, HeroNode, Detail))
			{
				State.ActionId = Answer.Action.Id;
				bDone = true;
			}
			else if (Answer.Action.Kind != TEXT("none") && Offered.Num() > 0)
			{
				// The next act on the list after the one that could not be done (wraps to the first when the judge's pick is not on it).
				int32 Index = -1;
				for (int32 i = 0; i < Offered.Num(); ++i)
				{
					if (Offered[i].Id == Answer.Action.Id) { Index = i; break; }
				}
				const int32 NextIndex = (Index < 0) ? 0 : (Index + 1) % Offered.Num();
				const DDJudge::FActionPick& Next = Offered[NextIndex];
				UE_LOG(LogDDWatchers, Log, TEXT("DDEVENT god_act %s %s cannot be done on day %d; takes next: %s"), *Report.Entity,
					*Answer.Action.Id, Day, *Next.Id);
				if (Next.Id != Answer.Action.Id && ApplyAct(Hero, Config, State, Next, NewBand, Day, HeroNode, Detail))
				{
					State.ActionId = Next.Id;
					bDone = true;
				}
			}
			if (!bDone)
			{
				UE_LOG(LogDDWatchers, Log, TEXT("DDEVENT god_act %s does nothing tonight on day %d (no act could be done)"), *Report.Entity, Day);
			}
			else if (!Detail.IsEmpty())
			{
				UE_LOG(LogDDWatchers, Log, TEXT("DDEVENT god_act %s %s: %s"), *Report.Entity, *State.ActionId, *Detail);
			}
		}
		if (!State.ActionId.IsEmpty())
		{
			UE_LOG(LogDDWatchers, Log, TEXT("DDEVENT god %s acts on day %d: %s %s %+d"), *Report.Entity, Day,
				*State.ActionId, *State.CheckName.ToString(), State.CheckBonus);
				// T008 debug line for QA (design/gods-act-rules.md section 5): god_act <god> <action> <detail>
				UE_LOG(LogDDWatchers, Log, TEXT("DDEVENT god_act %s %s loot %+d check %s %+d stat %s %+d"), *Report.Entity,
					*State.ActionId, State.LootBias, *State.CheckName.ToString(), State.CheckBonus,
					*State.StatKey.ToString(), State.StatBonus);
		}
		return true;
	}

	int32 LootBiasFor(const FDDCharacter& Hero)
	{
		int32 Sum = 0;
		for (const FDDWatcherState& S : Hero.Watchers)
		{
			Sum += S.LootBias;
		}
		return Sum;
	}

	int32 StatBonusFor(const FDDCharacter& Hero, FName StatKey)
	{
		if (StatKey.IsNone()) return 0;
		int32 Sum = 0;
		for (const FDDWatcherState& S : Hero.Watchers)
		{
			if (S.StatKey == StatKey) Sum += S.StatBonus;
		}
		return Sum;
	}

	int32 CheckBonusFor(const FDDCharacter& Hero, FName Check)
	{
		int32 Sum = 0;
		for (const FDDWatcherState& S : Hero.Watchers)
		{
			if (S.CheckName == Check)
			{
				Sum += S.CheckBonus;
			}
		}
		return Sum;
	}

	// T008 sw-night-resume-2: TEST ONLY cut hook. -1 = not armed.
	static int32 GCutAfter = -1;
	static bool GCutFired = false;

	void ArmCutAfter(int32 Judgments)
	{
		GCutAfter = Judgments;
	}

	bool TakeCutFired()
	{
		const bool bFired = GCutFired;
		GCutFired = false;
		return bFired;
	}

	void AssessAll(FDDCharacter& Hero, int32 Day, int32 DaysAdvanced, const TFunction<void()>& AfterEach, FName HeroNode)
	{
		FString Err;
		if (!LoadConfig(Err))
		{
			GCutAfter = -1;   // T008 sw-night-resume-2: a failed load must not leave the test cut armed
			return;   // the warning was logged when the config failed to load
		}
		// T008 sw-night-resume: the morning-after records are NOT reset here. The caller clears them when a new night
		// starts (AdvanceDay) and restores them when a night is resumed after a load. A watcher already judged for Day
		// is skipped below, so its record is not written twice.
		const bool bJudge = JudgeReady();
		const int32 CutAfter = GCutAfter;   // T008 sw-night-resume-2: one-shot test cut
		GCutAfter = -1;
		GCutFired = false;
		int32 Started = 0;
		for (const FDDWatcherConfig& Config : GWatchers)
		{
			// T008 sw-night-resume-2: test cut. Stops after CutAfter judgments were finished and saved (AfterEach ran for each).
			if (CutAfter > 0 && Started == CutAfter && Started < GWatchers.Num())
			{
				GCutFired = true;
				return;
			}
			++Started;
			// A finished judgment (LastDay >= Day) makes JudgeOne/AssessOne return at once: nothing reruns.
			if (!bJudge || !JudgeOne(Hero, Config, Config.LinkedNpc, Day, DaysAdvanced, HeroNode))
			{
				AssessOne(Hero, Config, Day, DaysAdvanced);
			}
			if (AfterEach)
			{
				AfterEach();   // T008 sw-night-resume: save after each finished judgment, so a cut-short night resumes here
			}
		}
	}

	// T008 sw-night-resume: the morning-after records, as they are saved in the game.
	TArray<FDDMorningLine> MorningSnapshot()
	{
		return GMorning;
	}

	void SetMorning(const TArray<FDDMorningLine>& Lines)
	{
		GMorning = Lines;
	}

	void ClearMorning()
	{
		GMorning.Reset();
	}
}

// The morning-after lines of the last night, biggest move first, at most three. Empty means nothing noticed.
TArray<FString> DDWatchers::MorningLines()
{
	TArray<FMorningRecord> Sorted = GMorning;
	Sorted.StableSort([](const FMorningRecord& A, const FMorningRecord& B)
	{
		return A.Magnitude > B.Magnitude;
	});
	TArray<FString> Out;
	for (const FMorningRecord& R : Sorted)
	{
		if (Out.Num() >= 3)
		{
			break;
		}
		if (!R.Text.IsEmpty())
		{
			Out.Add(R.Text);
		}
	}
	return Out;
}

// The shopkeeper's greeting for the hero's current stage, with the hero's name filled in.
// Empty when there is no usable line (the allied line needs an item and a price, not wired yet).
FString DDWatchers::ShopkeeperGreeting(FDDCharacter& Hero)
{
	const FDDWatcherState* State = FindState(Hero, FName(TEXT("shopkeeper")));
	const int32 Band = State != nullptr ? BandOf(State->Score) : DDWatcherBand::Neutral;
	const TSharedPtr<FJsonObject> Stages = ObjectAt(TEXT("shopkeeper.greeting_by_stage"));
	if (!Stages.IsValid())
	{
		return FString();
	}
	FString Line = StrOf(Stages, *BandKey(Band), FString());
	if (Line.IsEmpty())
	{
		return FString();
	}
	const FString Name = Hero.Name.TrimStartAndEnd();
	if (Name.IsEmpty())
	{
		return FString();
	}
	Line.ReplaceInline(TEXT("{hero}"), *Name);
	if (Line.Contains(TEXT("{")))
	{
		return FString();   // another blank the game does not fill here
	}
	return Line;
}

// -------------------------------------------------------------------------------------------------
// The minds (file scope: the classes are global, declared in DDWatchers.h)
// -------------------------------------------------------------------------------------------------

FString FDDStandInMind::Name() const
{
	return TEXT("stand_in");
}

// TEMPORARY: the stand-in makes the decisions until the Anthropic mind is wired in (user's words:
// "a temporary stand-in code ... that makes decisions", "space for me to integrate in an anthropic api").
void FDDStandInMind::Assess(const FDDWatcherRequest& Request, TFunction<void(FDDWatcherAnswer)> OnDone)
{
	const FDDWatcherConfig* Config = DDWatchers::FindWatcher(FName(*Request.Entity));
	if (!Config)
	{
		FDDWatcherAnswer Bad;
		Bad.bOk = false;
		Bad.Entity = Request.Entity;
		Bad.Day = Request.Day;
		Bad.Source = TEXT("stand_in");
		Bad.Error = TEXT("no watcher config for this entity");
		OnDone(Bad);
		return;
	}
	OnDone(DDWatchers::StandInAnswer(Request, *Config));
}

FString FDDAnthropicMind::Name() const
{
	return TEXT("anthropic");
}

// NOT SET UP. The slot for the real mind. Nothing is sent and no key is read yet.
// When it is wired in (watchers.json "anthropic" block): read the key from the env var
// DD_ANTHROPIC_API_KEY (never stored in a file, logged or saved), send the request JSON, 15 s timeout,
// retry once, then the five-model fallback ladder (DeepSeek first). The ladder is NOT built now.
// If a real call answers later than this function returns, the answer must be applied on the game
// thread through a pending record; AssessOne would then have to wait for it. Until then, every failure
// here makes the stand-in answer for the day (AssessOne checks the answer).
void FDDAnthropicMind::Assess(const FDDWatcherRequest& Request, TFunction<void(FDDWatcherAnswer)> OnDone)
{
	FDDWatcherAnswer Answer;
	Answer.bOk = false;
	Answer.Entity = Request.Entity;
	Answer.Day = Request.Day;
	Answer.Source = TEXT("anthropic");
	Answer.Error = TEXT("not set up");
	OnDone(Answer);
}

// -------------------------------------------------------------------------------------------------
// Walking past: nearer than 3 m (RadiusCm) without talking before leaving the circle.
// -------------------------------------------------------------------------------------------------

bool FDDWalkPast::Update(float DistanceCm)
{
	if (DistanceCm < RadiusCm)
	{
		if (!bNear)
		{
			bTalked = false;   // a new approach starts
		}
		bNear = true;
		return false;
	}
	if (!bNear)
	{
		return false;
	}
	// Leaving the circle: counts as walking past only if no talk happened during this approach.
	const bool bPassed = !bTalked;
	bNear = false;
	bTalked = false;
	return bPassed;
}

// -------------------------------------------------------------------------------------------------
// Save and load of the watcher states, and Hobb's lines.
// -------------------------------------------------------------------------------------------------

namespace DDWatchers
{
	TArray<TSharedPtr<FJsonValue>> WatchersToJson(const TArray<FDDWatcherState>& In)
	{
		TArray<TSharedPtr<FJsonValue>> Out;
		for (const FDDWatcherState& S : In)
		{
			TSharedPtr<FJsonObject> O = MakeShared<FJsonObject>();
			O->SetStringField(TEXT("id"), S.WatcherId.ToString());
			O->SetNumberField(TEXT("score"), S.Score);
			O->SetNumberField(TEXT("last_day"), S.LastDay);
			O->SetNumberField(TEXT("greet_day"), S.GreetDay);
			O->SetStringField(TEXT("last_reason"), S.LastReason);
			O->SetStringField(TEXT("last_choice"), S.LastChoice);
			O->SetNumberField(TEXT("pending_morning"), S.PendingMorning);
			O->SetStringField(TEXT("action_id"), S.ActionId);
			O->SetNumberField(TEXT("check_bonus"), S.CheckBonus);
			O->SetStringField(TEXT("check_name"), S.CheckName.IsNone() ? FString() : S.CheckName.ToString());
			O->SetNumberField(TEXT("loot_bias"), S.LootBias);
			O->SetStringField(TEXT("stat_key"), S.StatKey.IsNone() ? FString() : S.StatKey.ToString());
			O->SetNumberField(TEXT("stat_bonus"), S.StatBonus);
			// T008 god gift: empty strings = no gift out
			O->SetStringField(TEXT("gift_item"), S.GiftItem.IsNone() ? FString() : S.GiftItem.ToString());
			O->SetStringField(TEXT("gift_monster"), S.GiftMonster.IsNone() ? FString() : S.GiftMonster.ToString());
			// T008 place_enemy: the node where this god's creature stands tonight; empty = none
			O->SetStringField(TEXT("placed_node"), S.PlacedNode.IsNone() ? FString() : S.PlacedNode.ToString());

			TArray<TSharedPtr<FJsonValue>> Snap;
			for (const FDDDeed& D : S.Snapshot)
			{
				TSharedPtr<FJsonObject> DO = MakeShared<FJsonObject>();
				DO->SetStringField(TEXT("id"), D.Id.ToString());
				DO->SetNumberField(TEXT("count"), D.Count);
				DO->SetNumberField(TEXT("last_day"), D.LastDay);
				Snap.Add(MakeShared<FJsonValueObject>(DO));
			}
			O->SetArrayField(TEXT("snapshot"), Snap);

			Out.Add(MakeShared<FJsonValueObject>(O));
		}
		return Out;
	}

	void WatchersFromJson(const TArray<TSharedPtr<FJsonValue>>& In, TArray<FDDWatcherState>& Out)
	{
		Out.Reset();
		for (const TSharedPtr<FJsonValue>& V : In)
		{
			const TSharedPtr<FJsonObject>* ObjPtr = nullptr;
			if (!V.IsValid() || !V->TryGetObject(ObjPtr) || !ObjPtr || !ObjPtr->IsValid())
			{
				continue;
			}
			const TSharedPtr<FJsonObject>& O = *ObjPtr;

			FDDWatcherState S;
			S.WatcherId = FName(*StrOf(O, TEXT("id"), TEXT("")));
			S.Score = IntOf(O, TEXT("score"), 45);
			S.LastDay = IntOf(O, TEXT("last_day"), 0);
			S.GreetDay = IntOf(O, TEXT("greet_day"), 0);
			S.LastReason = StrOf(O, TEXT("last_reason"), TEXT(""));
			S.LastChoice = StrOf(O, TEXT("last_choice"), TEXT(""));
			S.PendingMorning = IntOf(O, TEXT("pending_morning"), 0);
			S.ActionId = StrOf(O, TEXT("action_id"), TEXT(""));
			S.CheckBonus = IntOf(O, TEXT("check_bonus"), 0);
			S.LootBias = IntOf(O, TEXT("loot_bias"), 0);
			const FString StatKeyText = StrOf(O, TEXT("stat_key"), TEXT(""));
			S.StatKey = StatKeyText.IsEmpty() ? NAME_None : FName(*StatKeyText);
			S.StatBonus = IntOf(O, TEXT("stat_bonus"), 0);
			const FString CheckText = StrOf(O, TEXT("check_name"), TEXT(""));
			S.CheckName = CheckText.IsEmpty() ? NAME_None : FName(*CheckText);
			// T008 god gift: empty strings = no gift out
			const FString GiftItemText = StrOf(O, TEXT("gift_item"), TEXT(""));
			const FString GiftMonsterText = StrOf(O, TEXT("gift_monster"), TEXT(""));
			S.GiftItem = GiftItemText.IsEmpty() ? NAME_None : FName(*GiftItemText);
			S.GiftMonster = GiftMonsterText.IsEmpty() ? NAME_None : FName(*GiftMonsterText);
			const FString PlacedNodeText = StrOf(O, TEXT("placed_node"), TEXT(""));
			S.PlacedNode = PlacedNodeText.IsEmpty() ? NAME_None : FName(*PlacedNodeText);

			const TArray<TSharedPtr<FJsonValue>>* Snap = nullptr;
			if (O->TryGetArrayField(TEXT("snapshot"), Snap) && Snap)
			{
				for (const TSharedPtr<FJsonValue>& DV : *Snap)
				{
					const TSharedPtr<FJsonObject>* DPtr = nullptr;
					if (!DV.IsValid() || !DV->TryGetObject(DPtr) || !DPtr || !DPtr->IsValid())
					{
						continue;
					}
					FDDDeed D;
					D.Id = FName(*StrOf(*DPtr, TEXT("id"), TEXT("")));
					D.Count = IntOf(*DPtr, TEXT("count"), 0);
					D.LastDay = IntOf(*DPtr, TEXT("last_day"), 0);
					S.Snapshot.Add(D);
				}
			}
			Out.Add(S);
		}
	}

	// T008: a "useful" rumour has blanks ({what}, {direction}, {distance}). The seer's own reading fills them
	// from one placed, unfound thing. Returns false (the line is not said) when nothing can be filled.
	// Friendly rumours may slip one step (the seer's blur); allied rumours are exact.
	// PROPOSAL (T008): the blur split by stage is for the Systems Designer to confirm.
	static bool FillUsefulRumour(const UWorld* World, const FString& CharacterId, const FString& Raw, bool bBlurred, FString& OutText)
	{
		return DDSeer::FillRumour(World, CharacterId, Raw, bBlurred, OutText);
	}

	// T008 (decision 2): the rumour each hero got from Hobb on a day. The save keeps it (T008 hid-lines), so a load repeats it.
	struct FHobbRumourToday
	{
		int32 Day = -1;
		FString Text;
	};
	TMap<FString, FHobbRumourToday> GRumourToday;

	// T008 hid-lines: the rumours as they are saved. SetRumours replaces them (on load); ClearRumours empties them (new game).
	TArray<FDDHobbRumour> RumourSnapshot()
	{
		TArray<FDDHobbRumour> Out;
		for (const TPair<FString, FHobbRumourToday>& Pair : GRumourToday)
		{
			FDDHobbRumour Entry;
			Entry.CharacterId = Pair.Key;
			Entry.Day = Pair.Value.Day;
			Entry.Text = Pair.Value.Text;
			Out.Add(Entry);
		}
		return Out;
	}

	void SetRumours(const TArray<FDDHobbRumour>& Lines)
	{
		GRumourToday.Reset();
		for (const FDDHobbRumour& Entry : Lines)
		{
			FHobbRumourToday& Today = GRumourToday.FindOrAdd(Entry.CharacterId);
			Today.Day = Entry.Day;
			Today.Text = Entry.Text;
		}
	}

	void ClearRumours()
	{
		GRumourToday.Reset();
	}

	// T008 (Hobb's god lines): god-standing rumours from hobb_god_lines.json, which holds Hobb's own wording. Each god
	// contributes the lines for that god's band with this hero (god_good, god_neutral, god_evil), with {god_name} filled
	// from its _fill entry. Hostile gets none (his "none" tier), so the caller skips this for hostile Hobb.
	void AddStandingRumours(FDDCharacter& Hero, TArray<FString>& Pool)
	{
		FString Err;
		TSharedPtr<FJsonObject> Root;
		if (!ReadJsonFile(TEXT("hobb_god_lines.json"), Root, Err))
		{
			return;
		}
		const TSharedPtr<FJsonObject>* FillPtr = nullptr;
		const bool bHaveFill = Root->TryGetObjectField(TEXT("_fill"), FillPtr) && FillPtr;
		static const TCHAR* Gods[3] = { TEXT("good"), TEXT("neutral"), TEXT("evil") };
		static const TCHAR* GodWatchers[3] = { TEXT("god_good"), TEXT("god_neutral"), TEXT("god_evil") };
		for (int32 G = 0; G < 3; ++G)
		{
			const TSharedPtr<FJsonObject>* GodPtr = nullptr;
			if (!Root->TryGetObjectField(Gods[G], GodPtr) || !GodPtr)
			{
				continue;
			}
			const FDDWatcherState* State = DDWatchers::FindState(Hero, FName(GodWatchers[G]));
			FDDWatcherState Fresh;
			const int32 Score = State ? State->Score : Fresh.Score;
			const FString Stage = BandKey(BandOf(Score));
			FString GodName;
			if (bHaveFill)
			{
				(*FillPtr)->TryGetStringField(Gods[G], GodName);
			}
			for (const FString& Line : StringsOf(*GodPtr, *Stage))
			{
				Pool.Add(GodName.IsEmpty() ? Line : Line.Replace(TEXT("{god_name}"), *GodName));
			}
		}
	}

	FString HobbLine(EDDHobbStep Step, FDDWatcherState& State, int32 Day)
	{
		FString Err;
		LoadConfig(Err);

		const int32 Band = BandOf(State.Score);
		const FHobbBand* B = HobbBandFor(Band);
		if (!B)
		{
			return FString();
		}

		// Morning-after: set once when the score moved into another band; the first greeting of the day says it.
		if (Step == EDDHobbStep::Greet && State.PendingMorning != 0)
		{
			const TArray<FString>& Lines = State.PendingMorning > 0 ? B->MorningUp : B->MorningDown;
			State.PendingMorning = 0;
			const FString Line = PickLine(Lines, Day);
			if (!Line.IsEmpty())
			{
				return Line;
			}
		}

		switch (Step)
		{
		case EDDHobbStep::Greet:     return PickLine(B->Greeting, Day);
		case EDDHobbStep::GiveCoin:  return PickLine(B->CoinGiven, Day);
		case EDDHobbStep::Refuse:    return PickLine(B->Refused, Day);
		case EDDHobbStep::Farewell:  return PickLine(B->Farewell, Day);
		case EDDHobbStep::Rumour:    return FString();   // see HobbRumour
		}
		return FString();
	}

	// Rumour tiers by stage: hostile hears its "none" lines, threatening and neutral the "vague" ones,
	// friendly both "vague" and "useful", allied only "useful" (which waits for the seer's blanks).
	// Decision 2: one rumour per hero per in-game day. The same day gives the same text again; a new day takes a new
	// one, chosen at random from the stage's pool (plus the god-standing lines, for threatening and up).
	FString HobbRumour(const UWorld* World, FDDCharacter& Hero, const FString& CharacterId, const FDDWatcherState& State, int32 Day)
	{
		FString Err;
		LoadConfig(Err);

		const int32 Band = BandOf(State.Score);
		const FHobbBand* B = HobbBandFor(Band);
		if (!B)
		{
			return FString();
		}

		if (const FHobbRumourToday* Today = GRumourToday.Find(CharacterId))
		{
			if (Today->Day == Day && !Today->Text.IsEmpty())
			{
				return Today->Text;
			}
		}

		TArray<FString> AllowedTiers;
		if (Band == DDWatcherBand::Hostile)
		{
			AllowedTiers = { TEXT("none") };
		}
		else if (Band == DDWatcherBand::Threatening || Band == DDWatcherBand::Neutral)
		{
			AllowedTiers = { TEXT("vague") };
		}
		else if (Band == DDWatcherBand::Friendly)
		{
			AllowedTiers = { TEXT("vague"), TEXT("useful") };
		}
		else
		{
			AllowedTiers = { TEXT("useful") };
		}

		TArray<FString> Pool;
		for (const FHobbRumour& R : B->Rumours)
		{
			if (!AllowedTiers.Contains(R.Tier))
			{
				continue;
			}
			FString Text = R.Text;
			if (R.Tier == TEXT("useful") && !FillUsefulRumour(World, CharacterId, R.Text, Band == DDWatcherBand::Friendly, Text))
			{
				continue;
			}
			Pool.Add(Text);
		}
		// Threatening and up also draw on the god-standing lines (the seer's cards lines are skipped).
		if (Band != DDWatcherBand::Hostile)
		{
			AddStandingRumours(Hero, Pool);
		}
		if (Pool.IsEmpty())
		{
			return FString();
		}

		FRandomStream Rng;
		Rng.GenerateNewSeed();
		const FString Line = Pool[Rng.RandRange(0, Pool.Num() - 1)];

		FHobbRumourToday& Today = GRumourToday.FindOrAdd(CharacterId);
		Today.Day = Day;
		Today.Text = Line;
		return Line;
	}
}

// -------------------------------------------------------------------------------------------------
// UDDGameStore members for Hobb (declared by JOIN_hobb.md in DDGameStore.h)
// -------------------------------------------------------------------------------------------------

// Adds one count of a daily deed for the active character, at most once per in-game day.
// Returns false if it was already counted today (nothing changes then).
void UDDGameStore::NoteDeed(FName DeedId)
{
	if (FDDCharacter* Hero = ActiveCharacter())
	{
		AddDeed(*Hero, DeedId.ToString(), 1);
		MarkChanged(false);
	}
}

bool UDDGameStore::NoteDailyDeed(FName DeedId)
{
	FDDCharacter* Hero = ActiveCharacter();
	if (!Hero)
	{
		return false;
	}
	if (DeedCountedToday(*Hero, DeedId, GetDay()))
	{
		return false;
	}
	AddDeed(*Hero, DeedId.ToString(), 1);
	MarkChanged(false);
	return true;
}

// One talk step with Hobb. Returns the line to show; an empty string means "show nothing"
// (the coin or refusal was already done today; that case has no authored line yet, see ISSUES).
FString UDDGameStore::HobbStep(EDDHobbStep Step)
{
	FDDCharacter* Hero = ActiveCharacter();
	if (!Hero)
	{
		return FString();
	}
	const FDDWatcherConfig* Config = DDWatchers::FindWatcher(FName(TEXT("hobb")));
	if (!Config)
	{
		return FString();
	}
	const int32 Day = GetDay();
	FDDWatcherState& State = DDWatchers::EnsureState(*Hero, *Config, Day);

	if (Step == EDDHobbStep::Greet)
	{
		NoteDailyDeed(FName(TEXT("greeted:hobb")));
		State.GreetDay = Day;   // a greeting resets the absence count
		return DDWatchers::HobbLine(Step, State, Day);
	}

	if (Step == EDDHobbStep::GiveCoin)
	{
		// One coin per in-game day. The coin is taken first; AddGold's false return = not enough gold (unconfirmed).
		if (DeedCountedToday(*Hero, FName(TEXT("gave:coin")), Day))
		{
			return FString();
		}
		if (!AddGold(GetActiveCharacterId(), -1))
		{
			return FString();
		}
		NoteDailyDeed(FName(TEXT("gave:coin")));
		return DDWatchers::HobbLine(Step, State, Day);
	}

	if (Step == EDDHobbStep::Refuse)
	{
		if (DeedCountedToday(*Hero, FName(TEXT("refused:coin")), Day))
		{
			return FString();
		}
		NoteDailyDeed(FName(TEXT("refused:coin")));
		return DDWatchers::HobbLine(Step, State, Day);
	}

	// T008: a rumour counts nothing; it comes from his stage with this hero, and the talk keeps the subject's lines when it is empty.
	if (Step == EDDHobbStep::Rumour)
	{
		return DDWatchers::HobbRumour(GetWorld(), *Hero, GetActiveCharacterId(), State, Day);
	}

	// Farewell counts nothing.
	return DDWatchers::HobbLine(Step, State, Day);
}
