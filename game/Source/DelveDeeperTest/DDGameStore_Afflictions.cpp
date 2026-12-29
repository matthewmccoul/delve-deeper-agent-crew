// T008 afflictions (work/T008/design/afflictions.md; values from rules.json "afflictions" and monsters/traps "afflict").
// Stunned (ore golem blow, pit trap) and Poisoned (dart volley, cave crawler bite). The stun and poison clocks are real
// seconds and are not saved; PoisonDaysLeft is saved on the character. Status: STATIC, not yet compiled.
#include "DDGameStore.h"
#include "DDRules.h"

bool UDDGameStore::IsStunned(const FString& CharacterId) const
{
	return StunLeftSec > 0.f && StunnedId == CharacterId;
}

int32 UDDGameStore::AfflictChancePct(const FString& CharacterId, int32 BasePct, int32 MinPct, int32 MaxPct, bool bNoConRoll) const
{
	if (bNoConRoll)
	{
		return BasePct;
	}
	const FDDCharacter* Hero = FindCharacterConst(CharacterId);
	const int32 ConMod = Hero ? FDDRules::Mod(Hero->Stats.Con) : 0;
	const int32 Chance = BasePct - ConMod * FDDRules::Get().Tuning().AfflictConResistPerModPct;
	return FMath::Clamp(Chance, MinPct, MaxPct);
}

bool UDDGameStore::RollAffliction(const FString& CharacterId, FName Kind, FName SourceId, int32 ChancePct, float StunSeconds)
{
	FDDCharacter* Hero = FindCharacter(CharacterId);
	if (!bHasGame || !Hero || Hero->bDead || Hero->bPermanentlyDead)
	{
		return false;
	}
	const bool bRolled = ChancePct >= 100 || (ChancePct > 0 && FDDRules::Percent(Rng, ChancePct));
	if (!bRolled)
	{
		LogEvent(TEXT("afflict"), FString::Printf(TEXT("character=%s kind=%s source=%s chance=%d result=resisted"),
			*CharacterId, *Kind.ToString(), *SourceId.ToString(), ChancePct));
		return false;
	}

	if (Kind == FName(TEXT("stun")))
	{
		if (IsStunned(CharacterId) || StunImmuneLeftSec > 0.f)
		{
			LogEvent(TEXT("afflict"), FString::Printf(TEXT("character=%s kind=stun source=%s chance=%d result=immune"),
				*CharacterId, *SourceId.ToString(), ChancePct));
			return false;
		}
		StunnedId = CharacterId;
		StunLeftSec = StunSeconds;
		OnMessage.Broadcast(TEXT("You are stunned!"));
		LogEvent(TEXT("afflict"), FString::Printf(TEXT("character=%s kind=stun source=%s chance=%d result=applied seconds=%.1f"),
			*CharacterId, *SourceId.ToString(), ChancePct, StunSeconds));
		return true;
	}

	// Poison: no stacking; a new poison sets the days back to the full duration.
	const bool bWasPoisoned = Hero->PoisonDaysLeft > 0;
	Hero->PoisonDaysLeft = FDDRules::Get().Tuning().PoisonDays;
	if (!bWasPoisoned)
	{
		PoisonClockSec = 0.f;
		bPoisonWeakSaid = false;
		OnMessage.Broadcast(TEXT("Poison burns in the wound!"));
	}
	MarkChanged(true);
	LogEvent(TEXT("afflict"), FString::Printf(TEXT("character=%s kind=poison source=%s chance=%d result=applied days=%d"),
		*CharacterId, *SourceId.ToString(), ChancePct, Hero->PoisonDaysLeft));
	return true;
}

void UDDGameStore::TickStun(float DeltaSeconds)
{
	if (StunLeftSec > 0.f)
	{
		StunLeftSec -= DeltaSeconds;
		if (StunLeftSec <= 0.f)
		{
			const FString Ended = StunnedId;
			StunLeftSec = 0.f;
			StunnedId.Empty();
			StunImmuneLeftSec = FDDRules::Get().Tuning().StunImmuneSeconds;
			OnMessage.Broadcast(TEXT("You can move again."));
			LogEvent(TEXT("afflict"), FString::Printf(TEXT("character=%s kind=stun ended immune=%.1f"), *Ended, StunImmuneLeftSec));
		}
	}
	else if (StunImmuneLeftSec > 0.f)
	{
		StunImmuneLeftSec = FMath::Max(0.f, StunImmuneLeftSec - DeltaSeconds);
	}
}

void UDDGameStore::TickPoison(float DeltaSeconds, bool bFree)
{
	if (!bHasGame)
	{
		return;
	}
	const FDDTuning& T = FDDRules::Get().Tuning();
	FDDCharacter* Target = nullptr;
	for (FDDCharacter& C : Game.Characters)
	{
		if (C.PoisonDaysLeft > 0 && !C.bDead && !C.bPermanentlyDead && C.Place == EDDPlace::Dungeon)
		{
			Target = &C;
			break;
		}
	}
	if (!Target)
	{
		// Town, death or no poison: the clock resets.
		PoisonClockSec = 0.f;
		return;
	}
	if (!bFree)
	{
		// Paused, or a menu or page is open: the clock stands still and nothing is lost.
		return;
	}
	PoisonClockSec += DeltaSeconds;
	if (PoisonClockSec < T.PoisonTickSeconds)
	{
		return;
	}
	PoisonClockSec -= T.PoisonTickSeconds;

	if (Target->HitPoints <= T.PoisonFloorHp)
	{
		// Poison never takes the last HP; the weak line is said once.
		if (!bPoisonWeakSaid)
		{
			bPoisonWeakSaid = true;
			OnMessage.Broadcast(TEXT("The poison has left you weak."));
			LogEvent(TEXT("afflict"), FString::Printf(TEXT("character=%s kind=poison tick floor hp=%d"), *Target->Id, Target->HitPoints));
		}
		return;
	}
	const int32 Before = Target->HitPoints;
	Target->HitPoints = FMath::Max(T.PoisonFloorHp, Target->HitPoints - T.PoisonHpPerTick);
	MarkChanged(true);
	LogEvent(TEXT("afflict"), FString::Printf(TEXT("character=%s kind=poison tick hp=%d->%d"), *Target->Id, Before, Target->HitPoints));
	if (Target->HitPoints <= T.PoisonFloorHp && !bPoisonWeakSaid)
	{
		bPoisonWeakSaid = true;
		OnMessage.Broadcast(TEXT("The poison has left you weak."));
	}
}

void UDDGameStore::PoisonDaysPass(int32 Days)
{
	for (FDDCharacter& C : Game.Characters)
	{
		if (C.PoisonDaysLeft <= 0)
		{
			continue;
		}
		C.PoisonDaysLeft = FMath::Max(0, C.PoisonDaysLeft - Days);
		if (C.PoisonDaysLeft == 0)
		{
			PoisonClockSec = 0.f;
			bPoisonWeakSaid = false;
			OnMessage.Broadcast(TEXT("The poison has worn off."));
			LogEvent(TEXT("afflict"), FString::Printf(TEXT("character=%s kind=poison ended day=%d"), *C.Id, Game.Day));
		}
	}
}

void UDDGameStore::ClearAfflictions(FDDCharacter& C)
{
	C.PoisonDaysLeft = 0;
	C.HitPoints = MaxHpOf(C);
	if (StunnedId == C.Id || StunLeftSec > 0.f)
	{
		ClearStun();
	}
	PoisonClockSec = 0.f;
	bPoisonWeakSaid = false;
}

void UDDGameStore::ClearStun()
{
	StunnedId.Empty();
	StunLeftSec = 0.f;
	StunImmuneLeftSec = 0.f;
}
