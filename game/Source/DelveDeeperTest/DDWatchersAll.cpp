// DDWatchersAll.cpp
// version 0.1 | task T008 | piece: watchers | author: development-ai-integration-engineer
// status: written, NOT BUILT, NOT JOINED, NOT TESTED in Unreal. Evidence: STATIC.
// See DDWatchersAll.h. No key, no network. Every stand-in answer is logged as STAND-IN.
#include "DDWatchersAll.h"

#include "Dom/JsonObject.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"

// Log category of the judging (T008 brief: LogDDJudge). DDWatchers.cpp keeps its own static LogDDWatchers.
DEFINE_LOG_CATEGORY(LogDDJudge);

namespace DDJudge
{
	namespace
	{
		// PROPOSAL defaults; watchers.json overrides them.
		int32 GStart = 45;
		int32 GMin = 0;
		int32 GMax = 100;
		int32 GMaxMove = 15;
		int32 GMaxReason = 120;
		FString GMindSetting = TEXT("stand_in");
		bool GLoaded = false;

		TArray<FWatcherRule> GWatchers;
		TArray<FActionLimit> GLimits;
		TArray<FString> GMoods; // index = stage 0..4

		const FWatcherRule* FindRule(const FString& Id)
		{
			for (const FWatcherRule& R : GWatchers)
			{
				if (R.Id == Id) { return &R; }
			}
			return nullptr;
		}

		const FActionLimit* FindLimit(const FString& Id)
		{
			for (const FActionLimit& L : GLimits)
			{
				if (L.Id == Id) { return &L; }
			}
			return nullptr;
		}

		FString StringOr(const TSharedPtr<FJsonObject>& O, const TCHAR* Field)
		{
			FString S;
			if (O.IsValid() && O->TryGetStringField(Field, S)) { return S; }
			return FString();
		}

		int32 IntOr(const TSharedPtr<FJsonObject>& O, const TCHAR* Field, int32 Default)
		{
			double D = 0.0;
			if (O.IsValid() && O->TryGetNumberField(Field, D)) { return static_cast<int32>(D); }
			return Default;
		}

		TArray<FString> StringArray(const TSharedPtr<FJsonObject>& O, const TCHAR* Field)
		{
			TArray<FString> Out;
			const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
			if (O.IsValid() && O->TryGetArrayField(Field, Arr))
			{
				for (const TSharedPtr<FJsonValue>& V : *Arr)
				{
					FString S;
					if (V.IsValid() && V->TryGetString(S)) { Out.Add(S); }
				}
			}
			return Out;
		}

		// Stage of a score. Hostile 0, threatening 1, neutral 2, friendly 3, allied 4.
		// Stage moves are the GDD's fixed rule.
		// Band term used by standing terms: +1 friendly or allied, -1 threatening or hostile, 0 neutral.
		int32 BandTerm(int32 Score)
		{
			const int32 Stage = StageOf(Score);
			if (Stage >= 3) { return 1; }
			if (Stage <= 1) { return -1; }
			return 0;
		}

		// Alignment term: +1 match, -1 opposed (Good vs Evil), 0 otherwise. Neutral matches only Neutral.
		int32 AlignmentTerm(const FString& Mine, const FString& Hero)
		{
			if (Mine.IsEmpty() || Hero.IsEmpty()) { return 0; }
			if (Mine == Hero) { return 1; }
			if ((Mine == TEXT("Good") && Hero == TEXT("Evil")) || (Mine == TEXT("Evil") && Hero == TEXT("Good")))
			{
				return -1;
			}
			return 0;
		}

		FString Signed(int32 V)
		{
			return V >= 0 ? FString::Printf(TEXT("+%d"), V) : FString::Printf(TEXT("%d"), V);
		}

		void LogEvent(const FAnswer& A, const FReport& R)
		{
			UE_LOG(LogDDJudge, Log, TEXT("STAND-IN %s day %d: score %d -> %d, mood %s, line '%s', action %s %s. Reason: %s"),
				*A.Entity, A.Day, R.YesterdayScore, A.Score, *A.Mood, *A.LineKey, *A.Action.Kind, *A.Action.Id, *A.Reason);
			UE_LOG(LogDDJudge, Log, TEXT("DDEVENT watcher %s %d -> %d (%s)"),
				*A.Entity, R.YesterdayScore, A.Score, *A.Reason);
		}

		FAnswer Fail(const FReport& R, const FString& Why)
		{
			FAnswer A;
			A.bOk = false;
			A.Entity = R.Entity;
			A.Day = R.Day;
			A.Source = TEXT("STAND-IN");
			A.Error = Why;
			A.Score = R.YesterdayScore; // the caller keeps yesterday's score on failure
			UE_LOG(LogDDJudge, Warning, TEXT("STAND-IN FAILED %s day %d: %s"), *R.Entity, R.Day, *Why);
			return A;
		}
	}

	int32 StageOf(int32 Score)
	{
		if (Score < 20) { return 0; }
		if (Score < 40) { return 1; }
		if (Score < 60) { return 2; }
		if (Score < 80) { return 3; }
		return 4;
	}

	bool IsLoaded()
	{
		return GLoaded;
	}

	// T008 sw-gods-act-3: the switched-on acts a god's list offers at this stage, in list order. The filter, GodIdx and
	// check-target formulas are the same as the stand-in's (section 5 of StandInAnswer). Keep the two in step.
	TArray<FActionPick> OfferedActions(const FString& Entity, int32 Stage, int32 Day)
	{
		TArray<FActionPick> Out;
		const FWatcherRule* Rule = FindRule(Entity);
		if (!GLoaded || !Rule || Rule->Kind != TEXT("god"))
		{
			return Out;
		}
		const TArray<FString>* List = nullptr;
		if (Stage >= 3) { List = &Rule->Favour; }
		else if (Stage <= 1) { List = &Rule->Disfavour; }
		if (!List)
		{
			return Out;
		}
		TArray<FString> On;
		for (const FString& Name : *List)
		{
			if (const FActionLimit* L = FindLimit(Name))
			{
				if (L->Enabled) { On.Add(Name); }
			}
		}
		const int32 GodIdx = (Rule->Id == TEXT("god_neutral")) ? 1 : ((Rule->Id == TEXT("god_evil")) ? 2 : 0);
		for (const FString& Id : On)
		{
			const FActionLimit* Lim = FindLimit(Id);
			if (!Lim)
			{
				continue;
			}
			FActionPick Pick;
			Pick.Id = Id;
			Pick.Kind = Lim->Kind;
			Pick.Amount = (Lim->Kind == TEXT("loot_bias") || Lim->Kind == TEXT("check_bonus") || Lim->Kind == TEXT("stat_bonus")) ? Lim->StandInAmount : 0;
			Pick.Count = (Lim->Kind == TEXT("give_item") || Lim->Kind == TEXT("place_enemy")) ? Lim->Count : 0;
			if (Lim->Kind == TEXT("check_bonus"))
			{
				static const TCHAR* const StandInChecks[] = { TEXT("haggling"), TEXT("negotiation"), TEXT("searching") };
				Pick.Target = StandInChecks[(Day / 4 + GodIdx) % 3];   // T008 sw-gods-act-5: Day / 4, as the rules file says
			}
			Out.Add(Pick);
		}
		return Out;
	}

	bool LoadConfig(const FString& WatchersJsonText, FString& OutError)
	{
		GLoaded = false;
		GWatchers.Reset();
		GLimits.Reset();
		GMoods.Reset();

		TSharedPtr<FJsonObject> Root;
		TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(WatchersJsonText);
		if (!FJsonSerializer::Deserialize(Reader, Root) || !Root.IsValid())
		{
			OutError = TEXT("watchers.json did not parse");
			return false;
		}

		// meta.mind_setting and meta.score
		const TSharedPtr<FJsonObject>* MetaPtr = nullptr;
		if (Root->TryGetObjectField(TEXT("meta"), MetaPtr) && MetaPtr)
		{
			GMindSetting = StringOr(*MetaPtr, TEXT("mind_setting"));
			if (GMindSetting.IsEmpty()) { GMindSetting = TEXT("stand_in"); }

			const TSharedPtr<FJsonObject>* ScorePtr = nullptr;
			if ((*MetaPtr)->TryGetObjectField(TEXT("score"), ScorePtr) && ScorePtr)
			{
				GStart = IntOr(*ScorePtr, TEXT("start"), GStart);
				GMin = IntOr(*ScorePtr, TEXT("min"), GMin);
				GMax = IntOr(*ScorePtr, TEXT("max"), GMax);
				GMaxMove = IntOr(*ScorePtr, TEXT("max_move_per_night"), GMaxMove);

				const TArray<TSharedPtr<FJsonValue>>* Bands = nullptr;
				if ((*ScorePtr)->TryGetArrayField(TEXT("bands"), Bands))
				{
					for (const TSharedPtr<FJsonValue>& V : *Bands)
					{
						const TSharedPtr<FJsonObject> B = V.IsValid() ? V->AsObject() : nullptr;
						GMoods.Add(StringOr(B, TEXT("mood")));
					}
				}
			}
		}

		// watchers
		const TArray<TSharedPtr<FJsonValue>>* WatcherArr = nullptr;
		if (!Root->TryGetArrayField(TEXT("watchers"), WatcherArr))
		{
			OutError = TEXT("watchers.json has no watchers array");
			return false;
		}
		for (const TSharedPtr<FJsonValue>& WV : *WatcherArr)
		{
			const TSharedPtr<FJsonObject> W = WV.IsValid() ? WV->AsObject() : nullptr;
			if (!W.IsValid()) { continue; }

			FWatcherRule Rule;
			Rule.Id = StringOr(W, TEXT("id"));
			Rule.Name = StringOr(W, TEXT("name"));
			Rule.Kind = StringOr(W, TEXT("kind"));
			Rule.Alignment = StringOr(W, TEXT("alignment"));
			Rule.LinkedNpc = StringOr(W, TEXT("linked_npc"));
			Rule.Terms = StringArray(W, TEXT("standing_terms"));

			const TArray<TSharedPtr<FJsonValue>>* DeedArr = nullptr;
			if (W->TryGetArrayField(TEXT("deeds"), DeedArr))
			{
				for (const TSharedPtr<FJsonValue>& DV : *DeedArr)
				{
					const TSharedPtr<FJsonObject> D = DV.IsValid() ? DV->AsObject() : nullptr;
					if (!D.IsValid()) { continue; }
					FDeedRule Deed;
					Deed.Id = StringOr(D, TEXT("id"));
					Deed.Points = IntOr(D, TEXT("points"), 0);
					Deed.MaxPerNight = IntOr(D, TEXT("max_per_night"), 1);
					Rule.Deeds.Add(Deed);
				}
			}

			const TSharedPtr<FJsonObject>* LinePtr = nullptr;
			if (W->TryGetObjectField(TEXT("line_keys"), LinePtr) && LinePtr)
			{
				Rule.LineUp = StringOr(*LinePtr, TEXT("band_up"));
				Rule.LineDown = StringOr(*LinePtr, TEXT("band_down"));
			}

			const TSharedPtr<FJsonObject>* ModePtr = nullptr;
			if (W->TryGetObjectField(TEXT("action_mode"), ModePtr) && ModePtr)
			{
				Rule.Favour = StringArray(*ModePtr, TEXT("favour"));
				Rule.Disfavour = StringArray(*ModePtr, TEXT("disfavour"));
			}

			GWatchers.Add(Rule);
		}

		// allowed_actions (every key except "_rule")
		const TSharedPtr<FJsonObject>* AllowedPtr = nullptr;
		if (Root->TryGetObjectField(TEXT("allowed_actions"), AllowedPtr) && AllowedPtr)
		{
			for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : (*AllowedPtr)->Values)
			{
				if (Pair.Key.StartsWith(TEXT("_"))) { continue; }
				const TSharedPtr<FJsonObject> A = Pair.Value.IsValid() ? Pair.Value->AsObject() : nullptr;
				if (!A.IsValid()) { continue; }
				FActionLimit L;
				L.Id = Pair.Key;
				L.Kind = StringOr(A, TEXT("kind"));
				L.Min = IntOr(A, TEXT("min"), 0);
				L.Max = IntOr(A, TEXT("max"), 0);
				L.Count = IntOr(A, TEXT("count"), 0);
				L.StandInAmount = IntOr(A, TEXT("stand_in_amount"), L.Count);
					L.Enabled = A->HasField(TEXT("enabled")) && A->GetBoolField(TEXT("enabled"));
				GLimits.Add(L);
			}
		}

		if (GWatchers.Num() == 0 || GMoods.Num() != 5)
		{
			OutError = FString::Printf(TEXT("watchers.json incomplete: %d watchers, %d moods"), GWatchers.Num(), GMoods.Num());
			return false;
		}

		GLoaded = true;
		UE_LOG(LogDDJudge, Log, TEXT("STAND-IN config loaded: %d watchers, %d actions, mind_setting=%s"),
			GWatchers.Num(), GLimits.Num(), *GMindSetting);
		return true;
	}

	FAnswer Judge(const FReport& R)
	{
		if (!GLoaded)
		{
			return Fail(R, TEXT("config not loaded"));
		}
		if (GMindSetting == TEXT("anthropic"))
		{
			// The Anthropic slot is not set up. No network call is made here.
			FAnswer A = Fail(R, TEXT("Anthropic slot not set up"));
			A.Source = TEXT("ANTHROPIC");
			return A;
		}
		const FWatcherRule* Rule = FindRule(R.Entity);
		if (!Rule) { return Fail(R, TEXT("unknown entity")); }
		if (R.Day <= 0 || R.Day <= R.YesterdayDay) { return Fail(R, TEXT("day is not after yesterday")); }

		// 1. Deeds: points times the count, the count capped at max_per_night.
		int32 Sum = 0;
		TArray<FString> Parts;
		for (const FDeedRule& D : Rule->Deeds)
		{
			const int32* CountPtr = R.Deeds.Find(D.Id);
			const int32 Count = CountPtr ? *CountPtr : 0;
			const int32 Units = FMath::Clamp(Count, 0, D.MaxPerNight);
			if (Units > 0)
			{
				const int32 Pts = Units * D.Points;
				Sum += Pts;
				Parts.Add(FString::Printf(TEXT("%s x%d %s"), *D.Id, Units, *Signed(Pts)));
			}
		}

		// 2. Standing terms, once a night.
		if (Rule->Terms.Contains(TEXT("absence")))
		{
			// Being away lets good will fade back to where it began, and no further (the Producer, December 25, 2026):
			// eleven quiet days had turned the bandits hostile to a hero who never met them.
			const int32 Blocks = FMath::Min3(R.DaysSinceSeen / 3, 3, FMath::Max(0, R.YesterdayScore - R.StartScore));
			if (Blocks > 0)
			{
				Sum -= Blocks;
				Parts.Add(FString::Printf(TEXT("absence %s"), *Signed(-Blocks)));
			}
		}
		if (Rule->Terms.Contains(TEXT("alignment")) && R.bHasAlignment)
		{
			const int32 T = AlignmentTerm(Rule->Alignment, R.HeroAlignment);
			if (T != 0)
			{
				Sum += T;
				Parts.Add(FString::Printf(TEXT("alignment %s"), *Signed(T)));
			}
		}
		if (Rule->Terms.Contains(TEXT("linked_npc")) && R.bHasLinked)
		{
			const int32 T = BandTerm(R.LinkedScore);
			if (T != 0)
			{
				Sum += T;
				Parts.Add(FString::Printf(TEXT("linked_npc %s"), *Signed(T)));
			}
		}
		if (Rule->Terms.Contains(TEXT("boss_standing")) && R.bHasBoss)
		{
			const int32 T = BandTerm(R.BossScore);
			if (T != 0)
			{
				Sum += T;
				Parts.Add(FString::Printf(TEXT("boss %s"), *Signed(T)));
			}
		}

		// T008 sw-wait-floor: note the length of the advance in the reason (log text only; the score does not read it here).
		if (R.DaysAdvanced > 1)
		{
			Parts.Add(FString::Printf(TEXT("away %d days"), R.DaysAdvanced));
		}

		// 3. Clamp the night's move, then the score.
		const int32 Move = FMath::Clamp(Sum, -GMaxMove, GMaxMove);
		const int32 Score = FMath::Clamp(R.YesterdayScore + Move, GMin, GMax);

		FAnswer A;
		A.bOk = true;
		A.Entity = R.Entity;
		A.Day = R.Day;
		A.Score = Score;
		A.Source = TEXT("STAND-IN");
		A.Mood = GMoods[StageOf(Score)];

		// 4. Band move gives the line key for that direction; no move gives none.
		const int32 OldStage = StageOf(R.YesterdayScore);
		const int32 NewStage = StageOf(Score);
		if (NewStage > OldStage) { A.LineKey = Rule->LineUp; }
		else if (NewStage < OldStage) { A.LineKey = Rule->LineDown; }

		// 5. Gods only: one action a night, by how the band stands that night (friendly/allied favour;
		// threatening/hostile disfavour; neutral none), whether or not it has just moved.
		A.Action.Kind = TEXT("none");
		if (Rule->Kind == TEXT("god"))
		{
			const TArray<FString>* List = nullptr;
			if (NewStage >= 3) { List = &Rule->Favour; }
			else if (NewStage <= 1) { List = &Rule->Disfavour; }
			// Only switched-on actions are picked; the list is filtered first so the day's pick stays even.
				TArray<FString> On;
				if (List) { for (const FString& Name : *List) { if (const FActionLimit* L = FindLimit(Name)) { if (L->Enabled) { On.Add(Name); } } } }
				if (On.Num() > 0)
			{
				// T008 (PROPOSAL): each god starts its rotation at its own offset (Good 0, Neutral 1, Evil 2),
				// so the three gods do not all pick the same act on the same night.
				const int32 GodIdx = (Rule->Id == TEXT("god_neutral")) ? 1 : ((Rule->Id == TEXT("god_evil")) ? 2 : 0);
				const FString Id = On[(R.Day + GodIdx) % On.Num()];
				if (const FActionLimit* Lim = FindLimit(Id))
				{
					A.Action.Id = Id;
					A.Action.Kind = Lim->Kind;
					A.Action.Amount = (Lim->Kind == TEXT("loot_bias") || Lim->Kind == TEXT("check_bonus") || Lim->Kind == TEXT("stat_bonus")) ? Lim->StandInAmount : 0;
					A.Action.Count = (Lim->Kind == TEXT("give_item") || Lim->Kind == TEXT("place_enemy")) ? Lim->Count : 0;
						// The judge names the check. It moves every 4 days (Day / 4), so all three come up over 12 days.
						if (Lim->Kind == TEXT("check_bonus"))
						{
							static const TCHAR* const StandInChecks[] = { TEXT("haggling"), TEXT("negotiation"), TEXT("searching") };
							A.Action.Target = StandInChecks[(R.Day / 4 + GodIdx) % 3];   // T008 sw-gods-act-5: Day / 4, as the rules file says
						}
				}
			}
		}

		// 6. Reason, for the log only.
		FString Reason = Parts.Num() > 0 ? TEXT("STAND-IN: ") : TEXT("STAND-IN: no change. ");
		for (int32 i = 0; i < Parts.Num(); ++i)
		{
			Reason += (i > 0 ? TEXT(", ") : TEXT("")) + Parts[i];
		}
		if (Parts.Num() > 0) { Reason += FString::Printf(TEXT("; move %s."), *Signed(Move)); }
		A.Reason = Reason.Left(GMaxReason);

		FString VErr;
		if (!ValidateAnswer(R, A, VErr))
		{
			return Fail(R, FString::Printf(TEXT("stand-in produced an invalid answer: %s"), *VErr));
		}

		LogEvent(A, R);
		return A;
	}

	bool ValidateAnswer(const FReport& R, const FAnswer& A, FString& Err)
	{
		const FWatcherRule* Rule = FindRule(R.Entity);
		if (!Rule) { Err = TEXT("unknown entity"); return false; }
		if (A.Entity != R.Entity) { Err = TEXT("entity does not match the request"); return false; }
		if (A.Day != R.Day) { Err = TEXT("day does not match the request"); return false; }
		if (A.Score < GMin || A.Score > GMax) { Err = TEXT("score outside 0..100"); return false; }
		if (!GMoods.Contains(A.Mood)) { Err = FString::Printf(TEXT("mood '%s' not in list"), *A.Mood); return false; }
		if (!A.LineKey.IsEmpty() && A.LineKey != Rule->LineUp && A.LineKey != Rule->LineDown)
		{
			Err = FString::Printf(TEXT("line_key '%s' not in the watcher's keys"), *A.LineKey);
			return false;
		}
		if (A.Reason.Len() > GMaxReason) { Err = TEXT("reason too long"); return false; }

		if (A.Action.Kind == TEXT("none") || A.Action.Kind.IsEmpty()) { return true; }
		if (Rule->Kind != TEXT("god")) { Err = TEXT("only gods may act"); return false; }

		const FActionLimit* Lim = FindLimit(A.Action.Id);
		if (!Lim) { Err = FString::Printf(TEXT("action '%s' not allowed"), *A.Action.Id); return false; }
			if (!Lim->Enabled) { Err = FString::Printf(TEXT("action '%s' is switched off"), *A.Action.Id); return false; }
		if (!Rule->Favour.Contains(A.Action.Id) && !Rule->Disfavour.Contains(A.Action.Id))
		{
			Err = TEXT("action is not on this god's list");
			return false;
		}
		if (A.Action.Kind != Lim->Kind) { Err = TEXT("action kind does not match its id"); return false; }
		if (Lim->Kind == TEXT("loot_bias") || Lim->Kind == TEXT("check_bonus") || Lim->Kind == TEXT("stat_bonus"))
		{
			if (A.Action.Amount < Lim->Min || A.Action.Amount > Lim->Max)
			{
				Err = TEXT("action amount outside its limits");
				return false;
			}
		}
		else if (A.Action.Count != Lim->Count)
		{
			Err = TEXT("action count does not match its limit");
			return false;
		}
		return true;
	}

	bool ParseAnswerJson(const FString& JsonText, FAnswer& Out, FString& Err)
	{
		TSharedPtr<FJsonObject> Root;
		TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(JsonText);
		if (!FJsonSerializer::Deserialize(Reader, Root) || !Root.IsValid())
		{
			Err = TEXT("reply is not JSON");
			return false;
		}
		Out = FAnswer();
		Out.Source = TEXT("ANTHROPIC");
		Out.Entity = StringOr(Root, TEXT("entity"));
		Out.Mood = StringOr(Root, TEXT("mood"));
		Out.LineKey = StringOr(Root, TEXT("line_key"));
		Out.Reason = StringOr(Root, TEXT("reason"));
		Out.Day = IntOr(Root, TEXT("day"), -1);

		double ScoreD = 0.0;
		if (!Root->TryGetNumberField(TEXT("score"), ScoreD) || FMath::Frac(ScoreD) != 0.0)
		{
			Err = TEXT("score is missing or not an integer");
			return false;
		}
		Out.Score = static_cast<int32>(ScoreD);

		const TSharedPtr<FJsonObject>* ActPtr = nullptr;
		if (Root->TryGetObjectField(TEXT("action"), ActPtr) && ActPtr)
		{
			Out.Action.Kind = StringOr(*ActPtr, TEXT("kind"));
			Out.Action.Id = StringOr(*ActPtr, TEXT("id"));
			Out.Action.Amount = IntOr(*ActPtr, TEXT("amount"), 0);
			Out.Action.Count = IntOr(*ActPtr, TEXT("count"), 0);
			Out.Action.Target = StringOr(*ActPtr, TEXT("target"));
		}
		if (Out.Action.Kind.IsEmpty()) { Out.Action.Kind = TEXT("none"); }
		Out.bOk = true;
		return true;
	}

	FString CallLogLine(const FAnswer& A, const FString& ModelRung, int32 Attempt)
	{
		TSharedRef<FJsonObject> Obj = MakeShared<FJsonObject>();
		Obj->SetStringField(TEXT("assessor"), A.Entity);
		Obj->SetNumberField(TEXT("day"), A.Day);
		Obj->SetStringField(TEXT("model_rung"), ModelRung);
		Obj->SetNumberField(TEXT("attempt"), Attempt);
		Obj->SetStringField(TEXT("status"), A.bOk ? TEXT("ok") : TEXT("failed"));
		if (A.bOk) { Obj->SetNumberField(TEXT("validated_score"), A.Score); }
		else { Obj->SetField(TEXT("validated_score"), MakeShared<FJsonValueNull>()); }
		Obj->SetStringField(TEXT("error"), A.Error);

		FString Out;
		TSharedRef<TJsonWriter<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>> Writer =
			TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&Out);
		FJsonSerializer::Serialize(Obj, Writer);
		return Out;
	}
}
