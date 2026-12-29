// Delve Deeper | DDServiceTown.cpp | Version 0.1 | Task T007
// Author: development-software-engineer (sw-town)
// Status: written, NOT built, NOT tested | Evidence: STATIC
// Town services: the shop (buy, sell), the inn (free rest) and the healer (revive a body for gold).
// Every fact is held by UDDGameStore; every number comes from FDDRules; every line comes from words.json,
// except the healer's waiting and revival lines, which the store writes (see ISSUES in the report).
// Walls and ceilings are full height in the reference; nothing here depends on the 1/8th test walls.

#include "DDServiceTown.h"
#include "DDGameStore.h"
#include "DDGameTypes.h"
#include "DDRules.h"
#include "DDMenu.h"
#include "DDSound.h" // T008 sound

namespace DDServiceTown
{
	void Say(const UWorld* World, FName Key, const TMap<FString, FString>& Blanks)
	{
		UDDGameStore* Store = UDDGameStore::Get(World);
		if (!Store)
		{
			return;
		}
		// The store's own Say is private; this posts the same line through its public OnMessage.
		Store->OnMessage.Broadcast(FDDRules::Get().Word(Key, Blanks));
	}

	bool BuyItem(const UWorld* World, FName ItemId)
	{
		UDDGameStore* Store = UDDGameStore::Get(World);
		if (!Store)
		{
			return false;
		}
		const FString Active = Store->GetActiveCharacterId();
		if (Active.IsEmpty())
		{
			return false;
		}
		// ShopBuy checks the stock, the gold and the pack room in that order, and posts the matching
		// shop line for each refusal (shop_nothing_left, shop_not_enough_gold, shop_pack_full), so no line is repeated here.
		const bool bBought = Store->ShopBuy(Active, ItemId);
		if (bBought)
		{
			DDSound::PlayForPlayer(World, FName(TEXT("snd_coin"))); // T008 sound
		}
		return bBought;
	}

	bool SellItem(const UWorld* World, int32 PackIndex)
	{
		UDDGameStore* Store = UDDGameStore::Get(World);
		if (!Store)
		{
			return false;
		}
		const FString Active = Store->GetActiveCharacterId();
		if (Active.IsEmpty())
		{
			return false;
		}
		// ShopSell pays the rules' sell price, moves the item into the shop stock and posts shop_sold itself.
		const bool bSold = Store->ShopSell(Active, PackIndex);
		if (bSold)
		{
			DDSound::PlayForPlayer(World, FName(TEXT("snd_coin"))); // T008 sound
		}
		return bSold;
	}

	bool RestAtInn(const UWorld* World)
	{
		UDDGameStore* Store = UDDGameStore::Get(World);
		if (!Store)
		{
			return false;
		}
		const FString Active = Store->GetActiveCharacterId();
		if (Active.IsEmpty())
		{
			return false;
		}
		// InnRest gives the full heal, pending levels and the XP cap lift, and advances one day.
		// It is refused in the dungeon, which keeps the dungeon rest rules (ambush) in the store.
		// T008 sound: a successful rest plays snd_rest; a rise in skill points (one per level) plays snd_level_up.
		FDDCharacter Before;
		const bool bHadBefore = Store->GetCharacter(Active, Before);
		const bool bRested = Store->InnRest(Active);
		if (bRested)
		{
			DDSound::PlayForPlayer(World, FName(TEXT("snd_rest"))); // T008 sound
			FDDCharacter After;
			if (bHadBefore && Store->GetCharacter(Active, After) && After.SkillPoints > Before.SkillPoints)
			{
				DDSound::PlayForPlayer(World, FName(TEXT("snd_level_up"))); // T008 sound
			}
		}
		return bRested;
	}

	// T008 paid healing: heals the active hero for the healer's price and posts the result line.
bool HealAtHealer(const UWorld* World)
{
	UDDGameStore* Store = UDDGameStore::Get(World);
	if (!Store)
	{
		return false;
	}
	FString Result;
	const bool bHealed = Store->HealAtHealer(Store->GetActiveCharacterId(), Result);
	Store->OnMessage.Broadcast(Result);
	if (bHealed)
	{
		DDSound::PlayForPlayer(World, FName(TEXT("snd_coin")));
	}
	return bHealed;
}

bool HealBodies(const UWorld* World)
	{
		UDDGameStore* Store = UDDGameStore::Get(World);
		if (!Store)
		{
			return false;
		}

		// Collect the ids first: reviving removes bodies from the store, so the list must not change under the loop.
		TArray<FString> AtHealer;
		for (const FDDBody& Body : Store->GetCurrentGame().Bodies)
		{
			if (Body.State == EDDBodyState::Home)
			{
				AtHealer.Add(Body.CharacterId);
			}
		}

		bool bAnyLeftHealer = false;
		for (const FString& DeadId : AtHealer)
		{
			// ReviveCharacter pays the rules' fee (the dead character's purse first) and returns the healer's
			// line in OutResult: the revival, the body waiting for lack of gold, or a permanent death.
			FString Result;
			Store->ReviveCharacter(DeadId, Result);
			if (!Result.IsEmpty())
			{
				Store->OnMessage.Broadcast(Result);
			}

			// The body has left the healer when it is no longer a Home body in the store (revived or lost for good).
			bool bStillHome = false;
			for (const FDDBody& Body : Store->GetCurrentGame().Bodies)
			{
				if (Body.CharacterId == DeadId && Body.State == EDDBodyState::Home)
				{
					bStillHome = true;
					break;
				}
			}
			if (!bStillHome)
			{
				bAnyLeftHealer = true;
				DDSound::PlayForPlayer(World, FName(TEXT("snd_coin"))); // T008 sound
			}
		}
		return bAnyLeftHealer;
	}

	void OpenShop(const UWorld* World)
	{
		// The shopkeeper's E line has already greeted the adventurer (the talker posts it); this only opens the page.
		UDDMenu* Menu = UDDMenu::Get(World);
		if (Menu)
		{
			Menu->Open(TEXT("shop"));
		}
	}

	void OpenHall(const UWorld* World)
	{
		// The hall desk's E line has already been posted; this opens character creation.
		UDDMenu* Menu = UDDMenu::Get(World);
		if (Menu)
		{
			Menu->Open(TEXT("creation"));
		}
	}
}
