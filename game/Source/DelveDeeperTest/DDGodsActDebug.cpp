// T008 gods act-2 (Software Engineer, sloppy stand-in): a test-only hook that sets one god's favour score
// for one character, so a rest can show the nightly act without walking to the god. Not a player feature.
#include "DDGameStore.h"
#include "DDWatchers.h"
#include "DDGameTypes.h"
#include "DDRules.h"

void UDDGameStore::DebugSetWatcherScore(const FString& CharacterId, FName WatcherId, int32 Score)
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
		// Not yet met by this god: make the state the way the first judgment would.
		const FDDWatcherConfig* Config = DDWatchers::FindWatcher(WatcherId);
		if (!Config)
		{
			return;
		}
		State = &DDWatchers::EnsureState(*Hero, *Config, GetDay());
	}
	State->Score = FMath::Clamp(Score, 0, 100);
	UE_LOG(LogTemp, Log, TEXT("DDEVENT god_act debug_set %s %s score %d"), *WatcherId.ToString(), *CharacterId, State->Score);
	OnChanged.Broadcast();
#endif
}

// T008 sw-gods-act-5 (TEST ONLY, not in Shipping): the numbers now in force for one hero. Each one comes from the same
// function the game calls at that moment (no copy of any formula), so the readout cannot drift from the game.
// Returns key=value lines. Changes nothing the hero owns.
FString UDDGameStore::DebugHeroNumbers(const FString& CharacterId)
{
	FString Out;
#if !UE_BUILD_SHIPPING
	const FDDCharacter* Hero = FindCharacterConst(CharacterId);
	const FDDRules& R = FDDRules::Get();
	const FDDMonster* Crawler = R.FindMonster(FName(TEXT("mon_1")));
	if (!Hero || !Crawler)
	{
		return TEXT("error=no_hero_or_monster");
	}

	const int32 LootBias = DDWatchers::LootBiasFor(*Hero);
	Out += FString::Printf(TEXT("hero=%s\n"), *Hero->Name);
	Out += FString::Printf(TEXT("loot_bias=%d\n"), LootBias);
	Out += FString::Printf(TEXT("mon_1_item_pct_base=%d\n"), Crawler->ItemPct);
	Out += FString::Printf(TEXT("mon_1_item_pct_now=%d\n"), FDDRules::DropChancePct(Crawler->ItemPct, LootBias));
	Out += FString::Printf(TEXT("mon_1_gold_pct_base=%d\n"), Crawler->GoldPct);
	Out += FString::Printf(TEXT("mon_1_gold_pct_now=%d\n"), FDDRules::DropChancePct(Crawler->GoldPct, LootBias));
	Out += FString::Printf(TEXT("hit_vs_mon_1=%d\n"), MeleeHitPctAgainst(CharacterId, FName(TEXT("mon_1"))));
	Out += FString::Printf(TEXT("haggle=%d\n"), HaggleChancePct(CharacterId));

	const FDDTalkResult Peace = TalkCan(CharacterId, FName(TEXT("mon_1")), EDDTalkChoice::AskForPeace);
	Out += FString::Printf(TEXT("peace_mon_1_chance=%d\n"), Peace.Chance);
	Out += FString::Printf(TEXT("peace_mon_1_rolled=%d\n"), Peace.bRolled ? 1 : 0);
	Out += FString::Printf(TEXT("peace_mon_1_possible=%d\n"), Peace.bPossible ? 1 : 0);
	Out += FString::Printf(TEXT("peace_mon_1_why=%s\n"), *Peace.Why.ToString());

	Out += FString::Printf(TEXT("search_difficulty_1=%d\n"), TrapSearchChancePct(CharacterId, 1));

	Out += FString::Printf(TEXT("check_haggling=%d\n"), DDWatchers::CheckBonusFor(*Hero, FName(TEXT("haggling"))));
	Out += FString::Printf(TEXT("check_negotiation=%d\n"), DDWatchers::CheckBonusFor(*Hero, FName(TEXT("negotiation"))));
	Out += FString::Printf(TEXT("check_searching=%d\n"), DDWatchers::CheckBonusFor(*Hero, FName(TEXT("searching"))));

	static const TCHAR* Stats[] = { TEXT("str"), TEXT("int"), TEXT("wis"), TEXT("con"), TEXT("cha"), TEXT("dex") };
	for (const TCHAR* Key : Stats)
	{
		Out += FString::Printf(TEXT("stat_%s=%d\n"), Key, DDWatchers::StatBonusFor(*Hero, FName(Key)));
	}

	UE_LOG(LogTemp, Log, TEXT("DDEVENT god_act readout %s loot %d hit_mon_1 %d haggle %d search1 %d peace %d"),
		*CharacterId, LootBias, MeleeHitPctAgainst(CharacterId, FName(TEXT("mon_1"))), HaggleChancePct(CharacterId),
		TrapSearchChancePct(CharacterId, 1), Peace.Chance);
#endif
	return Out;
}

// T008 sw-gods-act-5 (TEST ONLY, not in Shipping): rolls one monster kind's drops Times times with the game's own roll
// (RollDrops when BiasPts is 0, else RollDropsBiased). It uses a stream of its own seeded by Seed, so the game's random
// stream is not touched, and it gives the hero nothing. Returns key=value lines: gold rolls, gold total, gold by amount,
// none, and item_<id>=<count> for each item that dropped.
FString UDDGameStore::DebugRollDrops(const FString& CharacterId, FName MonsterId, int32 Times, int32 BiasPts, int32 Seed)
{
	FString Out;
#if !UE_BUILD_SHIPPING
	const FDDRules& R = FDDRules::Get();
	const FDDMonster* Monster = R.FindMonster(MonsterId);
	if (!Monster || Times <= 0)
	{
		return TEXT("error=no_monster_or_times");
	}

	FRandomStream Local(Seed);
	int32 GoldRolls = 0;
	int32 GoldTotal = 0;
	int32 NoItem = 0;
	TMap<int32, int32> GoldByAmount;
	TMap<FName, int32> ItemCounts;
	for (int32 i = 0; i < Times; ++i)
	{
		int32 Gold = 0;
		FName Item = NAME_None;
		if (BiasPts == 0)
		{
			R.RollDrops(Local, *Monster, Gold, Item);
		}
		else
		{
			R.RollDropsBiased(Local, *Monster, BiasPts, Gold, Item);
		}
		if (Gold > 0)
		{
			++GoldRolls;
			GoldTotal += Gold;
			++GoldByAmount.FindOrAdd(Gold);
		}
		if (Item.IsNone())
		{
			++NoItem;
		}
		else
		{
			++ItemCounts.FindOrAdd(Item);
		}
	}

	Out += FString::Printf(TEXT("monster=%s\n"), *MonsterId.ToString());
	Out += FString::Printf(TEXT("times=%d\n"), Times);
	Out += FString::Printf(TEXT("bias=%d\n"), BiasPts);
	Out += FString::Printf(TEXT("hero_found=%d\n"), FindCharacterConst(CharacterId) ? 1 : 0);
	Out += FString::Printf(TEXT("gold_rolls=%d\n"), GoldRolls);
	Out += FString::Printf(TEXT("gold_total=%d\n"), GoldTotal);
	for (const TPair<int32, int32>& Pair : GoldByAmount)
	{
		Out += FString::Printf(TEXT("gold_%d=%d\n"), Pair.Key, Pair.Value);
	}
	Out += FString::Printf(TEXT("none=%d\n"), NoItem);
	for (const TPair<FName, int32>& Pair : ItemCounts)
	{
		Out += FString::Printf(TEXT("item_%s=%d\n"), *Pair.Key.ToString(), Pair.Value);
	}
	UE_LOG(LogTemp, Log, TEXT("DDEVENT god_act drops %s times %d bias %d gold_rolls %d gold_total %d none %d"),
		*MonsterId.ToString(), Times, BiasPts, GoldRolls, GoldTotal, NoItem);
#endif
	return Out;
}
