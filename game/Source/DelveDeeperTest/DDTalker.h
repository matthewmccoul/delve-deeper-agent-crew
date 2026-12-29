// T006 talk: a person in the world who says the lines of npc_dialogue.json.
#pragma once

#include "CoreMinimal.h"
#include "DDDemoInteractable.h"
#include "DDTalker.generated.h"

// One talk subject of a person (one entry of "subjects" in npc_dialogue.json).
struct FDDTalkSubject
{
    FString Label;
    bool bRandom = false;
    TArray<FString> Lines;
    FString Unfinished;
    // Town action after the line is shown: shop_open, inn_rest, healer_revive, healer_heal, hall_create; empty for none.
    FString Action;
};

// One person (one entry of "npcs" in npc_dialogue.json).
struct FDDTalkNpc
{
    FString Id;
    FString Name;
    TArray<FDDTalkSubject> Subjects;
};

namespace DDTalk
{
    // Finds a person by id in Content/Data/npc_dialogue.json (parsed once).
    bool FindNpc(const FString& Id, FDDTalkNpc& Out);
}

// T008 pick list: one row of the list shown after "Give a gift" or "Offer a trade".
// Item = the pack item; bGold = the "Gold (N)" row of a gift (Gold = what the group's bar asks); bBack = "Back".
struct FDDPickEntry
{
    FName Item = NAME_None;
    bool bGold = false;
    bool bBack = false;
    int32 Gold = 0;
};

// Talker: stands on a figure (attached to it, so it follows) and says the next line of the chosen subject.
UCLASS()
class ADDTalker : public ADDDemoInteractable
{
    GENERATED_BODY()

public:
    ADDTalker();

    // Loads the person by id. StartLine picks where the lines begin (bandits start at different lines).
    // Returns false if the id is not in the dialogue file.
    bool Configure(const FString& InNpcId, int32 StartLine);

    // T008 talk with an ordinary creature (sloppy first cut): the five talk choices are the subjects.
    // Group is the monster group id (DDTalk::GroupOf). The talker shows nothing while the group is hostile (stage 0).
    void ConfigureMonster(FName Group, const FString& Name);

    virtual FString GetPrompt() const override;
    virtual void Interact(bool bAlt) override;
    virtual void GetActions(TArray<FDDDemoActionEntry>& Out) const override;
    // T006 point 6: a person's R line reads "Something else".
    virtual FString CycleLabel() const override { return TEXT("Something else"); }
    // T008 talk in a fight: a monster talker is looked at through the middle of its creature's body, not the floor under it (PROPOSAL aim choice).
    virtual bool GetOwnAimPoint(FVector& OutAim) const override;

    // T006 tests: the person's id, what this talker last said, its note (empty when the subject is finished), and how often it spoke.
    UFUNCTION(BlueprintPure)
    FString GetNpcId() const { return NpcId; }
    UFUNCTION(BlueprintPure)
    FString GetLastSaid() const { return LastSaid; }
    UFUNCTION(BlueprintPure)
    FString GetLastNote() const { return LastNote; }
    UFUNCTION(BlueprintPure)
    int32 GetSaidCount() const { return SaidCount; }

private:
    void Post(const FString& Speaker, const FString& Text) const;
    // Fills {revive_cost} and {day} in a line from the rules and the game store.
    FString Fill(const FString& Text) const;
    // Runs the town action of a subject (after its line is shown).
    void RunTownAction(const FString& Action);
    // Monster talk: runs one of the six choices (Index = EDDTalkChoice) through the store's rules and says the result.
    // A gift or trade with no pick yet opens the pick list. PickItem / PickGold carry the pick (none or 0 for no pick).
    void MonsterTalk(int32 Index, FName PickItem = NAME_None, int32 PickGold = 0);
    // T008 pick list: shows the pack items (and Gold (N) for a gift) in place of the six subjects; Back is last.
    void ShowPick(int32 Choice);
    // Runs the pick row Index (Back closes the list; Gold with too short a purse is refused and the list stays open).
    void PickDo(int32 Index);
    // Puts the six monster subjects back (ends any open pick list).
    void ShowMonsterSubjects();
    bool bMonster = false;
    FName MonsterGroup = NAME_None;
    // T008 pick list: the choice being picked for (-1 when no list is open) and the rows of the open list.
    int32 PickChoice = -1;
    TArray<FDDPickEntry> Picks;
    // While the healer revives a body, the store's answers are said under the healer's name.
    UFUNCTION()
    void OnHealerMessage(FString Line);
    FString NpcId;
    FString NpcName;
    TArray<FDDTalkSubject> Subjects;
    TArray<int32> Cursors;
    TArray<int32> LastRandom;
    FString LastSaid;
    FString LastNote;
    int32 SaidCount = 0;
};
