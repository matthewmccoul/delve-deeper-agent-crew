// DDSeer.cpp
// T007 seer piece (PROPOSAL, STATIC only: not compiled, not run).
// See DDSeer.h for the interface.

#include "DDSeer.h"

#include "DDGameStore.h"
#include "DDGameTypes.h"
#include "DDRules.h"
#include "DDMapLibrary.h"
#include "DDWatchers.h"
#include "DDChest.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Engine/World.h"
#include "Engine/GameInstance.h"
#include "HAL/IConsoleManager.h"

// Test-only seed for the seer's readings (0 = off). A test sets it with the console command: dd.seer.testseed <n>
// Only DDSeer reads it. Each reading seeds one stream from the hero, the day and this value.
static TAutoConsoleVariable<int32> CVarSeerTestSeed(TEXT("dd.seer.testseed"), 0,
	TEXT("Seer test seed for readings; 0 = off. Test use only."));

// The stream of the reading in progress. Pool and MakeHint draw from it, so one reading uses one stream.
// Null outside a reading: they then take a fresh stream, as before.
static FRandomStream* GReadingDice = nullptr;

namespace
{
	// Sets GReadingDice for the life of one reading, and puts back the old value on every return path.
	struct FReadingDiceScope
	{
		FRandomStream* Previous;
		explicit FReadingDiceScope(FRandomStream* Dice) : Previous(GReadingDice) { GReadingDice = Dice; }
		~FReadingDiceScope() { GReadingDice = Previous; }
	};
}

namespace
{
	// Distance thresholds in grid steps (PROPOSAL: exact values belong to the Systems Designer).
	constexpr int32 kVeryNearMax = 3;   // 0..3   very_near
	constexpr int32 kNotFarMax = 7;     // 4..7   not_far
	constexpr int32 kGoodWalkMax = 13;  // 8..13  good_walk, 14+ far

	// Blur: one reading in four moves the direction by one compass step.
	constexpr int32 kBlurPercent = 25;

	// Cached data, loaded once.
	struct FSeerData
	{
		bool bLoaded = false;
		TSharedPtr<FJsonObject> Lines;        // seer_lines.json
		TMap<FString, FVector> Pos;           // layout id -> world cm (dungeon_layout.json)
		TArray<FString> MonsterIds;           // ordinary monster figure ids (model mon_*), from dungeon_layout.json
		TArray<FString> NodeIds;              // floor graph node ids (floor1_map_16.json)
		TMap<FString, TArray<FString>> Adj;   // floor graph adjacency
	};

	FSeerData& SeerData()
	{
		static FSeerData Data;
		return Data;
	}

	TSharedPtr<FJsonObject> ParseDataFile(const FString& FileName)
	{
		FString Text;
		FString Error;
		if (!UDDMapLibrary::ReadDataFile(FileName, Text, Error))
		{
			UE_LOG(LogTemp, Warning, TEXT("DDEVENT seer_data_missing %s %s"), *FileName, *Error);
			return nullptr;
		}
		TSharedPtr<FJsonObject> Root;
		TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(Text);
		if (!FJsonSerializer::Deserialize(Reader, Root) || !Root.IsValid())
		{
			UE_LOG(LogTemp, Warning, TEXT("DDEVENT seer_data_bad_json %s"), *FileName);
			return nullptr;
		}
		return Root;
	}

	// Walks any JSON tree and records every object that has "id" and "pos" (3 numbers, cm).
	void CollectPositions(const TSharedPtr<FJsonValue>& Value, TMap<FString, FVector>& Out)
	{
		if (!Value.IsValid())
		{
			return;
		}
		const TSharedPtr<FJsonObject>* ObjPtr = nullptr;
		if (Value->TryGetObject(ObjPtr) && ObjPtr && ObjPtr->IsValid())
		{
			const TSharedPtr<FJsonObject>& Obj = *ObjPtr;
			FString Id;
			const TArray<TSharedPtr<FJsonValue>>* Pos = nullptr;
			if (Obj->TryGetStringField(TEXT("id"), Id) && Obj->TryGetArrayField(TEXT("pos"), Pos) && Pos && Pos->Num() >= 3)
			{
				Out.Add(Id, FVector((*Pos)[0]->AsNumber(), (*Pos)[1]->AsNumber(), (*Pos)[2]->AsNumber()));
			}
			// An object that names a floor node ("node": "entry_hall") also places that node, unless it is already placed.
			// Without this, no floor node has a world position and the walking distance is never known.
			FString NodeId;
			const TArray<TSharedPtr<FJsonValue>>* NodePos = nullptr;
			if (Obj->TryGetStringField(TEXT("node"), NodeId) && Obj->TryGetArrayField(TEXT("pos"), NodePos) && NodePos && NodePos->Num() >= 3 && !Out.Contains(NodeId))
			{
				Out.Add(NodeId, FVector((*NodePos)[0]->AsNumber(), (*NodePos)[1]->AsNumber(), (*NodePos)[2]->AsNumber()));
			}
			for (const auto& Pair : Obj->Values)
			{
				CollectPositions(Pair.Value, Out);
			}
			return;
		}
		const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
		if (Value->TryGetArray(Arr) && Arr)
		{
			for (const TSharedPtr<FJsonValue>& Item : *Arr)
			{
				CollectPositions(Item, Out);
			}
		}
	}

	// Walks the layout and records every figure that is an ordinary monster (model "mon_*").
	// Bandits (the faction and its boss) are not monsters and are left out.
	void CollectMonsters(const TSharedPtr<FJsonValue>& Value, TArray<FString>& Out)
	{
		if (!Value.IsValid())
		{
			return;
		}
		const TSharedPtr<FJsonObject>* ObjPtr = nullptr;
		if (Value->TryGetObject(ObjPtr) && ObjPtr && ObjPtr->IsValid())
		{
			const TSharedPtr<FJsonObject>& Obj = *ObjPtr;
			FString Id;
			FString Kind;
			FString Model;
			if (Obj->TryGetStringField(TEXT("kind"), Kind) && Kind == TEXT("figure")
				&& Obj->TryGetStringField(TEXT("id"), Id) && Obj->TryGetStringField(TEXT("model"), Model)
				&& Model.StartsWith(TEXT("mon_")))
			{
				Out.AddUnique(Id);
			}
			for (const auto& Pair : Obj->Values)
			{
				CollectMonsters(Pair.Value, Out);
			}
			return;
		}
		const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
		if (Value->TryGetArray(Arr) && Arr)
		{
			for (const TSharedPtr<FJsonValue>& Item : *Arr)
			{
				CollectMonsters(Item, Out);
			}
		}
	}

	// A string field inside one object of seer_lines.json, for example directions.north.
	FString ObjectWord(const TSharedPtr<FJsonObject>& Lines, const TCHAR* ObjectKey, const FString& Field)
	{
		FString Out;
		const TSharedPtr<FJsonObject>* Obj = nullptr;
		if (Lines.IsValid() && Lines->TryGetObjectField(ObjectKey, Obj) && Obj && Obj->IsValid())
		{
			(*Obj)->TryGetStringField(Field, Out);
		}
		return Out;
	}
}

bool DDSeer::EnsureData()
{
	FSeerData& Data = SeerData();
	if (Data.bLoaded)
	{
		return Data.Lines.IsValid();
	}
	Data.bLoaded = true;

	Data.Lines = ParseDataFile(TEXT("seer_lines.json"));

	if (TSharedPtr<FJsonObject> Layout = ParseDataFile(TEXT("dungeon_layout.json")))
	{
		CollectPositions(MakeShared<FJsonValueObject>(Layout), Data.Pos);
		CollectMonsters(MakeShared<FJsonValueObject>(Layout), Data.MonsterIds);
	}

	if (TSharedPtr<FJsonObject> Floor = ParseDataFile(TEXT("floor1_map_16.json")))
	{
		const TArray<TSharedPtr<FJsonValue>>* Nodes = nullptr;
		if (Floor->TryGetArrayField(TEXT("nodes"), Nodes) && Nodes)
		{
			for (const TSharedPtr<FJsonValue>& Value : *Nodes)
			{
				const TSharedPtr<FJsonObject>* Node = nullptr;
				FString Id;
				if (Value.IsValid() && Value->TryGetObject(Node) && Node && (*Node)->TryGetStringField(TEXT("id"), Id))
				{
					Data.NodeIds.Add(Id);
				}
			}
		}
		const TArray<TSharedPtr<FJsonValue>>* Edges = nullptr;
		if (Floor->TryGetArrayField(TEXT("edges"), Edges) && Edges)
		{
			for (const TSharedPtr<FJsonValue>& Value : *Edges)
			{
				const TSharedPtr<FJsonObject>* Edge = nullptr;
				FString From;
				FString To;
				if (Value.IsValid() && Value->TryGetObject(Edge) && Edge
					&& (*Edge)->TryGetStringField(TEXT("from"), From) && (*Edge)->TryGetStringField(TEXT("to"), To))
				{
					Data.Adj.FindOrAdd(From).Add(To);
					Data.Adj.FindOrAdd(To).Add(From);
				}
			}
		}
	}
	return Data.Lines.IsValid();
}

TArray<FString> DDSeer::Lines(const FString& Key)
{
	TArray<FString> Out;
	if (!EnsureData())
	{
		return Out;
	}
	// "hints.<kind>" reads the hints object; any other key reads a top-level array.
	TSharedPtr<FJsonObject> Scope = SeerData().Lines;
	FString Name = Key;
	if (Key.StartsWith(TEXT("hints.")))
	{
		const TSharedPtr<FJsonObject>* Hints = nullptr;
		if (!SeerData().Lines->TryGetObjectField(TEXT("hints"), Hints) || !Hints)
		{
			return Out;
		}
		Scope = *Hints;
		Name = Key.Mid(6);
	}
	const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
	if (Scope->TryGetArrayField(Name, Arr) && Arr)
	{
		for (const TSharedPtr<FJsonValue>& Value : *Arr)
		{
			FString Line;
			if (Value.IsValid() && Value->TryGetString(Line))
			{
				Out.Add(Line);
			}
		}
	}
	return Out;
}

FVector DDSeer::Entrance()
{
	EnsureData();
	// town_entrance is a floor-graph node with no layout object of its own. The mine mouth is the
	// layout spawn "from_town" (5600, 0, 0), so use it as the world origin for directions.
	const FVector* Pos = SeerData().Pos.Find(TEXT("town_entrance"));
	if (!Pos)
	{
		Pos = SeerData().Pos.Find(TEXT("from_town"));
	}
	return Pos ? *Pos : FVector::ZeroVector;
}

int32 DDSeer::WalkSteps(const FVector& Target)
{
	EnsureData();
	const FSeerData& Data = SeerData();

	// The floor node nearest the target (only nodes with a known world position count).
	FString Best;
	float BestDist = TNumericLimits<float>::Max();
	bool bFound = false;
	for (const FString& Id : Data.NodeIds)
	{
		const FVector* Pos = Data.Pos.Find(Id);
		if (!Pos)
		{
			continue;
		}
		const float Dist = FVector::Dist2D(*Pos, Target);
		if (Dist < BestDist)
		{
			BestDist = Dist;
			Best = Id;
			bFound = true;
		}
	}
	if (!bFound)
	{
		return -1;
	}

	// Breadth-first search over the grid graph from the entrance.
	TMap<FString, int32> Steps;
	TArray<FString> Queue;
	Steps.Add(TEXT("town_entrance"), 0);
	Queue.Add(TEXT("town_entrance"));
	for (int32 Head = 0; Head < Queue.Num(); ++Head)
	{
		const FString Current = Queue[Head];
		const int32 Here = Steps[Current];
		const TArray<FString>* Next = Data.Adj.Find(Current);
		if (!Next)
		{
			continue;
		}
		for (const FString& Neighbour : *Next)
		{
			if (!Steps.Contains(Neighbour))
			{
				Steps.Add(Neighbour, Here + 1);
				Queue.Add(Neighbour);
			}
		}
	}
	const int32* Found = Steps.Find(Best);
	return Found ? *Found : -1;
}

int32 DDSeer::CompassIndex(const FVector& From, const FVector& To)
{
	// The map's way (DDMinimap draws north up): east is +X, south is +Y, so north is -Y and west is -X.
	// Bearing runs clockwise from north: atan2(east, north) = atan2(dX, -dY). FMath::Atan2 takes (Y, X).
	float Bearing = FMath::RadiansToDegrees(FMath::Atan2(To.X - From.X, -(To.Y - From.Y)));
	if (Bearing < 0.f)
	{
		Bearing += 360.f;
	}
	// 0 north, 1 north_east, 2 east, 3 south_east, 4 south, 5 south_west, 6 west, 7 north_west.
	return FMath::RoundToInt(Bearing / 45.f) % 8;
}

FString DDSeer::DistanceWord(int32 Steps)
{
	if (Steps < 0 || Steps > kGoodWalkMax)
	{
		// PROPOSAL: unknown or past good_walk reads as "far".
		return TEXT("far");
	}
	if (Steps <= kVeryNearMax)
	{
		return TEXT("very_near");
	}
	if (Steps <= kNotFarMax)
	{
		return TEXT("not_far");
	}
	return TEXT("good_walk");
}

FString DDSeer::Fill(const FString& Line, const FString& Direction, const FString& Distance)
{
	return Line.Replace(TEXT("{direction}"), *Direction).Replace(TEXT("{distance}"), *Distance);
}

namespace
{
	// T008: {what} takes the noun phrase. At the start of a sentence (start of line, or after ". ", "? " or "! ")
	// the phrase's first letter is capitalised, so "Keep this. {what} lies" reads "The ore lift lies".
	FString FillWhat(const FString& Line, const FString& Noun)
	{
		const FString Token = TEXT("{what}");
		FString Out;
		int32 From = 0;
		for (;;)
		{
			const int32 At = From < Line.Len() ? Line.Find(Token, ESearchCase::CaseSensitive, ESearchDir::FromStart, From) : INDEX_NONE;
			if (At == INDEX_NONE)
			{
				Out += Line.Mid(From);
				return Out;
			}
			Out += Line.Mid(From, At - From);
			const bool bSentenceStart = At == 0
				|| (At >= 2 && Line[At - 1] == TEXT(' ') && (Line[At - 2] == TEXT('.') || Line[At - 2] == TEXT('?') || Line[At - 2] == TEXT('!')));
			FString Phrase = Noun;
			if (bSentenceStart && Phrase.Len() > 0)
			{
				Phrase[0] = FChar::ToUpper(Phrase[0]);
			}
			Out += Phrase;
			From = At + Token.Len();
		}
	}
}

namespace
{
	UDDGameStore* StoreOf(const UWorld* World)
	{
		UGameInstance* Instance = World ? World->GetGameInstance() : nullptr;
		return Instance ? Instance->GetSubsystem<UDDGameStore>() : nullptr;
	}

	FString PickLine(const TArray<FString>& Options, FRandomStream& Rng)
	{
		return Options.Num() > 0 ? Options[Rng.RandRange(0, Options.Num() - 1)] : FString();
	}

	// The lines of one standing kind for one band: hints.<Kind>.<Stage>, an array of strings.
	// Lines() reads only top-level arrays and hints.<kind> arrays, so the standing objects are read here.
	TArray<FString> StandingLines(const FString& Kind, const FString& Stage)
	{
		TArray<FString> Out;
		const TSharedPtr<FJsonObject> Lines = SeerData().Lines;
		const TSharedPtr<FJsonObject>* Hints = nullptr;
		const TSharedPtr<FJsonObject>* Group = nullptr;
		const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
		if (Lines.IsValid() && Lines->TryGetObjectField(TEXT("hints"), Hints) && Hints && (*Hints)->TryGetObjectField(Kind, Group)
			&& Group && (*Group)->TryGetArrayField(Stage, Arr) && Arr)
		{
			for (const TSharedPtr<FJsonValue>& Value : *Arr)
			{
				FString Line;
				if (Value.IsValid() && Value->TryGetString(Line))
				{
					Out.Add(Line);
				}
			}
		}
		return Out;
	}

	// Adds one standing thing for a watcher on this hero: its band is read from its score (default: a fresh state).
	void AddStanding(TArray<FDDSeerThing>& Out, FDDCharacter& Hero, const TCHAR* Kind, const TCHAR* WatcherId)
	{
		const FDDWatcherState* State = DDWatchers::FindState(Hero, FName(WatcherId));
		FDDWatcherState Fresh;
		const int32 Score = State ? State->Score : Fresh.Score;
		const FString Stage = DDWatchers::BandKey(DDWatchers::BandOf(Score));
		if (StandingLines(Kind, Stage).Num() == 0)
		{
			return;
		}
		FDDSeerThing Thing;
		Thing.Kind = FName(Kind);
		Thing.Id = Stage;
		Thing.bHasPlace = false;
		Out.Add(Thing);
	}

	void AddThing(TArray<FDDSeerThing>& Out, const TCHAR* Kind, const FString& Id, const FVector& Pos)
	{
		FDDSeerThing Thing;
		Thing.Kind = FName(Kind);
		Thing.Id = Id;
		Thing.Position = Pos;
		Out.Add(Thing);
	}
}

int32 DDSeer::PriceFor(const UWorld* World, const FString& CharacterId)
{
	const UDDGameStore* Store = StoreOf(World);
	FDDCharacter Hero;
	const int32 Cha = (Store && Store->GetCharacter(CharacterId, Hero)) ? Hero.Stats.Cha : 10;
	// The shop's own buy rule (charisma.shop_pct_per_mod / shop_max_pct), so the seer works on Charisma as the shop does.
	const FDDRules& R = FDDRules::Get();
	return R.BuyPriceFor(R.Tuning().SeerPrice, FDDRules::Mod(Cha));
}

TArray<FString> DDSeer::Recent(const UWorld* World, const FString& CharacterId)
{
	TArray<FString> Out;
	const UDDGameStore* Store = StoreOf(World);
	FDDCharacter Hero;
	if (!Store || !Store->GetCharacter(CharacterId, Hero))
	{
		return Out;
	}
	// The hero's journal is not in the project yet (see ISSUES); the last three hints are kept here.
	for (int32 Index = FMath::Max(0, Hero.SeerHints.Num() - 3); Index < Hero.SeerHints.Num(); ++Index)
	{
		Out.Add(Hero.SeerHints[Index]);
	}
	return Out;
}

FString DDSeer::Offer(const UWorld* World, const FString& CharacterId)
{
	FRandomStream Rng;
	Rng.GenerateNewSeed();
	FString Text = PickLine(Lines(TEXT("offer")), Rng).Replace(TEXT("{price}"), *FString::FromInt(PriceFor(World, CharacterId)));
	for (const FString& Old : Recent(World, CharacterId))
	{
		Text += TEXT("\n") + Old;
	}
	return Text;
}

TArray<FDDSeerThing> DDSeer::Pool(const UWorld* World, const FString& CharacterId)
{
	TArray<FDDSeerThing> Out;
	const UDDGameStore* Store = StoreOf(World);
	if (!Store || !EnsureData())
	{
		return Out;
	}
	const FSeerData& Data = SeerData();
	const FDDGame Game = Store->GetCurrentGame();

	// A kind is offered only when its hint lines exist. Kinds without lines are left out.
	// Ore lift: a place on the main route, always there.
	if (Lines(TEXT("hints.ore_lift")).Num() > 0)
	{
		if (const FVector* Pos = Data.Pos.Find(TEXT("ore_lift")))
		{
			AddThing(Out, TEXT("ore_lift"), TEXT("ore_lift"), *Pos);
		}
	}

	// Hidden places not yet found or taken by anyone.
	if (Lines(TEXT("hints.hidden")).Num() > 0)
	{
		for (const FDDHiddenSpot& Spot : FDDRules::Get().Hidden())
		{
			if (!Store->IsHiddenFound(Spot.Id) && !Store->IsHiddenTaken(Spot.Id))
			{
				AddThing(Out, TEXT("hidden"), Spot.Id, Spot.Position);
			}
		}
	}

	// The living boss, while the boss spot has not died.
	if (Lines(TEXT("hints.boss")).Num() > 0 && !Store->IsMonsterDead(FName(TEXT("boss_room_bandit_boss"))))
	{
		if (const FVector* Pos = Data.Pos.Find(TEXT("boss_room_bandit_boss")))
		{
			AddThing(Out, TEXT("boss"), TEXT("boss_room_bandit_boss"), *Pos);
		}
	}

	// Ordinary monsters still alive on the floor (bandits are left out: they are the faction).
		if (Lines(TEXT("hints.monster")).Num() > 0)
		{
			for (const FString& Id : Data.MonsterIds)
			{
				const FVector* Pos = Data.Pos.Find(Id);
				if (Pos && !Store->IsMonsterDead(FName(*Id)))
				{
					AddThing(Out, TEXT("monster"), Id, *Pos);
				}
			}
		}

		// Chests that are not yet open, from the chest subsystem (the same list the town uses).
		if (Lines(TEXT("hints.chest")).Num() > 0)
		{
			if (const UDDChestSubsystem* Chests = World ? World->GetSubsystem<UDDChestSubsystem>() : nullptr)
			{
				for (const FDDChestPlace& Place : Chests->ListPlaces())
				{
					if (!Place.bOpened)
					{
						AddThing(Out, TEXT("chest"), Place.Id, Place.Position);
					}
				}
			}
		}

		// Standing: one god (chosen at random) and the bandits, each by its band. No place, so no direction.
		{
			FDDCharacter Hero;
			if (Store->GetCharacter(CharacterId, Hero))
			{
				FRandomStream OwnDice;
				FRandomStream* Dice = GReadingDice;
				if (!Dice)
				{
					OwnDice.GenerateNewSeed();
					Dice = &OwnDice;
				}
				static const TCHAR* Gods[3] = { TEXT("god_good"), TEXT("god_neutral"), TEXT("god_evil") };
				AddStanding(Out, Hero, TEXT("god_standing"), Gods[Dice->RandRange(0, 2)]);
				AddStanding(Out, Hero, TEXT("faction_standing"), TEXT("bandits"));
			}
		}

		// Any dead hero's body, while it lies on the floor, is waiting to be found, or is being fetched.
	if (Lines(TEXT("hints.body")).Num() > 0)
	{
		for (const FDDBody& Body : Game.Bodies)
		{
			if (Body.State == EDDBodyState::Lying || Body.State == EDDBodyState::Waiting || Body.State == EDDBodyState::Retrieving)
			{
				AddThing(Out, TEXT("body"), Body.CharacterId, Body.Position);
			}
		}
	}
	return Out;
}

FDDHint DDSeer::MakeHint(const UWorld* World, const FDDSeerThing& What, int32 BlurSteps, const FString& TemplateKey)
{
	FDDHint Hint;
	Hint.Kind = What.Kind;
	Hint.BlurSteps = BlurSteps;
	if (!What.bHasPlace)
	{
		// Standing: a stage of a god or the faction, with no direction and no distance, so no blur.
		Hint.BlurSteps = 0;
		if (!EnsureData())
		{
			return Hint;
		}
		const TArray<FString> Stand = StandingLines(What.Kind.ToString(), What.Id);
		if (Stand.Num() == 0)
		{
			return Hint;
		}
		FRandomStream OwnDice;
		FRandomStream* Dice = GReadingDice;
		if (!Dice)
		{
			OwnDice.GenerateNewSeed();
			Dice = &OwnDice;
		}
		Hint.Text = PickLine(Stand, *Dice);
		Hint.bOk = true;
		return Hint;
	}
	const FString Key = TemplateKey.IsEmpty() ? What.Kind.ToString() : TemplateKey;
	const TArray<FString> Options = Lines(TEXT("hints.") + Key);
	if (Options.Num() == 0 || !SeerData().Lines.IsValid())
	{
		return Hint;
	}

	// Direction: from the entrance to the thing, one of eight points, then the blur.
	static const TCHAR* Names[8] = { TEXT("north"), TEXT("north_east"), TEXT("east"), TEXT("south_east"),
		TEXT("south"), TEXT("south_west"), TEXT("west"), TEXT("north_west") };
	const int32 Index = ((CompassIndex(Entrance(), What.Position) + BlurSteps) % 8 + 8) % 8;
	Hint.Direction = ObjectWord(SeerData().Lines, TEXT("directions"), Names[Index]);

	// Distance: walking steps on the grid, one of the distance words.
	Hint.Distance = DistanceWord(WalkSteps(What.Position));
	const FString DistanceText = ObjectWord(SeerData().Lines, TEXT("distance_words"), Hint.Distance);
	if (Hint.Direction.IsEmpty() || DistanceText.IsEmpty())
	{
		return Hint;
	}

	FRandomStream OwnDice;
	FRandomStream* Dice = GReadingDice;
	if (!Dice)
	{
		OwnDice.GenerateNewSeed();
		Dice = &OwnDice;
	}
	Hint.Text = Fill(PickLine(Options, *Dice), Hint.Direction, DistanceText);
	Hint.bOk = true;
	return Hint;
}

bool DDSeer::FillRumour(const UWorld* World, const FString& CharacterId, const FString& Raw, bool bBlurred, FString& OutText)
{
	OutText = FString();
	if (!EnsureData())
	{
		return false;
	}

	// Only things with a place: standing has no direction and no distance, so it cannot fill these blanks.
	TArray<FDDSeerThing> Options;
	for (const FDDSeerThing& Option : Pool(World, CharacterId))
	{
		if (Option.bHasPlace)
		{
			Options.Add(Option);
		}
	}
	if (Options.Num() == 0)
	{
		return false;
	}

	// As in Read (PROPOSAL, for the Systems Designer and Narrative Designer to review): a kind first, with an equal
	// chance for each kind, then one thing of that kind.
	FRandomStream Rng;
	Rng.GenerateNewSeed();
	TArray<FName> Kinds;
	for (const FDDSeerThing& Option : Options)
	{
		Kinds.AddUnique(Option.Kind);
	}
	const FName PickedKind = Kinds[Rng.RandRange(0, Kinds.Num() - 1)];
	TArray<const FDDSeerThing*> OfKind;
	for (const FDDSeerThing& Option : Options)
	{
		if (Option.Kind == PickedKind)
		{
			OfKind.Add(&Option);
		}
	}
	const FDDSeerThing& Thing = *OfKind[Rng.RandRange(0, OfKind.Num() - 1)];

	// The subject: the kind's noun phrase. No noun for a kind means no line, so nothing is said.
	const FString Noun = ObjectWord(SeerData().Lines, TEXT("hobb_rumour_nouns"), Thing.Kind.ToString());
	if (Noun.IsEmpty())
	{
		return false;
	}

	// Direction: from the entrance to the thing, one of eight points; a blurred rumour may slip one step, as a reading may.
	static const TCHAR* Names[8] = { TEXT("north"), TEXT("north_east"), TEXT("east"), TEXT("south_east"),
		TEXT("south"), TEXT("south_west"), TEXT("west"), TEXT("north_west") };
	const int32 Blur = (bBlurred && FDDRules::Percent(Rng, kBlurPercent)) ? (Rng.FRand() < 0.5f ? -1 : 1) : 0;
	const int32 Index = ((CompassIndex(Entrance(), Thing.Position) + Blur) % 8 + 8) % 8;
	const FString Direction = ObjectWord(SeerData().Lines, TEXT("directions"), Names[Index]);

	// Distance: walking steps on the grid, as the seer's readings use them.
	const FString DistanceText = ObjectWord(SeerData().Lines, TEXT("hobb_rumour_distance"), DistanceWord(WalkSteps(Thing.Position)));
	if (Direction.IsEmpty() || DistanceText.IsEmpty())
	{
		return false;
	}

	OutText = Fill(FillWhat(Raw, Noun), Direction, DistanceText);
	return true;
}

FString DDSeer::Read(UWorld* World, const FString& CharacterId)
{
	UDDGameStore* Store = StoreOf(World);
	FDDCharacter Hero;
	if (!Store || !EnsureData() || !Store->GetCharacter(CharacterId, Hero))
	{
		return FString();
	}
	// One stream for this whole reading: seeded from the hero, the day and the seer-only test seed (0 = off).
	// Pool and MakeHint draw from it through GReadingDice. Same hero, same day: same dice.
	uint32 SeedHash = HashCombine(GetTypeHash(CharacterId), GetTypeHash(Store->GetDay()));
	const int32 TestSeed = CVarSeerTestSeed.GetValueOnGameThread();
	if (TestSeed != 0)
	{
		SeedHash = HashCombine(GetTypeHash(TestSeed), SeedHash);
	}
	FRandomStream Rng(static_cast<int32>(SeedHash));
	const FReadingDiceScope DiceScope(&Rng);

	// One reading a day per hero.
	for (const FDDDeed& Deed : Hero.Deeds)
	{
		if (Deed.Id == FName(TEXT("seer_read")) && Deed.LastDay == Store->GetDay())
		{
			return PickLine(Lines(TEXT("already_read_today")), Rng);
		}
	}

	const int32 Price = PriceFor(World, CharacterId);
	if (Hero.Gold < Price)
	{
		return PickLine(Lines(TEXT("no_money")), Rng);
	}

	// Nothing left to find: say so, and charge nothing.
	const TArray<FDDSeerThing> Options = Pool(World, CharacterId);
	if (Options.Num() == 0)
	{
		return PickLine(Lines(TEXT("nothing_left")), Rng);
	}

	const FDDTuning Tune = FDDRules::Get().Tuning();
	const bool bGood = FDDRules::Percent(Rng, Tune.SeerChance);
	FDDHint Hint;
	// The thing the good reading named, for the log (the test compares the hint with its true place).
	FString PickedId;
	FVector PickedPos = FVector::ZeroVector;
	if (bGood)
	{
		// PROPOSAL (Producer's decision, for the Systems Designer to review): first a kind, with an equal chance for
		// each kind that has something to tell, then one thing of that kind. Monsters no longer crowd out the rest.
		TArray<FName> Kinds;
		for (const FDDSeerThing& Option : Options)
		{
			Kinds.AddUnique(Option.Kind);
		}
		const FName PickedKind = Kinds[Rng.RandRange(0, Kinds.Num() - 1)];
		TArray<const FDDSeerThing*> OfKind;
		for (const FDDSeerThing& Option : Options)
		{
			if (Option.Kind == PickedKind)
			{
				OfKind.Add(&Option);
			}
		}
		const FDDSeerThing& Thing = *OfKind[Rng.RandRange(0, OfKind.Num() - 1)];
		PickedId = Thing.Id;
		PickedPos = Thing.Position;
		// Some readings blur the direction by one step, either way (kBlurPercent of them).
		const int32 Blur = FDDRules::Percent(Rng, kBlurPercent) ? (Rng.FRand() < 0.5f ? -1 : 1) : 0;
		Hint = MakeHint(World, Thing, Blur);
		if (!Hint.bOk)
		{
			return PickLine(Lines(TEXT("nothing_left")), Rng);
		}
	}

	// The reading is used up for the day, good or failed. A failed reading costs half.
	Store->MarkSeerRead(CharacterId);
	if (!bGood)
	{
		Store->AddGold(CharacterId, -(Price / 2));
		UE_LOG(LogTemp, Log, TEXT("DDEVENT seer_read %s fail gold=%d day=%d"), *CharacterId, Price / 2, Store->GetDay());
		return PickLine(Lines(TEXT("vision_fail")), Rng);
	}

	Store->AddGold(CharacterId, -Price);
	Store->AddSeerHint(CharacterId, Hint.Text);
	UE_LOG(LogTemp, Log, TEXT("DDEVENT seer_read %s ok kind=%s blur=%d day=%d thing=%s at=%.0f,%.0f"), *CharacterId, *Hint.Kind.ToString(), Hint.BlurSteps, Store->GetDay(), *PickedId, PickedPos.X, PickedPos.Y);
	return Hint.Text;
}
