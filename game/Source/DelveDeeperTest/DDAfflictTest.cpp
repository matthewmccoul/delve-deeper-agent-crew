// Version 0.1 | task T008 | author development-software-engineer (sw-afflictions) | status: built (see the T008 software report); not run in full
// 0.1: dd.afflict <stun|poison> [seconds] puts the afflictions on the active hero at once (100% chance), for the
//      T008 tests. Test only: compiled out of shipping builds. Writes one log line (LogDDAfflictTest).
// Inputs read: DDGameStore.h (public RollAffliction, IsStunned, GetActiveCharacterId); DDTestInput.cpp (the
//      console-command pattern and world handling, copied, not shared).

#include "CoreMinimal.h"

#if !UE_BUILD_SHIPPING

#include "DDGameStore.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"

DEFINE_LOG_CATEGORY_STATIC(LogDDAfflictTest, Log, All);

namespace
{
	// The play world the console passes in, or the first play world among the engine's contexts.
	UWorld* AfflictTestWorld(UWorld* Given)
	{
		if (Given && (Given->WorldType == EWorldType::Game || Given->WorldType == EWorldType::PIE))
		{
			return Given;
		}
		if (GEngine)
		{
			for (const FWorldContext& Ctx : GEngine->GetWorldContexts())
			{
				UWorld* W = Ctx.World();
				if (W && (W->WorldType == EWorldType::Game || W->WorldType == EWorldType::PIE))
				{
					return W;
				}
			}
		}
		return nullptr;
	}

	void DdAfflict(const TArray<FString>& Args, UWorld* Given)
	{
		UWorld* World = AfflictTestWorld(Given);
		UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;
		if (!Store)
		{
			UE_LOG(LogDDAfflictTest, Log, TEXT("dd.afflict: no play world or game store; nothing done"));
			return;
		}
		if (Args.Num() < 1)
		{
			UE_LOG(LogDDAfflictTest, Log, TEXT("dd.afflict: usage dd.afflict <stun|poison> [seconds]"));
			return;
		}

		const FString Kind = Args[0].ToLower();
		const FString Id = Store->GetActiveCharacterId();
		if (Kind == TEXT("stun"))
		{
			const float Seconds = Args.Num() > 1 ? FCString::Atof(*Args[1]) : 3.f;
			const bool bApplied = Store->RollAffliction(Id, FName(TEXT("stun")), FName(TEXT("dd_afflict_test")), 100, Seconds);
			UE_LOG(LogDDAfflictTest, Log, TEXT("dd.afflict: stun on %s seconds=%.2f stunned_now=%d applied_call=%d"), *Id, Seconds, Store->IsStunned(Id) ? 1 : 0, bApplied ? 1 : 0);
		}
		else if (Kind == TEXT("poison"))
		{
			const bool bApplied = Store->RollAffliction(Id, FName(TEXT("poison")), FName(TEXT("dd_afflict_test")), 100, 0.f);
			UE_LOG(LogDDAfflictTest, Log, TEXT("dd.afflict: poison on %s applied_call=%d"), *Id, bApplied ? 1 : 0);
		}
		else
		{
			UE_LOG(LogDDAfflictTest, Log, TEXT("dd.afflict: unknown kind %s (use stun or poison)"), *Args[0]);
		}
	}

	FAutoConsoleCommandWithWorldAndArgs GDdAfflictCommand(
		TEXT("dd.afflict"),
		TEXT("dd.afflict <stun|poison> [seconds]: put the stun or poison on the active hero now (test only)."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&DdAfflict));
}

#endif // !UE_BUILD_SHIPPING
