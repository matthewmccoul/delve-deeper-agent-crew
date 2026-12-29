// T007 services in town: the shop (buy, sell), the inn (free rest) and the healer (revive a body for gold).
// Every fact is held by UDDGameStore; every number comes from the rules; every line comes from words.json.
#pragma once

#include "CoreMinimal.h"

namespace DDServiceTown
{
    // Posts one words.json line with its blanks filled, through the store's OnMessage (the message log and HUD read it).
    void Say(const UWorld* World, FName Key, const TMap<FString, FString>& Blanks);

    // Buys one item for the active character: stock, gold and pack room are checked first, each with its own line.
    bool BuyItem(const UWorld* World, FName ItemId);

    // Sells the pack slot PackIndex of the active character for the rules' sell price.
    bool SellItem(const UWorld* World, int32 PackIndex);

    // Free rest at the inn: full HP and mana, pending levels, one day through the store's AdvanceDay.
    bool RestAtInn(const UWorld* World);

    // The healer revives every returned body for the rules' fee; a body whose fee cannot be paid waits where it lies.
    bool HealBodies(const UWorld* World);

    // T008 paid healing: the active hero is healed to full for the healer's price (DDGameStore::HealAtHealer); the result line is posted to the message log.
    bool HealAtHealer(const UWorld* World);

    // The shopkeeper's E line: greets, then asks the shop menu to open (UDDServiceWorld::TakeShopRequest).
    void OpenShop(const UWorld* World);

    // The hall desk's E line: asks character creation to open (UDDServiceWorld::TakeHallRequest).
    void OpenHall(const UWorld* World);
}
