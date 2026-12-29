// T008 god act: drop weights by favour (design/gods-act-rules.md section 4; data in Data/gods_act.json).
// PROPOSAL, team decision. Rough build: the table is read from data; the rule is code.
#include "DDGodsAct.h"
#include "DDWatchers.h"
#include "DDMapLibrary.h"
#include "DDDemoDirector.h"
#include "EngineUtils.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

DEFINE_LOG_CATEGORY_STATIC(LogDDGodsAct, Log, All);

namespace
{
	struct FTableRow
	{
		FName ItemId;
		TArray<int32> Weights;   // hostile, threatening, neutral, friendly, allied
	};

	struct FKindTable
	{
		FName Kind;              // mon_1, mon_2, mon_3
		TArray<FTableRow> Rows;
	};

	// Reads gods_act.json once. If it does not read, the table is empty and every monster keeps its base weights.
	const TArray<FKindTable>& Tables()
	{
		static TArray<FKindTable> Cache;
		static bool bLoaded = false;
		if (bLoaded)
		{
			return Cache;
		}
		bLoaded = true;

		FString Text;
		FString Error;
		if (!UDDMapLibrary::ReadDataFile(TEXT("gods_act.json"), Text, Error))
		{
			UE_LOG(LogDDGodsAct, Warning, TEXT("DDEVENT gods_act.json not read: %s; base drop weights used"), *Error);
			return Cache;
		}
		TSharedPtr<FJsonObject> Root;
		const TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(Text);
		if (!FJsonSerializer::Deserialize(Reader, Root) || !Root.IsValid())
		{
			UE_LOG(LogDDGodsAct, Warning, TEXT("DDEVENT gods_act.json is not valid JSON; base drop weights used"));
			return Cache;
		}
		const TSharedPtr<FJsonObject>* DropTables = nullptr;
		if (!Root->TryGetObjectField(TEXT("drop_tables"), DropTables) || !DropTables)
		{
			return Cache;
		}
		for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : (*DropTables)->Values)
		{
			if (Pair.Key.StartsWith(TEXT("_")) || !Pair.Value.IsValid())
			{
				continue;
			}
			const TSharedPtr<FJsonObject>* Kind = nullptr;
			if (!Pair.Value->TryGetObject(Kind) || !Kind)
			{
				continue;
			}
			FKindTable Table;
			Table.Kind = FName(*Pair.Key);
			const TSharedPtr<FJsonObject>* Items = nullptr;
			if ((*Kind)->TryGetObjectField(TEXT("items"), Items) && Items)
			{
				for (const auto& Row : (*Items)->Values)
				{
					const TArray<TSharedPtr<FJsonValue>>* Cols = nullptr;
					if (!Row.Value.IsValid() || !Row.Value->TryGetArray(Cols) || !Cols)
					{
						continue;
					}
					FTableRow R;
					R.ItemId = FName(*Row.Key);
					for (const TSharedPtr<FJsonValue>& C : *Cols)
					{
						R.Weights.Add(C.IsValid() ? static_cast<int32>(C->AsNumber()) : 0);
					}
					Table.Rows.Add(R);
				}
			}
			Cache.Add(Table);
		}
		return Cache;
	}

	const FKindTable* FindTable(FName Kind)
	{
		for (const FKindTable& T : Tables())
		{
			if (T.Kind == Kind)
			{
				return &T;
			}
		}
		return nullptr;
	}
}

namespace DDGodsAct
{
	// gods_act.json place_enemy_nodes, in order (rough build: fixed here; the same list is in the data file).
	static const TCHAR* PlaceNodes[] = { TEXT("mess_hall"), TEXT("collapsed_gallery"), TEXT("slag_passage"),
		TEXT("ore_lift"), TEXT("smelter_hall"), TEXT("storeroom") };

	static const TCHAR* GodNames[] = { TEXT("god_good"), TEXT("god_neutral"), TEXT("god_evil") };

	FName HeroNodeFor(const UWorld* World, const FDDCharacter& Hero)
	{
		// Only a hero in the dungeon stands in a room. Town: nothing is skipped.
		if (!World || Hero.Place != EDDPlace::Dungeon)
		{
			return NAME_None;
		}
		// The live pawn is the freshest position; Hero.Position is refreshed only on arrival and on leaving the level.
		FVector Where = Hero.Position;
		if (const APawn* Pawn = UGameplayStatics::GetPlayerPawn(World, 0))
		{
			Where = Pawn->GetActorLocation();
		}
		for (TActorIterator<ADDDemoDirector> It(World); It; ++It)
		{
			const FString Id = It->NodeIdAt(Where);
			return Id.IsEmpty() ? NAME_None : FName(*Id);
		}
		return NAME_None;
	}

	FName PickPlaceNode(FDDCharacter& Hero, int32 Day, FName GodWatcherId, FName HeroNode)
	{
		int32 GodIdx = 1;
		for (int32 i = 0; i < 3; ++i)
		{
			if (GodWatcherId == FName(GodNames[i])) { GodIdx = i; }
		}
		TArray<FName> Taken;
		if (!HeroNode.IsNone())
		{
			Taken.Add(HeroNode);   // T008 sw-gods-act-3 (D-5): the hero's own room is skipped, once, tonight
		}
		for (const TCHAR* Other : GodNames)
		{
			const FDDWatcherState* S = DDWatchers::FindState(Hero, FName(Other));
			if (S && FName(Other) != GodWatcherId && !S->PlacedNode.IsNone())
			{
				Taken.Add(S->PlacedNode);
			}
		}
		const int32 N = UE_ARRAY_COUNT(PlaceNodes);
		for (int32 k = 0; k < N; ++k)
		{
			const FName Node(PlaceNodes[((Day + GodIdx + k) % N + N) % N]);
			if (!Taken.Contains(Node))
			{
				return Node;
			}
		}
		return NAME_None;
	}

	void ClearPlaced(FDDCharacter& Hero)
	{
		for (const TCHAR* G : GodNames)
		{
			if (FDDWatcherState* S = DDWatchers::FindState(Hero, FName(G)))
			{
				S->PlacedNode = NAME_None;
			}
		}
	}

	void ClearPlacedFor(FDDCharacter& Hero, FName MonsterId)
	{
		const FName God = GodForMonster(MonsterId);
		if (!God.IsNone())
		{
			if (FDDWatcherState* S = DDWatchers::FindState(Hero, God))
			{
				S->PlacedNode = NAME_None;
			}
		}
	}

	FName GodForMonster(FName MonsterId)
	{
		if (MonsterId == FName(TEXT("mon_1"))) { return FName(TEXT("god_neutral")); }   // Quill
		if (MonsterId == FName(TEXT("mon_2"))) { return FName(TEXT("god_good")); }      // Brannoc
		if (MonsterId == FName(TEXT("mon_3"))) { return FName(TEXT("god_evil")); }      // Vauthe
		return NAME_None;
	}

	FName MonsterForGod(FName GodWatcherId)
	{
		if (GodWatcherId == FName(TEXT("god_neutral"))) { return FName(TEXT("mon_1")); }
		if (GodWatcherId == FName(TEXT("god_good"))) { return FName(TEXT("mon_2")); }
		if (GodWatcherId == FName(TEXT("god_evil"))) { return FName(TEXT("mon_3")); }
		return NAME_None;
	}

	int32 TiedBand(FDDCharacter& Hero, FName MonsterId)
	{
		const FName God = GodForMonster(MonsterId);
		const FDDWatcherState* State = God.IsNone() ? nullptr : DDWatchers::FindState(Hero, God);
		return State ? DDWatchers::BandOf(State->Score) : 2;
	}

	FDDMonster BandedMonster(const FDDMonster& Base, FDDCharacter& Hero)
	{
		FDDMonster Out = Base;
		const FKindTable* Table = FindTable(Base.Id);
		if (!Table)
		{
			return Out;
		}
		const int32 Band = FMath::Clamp(TiedBand(Hero, Base.Id), 0, 4);

		Out.Items.Reset();
		// Base items the table does not name keep their own weight.
		for (const FDDWeighted& W : Base.Items)
		{
			const bool bNamed = Table->Rows.ContainsByPredicate([&W](const FTableRow& R) { return R.ItemId == W.Id; });
			if (!bNamed)
			{
				Out.Items.Add(W);
			}
		}
		// The table's items at this band; weight 0 means the item does not drop at this favour.
		for (const FTableRow& R : Table->Rows)
		{
			const int32 Weight = R.Weights.IsValidIndex(Band) ? R.Weights[Band] : 0;
			if (Weight > 0)
			{
				FDDWeighted E;
				E.Id = R.ItemId;
				E.Weight = Weight;
				Out.Items.Add(E);
			}
		}
		return Out;
	}
}
