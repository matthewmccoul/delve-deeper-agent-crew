// T006 talk: a person in the world who says the lines of npc_dialogue.json.
#include "DDTalker.h"

#include "DDDemoDirector.h"
#include "DDGameStore.h"
#include "DDGameTypes.h"
#include "DDMapLibrary.h"
#include "DDMenu.h"
#include "DDRules.h"
#include "DDSceneCreature.h"
#include "DDSeer.h"
#include "DDTalk.h"
#include "DDWatchers.h"
#include "DDServiceTown.h"
#include "DDTownFigure.h"

#include "Dom/JsonObject.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace DDTalk
{
    static TArray<FDDTalkNpc> GNpcs;
    static bool GLoaded = false;

    static void Load()
    {
        if (GLoaded)
        {
            return;
        }
        GLoaded = true;

        FString Text;
        FString Error;
        if (!UDDMapLibrary::ReadDataFile(TEXT("npc_dialogue.json"), Text, Error))
        {
            UE_LOG(LogTemp, Error, TEXT("T006 talk: cannot read npc_dialogue.json: %s"), *Error);
            return;
        }

        TSharedPtr<FJsonObject> Root;
        TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(Text);
        if (!FJsonSerializer::Deserialize(Reader, Root) || !Root.IsValid())
        {
            UE_LOG(LogTemp, Error, TEXT("T006 talk: npc_dialogue.json is not valid JSON"));
            return;
        }

        const TArray<TSharedPtr<FJsonValue>>* Npcs = nullptr;
        if (!Root->TryGetArrayField(TEXT("npcs"), Npcs) || !Npcs)
        {
            return;
        }

        for (const TSharedPtr<FJsonValue>& NpcValue : *Npcs)
        {
            const TSharedPtr<FJsonObject>* NpcObj = nullptr;
            if (!NpcValue.IsValid() || !NpcValue->TryGetObject(NpcObj) || !NpcObj || !NpcObj->IsValid())
            {
                continue;
            }

            FDDTalkNpc Npc;
            (*NpcObj)->TryGetStringField(TEXT("id"), Npc.Id);
            (*NpcObj)->TryGetStringField(TEXT("name"), Npc.Name);

            const TArray<TSharedPtr<FJsonValue>>* Subs = nullptr;
            if ((*NpcObj)->TryGetArrayField(TEXT("subjects"), Subs) && Subs)
            {
                for (const TSharedPtr<FJsonValue>& SubValue : *Subs)
                {
                    const TSharedPtr<FJsonObject>* SubObj = nullptr;
                    if (!SubValue.IsValid() || !SubValue->TryGetObject(SubObj) || !SubObj || !SubObj->IsValid())
                    {
                        continue;
                    }

                    // Nobody says another person's line: a subject whose speaker is someone else is skipped.
                    FString Speaker;
                    (*SubObj)->TryGetStringField(TEXT("speaker"), Speaker);
                    if (!Speaker.IsEmpty() && Speaker != Npc.Id)
                    {
                        UE_LOG(LogTemp, Warning, TEXT("T007 talk: subject of %s has speaker %s; skipped"), *Npc.Id, *Speaker);
                        continue;
                    }

                    FDDTalkSubject Subject;
                    (*SubObj)->TryGetStringField(TEXT("label"), Subject.Label);
                    (*SubObj)->TryGetStringField(TEXT("action"), Subject.Action);
                    FString Order;
                    (*SubObj)->TryGetStringField(TEXT("order"), Order);
                    Subject.bRandom = Order.Equals(TEXT("random"), ESearchCase::IgnoreCase);
                    (*SubObj)->TryGetStringField(TEXT("unfinished"), Subject.Unfinished);

                    const TArray<TSharedPtr<FJsonValue>>* Lines = nullptr;
                    if ((*SubObj)->TryGetArrayField(TEXT("lines"), Lines) && Lines)
                    {
                        for (const TSharedPtr<FJsonValue>& LineValue : *Lines)
                        {
                            FString LineText;
                            if (LineValue.IsValid() && LineValue->TryGetString(LineText) && !LineText.IsEmpty())
                            {
                                Subject.Lines.Add(LineText);
                            }
                        }
                    }
                    Npc.Subjects.Add(Subject);
                }
            }
            GNpcs.Add(Npc);
        }
        UE_LOG(LogTemp, Log, TEXT("T006 talk: %d people loaded from npc_dialogue.json"), GNpcs.Num());
    }
}

bool DDTalk::FindNpc(const FString& Id, FDDTalkNpc& Out)
{
    Load();
    for (const FDDTalkNpc& Npc : GNpcs)
    {
        if (Npc.Id == Id)
        {
            Out = Npc;
            return true;
        }
    }
    return false;
}

ADDTalker::ADDTalker()
{
    DisplayName = TEXT("Talk");
}

bool ADDTalker::Configure(const FString& InNpcId, int32 StartLine)
{
    FDDTalkNpc Npc;
    if (!DDTalk::FindNpc(InNpcId, Npc))
    {
        UE_LOG(LogTemp, Error, TEXT("T006 talk: no person %s in npc_dialogue.json"), *InNpcId);
        return false;
    }
    NpcId = Npc.Id;
    NpcName = Npc.Name;
    DisplayName = Npc.Name;
    Subjects = Npc.Subjects;
    Cursors.Init(0, Subjects.Num());
    LastRandom.Init(-1, Subjects.Num());
    for (int32 i = 0; i < Subjects.Num(); ++i)
    {
        if (Subjects[i].Lines.Num() > 0)
        {
            Cursors[i] = FMath::Max(StartLine, 0) % Subjects[i].Lines.Num();
        }
    }
    return Subjects.Num() > 0;
}

void ADDTalker::ConfigureMonster(FName Group, const FString& Name)
{
    bMonster = true;
    MonsterGroup = Group;
    NpcId = Group.ToString();
    NpcName = Name;
    DisplayName = Name;
    ShowMonsterSubjects();
}

void ADDTalker::ShowMonsterSubjects()
{
    // Same order as EDDTalkChoice: AskForPeace, GiveGift, AskDungeon, Buy, AskForLoot, Trade.
    static const TCHAR* Labels[6] = {
        TEXT("Ask for peace"), TEXT("Give a gift"), TEXT("Ask about the dungeon"), TEXT("Buy something"), TEXT("Ask for loot"), TEXT("Offer a trade") };
    PickChoice = -1;
    Picks.Reset();
    Subjects.Reset();
    for (const TCHAR* LabelText : Labels)
    {
        FDDTalkSubject Subject;
        Subject.Label = LabelText;
        Subjects.Add(Subject);
    }
    Cursors.Init(0, Subjects.Num());
    LastRandom.Init(-1, Subjects.Num());
    ActionIndex = 0;
}

// T008 pick list: the pack items of the hero (each kind once), then "Gold (N)" for a gift, then "Back".
void ADDTalker::ShowPick(int32 Choice)
{
    UWorld* World = GetWorld();
    UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;
    if (!Store)
    {
        return;
    }
    const FString Who = Store->GetActiveCharacterId();
    FDDCharacter Hero;
    if (!Store->GetCharacter(Who, Hero))
    {
        return;
    }
    const bool bGift = Choice == static_cast<int32>(EDDTalkChoice::GiveGift);
    TArray<FDDPickEntry> Rows;
    TArray<FName> Seen;
    for (const FDDItemStack& Stack : Hero.Pack)
    {
        if (Stack.IsEmpty() || Seen.Contains(Stack.Id))
        {
            continue;
        }
        Seen.Add(Stack.Id);
        FDDPickEntry Row;
        Row.Item = Stack.Id;
        Rows.Add(Row);
    }
    if (bGift)
    {
        FDDPickEntry Row;
        Row.bGold = true;
        Row.Gold = Store->TalkGiftBar(Who, MonsterGroup);
        Rows.Add(Row);
    }
    if (Rows.Num() == 0)
    {
        Post(NpcName, FDDRules::Get().Word(FName(TEXT("talk.nothing_to_give"))));
        return;
    }
    FDDPickEntry Back;
    Back.bBack = true;
    Rows.Add(Back);

    // The rows become the subjects, so E runs the row shown and R cycles them like the six subjects.
    const FDDRules& Rules = FDDRules::Get();
    Subjects.Reset();
    for (const FDDPickEntry& Row : Rows)
    {
        FDDTalkSubject Subject;
        if (Row.bBack)
        {
            Subject.Label = TEXT("Back");
        }
        else if (Row.bGold)
        {
            Subject.Label = FString::Printf(TEXT("Gold (%d)"), Row.Gold);
        }
        else
        {
            const FDDItem* Item = Rules.FindItem(Row.Item);
            Subject.Label = Item && !Item->Name.IsEmpty() ? Item->Name : Row.Item.ToString();
        }
        Subjects.Add(Subject);
    }
    Picks = Rows;
    PickChoice = Choice;
    Cursors.Init(0, Subjects.Num());
    LastRandom.Init(-1, Subjects.Num());
    ActionIndex = 0;
}

// T008 pick list: runs the row the player picked. Back and a finished choice put the six subjects back.
void ADDTalker::PickDo(int32 Index)
{
    if (PickChoice < 0 || !Picks.IsValidIndex(Index))
    {
        ShowMonsterSubjects();
        return;
    }
    const FDDPickEntry Row = Picks[Index];
    const int32 Choice = PickChoice;
    if (Row.bBack)
    {
        ShowMonsterSubjects();
        return;
    }
    if (Row.bGold)
    {
        UWorld* World = GetWorld();
        UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;
        FDDCharacter Hero;
        if (!Store || !Store->GetCharacter(Store->GetActiveCharacterId(), Hero) || Hero.Gold < Row.Gold)
        {
            Post(NpcName, FDDRules::Get().Word(FName(TEXT("talk.no_gold"))));
            return;
        }
        ShowMonsterSubjects();
        MonsterTalk(Choice, NAME_None, Row.Gold);
        return;
    }
    ShowMonsterSubjects();
    MonsterTalk(Choice, Row.Item, 0);
}

// T008 talk in a fight: the talker has no mesh, so its own aim would be the floor under its creature. A monster talker
// aims at the middle of its creature's posed body instead (the same middle the fight-start tilt uses, sw-fight-view-4),
// so the hero's focus window can take the talker while it hunts.
bool ADDTalker::GetOwnAimPoint(FVector& OutAim) const
{
    const ADDSceneCreature* Me = Cast<ADDSceneCreature>(GetAttachParentActor());
    if (!Me)
    {
        return false;
    }
    const FBox Body = Me->PosedBodyBox();
    if (!Body.IsValid)
    {
        return false;
    }
    OutAim = Body.GetCenter();
    return true;
}

FString ADDTalker::GetPrompt() const
{
    if (bMonster)
    {
        // Talk box opens at every stage, hostile (stage 0) included: the GDD lets the player choose to
        // negotiate with encountered creatures. Each subject's stage need and roll is still enforced by
        // TalkCan in DDTalk.cpp (a stage too low gives its own reason). Dead: nothing to say.
        // T008 (flee-rules.md section 1): a hunting creature can still be talked to; a talk that calms it ends the fight.
        UWorld* World = GetWorld();
        UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;
        const ADDSceneCreature* Me = Cast<ADDSceneCreature>(GetAttachParentActor());
        if (!Store || !Me || Me->IsDead())
        {
            return FString();
        }
    }
    // One "E  <subject>" line; "R  Something else" appears only when there is more than one subject.
    return BuildActionPrompt();
}

void ADDTalker::GetActions(TArray<FDDDemoActionEntry>& Out) const
{
    Out.Reset();
    for (const FDDTalkSubject& Subject : Subjects)
    {
        FDDDemoActionEntry Entry;
        Entry.Action = EDDDemoAction::Use;
        Entry.Label = Subject.Label;
        Out.Add(Entry);
    }
}

void ADDTalker::Interact(bool bAlt)
{
    if (bAlt || Subjects.Num() == 0)
    {
        return;
    }
    const int32 Index = FMath::Clamp(ActionIndex, 0, Subjects.Num() - 1);
    if (bMonster)
    {
        // T008 pick list: while a list is open, E runs the row shown instead of a talk choice.
        if (PickChoice >= 0)
        {
            PickDo(Index);
            return;
        }
        MonsterTalk(Index);
        return;
    }
    const FDDTalkSubject& Subject = Subjects[Index];
    if (Subject.Lines.Num() == 0)
    {
        return;
    }

    int32 LineIndex = 0;
    if (Subject.bRandom)
    {
        // A random line, never the same one twice running.
        const int32 N = Subject.Lines.Num();
        if (N == 1)
        {
            LineIndex = 0;
        }
        else
        {
            LineIndex = FMath::RandRange(0, N - 2);
            if (LineIndex >= LastRandom[Index])
            {
                ++LineIndex;
            }
        }
        LastRandom[Index] = LineIndex;
    }
    else
    {
        LineIndex = Cursors[Index] % Subject.Lines.Num();
        Cursors[Index] = (LineIndex + 1) % Subject.Lines.Num();
    }

    LastSaid = Fill(Subject.Lines[LineIndex]);
    // T008: a rumour asks Hobb's stage with this hero (DDWatchers::HobbRumour). If his stage has nothing
    // to say, the subject's own line above stays.
    if (Subject.Action == TEXT("hobb_rumour"))
    {
        if (UDDGameStore* Store = UDDGameStore::Get(GetWorld()))
        {
            const FString Rumour = Store->HobbStep(EDDHobbStep::Rumour);
            if (!Rumour.IsEmpty())
            {
                LastSaid = Rumour;
            }
        }
    }
    LastNote = Subject.Unfinished;
    const FString Action = Subject.Action;
    ++SaidCount;
    // T006: a bandit who is talking stands still for 6 s after E (the talker is attached to the creature).
    if (ADDSceneCreature* Me = Cast<ADDSceneCreature>(GetAttachParentActor()))
    {
        Me->HoldStill(6.f);
    }
    Post(NpcName, LastSaid);
    if (!LastNote.IsEmpty())
    {
        Post(FString(), LastNote);
    }
    // The line is shown; now the town action of this subject, if it has one.
    // (hobb_rumour was already done above, with the line it said.)
    if (!Action.IsEmpty() && Action != TEXT("hobb_rumour"))
    {
        RunTownAction(Action);
    }
}

FString ADDTalker::Fill(const FString& Text) const
{
    FString Out = Text;
    if (Out.Contains(TEXT("{revive_cost}")))
    {
        const FString Fee = FString::FromInt(FDDRules::Get().Tuning().ReviveFeeGold);
        Out = Out.Replace(TEXT("{revive_cost}"), *Fee);
    }
    if (Out.Contains(TEXT("{day}")))
    {
        // A rest passes one day, so the wake-up day is the next day (PROPOSAL reading of "wake up on day {day}").
        int32 Day = 1;
        if (UWorld* World = GetWorld())
        {
            if (UDDGameStore* Store = UDDGameStore::Get(World))
            {
                Day = Store->GetCurrentGame().Day + 1;
            }
        }
        const FString DayText = FString::FromInt(Day);
        Out = Out.Replace(TEXT("{day}"), *DayText);
    }
    return Out;
}

void ADDTalker::RunTownAction(const FString& Action)
{
    UWorld* World = GetWorld();
    if (!World)
    {
        return;
    }
    if (Action == TEXT("shop_open"))
    {
        DDServiceTown::OpenShop(World);
    }
    else if (Action == TEXT("inn_rest"))
    {
        if (UDDMenu* Menu = UDDMenu::Get(World))
        {
            Menu->Open(TEXT("inn"));
        }
    }
    else if (Action == TEXT("hobb_greet") || Action == TEXT("hobb_coin"))
    {
        // T008 day play: Hobb's deeds (greeted:hobb, gave:coin) are counted only when the talk gets here.
        if (UDDGameStore* Store = UDDGameStore::Get(World))
        {
            const EDDHobbStep Step = Action == TEXT("hobb_coin") ? EDDHobbStep::GiveCoin : EDDHobbStep::Greet;
            const FString Said = Store->HobbStep(Step);
            if (!Said.IsEmpty())
            {
                Post(NpcName, Said);
            }
            else
            {
                UE_LOG(LogTemp, Warning, TEXT("T008 day: %s counted nothing (no gold, or already done today)"), *Action);
            }
        }
    }
    else if (Action == TEXT("healer_revive"))
    {
        // HealBodies reports through the store's OnMessage; listen only while it runs.
        UDDGameStore* Store = UDDGameStore::Get(World);
        if (Store)
        {
            Store->OnMessage.AddDynamic(this, &ADDTalker::OnHealerMessage);
        }
        DDServiceTown::HealBodies(World);
        if (Store)
        {
            Store->OnMessage.RemoveDynamic(this, &ADDTalker::OnHealerMessage);
        }
    }
    else if (Action == TEXT("healer_heal"))
    {
        // T008 paid healing: HealAtHealer posts its result through the store's OnMessage; listen only while it runs.
        UDDGameStore* Store = UDDGameStore::Get(World);
        if (Store)
        {
            Store->OnMessage.AddDynamic(this, &ADDTalker::OnHealerMessage);
        }
        DDServiceTown::HealAtHealer(World);
        if (Store)
        {
            Store->OnMessage.RemoveDynamic(this, &ADDTalker::OnHealerMessage);
        }
    }
    else if (Action == TEXT("hall_create"))
    {
        DDServiceTown::OpenHall(World);
    }
    else if (Action == TEXT("seer_read"))
    {
        // T007: the player chose "Pay for a reading"; Read charges, rolls and returns the line she says.
        UDDGameStore* Store = UDDGameStore::Get(World);
        if (Store)
        {
            const FString Line = DDSeer::Read(World, Store->GetActiveCharacterId());
            if (!Line.IsEmpty())
            {
                Post(NpcName, Line);
            }
        }
    }
    else
    {
        UE_LOG(LogTemp, Warning, TEXT("T007 talk: unknown action %s"), *Action);
    }
}

void ADDTalker::OnHealerMessage(FString Line)
{
    // The healer's answer (revived, body waits, too little gold) is said under the healer's name.
    UWorld* World = GetWorld();
    if (World && !Line.IsEmpty())
    {
        Post(NpcName, Line);
    }
}

// T008 talk-lines: the creatures' own words from monster_lines.json and bandit_trade_lines.json (Data folder).
// A missing file or line falls back to the plain words. Stage-direction asterisks are stripped at load time.
namespace DDTalkLines
{
    static TMap<FString, TSharedPtr<FJsonObject>> GFiles;

    static TSharedPtr<FJsonObject> LoadFile(const FString& FileName)
    {
        if (const TSharedPtr<FJsonObject>* Cached = GFiles.Find(FileName))
        {
            return *Cached;
        }
        TSharedPtr<FJsonObject> Root;
        FString Text;
        FString Error;
        if (!UDDMapLibrary::ReadDataFile(FileName, Text, Error))
        {
            UE_LOG(LogTemp, Warning, TEXT("T008 talk-lines: cannot read %s, plain words used: %s"), *FileName, *Error);
        }
        else
        {
            TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(Text);
            if (!FJsonSerializer::Deserialize(Reader, Root) || !Root.IsValid())
            {
                UE_LOG(LogTemp, Warning, TEXT("T008 talk-lines: %s is not valid JSON, plain words used"), *FileName);
                Root.Reset();
            }
        }
        GFiles.Add(FileName, Root);
        return Root;
    }

    // groups[Group][Section][Key] with the asterisks removed. Empty when there is no such line.
    static FString Find(const TSharedPtr<FJsonObject>& Root, const FString& Group, const TCHAR* Section, const FString& Key)
    {
        const TSharedPtr<FJsonObject>* Groups = nullptr;
        const TSharedPtr<FJsonObject>* GroupObj = nullptr;
        const TSharedPtr<FJsonObject>* SectionObj = nullptr;
        FString Line;
        if (!Root.IsValid()
            || !Root->TryGetObjectField(TEXT("groups"), Groups) || !Groups || !Groups->IsValid()
            || !(*Groups)->TryGetObjectField(Group, GroupObj) || !GroupObj || !GroupObj->IsValid()
            || !(*GroupObj)->TryGetObjectField(Section, SectionObj) || !SectionObj || !SectionObj->IsValid()
            || !(*SectionObj)->TryGetStringField(Key, Line))
        {
            return FString();
        }
        Line.ReplaceInline(TEXT("*"), TEXT(""));
        Line.TrimStartAndEndInline();
        return Line;
    }

    // The line with every blank filled. Empty when the line is missing, or a blank is still open ("{" left over).
    static FString Speak(const TCHAR* Section, const FString& Group, const FString& Key, const TMap<FString, FString>& Blanks)
    {
        FString Line = Find(LoadFile(TEXT("monster_lines.json")), Group, Section, Key);
        if (Line.IsEmpty())
        {
            Line = Find(LoadFile(TEXT("bandit_trade_lines.json")), Group, Section, Key);
        }
        if (Line.IsEmpty())
        {
            return FString();
        }
        for (const TPair<FString, FString>& Pair : Blanks)
        {
            Line.ReplaceInline(*Pair.Key, *Pair.Value);
        }
        if (Line.Contains(TEXT("{")))
        {
            return FString();
        }
        return Line;
    }

    // The creature's words for a refused choice: refuse[Why], then result[LineKind] (a trade the hero cannot pay for).
    static FString Refusal(const FString& Group, FName Why, FName LineKind, const TMap<FString, FString>& Blanks)
    {
        FString Line = Speak(TEXT("refuse"), Group, Why.ToString(), Blanks);
        if (Line.IsEmpty() && !LineKind.IsNone())
        {
            Line = Speak(TEXT("result"), Group, LineKind.ToString(), Blanks);
        }
        return Line;
    }

    static void Put(TMap<FString, FString>& Blanks, const TCHAR* Blank, const FString& Value)
    {
        if (!Value.IsEmpty())
        {
            Blanks.Add(FString(Blank), Value);
        }
    }

    static FString ItemText(FName ItemId)
    {
        if (ItemId.IsNone())
        {
            return FString();
        }
        const FDDItem* Item = FDDRules::Get().FindItem(ItemId);
        return Item ? Item->Name : ItemId.ToString();
    }

    // Fills the blanks the store's result supplies. A blank with no value is left open, so its line is not used.
    static TMap<FString, FString> Blanks(const FString& Creature, const FString& Hero, const FDDTalkResult& Did, FName Gift)
    {
        TMap<FString, FString> Map;
        Put(Map, TEXT("{creature}"), Creature);
        Put(Map, TEXT("{hero}"), Hero);
        const FString Item = ItemText(Did.ItemId);
        Put(Map, TEXT("{item}"), Item);
        Put(Map, TEXT("{loot_item}"), Item.IsEmpty() ? FString(TEXT("its hoard")) : Item);
        if (Did.Gold != 0)
        {
            Put(Map, TEXT("{price}"), FString::FromInt(FMath::Abs(Did.Gold)));
        }
        Put(Map, TEXT("{gift_item}"), ItemText(Gift));
        Put(Map, TEXT("{hint_thing}"), Did.HintName);
        Put(Map, TEXT("{direction}"), Did.HintDirection);
        Put(Map, TEXT("{distance}"), Did.HintDistance);
        Put(Map, TEXT("{given_item}"), ItemText(Did.GivenItemId));
        if (Did.GoldPaid > 0)
        {
            Put(Map, TEXT("{gold_paid}"), FString::FromInt(Did.GoldPaid));
        }
        if (Did.GoldNeed > 0)
        {
            Put(Map, TEXT("{gold_need}"), FString::FromInt(Did.GoldNeed));
        }
        return Map;
    }
}

// T008 talk: one plain line from words.json (talk.*), with its {blanks} filled. Keys in Blanks carry no braces.
static FString TalkWords(const TCHAR* Key, const TMap<FString, FString>& Blanks = TMap<FString, FString>())
{
    return FDDRules::Get().Word(FName(Key), Blanks);
}

// T008 talk: plain English for a choice that cannot happen (the store's Why key). Sloppy on purpose.
static FString TalkReasonText(FName Why, int32 GoldNeed = 0)
{
    const FString Key = Why.ToString();
    if (Key == TEXT("no_hero")) return FDDRules::Get().Word(FName(TEXT("talk.no_hero")));
    if (Key == TEXT("not_in_stage")) return FDDRules::Get().Word(FName(TEXT("talk.not_in_stage")));
    if (Key == TEXT("gift_used")) return FDDRules::Get().Word(FName(TEXT("talk.gift_used")));
    if (Key == TEXT("nothing_to_sell")) return FDDRules::Get().Word(FName(TEXT("talk.nothing_to_sell")));
    if (Key == TEXT("no_gold")) return FDDRules::Get().Word(FName(TEXT("talk.no_gold")));
    if (Key == TEXT("loot_taken")) return FDDRules::Get().Word(FName(TEXT("talk.loot_taken")));
    if (Key == TEXT("closed")) return FDDRules::Get().Word(FName(TEXT("talk.closed")));
    if (Key == TEXT("nothing_to_give")) return FDDRules::Get().Word(FName(TEXT("talk.nothing_to_give")));
    if (Key == TEXT("pack_full")) return FDDRules::Get().Word(FName(TEXT("talk.pack_full")));
    if (Key == TEXT("nothing_to_trade")) return FDDRules::Get().Word(FName(TEXT("talk.nothing_to_trade")));
    if (Key == TEXT("trade_short")) { TMap<FString, FString> Need; Need.Add(TEXT("gold_need"), FString::FromInt(GoldNeed)); return FDDRules::Get().Word(FName(TEXT("talk.trade_short")), Need); }
    if (Key == TEXT("killed_by_you")) return FDDRules::Get().Word(FName(TEXT("talk.killed_by_you")));
    return FDDRules::Get().Word(FName(TEXT("talk.not_now")));
}

// T008 talk-lines: a refused choice. A purse too short for a gift always says the plain sentence.
static FString RefusalSaid(const FString& Group, const FDDTalkResult& Result, const FString& Creature, const FString& Hero, FName Gift)
{
    if (Result.Why == FName(TEXT("no_gold")))
    {
        return FDDRules::Get().Word(FName(TEXT("talk.no_gold")));
    }
    const FString Spoken = DDTalkLines::Refusal(Group, Result.Why, Result.LineKind, DDTalkLines::Blanks(Creature, Hero, Result, Gift));
    return Spoken.IsEmpty() ? TalkReasonText(Result.Why, Result.GoldNeed) : Spoken;
}

void ADDTalker::MonsterTalk(int32 Index, FName PickItem, int32 PickGold)
{
    UWorld* World = GetWorld();
    UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;
    ADDSceneCreature* Me = Cast<ADDSceneCreature>(GetAttachParentActor());
    if (!Store || !Me || Me->IsDead())
    {
        return;
    }
    // T008: hunting no longer refuses the talk (flee-rules.md section 1).

    const FString Who = Store->GetActiveCharacterId();
    const EDDTalkChoice Choice = static_cast<EDDTalkChoice>(FMath::Clamp(Index, 0, 5));
    // T008 (talk-rules.md section 3): a hostile gift works only before the first blow; after a blow, no gifts for that encounter.
    if (Choice == EDDTalkChoice::GiveGift && Me->WasStruck())
    {
        Post(NpcName, FDDRules::Get().Word(FName(TEXT("talk.already_coming"))));
        return;
    }
    const FDDTalkResult Can = Store->TalkCan(Who, MonsterGroup, Choice);
    // T008 talk-lines: the creature's group key (mon_1..3, bandit, bandit_boss) and the hero's name for the lines.
    const FString GroupKey = Me->GetMonsterId().ToString();
    FDDCharacter Hero;
    const FString HeroName = Store->GetCharacter(Who, Hero) ? Hero.Name : FString();
    if (!Can.bPossible)
    {
        Post(NpcName, RefusalSaid(GroupKey, Can, NpcName, HeroName, NAME_None));
        return;
    }

    // T008 pick list: a gift or a trade with nothing picked yet opens the list of what to give or trade.
    const bool bGiftOrTrade = Choice == EDDTalkChoice::GiveGift || Choice == EDDTalkChoice::Trade;
    if (bGiftOrTrade && PickItem.IsNone() && PickGold <= 0)
    {
        ShowPick(static_cast<int32>(Choice));
        return;
    }
    // The pick: a pack item (gift or trade) or gold for a gift. The store checks and takes it.
    const FName Gift = PickItem;

    // The store's rules roll and apply the result (and write the DDEVENT talk log line).
    const FDDTalkResult Did = Store->TalkDo(Who, MonsterGroup, Choice, Gift, PickGold);
    Me->HoldStill(6.f);
    if (!Did.bPossible)
    {
        Post(NpcName, RefusalSaid(GroupKey, Did, NpcName, HeroName, Gift));
        return;
    }

    // T008 liked-gift stop (talk-rules.md section 3): a liked gift given at hostile, before any blow, stops this creature.
    if (Choice == EDDTalkChoice::GiveGift && Did.LineKind == FName(TEXT("gift_liked")) && DDWatchers::BandOf(Did.ScoreBefore) == 0)
    {
        Me->StopForTalk();
        // T008 (flee-rules.md section 1): a liked gift sends only this creature home, through the existing SendHome().
        if (Me->IsHunting())
        {
            Me->SendHome();
        }
    }

    // T008 peace (flee-rules.md section 1): a successful peace sends the creature and its group home, through SendHome().
    // Only hunting creatures are sent, so wandering creatures keep their routes.
    if (Choice == EDDTalkChoice::AskForPeace && Did.bSuccess && World)
    {
        if (Me->IsHunting())
        {
            Me->StopForTalk();
            Me->SendHome();
        }
        for (TActorIterator<ADDSceneCreature> It(World); It; ++It)
        {
            ADDSceneCreature* Other = *It;
            if (!IsValid(Other) || Other == Me || Other->IsDead() || !Other->IsHunting())
            {
                continue;
            }
            if (DDTalk::GroupOf(Other->GetMonsterId()) != MonsterGroup)
            {
                continue;
            }
            Other->StopForTalk();
            Other->SendHome();
        }
    }

    const FString LineKindText = Did.LineKind.ToString();
    // T008: the creature's own words first (monster_lines.json, bandit_trade_lines.json); the plain words below are the fallback.
    FString LineKey = LineKindText;
    if (LineKindText == TEXT("trade") && Did.GoldPaid > 0)
    {
        LineKey = TEXT("trade_plus_gold");
    }
    FString Said = DDTalkLines::Speak(TEXT("result"), GroupKey, LineKey, DDTalkLines::Blanks(NpcName, HeroName, Did, Gift));
    if (!Said.IsEmpty())
    {
        // The creature's own line was found and filled; nothing more to choose.
    }
    else if (!Did.HintId.IsEmpty())
    {
        TMap<FString, FString> Hint;
        Hint.Add(TEXT("hint_thing"), Did.HintName);
        Hint.Add(TEXT("direction"), Did.HintDirection);
        Hint.Add(TEXT("distance"), Did.HintDistance);
        Said = TalkWords(TEXT("talk.hint"), Hint);
    }
    else if (LineKindText.EndsWith(TEXT("_yes")))
    {
        Said = TalkWords(TEXT("talk.agree"));
    }
    else if (LineKindText.EndsWith(TEXT("_no")))
    {
        Said = TalkWords(TEXT("talk.refuse"));
    }
    else if (LineKindText == TEXT("gift_trifle"))
    {
        Said = TalkWords(TEXT("talk.gift_trifle"));
    }
    else if (LineKindText == TEXT("gift_liked"))
    {
        Said = TalkWords(TEXT("talk.gift_liked"));
    }
    else if (LineKindText == TEXT("gift_disliked"))
    {
        Said = TalkWords(TEXT("talk.gift_disliked"));
    }
    else if (LineKindText == TEXT("gift_neutral"))
    {
        Said = TalkWords(TEXT("talk.gift_neutral"));
    }
    else if (LineKindText == TEXT("sell"))
    {
        Said = TalkWords(TEXT("talk.sell"));
    }
    else if (LineKindText == TEXT("trade"))
    {
        // Sloppy trade words; the trade-plus-gold words show when the hero pays gold on top of the item.
        Said = TalkWords(Did.GoldPaid > 0 ? TEXT("talk.trade_plus_gold") : TEXT("talk.trade"));
    }
    else if (LineKindText == TEXT("dungeon_nothing_new"))
    {
        Said = TalkWords(TEXT("talk.dungeon_nothing_new"));
    }
    else if (LineKindText == TEXT("loot"))
    {
        Said = TalkWords(TEXT("talk.loot"));
    }
    else
    {
        Said = TalkWords(TEXT("talk.nothing_more"));
    }
    Post(NpcName, Said);

    // Plain words for what changed. No standing number, no roll, no ids: the player never sees them.
    // Each line is posted on its own, from words.json (talk.*).
    TMap<FString, FString> Ev;
    Ev.Add(TEXT("creature"), NpcName);
    if (Did.ScoreAfter > Did.ScoreBefore)
    {
        Post(FString(), TalkWords(TEXT("talk.likes_better"), Ev));
    }
    else if (Did.ScoreAfter < Did.ScoreBefore)
    {
        Post(FString(), TalkWords(TEXT("talk.likes_less"), Ev));
    }
    const int32 XpGained = static_cast<int32>(Did.Xp);
    if (XpGained != 0)
    {
        TMap<FString, FString> Xp;
        Xp.Add(TEXT("xp"), FString::FromInt(XpGained));
        Post(FString(), TalkWords(TEXT("talk.xp"), Xp));
    }
    // Gold: the hero paid (a gift of gold, or the gold on top of a trade) or got gold (loot).
    if (Did.GoldPaid > 0 || Did.Gold < 0)
    {
        TMap<FString, FString> Paid;
        Paid.Add(TEXT("price"), FString::FromInt(Did.GoldPaid > 0 ? Did.GoldPaid : -Did.Gold));
        Post(FString(), TalkWords(TEXT("talk.paid"), Paid));
    }
    else if (Did.Gold > 0)
    {
        TMap<FString, FString> Got;
        Got.Add(TEXT("price"), FString::FromInt(Did.Gold));
        Post(FString(), TalkWords(TEXT("talk.got_gold"), Got));
    }
    // Items: the hero handed one over (a gift or a trade); the creature handed one over (loot or a trade reward).
    if (!Did.GivenItemId.IsNone())
    {
        TMap<FString, FString> Took;
        Took.Add(TEXT("item"), DDTalkLines::ItemText(Did.GivenItemId));
        Post(FString(), TalkWords(TEXT("talk.took"), Took));
    }
    else if (Choice == EDDTalkChoice::GiveGift && !Gift.IsNone())
    {
        TMap<FString, FString> Took;
        Took.Add(TEXT("item"), DDTalkLines::ItemText(Gift));
        Post(FString(), TalkWords(TEXT("talk.took"), Took));
    }
    // A gift's item is also stored as the result's item; it is not something the hero got back.
    if (!Did.ItemId.IsNone() && Did.ItemId != Gift)
    {
        TMap<FString, FString> Got;
        Got.Add(TEXT("item"), DDTalkLines::ItemText(Did.ItemId));
        Post(FString(), TalkWords(TEXT("talk.got"), Got));
    }
}

void ADDTalker::Post(const FString& Speaker, const FString& Text) const
{
    UWorld* World = GetWorld();
    if (!World)
    {
        return;
    }
    // Same feed the HUD shows: the director's in the dungeon, the town figure's in town.
    for (TActorIterator<ADDDemoDirector> It(World); It; ++It)
    {
        It->PostTalk(Speaker, Text);
        return;
    }
    for (TActorIterator<ADDTownFigure> It(World); It; ++It)
    {
        It->PostTalk(Speaker, Text);
        return;
    }
}
