// Version 0.1 | Task T008 | Haggling with the shopkeeper (work/T008/design/talk-rules.md section 6).
// Once a day per hero. Chance = clamp(50 + 5 x Mod(CHA) + 5 x shopkeeper stage, 5, 95).
// Won: buying 10% cheaper and selling 10% dearer for the rest of that day. Lost: no change.
// Both outcomes are recorded as deeds ("haggle:won" / "haggle:lost") for the night's judging.

#include "DDGameStore.h"
#include "DDRules.h"
#include "DDWatchers.h"

namespace
{
	const TCHAR* ShopkeeperWatcherId = TEXT("shopkeeper");
}

// Shopkeeper stage -2 (hostile) .. +2 (allied), from the shopkeeper's watcher score band.
// The shopkeeper's watcher state is created by the first nightly judging (DDWatchers::AssessAll).
// Before that, no state reads as stage 0 (neutral), the same band as the watchers.json start_score 45.
int32 UDDGameStore::ShopkeeperStage(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero)
	{
		return 0;
	}
	const FDDWatcherState* State = DDWatchers::FindState(*Hero, FName(ShopkeeperWatcherId));
	if (!State)
	{
		return 0;
	}
	return FMath::Clamp(DDWatchers::BandOf(State->Score) - 2, -2, 2);
}

// True when this hero has not yet haggled on the current day, is alive, is in town and the
// shopkeeper is not hostile (hostile = Haggle greyed).
bool UDDGameStore::CanHaggle(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero || Hero->bDead || Hero->Place != EDDPlace::Town)
	{
		return false;
	}
	if (Hero->HaggleDay == GetDay())
	{
		return false;
	}
	return ShopkeeperStage(CharacterId) > -2;
}

// T008 sw-gods-act-5: the haggle win chance (percent). 50 + 5 x (CHA mod + haggling god bonus) + 5 x shopkeeper stage; 5 to 95.
int32 UDDGameStore::HaggleChancePct(const FString& CharacterId)
{
	const FDDCharacter* Hero = FindCharacterConst(CharacterId);
	if (!Hero)
	{
		return 0;
	}
	const int32 Stage = ShopkeeperStage(CharacterId);
	const int32 ChaMod = FDDRules::Mod(Hero->Stats.Get(FName(TEXT("cha"))));
	return FMath::Clamp(50 + 5 * (ChaMod + DDWatchers::CheckBonusFor(*Hero, FName(TEXT("haggling")))) + 5 * Stage, 5, 95);   // T008 gods
}

// Returns -1 when not allowed (already tried today, hostile, dead or not in town), 0 when lost, 1 when won.
int32 UDDGameStore::ShopHaggle(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero || !CanHaggle(CharacterId))
	{
		return -1;
	}

	const bool bWon = FDDRules::Percent(Rng, HaggleChancePct(CharacterId));

	// The day tried is saved, so a loss is not retried the same day and a win is not kept past the day.
	Hero->HaggleDay = GetDay();
	Hero->bHaggleWon = bWon;

	AddDeed(*Hero, bWon ? TEXT("haggle:won") : TEXT("haggle:lost"), 1);
	LogEvent(TEXT("haggle"), bWon ? TEXT("Haggled with the shopkeeper: won a better price for today.")
	                              : TEXT("Haggled with the shopkeeper: no luck. Ask again tomorrow."));
	MarkChanged(true);
	OnChanged.Broadcast();
	return bWon ? 1 : 0;
}

// True when the hero won a haggle on the current day (the discount holds for the rest of that day only).
bool UDDGameStore::HaggleWonToday(const FString& CharacterId)
{
	const FDDCharacter* Hero = FindCharacter(CharacterId);
	return Hero && Hero->bHaggleWon && Hero->HaggleDay == GetDay();
}

// Price after haggling: buying 10% cheaper, selling 10% dearer, while a win holds for today.
// Price is returned unchanged when no win holds today. bSell=false is the buy price, true the sell price.
int32 UDDGameStore::HagglePriceFor(const FString& CharacterId, int32 Price, bool bSell)
{
	if (Price <= 0 || !HaggleWonToday(CharacterId))
	{
		return Price;
	}
	const int32 Adjusted = bSell ? (Price * 110) / 100 : (Price * 90) / 100;
	return FMath::Max(1, Adjusted);
}
