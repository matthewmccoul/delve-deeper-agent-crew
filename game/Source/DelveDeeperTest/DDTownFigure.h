// T006 town talk: the Mysterious Figure's press-E spot in TownLevel. Its quest logic is the dungeon figure's logic,
// moved here unchanged (same quest component and files, same calls, same node). Holds no quest rules itself.
#pragma once

#include "CoreMinimal.h"

#include "DDDemoDirector.h"      // FDDDemoMessage, the message line the HUD draws
#include "DDDemoInteractable.h"

#include "DDTownFigure.generated.h"

class UDDQuestComponent;
class UDDGameStore;
struct FDDQuestStep;

UCLASS()
class ADDTownFigure : public ADDDemoInteractable
{
    GENERATED_BODY()

public:
    ADDTownFigure();

    virtual FString GetPrompt() const override;
    virtual void Interact(bool bAlt) override;
    // T006 point 2: the town figure answers from its own quest component, not the dungeon director's.
    virtual void GetActions(TArray<FDDDemoActionEntry>& Out) const override;
    // T006 pictures brief: his R line reads "Something else", as the other people's do.
    virtual FString CycleLabel() const override { return TEXT("Something else"); }

    UDDQuestComponent* GetQuest() const { return Quest; }
    const TArray<FDDDemoMessage>& GetMessages() const { return Messages; }
    // T006 talk: a line from a talker in town goes into this figure's feed.
    void PostTalk(const FString& Speaker, const FString& Text) { AddMessage(Speaker, Text); }

    // Exposed for the test harness (Python). Each one calls the same function the key press calls.
    UFUNCTION(BlueprintCallable, Category="Town")
    void PressInteract(bool bAlt);

    UFUNCTION(BlueprintPure, Category="Town")
    FString PromptText() const { return GetPrompt(); }

    UFUNCTION(BlueprintPure, Category="Town")
    FString QuestStateText() const;

    UFUNCTION(BlueprintPure, Category="Town")
    FString LastMessageText() const;

private:
    void AddMessage(const FString& Speaker, const FString& Text);
    void AddQuestStep(const FDDQuestStep& Step);
    // T006 talk: the next line of his dialogue (npc_dialogue.json, mysterious_figure) when his task is over.
    void SayFromDialogue();
    // T008 errands (slay, rough): the errand turn after the ore lift. Rules live in the store (DDGameStore_Errand.cpp).
    void PressErrand(UDDGameStore* Store, const FString& Id, bool bAlt);
    int32 ErrandPhaseHere() const;
    // T008: the ore lift's core quest key for the active character's current round.
    FString OreKeyHere() const;
    int32 TalkCursor = 0;

    UPROPERTY(VisibleAnywhere)
    TObjectPtr<UDDQuestComponent> Quest;

    TArray<FDDDemoMessage> Messages;
    // T008: the round key whose offer the player has already heard (each round's ore lift gets its own offer).
    FString OfferHeardKey;
    static constexpr const TCHAR* Hero = TEXT("hero");
};
