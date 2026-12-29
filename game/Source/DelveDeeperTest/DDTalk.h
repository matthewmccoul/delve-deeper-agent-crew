// T008 talk core (design/talk-rules.md v4, talk_rules.json). Piece: negotiate / sw-talk-core.
// The rules are in DDTalk.cpp, as UDDGameStore::TalkCan, TalkDo and the others beside them.
#pragma once

#include "CoreMinimal.h"
#include "DDGameTypes.h"
#include "Dom/JsonValue.h"
#include "DDTalk.generated.h"

// The five player choices of the talk system.
UENUM(BlueprintType)
enum class EDDTalkChoice : uint8
{
	AskForPeace   UMETA(DisplayName = "ask for peace"),
	GiveGift      UMETA(DisplayName = "give gift"),
	AskDungeon    UMETA(DisplayName = "ask about dungeon"),
	Buy           UMETA(DisplayName = "buy"),
	AskForLoot    UMETA(DisplayName = "ask for loot"),
	Trade         UMETA(DisplayName = "trade")
};

// What one choice returned. Filled by the UDDGameStore talk functions.
USTRUCT(BlueprintType)
struct FDDTalkResult
{
	GENERATED_BODY()

	// True when the choice was allowed at all.
	UPROPERTY(BlueprintReadOnly) bool bPossible = false;
	// Short reason key when not possible, e.g. "cap_today", "closed", "gift_used", "no_gold", "not_in_stage".
	UPROPERTY(BlueprintReadOnly) FName Why;
	// True when a roll was made.
	UPROPERTY(BlueprintReadOnly) bool bRolled = false;
	UPROPERTY(BlueprintReadOnly) int32 Roll = 0;
	UPROPERTY(BlueprintReadOnly) int32 Chance = 0;
	UPROPERTY(BlueprintReadOnly) bool bSuccess = false;
	UPROPERTY(BlueprintReadOnly) int32 ScoreBefore = 0;
	UPROPERTY(BlueprintReadOnly) int32 ScoreAfter = 0;
	UPROPERTY(BlueprintReadOnly) int32 Xp = 0;
	// Kind of line the player-facing box should say, e.g. "accept", "refuse", "hint", "sell", "loot".
	UPROPERTY(BlueprintReadOnly) FName LineKind;
	UPROPERTY(BlueprintReadOnly) FName GroupId;
	// What changed hands: loot or a purchase (gold below zero = paid).
	UPROPERTY(BlueprintReadOnly) FName ItemId;
	UPROPERTY(BlueprintReadOnly) int32 Gold = 0;
	// A hint about the dungeon: what it is (hidden, boss, body, ore_lift, chest), and where, in the seer's words.
	UPROPERTY(BlueprintReadOnly) FString HintId;
	UPROPERTY(BlueprintReadOnly) FName HintKind;
	UPROPERTY(BlueprintReadOnly) FString HintDirection;
	UPROPERTY(BlueprintReadOnly) FString HintDistance;
		// The readable place the hint names, lower case, e.g. "a secret door" or "the boss's room".
		UPROPERTY(BlueprintReadOnly) FString HintName;
	// True when a failure was bad (roll missed by more than bad_margin): the costlier outcome.
	UPROPERTY(BlueprintReadOnly) bool bBadFail = false;
	// Gold the hero added to a trade (P minus the worth of the item given), or gold given as a gift.
	UPROPERTY(BlueprintReadOnly) int32 GoldPaid = 0;
	// The pack item the hero gave in a trade or a gift.
	UPROPERTY(BlueprintReadOnly) FName GivenItemId;
		// Gold a trade still needs on top of the item, when the hero's purse is too short (0 otherwise).
		UPROPERTY(BlueprintReadOnly) int32 GoldNeed = 0;
};

namespace DDTalk
{
	// Save and load of the per-character talk states (key "talk" in the save file).
	// A missing key loads as an empty array, so old saves start at the starting scores.
	TArray<TSharedPtr<FJsonValue>> TalkToJson(const TArray<FDDTalkState>& Talk);
	void TalkFromJson(const TArray<TSharedPtr<FJsonValue>>& Arr, TArray<FDDTalkState>& Talk);

	// Stage bands are the watcher bands (DDWatchers::BandOf). Monsters start at 10 (hostile).
	constexpr int32 MonsterStartScore = 10;
	// The talk group of a creature: its own kind, or "bandits" for the crew and its boss.
	FName GroupOf(FName MonsterId);
}
