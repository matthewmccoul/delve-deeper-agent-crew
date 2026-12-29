// T008 errands (slay and bring, rough first version).
// Errand state lives on FDDCharacter::Errand (saved). Turn order: ore lift (core quest, key ErrandOreLiftKey:
// the world's first hero keeps "hero", every other hero uses their own id; "<base>#r<round>" from round 1),
// then slay, then bring, then the next round's ore lift and slay. Every next errand waits for a later day.
// A slay ends by moving on to the bring of the same round; a bring ends by moving on to the next round's
// ore lift (Round goes up). A withdrawal moves the turn on the same way. The Mysterious Figure's town
// actions call these methods; the rules live here.

#include "DDGameStore.h"
#include "DDRules.h"
#include "DDWatchers.h"

namespace
{
	const TCHAR* const FigureWatcherId = TEXT("mysterious_figure");

	// Slay target by round mod 3: mon_1 Cave crawler, mon_3 Mine wraith, mon_2 Ore golem.
	FName TargetFor(int32 Round)
	{
		switch (((Round % 3) + 3) % 3)
		{
		case 0: return FName(TEXT("mon_1"));
		case 1: return FName(TEXT("mon_3"));
		default: return FName(TEXT("mon_2"));
		}
	}

	// Bring item by round mod 3: wpn_knife, con_crystal, hlm_iron.
	FName BringFor(int32 Round)
	{
		switch (((Round % 3) + 3) % 3)
		{
		case 0: return FName(TEXT("wpn_knife"));
		case 1: return FName(TEXT("con_crystal"));
		default: return FName(TEXT("hlm_iron"));
		}
	}

	// Kinds: 0 slay, 1 bring, 2 ore lift. Slay -> bring (same round); bring -> the next round's ore lift
	// (Round goes up). The ore lift -> slay step is ErrandNoteOreLift, not this.
	void AdvanceTurn(FDDErrandState& E)
	{
		if (E.Kind == 0)
		{
			E.Kind = 1;
		}
		else if (E.Kind == 1)
		{
			E.Kind = 2;
			E.Round += 1;
		}
	}

	// The core quest's plain key: the world's first hero's ore lift uses it (saves from before the per-hero keys too).
	const TCHAR* const CoreHeroKey = TEXT("hero");

	// Sum of every kill:<monster> deed for this hero, across all areas. The daily update does not
	// clear Count, so a baseline taken at accept time gives the kills made after accepting.
	int32 KillTotal(const FDDCharacter& Hero, FName Target)
	{
		const FName KillId(*FString::Printf(TEXT("kill:%s"), *Target.ToString()));
		int32 Total = 0;
		for (const FDDDeed& Deed : Hero.Deeds)
		{
			if (Deed.Id == KillId)
			{
				Total += Deed.Count;
			}
		}
		return Total;
	}
}

int32 UDDGameStore::FigureStage(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero)
	{
		return 0;
	}
	const FDDWatcherState* State = DDWatchers::FindState(*Hero, FName(FigureWatcherId));
	if (!State)
	{
		return 0;
	}
	return FMath::Clamp(DDWatchers::BandOf(State->Score) - 2, -2, 2);
}

int32 UDDGameStore::CurrentDay()
{
	return GetDay();
}

int32 UDDGameStore::ErrandPhase(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	return Hero ? Hero->Errand.Phase : 0;
}

int32 UDDGameStore::ErrandRound(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	return Hero ? Hero->Errand.Round : 0;
}

FName UDDGameStore::ErrandTarget(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	return TargetFor(Hero ? Hero->Errand.Round : 0);
}

int32 UDDGameStore::ErrandKills(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero || Hero->Errand.Phase != 2 || Hero->Errand.Kind != 0)
	{
		return 0;
	}
	return FMath::Max(0, KillTotal(*Hero, TargetFor(Hero->Errand.Round)) - Hero->Errand.KillBase);
}

bool UDDGameStore::ErrandMayOffer(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero)
	{
		return false;
	}
	const FDDErrandState& E = Hero->Errand;
	// Offer only at a later calendar day than the last report, and not while hostile (stage -2).
	return E.Phase == 0 && E.Kind != 2 && E.ReadyDay >= 0 && GetDay() > E.ReadyDay && FigureStage(CharacterId) > -2;
}

void UDDGameStore::ErrandOffered(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero || Hero->Errand.Phase != 0)
	{
		return;
	}
	Hero->Errand.Phase = 1;
	MarkChanged(true);
	OnChanged.Broadcast();
}

void UDDGameStore::ErrandAccept(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero || Hero->Errand.Phase != 1)
	{
		return;
	}
	Hero->Errand.Phase = 2;
	Hero->Errand.AcceptDay = GetDay();
	Hero->Errand.KillBase = KillTotal(*Hero, TargetFor(Hero->Errand.Round));
	AddDeed(*Hero, TEXT("errand:accepted"), 1);
	MarkChanged(true);
	OnChanged.Broadcast();
}

void UDDGameStore::ErrandDecline(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero || Hero->Errand.Phase != 1)
	{
		return;
	}
	// Stays on offer: the turn does not advance.
	AddDeed(*Hero, TEXT("errand:refused"), 1);
	MarkChanged(true);
	OnChanged.Broadcast();
}

void UDDGameStore::ErrandNoteOreLift(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero)
	{
		return;
	}
	if (Hero->Errand.Kind == 2)
	{
		Hero->Errand.Kind = 0;   // the ore lift is done: this round's slay is next
	}
	Hero->Errand.ReadyDay = GetDay();
	MarkChanged(true);
	OnChanged.Broadcast();
}

FString UDDGameStore::ErrandOreLiftKey(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	const int32 Round = Hero ? Hero->Errand.Round : 0;
	// Per hero (GDD: relationships and errands are held separately for each character): the world's first hero
	// keeps the plain key, every other hero keys on their own id, so a second hero is not given the first one's ore lift.
	const bool bWorldFirst = Game.Characters.Num() == 0 || Game.Characters[0].Id == CharacterId;
	const FString Base = (Hero && !bWorldFirst) ? CharacterId : FString(CoreHeroKey);
	if (Round <= 0)
	{
		return Base;
	}
	return FString::Printf(TEXT("%s#r%d"), *Base, Round);
}

bool UDDGameStore::ErrandMayOfferOreLift(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero)
	{
		return false;
	}
	const FDDErrandState& E = Hero->Errand;
	// A hero's first ore lift has no ready day (-1), so it is offered at once. A later round's ore lift waits
	// for a later day than the bring report (ErrandFinish sets the ready day to that day).
	return E.Phase == 0 && E.Kind == 2 && GetDay() > E.ReadyDay;
}

int32 UDDGameStore::ErrandKind(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	return Hero ? Hero->Errand.Kind : 2;
}

void UDDGameStore::ErrandMigrateOreLift(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero || Hero->Errand.Kind != 2)
	{
		return;
	}
	// An ore lift finished before the errand layer existed: the slay is next. The day of that old ore lift is not
	// known, so the slay waits for a later day from today (the team's rule: every next errand waits for a later day).
	Hero->Errand.Kind = 0;
	Hero->Errand.ReadyDay = GetDay();
	MarkChanged(true);
	OnChanged.Broadcast();
}

bool UDDGameStore::ErrandDropIfIdle(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero || Hero->Errand.Phase != 2)
	{
		return false;
	}
	FDDErrandState& E = Hero->Errand;
	// A dead hero keeps the errand and it is not withdrawn. The days of a wait do not count: the ten days
	// restart on each day while the hero is dead, so they run from the day the hero is back.
	if (Hero->bDead || Hero->bPermanentlyDead)
	{
		if (E.AcceptDay != GetDay())
		{
			E.AcceptDay = GetDay();
			MarkChanged(true);
		}
		return false;
	}
	// Progress keeps the errand: a counted kill for a slay, or the item asked for in the bag for a bring.
	const bool bProgress = (E.Kind == 0) ? ErrandKills(CharacterId) >= 1 : (E.Kind == 1 && ErrandBringStatus(CharacterId) == 1);
	if (bProgress || GetDay() - E.AcceptDay < 10)
	{
		return false;
	}
	E.Phase = 0;
	AdvanceTurn(E);
	E.ReadyDay = GetDay();
	E.bWithdrawn = true;
	AddDeed(*Hero, TEXT("errand:dropped"), 1);
	MarkChanged(true);
	OnChanged.Broadcast();
	return true;
}

void UDDGameStore::ErrandWithdrawIdleAll()
{
	TArray<FString> Ids;
	for (const FDDCharacter& C : Game.Characters)
	{
		Ids.Add(C.Id);
	}
	for (const FString& Id : Ids)
	{
		ErrandDropIfIdle(Id);
	}
}

FName UDDGameStore::ErrandBringItem(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero || Hero->Errand.Kind != 1)
	{
		return NAME_None;
	}
	return BringFor(Hero->Errand.Round);
}

int32 UDDGameStore::ErrandBringStatus(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero || Hero->Errand.Phase != 2 || Hero->Errand.Kind != 1)
	{
		return 0;
	}
	const FName Item = BringFor(Hero->Errand.Round);

	// A spare copy in the bag (the Pack) counts; equipped gear and the torch-held weapon never do.
	int32 Spare = 0;
	for (const FDDItemStack& Stack : Hero->Pack)
	{
		if (Stack.Id == Item)
		{
			Spare += Stack.Count;
		}
	}
	if (Spare > 0)
	{
		return 1;
	}

	const FDDEquipment& Eq = Hero->Equipment;
	if (Eq.Weapon.Id == Item || Eq.Shield.Id == Item || Eq.Helmet.Id == Item || Eq.Armor.Id == Item || Hero->HandBeforeTorch.Id == Item)
	{
		return 2;
	}
	return 0;
}

bool UDDGameStore::ErrandTakeWithdrawNotice(const FString& CharacterId)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero || !Hero->Errand.bWithdrawn)
	{
		return false;
	}
	Hero->Errand.bWithdrawn = false;
	MarkChanged(true);
	OnChanged.Broadcast();
	return true;
}

bool UDDGameStore::ErrandReport(const FString& CharacterId, FName& OutItem)
{
	OutItem = NAME_None;
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero || Hero->Errand.Phase != 2)
	{
		return false;
	}
	if (Hero->Errand.Kind == 0)
	{
		if (ErrandKills(CharacterId) < 1)
		{
			return false;
		}
	}
	else
	{
		// Bring: one unequipped copy leaves the bag; equipped gear is never taken.
		if (ErrandBringStatus(CharacterId) != 1)
		{
			return false;
		}
		if (!RemoveItem(CharacterId, BringFor(Hero->Errand.Round), 1))
		{
			return false;
		}
	}
	ErrandFinish(CharacterId, OutItem);
	return true;
}

void UDDGameStore::ErrandFinish(const FString& CharacterId, FName& OutItem)
{
	OutItem = NAME_None;
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!Hero)
	{
		return;
	}
	FDDErrandState& E = Hero->Errand;
	E.Phase = 0;
	AdvanceTurn(E);
	E.ReadyDay = GetDay();
	AddDeed(*Hero, TEXT("errand:done"), 1);

	// Reward: a chance of one rare item, equal odds among three. No gold, no XP.
	if (Rng.FRand() < ErrandRareChance)
	{
		static const TCHAR* const Rewards[] = { TEXT("arm_mail"), TEXT("hlm_dwarf"), TEXT("shd_dwarf") };
		const FName Pick(Rewards[Rng.RandRange(0, 2)]);
		if (AddItem(CharacterId, Pick, 1))
		{
			OutItem = Pick;
		}
	}

	MarkChanged(true);
	OnChanged.Broadcast();
}
