// T007 sw-store-save (PROPOSAL, not yet compiled: Unreal missing).
// The Game store, the save files part: Get, Initialize, Deinitialize, the Games and saves section, and the JSON and
// file helpers. The rest of UDDGameStore is in DDGameStore_Play.cpp and DDGameStore_World.cpp.
#include "DDGameStore.h"
#include "DDRules.h"
#include "DDGodsAct.h"
#include "DDSceneCarry.h"
#include "DDTalk.h"
#include "DDTorchBag.h"
#include "Async/Async.h"
#include <atomic>
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "Engine/GameInstance.h"
#include "TimerManager.h"
#include "Engine/World.h"
#include "HAL/FileManager.h"
#include "Misc/DateTime.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/ScopeLock.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"

namespace
{
	const TCHAR* const AutosaveFile = TEXT("autosave");
	const TCHAR* const PreviousFile = TEXT("autosave_previous");
	const TCHAR* const TempSuffix = TEXT(".tmp");
	const float AutosaveSeconds = 20.f;

	// One save write at a time: shared by the game thread and the writes made off it.
	FCriticalSection GSaveLock;
		// Order of the autosave writes: a write made after another one is never overwritten by the older one.
		int64 GAutosaveSeq = 0;   // game thread only
		int64 GWrittenSeq = 0;    // read and written under GSaveLock
	// Set by a background autosave write that failed; the game thread sets bDirty from it, so the timer tries once more.
	std::atomic<bool> GAutosaveFailed{false};

	// Saved/SaveGames/DD: the folder that holds every Game's folder.
	FString SaveRoot()
	{
		return FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("SaveGames"), TEXT("DD"));
	}

	// The folder of one Game: Saved/SaveGames/DD/<id>.
	FString GameFolderOf(const FString& GameId)
	{
		return FPaths::Combine(SaveRoot(), GameId);
	}

	// The save time as text (local time).
	FString SaveTimeText()
	{
		return FDateTime::Now().ToString(TEXT("%Y-%m-%dT%H:%M:%S"));
	}

	// A stamp for file names (broken files moved aside, new Game ids).
	FString FileStamp()
	{
		return FDateTime::Now().ToString(TEXT("%Y%m%d-%H%M%S"));
	}

	// One log line: DDEVENT <kind> <details>.
	void LogDDEvent(const TCHAR* Kind, const FString& Details)
	{
		UE_LOG(LogTemp, Log, TEXT("DDEVENT %s %s"), Kind, *Details);
	}

	// Moves a broken file aside under a new name, never deleting it. Returns the new path, or empty when the move failed.
	FString MoveBrokenAside(const FString& Path)
	{
		const FString Stamp = FileStamp();
		FString Dest = Path + TEXT("_broken_") + Stamp;
		for (int32 N = 2; IFileManager::Get().FileExists(*Dest); ++N)
		{
			Dest = Path + TEXT("_broken_") + Stamp + FString::Printf(TEXT("_%d"), N);
		}
		if (!IFileManager::Get().Move(*Dest, *Path, true))
		{
			return FString();
		}
		return Dest;
	}

	// ---- JSON: pretty text out, and readers that give the default for a missing or wrong-typed field ----

	// The JSON text of one object.
	FString JsonText(const TSharedRef<FJsonObject>& Root)
	{
		FString Out;
		TSharedRef<TJsonWriter<TCHAR, TPrettyJsonPrintPolicy<TCHAR>>> Writer =
			TJsonWriterFactory<TCHAR, TPrettyJsonPrintPolicy<TCHAR>>::Create(&Out);
		FJsonSerializer::Serialize(Root, Writer);
		return Out;
	}

	// Parses JSON text into an object; false when the text is not a JSON object.
	bool ParseJsonObject(const FString& Text, TSharedPtr<FJsonObject>& OutRoot)
	{
		TSharedRef<TJsonReader<TCHAR>> Reader = TJsonReaderFactory<TCHAR>::Create(Text);
		return FJsonSerializer::Deserialize(Reader, OutRoot) && OutRoot.IsValid();
	}

	FString JStr(const TSharedPtr<FJsonObject>& O, const TCHAR* Key, const FString& Def = FString())
	{
		FString V;
		return O->TryGetStringField(Key, V) ? V : Def;
	}

	int32 JInt(const TSharedPtr<FJsonObject>& O, const TCHAR* Key, int32 Def = 0)
	{
		double V = 0.0;
		return O->TryGetNumberField(Key, V) ? (int32)V : Def;
	}

	float JFloat(const TSharedPtr<FJsonObject>& O, const TCHAR* Key, float Def = 0.f)
	{
		double V = 0.0;
		return O->TryGetNumberField(Key, V) ? (float)V : Def;
	}

	bool JBool(const TSharedPtr<FJsonObject>& O, const TCHAR* Key, bool Def = false)
	{
		bool V = false;
		return O->TryGetBoolField(Key, V) ? V : Def;
	}

	FName JName(const TSharedPtr<FJsonObject>& O, const TCHAR* Key, FName Def = NAME_None)
	{
		FString V;
		return O->TryGetStringField(Key, V) ? FName(*V) : Def;
	}

	// A sub-object field, or an empty object when it is missing (so every reader can use it).
	TSharedRef<FJsonObject> JObj(const TSharedPtr<FJsonObject>& O, const TCHAR* Key)
	{
		const TSharedPtr<FJsonObject>* Found = nullptr;
		if (O->TryGetObjectField(Key, Found) && Found && Found->IsValid())
		{
			return Found->ToSharedRef();
		}
		return MakeShared<FJsonObject>();
	}

	// The elements of an array field (empty when missing).
	TArray<TSharedPtr<FJsonValue>> JArr(const TSharedPtr<FJsonObject>& O, const TCHAR* Key)
	{
		const TArray<TSharedPtr<FJsonValue>>* Found = nullptr;
		if (O->TryGetArrayField(Key, Found) && Found)
		{
			return *Found;
		}
		return TArray<TSharedPtr<FJsonValue>>();
	}

	// The object at one array element (empty when the element is not an object).
	TSharedRef<FJsonObject> ElemObj(const TSharedPtr<FJsonValue>& V)
	{
		const TSharedPtr<FJsonObject>* P = nullptr;
		if (V.IsValid() && V->TryGetObject(P) && P && P->IsValid())
		{
			return P->ToSharedRef();
		}
		return MakeShared<FJsonObject>();
	}

	// The strings of an array field.
	TArray<FString> JStrings(const TSharedPtr<FJsonObject>& O, const TCHAR* Key)
	{
		TArray<FString> Out;
		for (const TSharedPtr<FJsonValue>& V : JArr(O, Key))
		{
			if (V.IsValid() && V->Type == EJson::String)
			{
				Out.Add(V->AsString());
			}
		}
		return Out;
	}

	// The numbers of a 3-element array (a position); zero when it is not one.
	FVector JVec(const TSharedPtr<FJsonObject>& O, const TCHAR* Key)
	{
		const TArray<TSharedPtr<FJsonValue>> A = JArr(O, Key);
		if (A.Num() < 3)
		{
			return FVector::ZeroVector;
		}
		auto Num = [](const TSharedPtr<FJsonValue>& V) -> double
		{
			return (V.IsValid() && V->Type == EJson::Number) ? V->AsNumber() : 0.0;
		};
		return FVector(Num(A[0]), Num(A[1]), Num(A[2]));
	}

	// ---- JSON writers for small values ----

	TArray<TSharedPtr<FJsonValue>> JStrArray(const TArray<FString>& In)
	{
		TArray<TSharedPtr<FJsonValue>> Out;
		for (const FString& S : In)
		{
			Out.Add(MakeShared<FJsonValueString>(S));
		}
		return Out;
	}

	TArray<TSharedPtr<FJsonValue>> JNameArray(const TArray<FName>& In)
	{
		TArray<TSharedPtr<FJsonValue>> Out;
		for (const FName& N : In)
		{
			Out.Add(MakeShared<FJsonValueString>(N.ToString()));
		}
		return Out;
	}

	TArray<TSharedPtr<FJsonValue>> JVecArray(const FVector& V)
	{
		TArray<TSharedPtr<FJsonValue>> Out;
		Out.Add(MakeShared<FJsonValueNumber>(V.X));
		Out.Add(MakeShared<FJsonValueNumber>(V.Y));
		Out.Add(MakeShared<FJsonValueNumber>(V.Z));
		return Out;
	}

	// ---- Small structs: to JSON and from JSON ----

	TSharedRef<FJsonObject> StatsToJson(const FDDStats& S)
	{
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetNumberField(TEXT("str"), S.Str);
		O->SetNumberField(TEXT("dex"), S.Dex);
		O->SetNumberField(TEXT("con"), S.Con);
		O->SetNumberField(TEXT("int"), S.Int);
		O->SetNumberField(TEXT("wis"), S.Wis);
		O->SetNumberField(TEXT("cha"), S.Cha);
		return O;
	}

	FDDStats StatsFromJson(const TSharedPtr<FJsonObject>& O)
	{
		const FDDStats Def;
		FDDStats S;
		S.Str = JInt(O, TEXT("str"), Def.Str);
		S.Dex = JInt(O, TEXT("dex"), Def.Dex);
		S.Con = JInt(O, TEXT("con"), Def.Con);
		S.Int = JInt(O, TEXT("int"), Def.Int);
		S.Wis = JInt(O, TEXT("wis"), Def.Wis);
		S.Cha = JInt(O, TEXT("cha"), Def.Cha);
		return S;
	}

	TSharedRef<FJsonObject> StackToJson(const FDDItemStack& S)
	{
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("id"), S.Id.ToString());
		O->SetNumberField(TEXT("count"), S.Count);
		O->SetNumberField(TEXT("seconds"), S.Seconds);
		return O;
	}

	FDDItemStack StackFromJson(const TSharedPtr<FJsonObject>& O)
	{
		FDDItemStack S;
		S.Id = JName(O, TEXT("id"));
		S.Count = JInt(O, TEXT("count"));
		S.Seconds = JFloat(O, TEXT("seconds"));
		return S;
	}

	TSharedRef<FJsonObject> EquipToJson(const FDDEquipment& E)
	{
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetObjectField(TEXT("weapon"), StackToJson(E.Weapon));
		O->SetObjectField(TEXT("shield"), StackToJson(E.Shield));
		O->SetObjectField(TEXT("helmet"), StackToJson(E.Helmet));
		O->SetObjectField(TEXT("armor"), StackToJson(E.Armor));
		return O;
	}

	FDDEquipment EquipFromJson(const TSharedPtr<FJsonObject>& O)
	{
		FDDEquipment E;
		E.Weapon = StackFromJson(JObj(O, TEXT("weapon")));
		E.Shield = StackFromJson(JObj(O, TEXT("shield")));
		E.Helmet = StackFromJson(JObj(O, TEXT("helmet")));
		E.Armor = StackFromJson(JObj(O, TEXT("armor")));
		return E;
	}

	TSharedRef<FJsonObject> ProgressToJson(const FDDClassProgress& P)
	{
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("class"), P.ClassId.ToString());
		O->SetNumberField(TEXT("xp"), P.Xp);
		O->SetNumberField(TEXT("level"), P.Level);
		return O;
	}

	FDDClassProgress ProgressFromJson(const TSharedPtr<FJsonObject>& O)
	{
		FDDClassProgress P;
		P.ClassId = JName(O, TEXT("class"));
		P.Xp = JInt(O, TEXT("xp"));
		P.Level = JInt(O, TEXT("level"), 1);
		return P;
	}

	TSharedRef<FJsonObject> DeedToJson(const FDDDeed& D)
	{
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("id"), D.Id.ToString());
		O->SetNumberField(TEXT("count"), D.Count);
		O->SetNumberField(TEXT("last_day"), D.LastDay);
		// T008: area and pending are optional; older saves have neither and load with NAME_None and 0.
		O->SetStringField(TEXT("area"), D.Area.ToString());
		O->SetNumberField(TEXT("pending"), D.Pending);
		return O;
	}

	FDDDeed DeedFromJson(const TSharedPtr<FJsonObject>& O)
	{
		FDDDeed D;
		D.Id = JName(O, TEXT("id"));
		D.Count = JInt(O, TEXT("count"));
		D.LastDay = JInt(O, TEXT("last_day"));
		D.Area = JName(O, TEXT("area"));
		D.Pending = JInt(O, TEXT("pending"));
		return D;
	}

	TSharedRef<FJsonObject> SuppressionToJson(const FDDSuppression& S)
	{
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("kind"), S.Kind.ToString());
		O->SetStringField(TEXT("area"), S.Area.ToString());
		O->SetNumberField(TEXT("pct"), S.Pct);
		return O;
	}

	FDDSuppression SuppressionFromJson(const TSharedPtr<FJsonObject>& O)
	{
		FDDSuppression S;
		S.Kind = JName(O, TEXT("kind"));
		S.Area = JName(O, TEXT("area"));
		S.Pct = O->HasTypedField<EJson::Number>(TEXT("pct")) ? O->GetNumberField(TEXT("pct")) : 0.0;
		return S;
	}

	TSharedRef<FJsonObject> StockToJson(const FDDStockLine& L)
	{
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("id"), L.Id.ToString());
		O->SetNumberField(TEXT("qty"), L.Qty);
		O->SetNumberField(TEXT("price"), L.Price);
		return O;
	}

	FDDStockLine StockFromJson(const TSharedPtr<FJsonObject>& O)
	{
		FDDStockLine L;
		L.Id = JName(O, TEXT("id"));
		L.Qty = JInt(O, TEXT("qty"));
		L.Price = JInt(O, TEXT("price"));
		return L;
	}

	TSharedRef<FJsonObject> DayToJson(const FDDDayEntry& D)
	{
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetNumberField(TEXT("day"), D.Day);
		O->SetNumberField(TEXT("days"), D.Days);
		O->SetStringField(TEXT("reason"), D.Reason);
		O->SetNumberField(TEXT("respawned"), D.Respawned);
		return O;
	}

	FDDDayEntry DayFromJson(const TSharedPtr<FJsonObject>& O)
	{
		FDDDayEntry D;
		D.Day = JInt(O, TEXT("day"), 1);
		D.Days = JInt(O, TEXT("days"), 1);
		D.Reason = JStr(O, TEXT("reason"));
		D.Respawned = JInt(O, TEXT("respawned"));
		return D;
	}

	TSharedRef<FJsonObject> DeadToJson(const FDDDeadMonster& M)
	{
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("spot"), M.SpotId.ToString());
		O->SetStringField(TEXT("monster"), M.MonsterId.ToString());
		O->SetArrayField(TEXT("position"), JVecArray(M.Position));
		O->SetNumberField(TEXT("died_day"), M.DiedDay);
		O->SetStringField(TEXT("area"), M.Area.ToString());
		return O;
	}

	FDDDeadMonster DeadFromJson(const TSharedPtr<FJsonObject>& O)
	{
		FDDDeadMonster M;
		M.SpotId = JName(O, TEXT("spot"));
		M.MonsterId = JName(O, TEXT("monster"));
		M.Position = JVec(O, TEXT("position"));
		M.DiedDay = JInt(O, TEXT("died_day"), 1);
		M.Area = JName(O, TEXT("area"));
		return M;
	}

	TSharedRef<FJsonObject> GroundToJson(const FDDGroundItem& G)
	{
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("id"), G.Id);
		O->SetStringField(TEXT("spot"), G.SpotId.ToString());
		O->SetArrayField(TEXT("position"), JVecArray(G.Position));
		O->SetObjectField(TEXT("item"), StackToJson(G.Item));
		O->SetNumberField(TEXT("gold"), G.Gold);
		return O;
	}

	FDDGroundItem GroundFromJson(const TSharedPtr<FJsonObject>& O)
	{
		FDDGroundItem G;
		G.Id = JStr(O, TEXT("id"));
		G.SpotId = JName(O, TEXT("spot"));
		G.Position = JVec(O, TEXT("position"));
		G.Item = StackFromJson(JObj(O, TEXT("item")));
		G.Gold = JInt(O, TEXT("gold"));
		return G;
	}

	TSharedRef<FJsonObject> BodyToJson(const FDDBody& B)
	{
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("character"), B.CharacterId);
		O->SetNumberField(TEXT("state"), (int32)B.State);
		O->SetNumberField(TEXT("place"), (int32)B.Place);
		O->SetStringField(TEXT("spot"), B.SpotId.ToString());
		O->SetArrayField(TEXT("position"), JVecArray(B.Position));
		O->SetNumberField(TEXT("died_day"), B.DiedDay);
		O->SetNumberField(TEXT("return_day"), B.ReturnDay);
		O->SetStringField(TEXT("retriever"), B.RetrieverId);
		return O;
	}

	FDDBody BodyFromJson(const TSharedPtr<FJsonObject>& O)
	{
		FDDBody B;
		B.CharacterId = JStr(O, TEXT("character"));
		B.State = (EDDBodyState)FMath::Clamp(JInt(O, TEXT("state")), 0, 3);
		B.Place = (EDDPlace)FMath::Clamp(JInt(O, TEXT("place")), 0, 1);
		B.SpotId = JName(O, TEXT("spot"));
		B.Position = JVec(O, TEXT("position"));
		B.DiedDay = JInt(O, TEXT("died_day"), 1);
		B.ReturnDay = JInt(O, TEXT("return_day"), -1);
		B.RetrieverId = JStr(O, TEXT("retriever"));
		return B;
	}

		// The looks of a character: part ids from looks.json, colours as 0-based places in their lists. A beard of none is saved as "".
		TSharedRef<FJsonObject> AppearanceToJson(const FDDAppearance& A)
		{
			TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
			O->SetStringField(TEXT("body"), A.Body.ToString());
			O->SetStringField(TEXT("face"), A.Face.ToString());
			O->SetStringField(TEXT("hair"), A.Hair.ToString());
			O->SetStringField(TEXT("beard"), A.Beard.IsNone() ? FString() : A.Beard.ToString());
			O->SetStringField(TEXT("clothes"), A.Clothes.IsNone() ? FString() : A.Clothes.ToString());
			O->SetNumberField(TEXT("skin_tone"), A.SkinTone);
			O->SetNumberField(TEXT("hair_colour"), A.HairColour);
			O->SetNumberField(TEXT("cloth_colour"), A.ClothColour);
			return O;
		}

		// The first look of a part that has files for the body; used only to fill an older save.
		FName FirstPartFor(const FDDRules& R, const TCHAR* Part, FName Body)
		{
			for (const FDDLook& Look : R.Looks())
			{
				if (Look.Part == FName(Part) && Look.FileBodies.Contains(Body))
				{
					return Look.Id;
				}
			}
			return NAME_None;
		}

		// The looks of a saved character. An older save has only the "look" string: it gets the body from the gender
		// (m gives body_m, anything else body_f), the first face, hair and clothes for that body, no beard and colour place 0.
		FDDAppearance AppearanceFromJson(const TSharedPtr<FJsonObject>& O, FName Gender)
		{
			FDDAppearance A;
			const TSharedPtr<FJsonObject>* LooksField = nullptr;
			if (O->TryGetObjectField(TEXT("looks"), LooksField) && LooksField && LooksField->IsValid())
			{
				const TSharedPtr<FJsonObject>& L = *LooksField;
				A.Body = JName(L, TEXT("body"), A.Body);
				A.Face = JName(L, TEXT("face"));
				A.Hair = JName(L, TEXT("hair"));
				A.Beard = JName(L, TEXT("beard"));
				A.Clothes = JName(L, TEXT("clothes"));
				A.SkinTone = JInt(L, TEXT("skin_tone"));
				A.HairColour = JInt(L, TEXT("hair_colour"));
				A.ClothColour = JInt(L, TEXT("cloth_colour"));
				return A;
			}
			const FDDRules& R = FDDRules::Get();
			A.Body = Gender == FName(TEXT("m")) ? FName(TEXT("body_m")) : FName(TEXT("body_f"));
			A.Face = FirstPartFor(R, TEXT("face"), A.Body);
			A.Hair = FirstPartFor(R, TEXT("hair"), A.Body);
			A.Clothes = FirstPartFor(R, TEXT("cloth"), A.Body);
			return A;
		}

	TSharedRef<FJsonObject> CharacterToJson(const FDDCharacter& C)
	{
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("id"), C.Id);
		O->SetStringField(TEXT("name"), C.Name);
		O->SetStringField(TEXT("gender"), C.Gender.ToString());
		O->SetObjectField(TEXT("looks"), AppearanceToJson(C.Looks));
		O->SetStringField(TEXT("race"), C.Race.ToString());
		O->SetNumberField(TEXT("alignment"), (int32)C.Alignment);
		O->SetObjectField(TEXT("stats"), StatsToJson(C.Stats));

		TArray<TSharedPtr<FJsonValue>> Classes;
		for (const FDDClassProgress& P : C.Classes)
		{
			Classes.Add(MakeShared<FJsonValueObject>(ProgressToJson(P)));
		}
		O->SetArrayField(TEXT("classes"), Classes);
		O->SetStringField(TEXT("selected_class"), C.SelectedClass.ToString());
		O->SetNumberField(TEXT("skill_points"), C.SkillPoints);
		O->SetNumberField(TEXT("hit_points"), C.HitPoints);
		O->SetNumberField(TEXT("mana"), C.Mana);
		O->SetNumberField(TEXT("gold"), C.Gold);

		TArray<TSharedPtr<FJsonValue>> Pack;
		for (const FDDItemStack& S : C.Pack)
		{
			Pack.Add(MakeShared<FJsonValueObject>(StackToJson(S)));
		}
		O->SetArrayField(TEXT("pack"), Pack);
		O->SetObjectField(TEXT("equipment"), EquipToJson(C.Equipment));
		O->SetObjectField(TEXT("hand_before_torch"), StackToJson(C.HandBeforeTorch));  // T007
		O->SetArrayField(TEXT("spells"), JNameArray(C.Spells));
		O->SetBoolField(TEXT("dead"), C.bDead);
		O->SetBoolField(TEXT("permanently_dead"), C.bPermanentlyDead);
		O->SetNumberField(TEXT("place"), (int32)C.Place);
		O->SetStringField(TEXT("spot"), C.SpotId.ToString());
		O->SetArrayField(TEXT("position"), JVecArray(C.Position));
		O->SetNumberField(TEXT("yaw"), C.Yaw);
		O->SetNumberField(TEXT("created_day"), C.CreatedDay);

		TArray<TSharedPtr<FJsonValue>> Deeds;
		for (const FDDDeed& D : C.Deeds)
		{
			Deeds.Add(MakeShared<FJsonValueObject>(DeedToJson(D)));
		}
		O->SetArrayField(TEXT("deeds"), Deeds);
		O->SetNumberField(TEXT("haggle_day"), C.HaggleDay);   // T008: absent in older saves: -1
		O->SetBoolField(TEXT("haggle_won"), C.bHaggleWon);
			// T008 errands: absent in older saves, read back as the defaults below.
			O->SetNumberField(TEXT("errand_round"), C.Errand.Round);
			O->SetNumberField(TEXT("errand_phase"), C.Errand.Phase);
			O->SetNumberField(TEXT("errand_ready_day"), C.Errand.ReadyDay);
			O->SetNumberField(TEXT("errand_accept_day"), C.Errand.AcceptDay);
			O->SetNumberField(TEXT("errand_kill_base"), C.Errand.KillBase);
				O->SetNumberField(TEXT("errand_kind"), C.Errand.Kind);
				O->SetBoolField(TEXT("errand_withdrawn"), C.Errand.bWithdrawn);
		O->SetArrayField(TEXT("watchers"), DDWatchers::WatchersToJson(C.Watchers));
		O->SetArrayField(TEXT("talk"), DDTalk::TalkToJson(C.Talk));
		O->SetArrayField(TEXT("relationships"), JStrArray(C.Relationships));
		O->SetArrayField(TEXT("assessments"), JStrArray(C.Assessments));
		O->SetArrayField(TEXT("seer_hints"), JStrArray(C.SeerHints));
		O->SetNumberField(TEXT("fatigue"), C.Fatigue);
			// T008 afflictions: days of poison left (the stun and the poison clock are not saved).
			O->SetNumberField(TEXT("poison_days_left"), C.PoisonDaysLeft);
		return O;
	}

	FDDCharacter CharacterFromJson(const TSharedPtr<FJsonObject>& O)
	{
		FDDCharacter C;
		C.Id = JStr(O, TEXT("id"));
		C.Name = JStr(O, TEXT("name"));
		C.Gender = JName(O, TEXT("gender"));
		C.Looks = AppearanceFromJson(O, C.Gender);
		C.Race = JName(O, TEXT("race"), C.Race);
		C.Alignment = (EDDAlign)FMath::Clamp(JInt(O, TEXT("alignment")), 0, 2);
		C.Stats = StatsFromJson(JObj(O, TEXT("stats")));
		for (const TSharedPtr<FJsonValue>& V : JArr(O, TEXT("classes")))
		{
			C.Classes.Add(ProgressFromJson(ElemObj(V)));
		}
		C.SelectedClass = JName(O, TEXT("selected_class"));
		C.SkillPoints = JInt(O, TEXT("skill_points"));
		C.HitPoints = JInt(O, TEXT("hit_points"), 1);
		C.Mana = JInt(O, TEXT("mana"));
		C.Gold = JInt(O, TEXT("gold"));
		for (const TSharedPtr<FJsonValue>& V : JArr(O, TEXT("pack")))
		{
			C.Pack.Add(StackFromJson(ElemObj(V)));
		}
		C.Equipment = EquipFromJson(JObj(O, TEXT("equipment")));
		C.HandBeforeTorch = StackFromJson(JObj(O, TEXT("hand_before_torch")));  // T007: absent in older saves: empty
		for (const FString& S : JStrings(O, TEXT("spells")))
		{
			C.Spells.Add(FName(*S));
		}
		C.bDead = JBool(O, TEXT("dead"));
		C.bPermanentlyDead = JBool(O, TEXT("permanently_dead"));
		C.Place = (EDDPlace)FMath::Clamp(JInt(O, TEXT("place")), 0, 1);
		C.SpotId = JName(O, TEXT("spot"));
		C.Position = JVec(O, TEXT("position"));
		C.Yaw = JFloat(O, TEXT("yaw"));
		C.CreatedDay = JInt(O, TEXT("created_day"), 1);
		C.HaggleDay = JInt(O, TEXT("haggle_day"), -1);      // T008
		C.bHaggleWon = JBool(O, TEXT("haggle_won"));
		// T008 errands: absent in older saves, so the defaults apply.
		C.Errand.Round = JInt(O, TEXT("errand_round"), 0);
		C.Errand.Phase = JInt(O, TEXT("errand_phase"), 0);
		C.Errand.ReadyDay = JInt(O, TEXT("errand_ready_day"), -1);
		C.Errand.AcceptDay = JInt(O, TEXT("errand_accept_day"), -1);
		C.Errand.KillBase = JInt(O, TEXT("errand_kill_base"), 0);
			C.Errand.Kind = JInt(O, TEXT("errand_kind"), 2);   // absent in older saves: the ore lift comes first
			C.Errand.bWithdrawn = JBool(O, TEXT("errand_withdrawn"));
		for (const TSharedPtr<FJsonValue>& V : JArr(O, TEXT("deeds")))
		{
			C.Deeds.Add(DeedFromJson(ElemObj(V)));
		}
		DDWatchers::WatchersFromJson(JArr(O, TEXT("watchers")), C.Watchers);
		DDTalk::TalkFromJson(JArr(O, TEXT("talk")), C.Talk);
		C.Relationships = JStrings(O, TEXT("relationships"));
		C.Assessments = JStrings(O, TEXT("assessments"));
		C.SeerHints = JStrings(O, TEXT("seer_hints"));
		C.Fatigue = FMath::Clamp(JInt(O, TEXT("fatigue"), 0), 0, 100);
		// T008 afflictions: an old save has no key and loads with no poison.
		C.PoisonDaysLeft = FMath::Clamp(JInt(O, TEXT("poison_days_left"), 0), 0, 99);
		return C;
	}

	// Every field of one Game as a JSON object. Written in save order; read back by GameFromObject.
	// T007 chests: one chest's saved state. A missing key reads as closed, locked, unknown, gold 0, no contents.
	TSharedRef<FJsonObject> ChestToJson(const FDDChestState& C)
	{
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("id"), C.Id);
		O->SetBoolField(TEXT("opened"), C.bOpened);
		O->SetBoolField(TEXT("unlocked"), C.bUnlocked);
		O->SetBoolField(TEXT("known"), C.bKnown);
		O->SetNumberField(TEXT("gold"), C.Gold);
		TArray<TSharedPtr<FJsonValue>> Items;
		for (const FDDItemStack& S : C.Contents)
		{
			TSharedRef<FJsonObject> IO = MakeShared<FJsonObject>();
			IO->SetStringField(TEXT("id"), S.Id.ToString());
			IO->SetNumberField(TEXT("count"), S.Count);
			Items.Add(MakeShared<FJsonValueObject>(IO));
		}
		O->SetArrayField(TEXT("contents"), Items);
		return O;
	}

	FDDChestState ChestFromJson(const TSharedRef<FJsonObject>& O)
	{
		FDDChestState C;
		C.Id = JStr(O, TEXT("id"));
		C.bOpened = JBool(O, TEXT("opened"));
		C.bUnlocked = JBool(O, TEXT("unlocked"));
		C.bKnown = JBool(O, TEXT("known"));
		C.Gold = JInt(O, TEXT("gold"), 0);
		for (const TSharedPtr<FJsonValue>& V : JArr(O, TEXT("contents")))
		{
			const TSharedRef<FJsonObject> IO = ElemObj(V);
			FDDItemStack S;
			S.Id = FName(*JStr(IO, TEXT("id")));
			S.Count = JInt(IO, TEXT("count"), 0);
			C.Contents.Add(S);
		}
		return C;
	}

	TSharedRef<FJsonObject> GameToObject(const FDDGame& G)
	{
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetNumberField(TEXT("version"), G.Version);
		O->SetStringField(TEXT("id"), G.Id);
		O->SetStringField(TEXT("name"), G.Name);
		O->SetNumberField(TEXT("day"), G.Day);
		O->SetStringField(TEXT("saved_at"), G.SavedAt);
		O->SetStringField(TEXT("active_character"), G.ActiveCharacterId);
		O->SetNumberField(TEXT("next_character"), G.NextCharacterNumber);
		O->SetNumberField(TEXT("next_ground"), G.NextGroundNumber);

		TArray<TSharedPtr<FJsonValue>> Chars;
		for (const FDDCharacter& C : G.Characters)
		{
			Chars.Add(MakeShared<FJsonValueObject>(CharacterToJson(C)));
		}
		O->SetArrayField(TEXT("characters"), Chars);

		TArray<TSharedPtr<FJsonValue>> Bodies;
		for (const FDDBody& B : G.Bodies)
		{
			Bodies.Add(MakeShared<FJsonValueObject>(BodyToJson(B)));
		}
		O->SetArrayField(TEXT("bodies"), Bodies);

		TArray<TSharedPtr<FJsonValue>> Stock;
		for (const FDDStockLine& L : G.Stock)
		{
			Stock.Add(MakeShared<FJsonValueObject>(StockToJson(L)));
		}
		O->SetArrayField(TEXT("stock"), Stock);

		O->SetArrayField(TEXT("open_doors"), JStrArray(G.OpenDoors));
		O->SetArrayField(TEXT("traps_sprung"), JStrArray(G.TrapsSprung));
		O->SetArrayField(TEXT("traps_disarmed"), JStrArray(G.TrapsDisarmed));
		O->SetArrayField(TEXT("hidden_found"), JStrArray(G.HiddenFound));
		O->SetArrayField(TEXT("map_fog"), JStrArray(G.MapFog));
		O->SetArrayField(TEXT("hidden_taken"), JStrArray(G.HiddenTaken));
		O->SetArrayField(TEXT("secret_doors_found"), JStrArray(G.SecretDoorsFound));
			O->SetArrayField(TEXT("purses_taken"), JStrArray(G.PursesTaken)); // T008 sw-purse-taken

		// T007 chests: beside open_doors.
		TArray<TSharedPtr<FJsonValue>> ChestJson;
		for (const FDDChestState& C : G.Chests)
		{
			ChestJson.Add(MakeShared<FJsonValueObject>(ChestToJson(C)));
		}
		O->SetArrayField(TEXT("chests"), ChestJson);

		TArray<TSharedPtr<FJsonValue>> Dead;
		for (const FDDDeadMonster& M : G.DeadMonsters)
		{
			Dead.Add(MakeShared<FJsonValueObject>(DeadToJson(M)));
		}
		O->SetArrayField(TEXT("dead_monsters"), Dead);

		// T008: suppression is shared by the world; an older save has no such list and loads with none.
		TArray<TSharedPtr<FJsonValue>> Suppression;
		for (const FDDSuppression& S : G.Suppression)
		{
			Suppression.Add(MakeShared<FJsonValueObject>(SuppressionToJson(S)));
		}
		O->SetArrayField(TEXT("suppression"), Suppression);

		TArray<TSharedPtr<FJsonValue>> Ground;
		for (const FDDGroundItem& GI : G.Ground)
		{
			Ground.Add(MakeShared<FJsonValueObject>(GroundToJson(GI)));
		}
		O->SetArrayField(TEXT("ground"), Ground);

		TArray<TSharedPtr<FJsonValue>> Log;
		for (const FDDDayEntry& D : G.DayLog)
		{
			Log.Add(MakeShared<FJsonValueObject>(DayToJson(D)));
		}
		O->SetArrayField(TEXT("day_log"), Log);

		O->SetStringField(TEXT("quest_text"), G.QuestText);
		O->SetStringField(TEXT("puzzle_text"), G.PuzzleText);
		O->SetStringField(TEXT("torch_text"), G.TorchText);
		// T008 sw-night-resume: an open night (judgments not all finished) and the morning-after lines. Absent in older saves.
		O->SetBoolField(TEXT("night_open"), G.bNightOpen);
		O->SetNumberField(TEXT("night_day"), G.NightDay);
		O->SetNumberField(TEXT("night_days"), G.NightDaysAdvanced);
		O->SetStringField(TEXT("night_character"), G.NightCharacterId);
		O->SetStringField(TEXT("wait_character"), G.WaitCharacterId);
		O->SetNumberField(TEXT("wait_days"), G.WaitDays);
		// T008 hid-lines: Hobb's rumour of the day per hero, so a same-day load repeats it.
		{
			TArray<TSharedPtr<FJsonValue>> RumourOut;
			for (const FDDHobbRumour& R : G.HobbRumours)
			{
				TSharedRef<FJsonObject> Ru = MakeShared<FJsonObject>();
				Ru->SetStringField(TEXT("character"), R.CharacterId);
				Ru->SetNumberField(TEXT("day"), R.Day);
				Ru->SetStringField(TEXT("text"), R.Text);
				RumourOut.Add(MakeShared<FJsonValueObject>(Ru));
			}
			O->SetArrayField(TEXT("hobb_rumours"), RumourOut);
		}
		{
			TArray<TSharedPtr<FJsonValue>> MorningOut;
			for (const FDDMorningLine& L : G.Morning)
			{
				TSharedRef<FJsonObject> M = MakeShared<FJsonObject>();
				M->SetStringField(TEXT("watcher"), L.Watcher.ToString());
				M->SetNumberField(TEXT("magnitude"), L.Magnitude);
				M->SetStringField(TEXT("text"), L.Text);
				MorningOut.Add(MakeShared<FJsonValueObject>(M));
			}
			O->SetArrayField(TEXT("morning"), MorningOut);
		}
		return O;
	}

	// Reads one Game. Unknown fields are ignored; a missing field keeps the FDDGame default.
	void GameFromObject(const TSharedPtr<FJsonObject>& O, FDDGame& G)
	{
		G.Version = JInt(O, TEXT("version"), 1);
		G.Id = JStr(O, TEXT("id"));
		G.Name = JStr(O, TEXT("name"));
		G.Day = JInt(O, TEXT("day"), 1);
		G.SavedAt = JStr(O, TEXT("saved_at"));
		G.ActiveCharacterId = JStr(O, TEXT("active_character"));
		G.NextCharacterNumber = JInt(O, TEXT("next_character"), 1);
		G.NextGroundNumber = JInt(O, TEXT("next_ground"), 1);
		for (const TSharedPtr<FJsonValue>& V : JArr(O, TEXT("characters")))
		{
			G.Characters.Add(CharacterFromJson(ElemObj(V)));
		}
		for (const TSharedPtr<FJsonValue>& V : JArr(O, TEXT("bodies")))
		{
			G.Bodies.Add(BodyFromJson(ElemObj(V)));
		}
		for (const TSharedPtr<FJsonValue>& V : JArr(O, TEXT("stock")))
		{
			G.Stock.Add(StockFromJson(ElemObj(V)));
		}
		G.OpenDoors = JStrings(O, TEXT("open_doors"));
		G.TrapsSprung = JStrings(O, TEXT("traps_sprung"));
		G.TrapsDisarmed = JStrings(O, TEXT("traps_disarmed"));
		G.HiddenFound = JStrings(O, TEXT("hidden_found"));
		G.MapFog = JStrings(O, TEXT("map_fog"));
		G.HiddenTaken = JStrings(O, TEXT("hidden_taken"));
		G.SecretDoorsFound = JStrings(O, TEXT("secret_doors_found"));
			G.PursesTaken = JStrings(O, TEXT("purses_taken")); // T008 sw-purse-taken
		for (const TSharedPtr<FJsonValue>& V : JArr(O, TEXT("chests")))
		{
			G.Chests.Add(ChestFromJson(ElemObj(V)));
		}
		for (const TSharedPtr<FJsonValue>& V : JArr(O, TEXT("dead_monsters")))
		{
			G.DeadMonsters.Add(DeadFromJson(ElemObj(V)));
		}
		for (const TSharedPtr<FJsonValue>& V : JArr(O, TEXT("suppression")))
		{
			G.Suppression.Add(SuppressionFromJson(ElemObj(V)));
		}
		for (const TSharedPtr<FJsonValue>& V : JArr(O, TEXT("ground")))
		{
			G.Ground.Add(GroundFromJson(ElemObj(V)));
		}
		for (const TSharedPtr<FJsonValue>& V : JArr(O, TEXT("day_log")))
		{
			G.DayLog.Add(DayFromJson(ElemObj(V)));
		}
		G.QuestText = JStr(O, TEXT("quest_text"));
		G.PuzzleText = JStr(O, TEXT("puzzle_text"));
		G.TorchText = JStr(O, TEXT("torch_text"));
		// T008 sw-night-resume: absent in older saves, so the defaults apply (no open night, no morning lines).
		G.bNightOpen = JBool(O, TEXT("night_open"));
		G.NightDay = JInt(O, TEXT("night_day"));
		G.NightDaysAdvanced = JInt(O, TEXT("night_days"), 1);
		G.NightCharacterId = JStr(O, TEXT("night_character"));
		G.WaitCharacterId = JStr(O, TEXT("wait_character"));
		G.WaitDays = JInt(O, TEXT("wait_days"));
	// T008 hid-lines: Hobb's rumour of the day per hero (a save without the list has none).
	for (const TSharedPtr<FJsonValue>& V : JArr(O, TEXT("hobb_rumours")))
	{
		const TSharedRef<FJsonObject> Ru = ElemObj(V);
		FDDHobbRumour R;
		R.CharacterId = JStr(Ru, TEXT("character"));
		R.Day = JInt(Ru, TEXT("day"), -1);
		R.Text = JStr(Ru, TEXT("text"));
		G.HobbRumours.Add(R);
	}
		for (const TSharedPtr<FJsonValue>& V : JArr(O, TEXT("morning")))
		{
			const TSharedRef<FJsonObject> M = ElemObj(V);
			FDDMorningLine L;
			L.Watcher = JName(M, TEXT("watcher"));
			L.Magnitude = JInt(M, TEXT("magnitude"));
			L.Text = JStr(M, TEXT("text"));
			G.Morning.Add(L);
		}
	}
}

UDDGameStore* UDDGameStore::Get(const UWorld* World)
{
	if (!World)
	{
		return nullptr;
	}
	UGameInstance* GI = World->GetGameInstance();
	return GI ? GI->GetSubsystem<UDDGameStore>() : nullptr;
}

void UDDGameStore::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	FDDRules::Get().LoadAll();
	Rng.GenerateNewSeed();
	bHasGame = false;
	bDirty = false;
	LastRespawns.Reset();

	// The 20-second autosave timer: it writes only when a change is waiting.
	if (UGameInstance* GI = GetGameInstance())
	{
		FTimerDelegate Delegate;
		Delegate.BindUObject(this, &UDDGameStore::OnAutosaveTimer);
		GI->GetTimerManager().SetTimer(AutosaveTimer, Delegate, AutosaveSeconds, true);
	}
}

void UDDGameStore::Deinitialize()
{
	if (UGameInstance* GI = GetGameInstance())
	{
		GI->GetTimerManager().ClearTimer(AutosaveTimer);
	}

	// Wait for every background autosave write still running, so that none can land after the write below.
	for (TFuture<void>& Write : AutosaveWrites)
	{
		Write.Wait();
	}
	AutosaveWrites.Reset();
	if (GAutosaveFailed.exchange(false))
	{
		bDirty = true;
	}

	// Write what is still waiting, now, on the game thread (the game is closing).
	if (bHasGame && bDirty)
	{
		const FString Text = GameToJson(Game);
		FString Error;
		bool bWritten = false;
		{
			FScopeLock Lock(&GSaveLock);
			bWritten = WriteSaveFile(Game.Id, AutosaveFile, Text, Error);
		}
		if (bWritten)
		{
			bDirty = false;
			LogDDEvent(TEXT("save"), FString::Printf(TEXT("closing game=%s file=autosave"), *Game.Id));
		}
		else
		{
			LogDDEvent(TEXT("save"), FString::Printf(TEXT("closing game=%s FAILED %s"), *Game.Id, *Error));
		}
	}
	Super::Deinitialize();
}

FString UDDGameStore::GameFolder(const FString& GameId) const
{
	return GameFolderOf(GameId);
}

FString UDDGameStore::MakeGameId() const
{
	// Timestamp plus a short random part; never reuses an existing folder.
	FString Id;
	do
	{
		const FString Random = FGuid::NewGuid().ToString(EGuidFormats::Digits).Left(6);
		Id = FString::Printf(TEXT("%s-%s"), *FileStamp(), *Random);
	} while (IFileManager::Get().DirectoryExists(*GameFolderOf(Id)));
	return Id;
}

bool UDDGameStore::ReadSaveFile(const FString& Path, FDDGame& OutGame, FString& OutError)
{
	FString Text;
	if (!FFileHelper::LoadFileToString(Text, *Path))
	{
		OutError = FString::Printf(TEXT("could not read %s"), *Path);
		return false;
	}
	return GameFromJson(Text, OutGame, OutError);
}

FString UDDGameStore::GameToJson(const FDDGame& InGame) const
{
	// T008 sw-night-resume: the morning-after lines live in the watchers' module; they are copied into the save here.
	FDDGame Copy = InGame;
	Copy.Morning = DDWatchers::MorningSnapshot();
	Copy.HobbRumours = DDWatchers::RumourSnapshot(); // T008 hid-lines
	return JsonText(GameToObject(Copy));
}

bool UDDGameStore::GameFromJson(const FString& Text, FDDGame& OutGame, FString& OutError)
{
	TSharedPtr<FJsonObject> Root;
	if (!ParseJsonObject(Text, Root))
	{
		OutError = TEXT("not valid JSON");
		return false;
	}
	if (!Root->HasField(TEXT("id")))
	{
		OutError = TEXT("no game id");
		return false;
	}
	OutGame = FDDGame();
	GameFromObject(Root, OutGame);
	return true;
}

bool UDDGameStore::WriteSaveFile(const FString& GameId, const FString& FileName, const FString& Text, FString& OutError)
{
	const FString Dir = GameFolderOf(GameId);
	IFileManager::Get().MakeDirectory(*Dir, true);
	const FString Path = FPaths::Combine(Dir, FileName);
	const FString PreviousPath = FPaths::Combine(Dir, PreviousFile);
	const FString Temp = Path + TempSuffix;

	// 1. Write the whole new text to a temp file first.
	if (!FFileHelper::SaveStringToFile(Text, *Temp, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
	{
		OutError = FString::Printf(TEXT("could not write %s"), *Temp);
		return false;
	}

	// 2. Keep the file that is there. A broken one is moved aside, never deleted.
	//    For autosave, a readable file becomes autosave_previous.
	if (IFileManager::Get().FileExists(*Path))
	{
		FDDGame Old;
		FString ReadError;
		const bool bReadable = ReadSaveFile(Path, Old, ReadError);
		if (!bReadable)
		{
			const FString Aside = MoveBrokenAside(Path);
			LogDDEvent(TEXT("save"), FString::Printf(TEXT("broken %s moved aside to %s (%s)"), *Path, *Aside, *ReadError));
		}
		else if (FileName == AutosaveFile)
		{
			if (IFileManager::Get().FileExists(*PreviousPath))
			{
				FDDGame Prev;
				FString PrevError;
				if (!ReadSaveFile(PreviousPath, Prev, PrevError))
				{
					MoveBrokenAside(PreviousPath);
				}
			}
			IFileManager::Get().Move(*PreviousPath, *Path, true);
		}
	}

	// 3. Rename the temp file into place.
	if (!IFileManager::Get().Move(*Path, *Temp, true))
	{
		OutError = FString::Printf(TEXT("could not rename %s to %s"), *Temp, *Path);
		return false;
	}
	return true;
}

// ---- Games and saves ----

// T008 new-game: clears what belonged to the game that was running. The scene carry and the torch bag are game-instance
// subsystems that outlive a level change, so they are reset here; the store's own last-respawn, wait-note and
// hand-memory fields are cleared too. Called after the new game is in place and before the level reads it.
void UDDGameStore::ForgetRunningGame()
{
	if (UGameInstance* GI = GetGameInstance())
	{
		if (UDDSceneCarry* Carry = GI->GetSubsystem<UDDSceneCarry>())
		{
			Carry->ResetForNewGame();
		}
		if (UDDTorchBag* Bag = GI->GetSubsystem<UDDTorchBag>())
		{
			Bag->ResetForNewGame();
		}
	}
	LastRespawns.Empty();
	LastWaitNote.Empty();
	HandMemory.Empty();
	// T008 afflictions: a stun and a poison clock never carry over (not saved; zeroed on every load and new game).
	ClearStun();
	PoisonClockSec = 0.f;
	bPoisonWeakSaid = false;
	// T008: the message log belongs to the game that was running; clear it on screen.
	OnLogCleared.Broadcast();
}

bool UDDGameStore::NewGame(const FString& Name, FString& OutGameId)
{
	FDDGame Fresh;
	BuildNewGame(Fresh, Name, MakeGameId());
	Game = Fresh;
	++GameSerial; // T008: a new game starts; the trap plates reset their noticed state.
	ForgetRunningGame(); // T008 new-game: nothing of the game that was running carries into this one.
	bHasGame = true;
	bDirty = false;
	DDWatchers::ClearMorning(); // T008: a new game has no morning lines yet.
	DDWatchers::ClearRumours(); // T008 hid-lines: and no rumours of the day yet.
	OutGameId = Game.Id;
	LogDDEvent(TEXT("save"), FString::Printf(TEXT("new game=%s name=%s"), *Game.Id, *Game.Name));
	MarkChanged(true);
	return true;
}

bool UDDGameStore::LoadGame(const FString& GameId, FString& OutMessage)
{
	const FString Folder = GameFolderOf(GameId);
	const FString AutosavePath = FPaths::Combine(Folder, AutosaveFile);
	const FString PreviousPath = FPaths::Combine(Folder, PreviousFile);

	FDDGame Loaded;
	FString Error;
	bool bLoaded = false;
	FString Note;
	{
		FScopeLock Lock(&GSaveLock);
		if (ReadSaveFile(AutosavePath, Loaded, Error))
		{
			bLoaded = true;
		}
		else
		{
			// The autosave is missing or broken. A broken one is moved aside, never deleted.
			if (IFileManager::Get().FileExists(*AutosavePath))
			{
				const FString Aside = MoveBrokenAside(AutosavePath);
				Note = FString::Printf(TEXT("autosave was broken and moved to %s; "), *Aside);
				LogDDEvent(TEXT("load"), FString::Printf(TEXT("broken game=%s file=autosave (%s)"), *GameId, *Error));
			}
			FString PrevError;
			if (ReadSaveFile(PreviousPath, Loaded, PrevError))
			{
				bLoaded = true;
				Note += TEXT("loaded autosave_previous");
			}
		}
	}

	if (!bLoaded)
	{
		OutMessage = Note + FString::Printf(TEXT("no readable save in %s"), *GameId);
		LogDDEvent(TEXT("load"), FString::Printf(TEXT("FAILED game=%s %s"), *GameId, *OutMessage));
		return false;
	}

	Game = Loaded;
	++GameSerial; // T008: a game is loaded; the trap plates reset their noticed state.
	ForgetRunningGame(); // T008 new-game: the loaded game starts clean of the game that was running.
	if (Game.Id.IsEmpty())
	{
		Game.Id = GameId;
	}
	bHasGame = true;
	bDirty = false;
	OutMessage = Note.IsEmpty() ? TEXT("Loaded autosave") : Note;
	LogDDEvent(TEXT("load"), FString::Printf(TEXT("game=%s day=%d file=%s"), *Game.Id, Game.Day,
		Note.IsEmpty() ? TEXT("autosave") : TEXT("autosave_previous")));
	ResumeLoaded(); // T008: a night cut short by the last close is finished here.
	OnChanged.Broadcast();
	return true;
}

bool UDDGameStore::AutosaveNow()
{
	if (!bHasGame)
	{
		return false;
	}
	Game.SavedAt = SaveTimeText();
	const FString Text = GameToJson(Game);
	const int64 Seq = ++GAutosaveSeq;
	FString Error;
	bool bWritten = false;
	{
		FScopeLock Lock(&GSaveLock);
		bWritten = WriteSaveFile(Game.Id, AutosaveFile, Text, Error);
		if (bWritten && Seq > GWrittenSeq)
		{
			// An older off-thread write still in flight must not overwrite this newer state.
			GWrittenSeq = Seq;
		}
	}
	if (bWritten)
	{
		bDirty = false;
		LogDDEvent(TEXT("save"), FString::Printf(TEXT("autosave game=%s day=%d"), *Game.Id, Game.Day));
	}
	else
	{
		LogDDEvent(TEXT("save"), FString::Printf(TEXT("autosave FAILED game=%s %s"), *Game.Id, *Error));
	}
	return bWritten;
}

// T008 sw-night-resume-2: TEST ONLY (see DDGameStore.h). Arms the cut for the next night.
void UDDGameStore::DebugArmNightCut(int32 AfterJudgments)
{
#if !UE_BUILD_SHIPPING
	DDWatchers::ArmCutAfter(AfterJudgments);
#endif
}

// T008 sw-night-resume: the watchers' night. Each judgment is saved as it finishes; a judgment already
// finished (its watcher's LastDay is today) is skipped by AssessAll, so a resumed night runs only the rest.
void UDDGameStore::RunNight(FDDCharacter& Hero, int32 NightDay, int32 DaysAdvanced)
{
	bNightRunning = true;
	// T008 sw-gods-act-3: the node the hero stands in while resting in the dungeon is skipped by place_enemy (D-5).
	DDWatchers::AssessAll(Hero, NightDay, DaysAdvanced, [this]() { AutosaveNow(); }, DDGodsAct::HeroNodeFor(GetWorld(), Hero));
	bNightRunning = false;
		// T008 sw-night-resume-2: TEST ONLY. A cut night stays open, as if the game had closed here; a load finishes it.
		if (DDWatchers::TakeCutFired())
		{
			LogDDEvent(TEXT("save"), FString::Printf(TEXT("night cut (test) game=%s day=%d"), *Game.Id, NightDay));
			return;
		}
	Game.bNightOpen = false;
	LogDDEvent(TEXT("save"), FString::Printf(TEXT("night closed game=%s day=%d"), *Game.Id, NightDay));
	AutosaveNow();
}

// T008 sw-night-resume: after a load (autosave, debug save or backup), the morning lines come back from the save,
// and a night that was open when the game closed is finished. Nothing finished is judged again.
void UDDGameStore::ResumeLoaded()
{
	DDWatchers::SetMorning(Game.Morning);
	DDWatchers::SetRumours(Game.HobbRumours); // T008 hid-lines: a load repeats the day's rumour
	ResumeNight();
	// T008 sw-night-resume-2: a Wait whose revival the close cut off is finished after its night, as the live path does.
	if (!Game.WaitCharacterId.IsEmpty())
	{
		LogDDEvent(TEXT("load"), FString::Printf(TEXT("wait finished game=%s character=%s"), *Game.Id, *Game.WaitCharacterId));
		FinishWait(Game.WaitCharacterId, Game.WaitDays);
		AutosaveNow();
	}
}

void UDDGameStore::ResumeNight()
{
	if (!Game.bNightOpen)
	{
		return;
	}
	FDDCharacter* Hero = FindCharacter(Game.NightCharacterId);
	if (!Hero)
	{
		LogDDEvent(TEXT("load"), FString::Printf(TEXT("night closed unfinished game=%s character %s not found"),
			*Game.Id, *Game.NightCharacterId));
		Game.bNightOpen = false;
		AutosaveNow();
		return;
	}
	LogDDEvent(TEXT("load"), FString::Printf(TEXT("night resumed game=%s day=%d character=%s"),
		*Game.Id, Game.NightDay, *Game.NightCharacterId));
	RunNight(*Hero, Game.NightDay, Game.NightDaysAdvanced);
}

bool UDDGameStore::DebugSave(int32 Number)
{
	if (!bHasGame)
	{
		return false;
	}
	Game.SavedAt = SaveTimeText();
	const FString FileName = FString::Printf(TEXT("debug_%d"), Number);
	const FString Text = GameToJson(Game);
	FString Error;
	bool bWritten = false;
	{
		FScopeLock Lock(&GSaveLock);
		bWritten = WriteSaveFile(Game.Id, FileName, Text, Error);
	}
	LogDDEvent(TEXT("save"), bWritten
		? FString::Printf(TEXT("debug game=%s file=%s"), *Game.Id, *FileName)
		: FString::Printf(TEXT("debug FAILED game=%s file=%s %s"), *Game.Id, *FileName, *Error));
	return bWritten;
}

bool UDDGameStore::DebugLoad(const FString& GameId, int32 Number, FString& OutMessage)
{
	// No fallback. A broken debug file is reported and left where it is.
	const FString FileName = FString::Printf(TEXT("debug_%d"), Number);
	const FString Path = FPaths::Combine(GameFolderOf(GameId), FileName);
	FDDGame Loaded;
	FString Error;
	bool bLoaded = false;
	{
		FScopeLock Lock(&GSaveLock);
		if (!IFileManager::Get().FileExists(*Path))
		{
			Error = FString::Printf(TEXT("no %s in %s"), *FileName, *GameId);
		}
		else
		{
			bLoaded = ReadSaveFile(Path, Loaded, Error);
		}
	}

	if (!bLoaded)
	{
		OutMessage = FString::Printf(TEXT("%s could not be loaded: %s"), *FileName, *Error);
		LogDDEvent(TEXT("load"), FString::Printf(TEXT("FAILED game=%s file=%s %s"), *GameId, *FileName, *Error));
		return false;
	}

	Game = Loaded;
	++GameSerial; // T008: a debug save is loaded; the trap plates reset their noticed state.
	ForgetRunningGame(); // T008 new-game: the loaded save starts clean of the game that was running.
	if (Game.Id.IsEmpty())
	{
		Game.Id = GameId;
	}
	bHasGame = true;
	bDirty = false;
	OutMessage = FString::Printf(TEXT("Loaded %s"), *FileName);
	LogDDEvent(TEXT("load"), FString::Printf(TEXT("game=%s day=%d file=%s"), *Game.Id, Game.Day, *FileName));
	ResumeLoaded(); // T008: a night cut short in this save is finished here.
	OnChanged.Broadcast();
	return true;
}

// T008: backups. One file, "backup", in the Game's folder. Never rotated, never read by play or autosave.
bool UDDGameStore::MakeBackup(FString& OutMessage)
{
	if (!bHasGame)
	{
		OutMessage = TEXT("No Game is loaded; nothing to back up.");
		return false;
	}
	Game.SavedAt = SaveTimeText();
	const FString FileName = TEXT("backup");
	const FString Text = GameToJson(Game);
	FString Error;
	bool bWritten = false;
	{
		FScopeLock Lock(&GSaveLock);
		bWritten = WriteSaveFile(Game.Id, FileName, Text, Error);
	}
	OutMessage = bWritten
		? FString::Printf(TEXT("Backup made at day %d"), Game.Day)
		: FString::Printf(TEXT("Backup failed: %s"), *Error);
	LogDDEvent(TEXT("save"), bWritten
		? FString::Printf(TEXT("backup game=%s day=%d"), *Game.Id, Game.Day)
		: FString::Printf(TEXT("backup FAILED game=%s %s"), *Game.Id, *Error));
	return bWritten;
}

bool UDDGameStore::HasBackup(const FString& GameId) const
{
	return IFileManager::Get().FileExists(*FPaths::Combine(GameFolderOf(GameId), TEXT("backup")));
}

bool UDDGameStore::RestoreBackup(const FString& GameId, FString& OutMessage)
{
	// T008: while a night's judgments run, the world is not at rest; refuse with a plain message.
	if (bNightRunning || Game.bNightOpen)
	{
		OutMessage = TEXT("A night's judgments are still running, so the backup cannot be restored yet. Try again when they finish.");
		LogDDEvent(TEXT("load"), FString::Printf(TEXT("backup refused game=%s night running"), *GameId));
		return false;
	}
	// No fallback. A broken backup is reported and left where it is.
	const FString FileName = TEXT("backup");
	const FString Path = FPaths::Combine(GameFolderOf(GameId), FileName);
	FDDGame Restored;
	FString Error;
	bool bLoaded = false;
	{
		FScopeLock Lock(&GSaveLock);
		if (!IFileManager::Get().FileExists(*Path))
		{
			Error = FString::Printf(TEXT("no backup for %s"), *GameId);
		}
		else
		{
			bLoaded = ReadSaveFile(Path, Restored, Error);
		}
	}

	if (!bLoaded)
	{
		OutMessage = FString::Printf(TEXT("Backup could not be restored: %s"), *Error);
		LogDDEvent(TEXT("load"), FString::Printf(TEXT("backup FAILED game=%s %s"), *GameId, *Error));
		return false;
	}

	Game = Restored;
	++GameSerial; // T008: like a debug load, the trap plates reset their noticed state.
	ForgetRunningGame(); // T008 new-game: the restored backup starts clean of the game that was running.
	if (Game.Id.IsEmpty())
	{
		Game.Id = GameId;
	}
	bHasGame = true;
	bDirty = false;
	OutMessage = FString::Printf(TEXT("Restored the backup from day %d"), Game.Day);
	LogDDEvent(TEXT("load"), FString::Printf(TEXT("backup game=%s day=%d"), *Game.Id, Game.Day));
	ResumeLoaded(); // T008: a night cut short in the backup is finished here.
	// The restored world becomes the autosave now; the autosave from before the restore moves to autosave_previous.
	AutosaveNow();
	OnChanged.Broadcast();
	return true;
}

TArray<FDDGameSummary> UDDGameStore::ListGames() const
{
	TArray<FDDGameSummary> Out;
	TArray<FString> Folders;
	IFileManager::Get().FindFiles(Folders, *FPaths::Combine(SaveRoot(), TEXT("*")), false, true);

	for (const FString& Id : Folders)
	{
		FDDGameSummary S;
		S.Id = Id;
		const FString Folder = GameFolderOf(Id);

		FDDGame G;
		FString Error;
		bool bOk = ReadSaveFile(FPaths::Combine(Folder, AutosaveFile), G, Error);
		if (!bOk)
		{
			bOk = ReadSaveFile(FPaths::Combine(Folder, PreviousFile), G, Error);
		}
		S.bReadable = bOk;
		if (bOk)
		{
			S.Name = G.Name;
			S.Day = G.Day;
			S.SavedAt = G.SavedAt;
			for (const FDDCharacter& C : G.Characters)
			{
				S.CharacterNames.Add(C.Name);
			}
		}
		Out.Add(S);
	}

	// Newest first.
	Out.Sort([](const FDDGameSummary& A, const FDDGameSummary& B) { return A.SavedAt > B.SavedAt; });
	return Out;
}

// T007: file check only. The debug save file is debug_<n> in the Game's folder.
bool UDDGameStore::HasDebugSave(const FString& GameId, int32 Number) const
{
	if (GameId.IsEmpty() || Number < 0)
	{
		return false;
	}
	const FString Path = FPaths::Combine(GameFolderOf(GameId), FString::Printf(TEXT("debug_%d"), Number));
	return IFileManager::Get().FileExists(*Path);
}

bool UDDGameStore::HasGame() const
{
	return bHasGame;
}

FDDGame UDDGameStore::GetCurrentGame() const
{
	return Game;
}

void UDDGameStore::SetSeed(int32 Seed)
{
	Rng = FRandomStream(Seed);
}

FString UDDGameStore::DumpState() const
{
	return GameToJson(Game);
}

void UDDGameStore::SetQuestText(const FString& Text)
{
	if (bHasGame)
	{
		Game.QuestText = Text;
		MarkChanged(false);
	}
}

FString UDDGameStore::GetQuestText() const
{
	return Game.QuestText;
}

void UDDGameStore::SetPuzzleText(const FString& Text)
{
	if (bHasGame)
	{
		Game.PuzzleText = Text;
		MarkChanged(false);
	}
}

FString UDDGameStore::GetPuzzleText() const
{
	return Game.PuzzleText;
}

void UDDGameStore::SetTorchText(const FString& Text)
{
	if (bHasGame)
	{
		Game.TorchText = Text;
		MarkChanged(false);
	}
}

FString UDDGameStore::GetTorchText() const
{
	return Game.TorchText;
}

void UDDGameStore::MarkChanged(bool bImportant)
{
	if (!bHasGame)
	{
		return;
	}
	bDirty = true;
	OnChanged.Broadcast();
	if (bImportant)
	{
		// Important changes are written at once, off the game thread.
		Game.SavedAt = SaveTimeText();
		StartAutosaveWrite(Game.Id, GameToJson(Game));
	}
}

void UDDGameStore::StartAutosaveWrite(const FString& GameId, const FString& Text)
{
	const int64 Seq = ++GAutosaveSeq;
	bDirty = false;
	// Finished writes are dropped; the rest are kept so that Deinitialize can wait for them.
	AutosaveWrites.RemoveAll([](const TFuture<void>& Write) { return Write.IsReady(); });
	// The write gets copies only and never touches this store, so it cannot touch freed memory.
	AutosaveWrites.Add(Async(EAsyncExecution::ThreadPool, [Seq, GameId, Text]()
	{
		FString Error;
		bool bWritten = true;
		FString Outcome = TEXT("superseded by a newer write");
		{
			FScopeLock Lock(&GSaveLock);
			if (Seq > GWrittenSeq)
			{
				bWritten = WriteSaveFile(GameId, AutosaveFile, Text, Error);
				if (bWritten)
				{
					GWrittenSeq = Seq;
					Outcome = TEXT("async");
				}
			}
		}
		LogDDEvent(TEXT("save"), bWritten
			? FString::Printf(TEXT("autosave game=%s %s seq=%lld"), *GameId, *Outcome, Seq)
			: FString::Printf(TEXT("autosave FAILED game=%s seq=%lld %s"), *GameId, Seq, *Error));
		if (!bWritten)
		{
			// The game thread sets bDirty from this flag, so the 20 second timer tries once more.
			GAutosaveFailed.store(true);
		}
	}));
}

void UDDGameStore::OnAutosaveTimer()
{
	if (GAutosaveFailed.exchange(false))
	{
		bDirty = true;
	}
	if (!bHasGame || !bDirty)
	{
		return;
	}
	Game.SavedAt = SaveTimeText();
	StartAutosaveWrite(Game.Id, GameToJson(Game));
}

void UDDGameStore::LogEvent(const TCHAR* Kind, const FString& Details) const
{
	LogDDEvent(Kind, Details);
}

void UDDGameStore::Say(FName Key, const TMap<FString, FString>& Blanks)
{
	OnMessage.Broadcast(FDDRules::Get().Word(Key, Blanks));
}

void UDDGameStore::BuildNewGame(FDDGame& OutGame, const FString& Name, const FString& Id) const
{
	OutGame = FDDGame();
	OutGame.Version = 1;
	OutGame.Id = Id;
	OutGame.Name = Name;
	OutGame.Day = 1;
	OutGame.SavedAt = SaveTimeText();
	OutGame.NextCharacterNumber = 1;
	OutGame.NextGroundNumber = 1;
	OutGame.Stock = FDDRules::Get().StartStock();
}
