// T006 town talk. The dungeon Director's Figure logic, moved here unchanged: same quest component, same calls, same
// node ("sewer_grate"), same prompts and same message lines. The Director keeps its own Figure code, but no Figure
// interactable is spawned in the dungeon any more, so this is the only press-E spot for the figure.
#include "DDTownFigure.h"

#include "DDQuestComponent.h"
#include "DDTalker.h"
#include "DDGameStore.h"    // T008 errands and the day and stage the figure uses
#include "DDMapLibrary.h"   // ReadDataFile for watcher_lines.json (the figure's errand lines)
#include "DDRules.h"        // FindItem: the item's display name for the bring errand's lines
#include "Dom/JsonObject.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

ADDTownFigure::ADDTownFigure()
{
    Quest = CreateDefaultSubobject<UDDQuestComponent>(TEXT("Quest"));
    Kind = EDDDemoKind::Figure;
    DisplayName = TEXT("Mysterious Figure");
}

void ADDTownFigure::AddMessage(const FString& Speaker, const FString& Text)
{
    if (Text.IsEmpty())
    {
        return;
    }
    Messages.Add({Speaker, Text});
    while (Messages.Num() > 7)
    {
        Messages.RemoveAt(0);
    }
    UE_LOG(LogTemp, Display, TEXT("[Demo] %s: %s"), *Speaker, *Text);
}

void ADDTownFigure::AddQuestStep(const FDDQuestStep& Step)
{
    for (const FDDQuestLine& Line : Step.Lines)
    {
        FString Speaker = Line.Kind;
        if (Line.Kind == TEXT("figure"))
        {
            Speaker = TEXT("Figure");
        }
        else if (Line.Kind == TEXT("log"))
        {
            Speaker = TEXT("Log");
        }
        else if (Line.Kind == TEXT("narration"))
        {
            Speaker = TEXT("");
        }
        AddMessage(Speaker, Line.Text);
    }
    if (Step.Lines.Num() == 0 && (!Step.bOk || Step.bRefused))
    {
        AddMessage(TEXT("Quest"), FString::Printf(TEXT("(%s %s)"), *Step.Code, *Step.Detail));
    }
}

void ADDTownFigure::GetActions(TArray<FDDDemoActionEntry>& Out) const
{
    Out.Reset();
    const FString State = Quest->GetRecord(OreKeyHere()).State;
    if ((State == TEXT("not_offered") && OfferHeardKey == OreKeyHere()) || State == TEXT("declined"))
    {
        FDDDemoActionEntry Accept;
        Accept.Action = EDDDemoAction::Use;
        Accept.Label = TEXT("Accept the task");
        Out.Add(Accept);
        FDDDemoActionEntry Decline;
        Decline.Action = EDDDemoAction::Alt;
        Decline.Label = TEXT("Decline");
        Out.Add(Decline);
    }
    else if (State == TEXT("completed"))
    {
        // T008 errands: the slay errand's accept and decline, then its report.
        const int32 Phase = ErrandPhaseHere();
        if (Phase == 1)
        {
            FDDDemoActionEntry Accept;
            Accept.Action = EDDDemoAction::Use;
            Accept.Label = TEXT("Accept the task");
            Out.Add(Accept);
            FDDDemoActionEntry Decline;
            Decline.Action = EDDDemoAction::Alt;
            Decline.Label = TEXT("Decline");
            Out.Add(Decline);
        }
        else if (Phase == 2)
        {
            FDDDemoActionEntry Report;
            Report.Action = EDDDemoAction::Use;
            // T008: a bring errand is handed in; a slay errand is reported.
            UDDGameStore* Store = UDDGameStore::Get(GetWorld());
            const bool bBring = Store && Store->ErrandBringItem(Store->GetActiveCharacterId()) != NAME_None;
            Report.Label = bBring ? TEXT("Hand over the item") : TEXT("Report the kill");
            Out.Add(Report);
        }
    }
}

FString ADDTownFigure::GetPrompt() const
{
    // T006 point 3: the action list builds the prompt when it has entries; the lines below are the fallback.
    const FString ListPrompt = BuildActionPrompt();
    if (!ListPrompt.IsEmpty())
    {
        return ListPrompt;
    }
    const FString State = Quest->GetRecord(OreKeyHere()).State;
    if ((State == TEXT("not_offered") && OfferHeardKey == OreKeyHere()) || State == TEXT("declined"))
    {
        return TEXT("E  Accept the task      Q  Decline");
    }
    if (State == TEXT("completed"))
    {
        const int32 Phase = ErrandPhaseHere();
        if (Phase == 1)
        {
            return TEXT("E  Accept the task      Q  Decline");
        }
        if (Phase == 2)
        {
            // T008: a bring errand is handed in; a slay errand is reported.
            UDDGameStore* Store = UDDGameStore::Get(GetWorld());
            const bool bBring = Store && Store->ErrandBringItem(Store->GetActiveCharacterId()) != NAME_None;
            return bBring ? TEXT("E  Hand over the item") : TEXT("E  Report the kill");
        }
    }
    if (State.StartsWith(TEXT("observed")))
    {
        return TEXT("E  Report what you saw");
    }
    return TEXT("E  Talk to the figure");
}

void ADDTownFigure::Interact(bool bAlt)
{
    // T008 bug fix: the stage is the figure's score band and the day is the store's day, not a literal 0 or a line count.
    UDDGameStore* Store = UDDGameStore::Get(GetWorld());
    const FString CharacterId = Store ? Store->GetActiveCharacterId() : FString();
    const int32 Stage = Store ? Store->FigureStage(CharacterId) : 0;
    const int32 Today = Store ? Store->CurrentDay() : 1;
    const FString State = Quest->GetRecord(OreKeyHere()).State;
    // T008 migration: a save from before the round key and errand kinds had a finished ore lift on the plain key.
    // It moves the turn to the slay errands, which wait for a later day (ErrandMigrateOreLift sets the ready day to today).
    if (Store && Store->ErrandKind(CharacterId) == 2 && Quest->GetRecord(OreKeyHere()).State == TEXT("completed"))
    {
        Store->ErrandMigrateOreLift(CharacterId);
    }
    // T008: a later round's ore lift is offered only on a later day than the bring report. Until then the figure talks as usual.
    if (State == TEXT("not_offered") && Store && !Store->ErrandMayOfferOreLift(CharacterId))
    {
        SayFromDialogue();
        return;
    }
    if (State == TEXT("not_offered") && OfferHeardKey != OreKeyHere())
    {
        AddQuestStep(Quest->Offer(OreKeyHere(),Stage, Today));
        OfferHeardKey = OreKeyHere();
    }
    else if (State == TEXT("not_offered") || State == TEXT("declined"))
    {
        AddQuestStep(bAlt ? Quest->Decline(OreKeyHere(),Stage, Today) : Quest->Accept(OreKeyHere(),Stage, Today));
    }
    else if (State == TEXT("completed") && Store)
    {
        // T008 errands: after the ore lift, the figure gives the slay errands in turn.
        PressErrand(Store, CharacterId, bAlt);
    }
    else if (!bAlt)
    {
        // T006 talk: with no task to act on (the task is over), he says his lines from npc_dialogue.json.
        const bool bTaskActive = State == TEXT("active") || State.StartsWith(TEXT("observed"));
        if (!bTaskActive)
        {
            SayFromDialogue();
            return;
        }
        AddQuestStep(Quest->Report(OreKeyHere(),TEXT("sewer_grate"), Stage, Today, FMath::FRand() * 0.999f));
        // T008: the ore lift is done; the next offer waits for a later day than this one.
        if (Store && Quest->GetRecord(OreKeyHere()).State == TEXT("completed"))
        {
            Store->ErrandNoteOreLift(CharacterId);
        }
    }
}

// T008 errands (rough, but the rule runs). The figure's errand lines come from watcher_lines.json, read when they are said.
// Names are not typed in here: creature names come from words.json (monsters.<id>.name), item names from FDDRules::FindItem,
// and the place name from the floor map node where dungeon_layout.json puts the monster.
namespace
{
    bool LoadFigureObject(TSharedPtr<FJsonObject>& OutFigure)
    {
        FString Text;
        FString Error;
        if (!UDDMapLibrary::ReadDataFile(TEXT("watcher_lines.json"), Text, Error))
        {
            return false;
        }
        TSharedPtr<FJsonObject> Root;
        TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(Text);
        if (!FJsonSerializer::Deserialize(Reader, Root) || !Root.IsValid())
        {
            return false;
        }
        const TSharedPtr<FJsonObject>* Figure = nullptr;
        if (!Root->TryGetObjectField(TEXT("mysterious_figure"), Figure) || !Figure || !Figure->IsValid())
        {
            return false;
        }
        OutFigure = *Figure;
        return true;
    }

    // Even rounds use the a-line, odd rounds the b-line.
    TSharedPtr<FJsonObject> ErrandEntry(const TSharedPtr<FJsonObject>& Figure, int32 Round)
    {
        const FString WantId = (Round % 2 == 0) ? TEXT("fig_slay_creature_a") : TEXT("fig_slay_creature_b");
        const TArray<TSharedPtr<FJsonValue>>* Errands = nullptr;
        if (!Figure->TryGetArrayField(TEXT("errands"), Errands) || !Errands)
        {
            return nullptr;
        }
        for (const TSharedPtr<FJsonValue>& Value : *Errands)
        {
            const TSharedPtr<FJsonObject> Obj = Value.IsValid() ? Value->AsObject() : nullptr;
            FString Id;
            if (Obj.IsValid() && Obj->TryGetStringField(TEXT("errand_id"), Id) && Id == WantId)
            {
                return Obj;
            }
        }
        return nullptr;
    }

    // The bring errand's entry is looked up by its id, whatever the round.
    TSharedPtr<FJsonObject> EntryById(const TSharedPtr<FJsonObject>& Figure, const TCHAR* WantId)
    {
        const TArray<TSharedPtr<FJsonValue>>* Errands = nullptr;
        if (!Figure->TryGetArrayField(TEXT("errands"), Errands) || !Errands)
        {
            return nullptr;
        }
        for (const TSharedPtr<FJsonValue>& Value : *Errands)
        {
            const TSharedPtr<FJsonObject> Obj = Value.IsValid() ? Value->AsObject() : nullptr;
            FString Id;
            if (Obj.IsValid() && Obj->TryGetStringField(TEXT("errand_id"), Id) && Id == WantId)
            {
                return Obj;
            }
        }
        return nullptr;
    }

    // The item's designers' name (words.json wins for display); empty when there is no item.
    FString ItemNameOfHere(FName ItemId)
    {
        if (ItemId.IsNone())
        {
            return FString();
        }
        const FDDItem* Item = FDDRules::Get().FindItem(ItemId);
        return Item ? Item->Name : ItemId.ToString();
    }

    FString StrField(const TSharedPtr<FJsonObject>& Obj, const TCHAR* Field)
    {
        FString Out;
        if (Obj.IsValid())
        {
            Obj->TryGetStringField(Field, Out);
        }
        return Out;
    }

    FString OfferLine(const TSharedPtr<FJsonObject>& Entry, bool bWarm)
    {
        const TSharedPtr<FJsonObject>* Offer = nullptr;
        if (!Entry.IsValid() || !Entry->TryGetObjectField(TEXT("offer"), Offer) || !Offer || !Offer->IsValid())
        {
            return FString();
        }
        return StrField(*Offer, bWarm ? TEXT("warm") : TEXT("cold"));
    }

    FString RandomLine(const TSharedPtr<FJsonObject>& Figure, const TCHAR* Field)
    {
        const TArray<TSharedPtr<FJsonValue>>* Lines = nullptr;
        if (!Figure->TryGetArrayField(Field, Lines) || !Lines || Lines->Num() == 0)
        {
            return FString();
        }
        const TSharedPtr<FJsonValue>& Value = (*Lines)[FMath::RandRange(0, Lines->Num() - 1)];
        FString Out;
        if (Value.IsValid())
        {
            Value->TryGetString(Out);
        }
        return Out;
    }

    FString RewardLine(const TSharedPtr<FJsonObject>& Figure, const TCHAR* Key)
    {
        const TSharedPtr<FJsonObject>* Rewards = nullptr;
        if (!Figure->TryGetObjectField(TEXT("reward_lines"), Rewards) || !Rewards || !Rewards->IsValid())
        {
            return FString();
        }
        return StrField(*Rewards, Key);
    }

    // T008 words from data: the monster's display name comes from words.json ("monsters.<id>.name").
    FString CreatureName(FName Target)
    {
        return FDDRules::Get().Word(FName(*FString::Printf(TEXT("monsters.%s.name"), *Target.ToString())));
    }

    // T008 words from data: the room where a monster of this kind is placed. dungeon_layout.json gives the
    // figure-kind piece's "node"; floor1_map_16.json gives that node's "name". Falls back to "mine".
    FString PlaceNameFor(FName Monster)
    {
        FString Text;
        FString Error;
        if (!UDDMapLibrary::ReadDataFile(TEXT("dungeon_layout.json"), Text, Error))
        {
            return TEXT("mine");
        }
        TSharedPtr<FJsonObject> Layout;
        TSharedRef<TJsonReader<>> LayoutReader = TJsonReaderFactory<>::Create(Text);
        if (!FJsonSerializer::Deserialize(LayoutReader, Layout) || !Layout.IsValid())
        {
            return TEXT("mine");
        }
        const TArray<TSharedPtr<FJsonValue>>* Pieces = nullptr;
        if (!Layout->TryGetArrayField(TEXT("pieces"), Pieces) || !Pieces)
        {
            return TEXT("mine");
        }
        FString NodeId;
        for (const TSharedPtr<FJsonValue>& Value : *Pieces)
        {
            const TSharedPtr<FJsonObject>* Obj = nullptr;
            FString Model;
            FString Kind;
            if (Value.IsValid() && Value->TryGetObject(Obj) && Obj && Obj->IsValid()
                && (*Obj)->TryGetStringField(TEXT("model"), Model) && Model == Monster.ToString()
                && (*Obj)->TryGetStringField(TEXT("kind"), Kind) && Kind == TEXT("figure")
                && (*Obj)->TryGetStringField(TEXT("node"), NodeId))
            {
                break;
            }
            NodeId.Reset();
        }
        if (NodeId.IsEmpty())
        {
            return TEXT("mine");
        }
        if (!UDDMapLibrary::ReadDataFile(TEXT("floor1_map_16.json"), Text, Error))
        {
            return TEXT("mine");
        }
        TSharedPtr<FJsonObject> Floor;
        TSharedRef<TJsonReader<>> FloorReader = TJsonReaderFactory<>::Create(Text);
        if (!FJsonSerializer::Deserialize(FloorReader, Floor) || !Floor.IsValid())
        {
            return TEXT("mine");
        }
        const TArray<TSharedPtr<FJsonValue>>* Nodes = nullptr;
        if (Floor->TryGetArrayField(TEXT("nodes"), Nodes) && Nodes)
        {
            for (const TSharedPtr<FJsonValue>& Value : *Nodes)
            {
                const TSharedPtr<FJsonObject>* NodeObj = nullptr;
                FString Id;
                FString Name;
                if (Value.IsValid() && Value->TryGetObject(NodeObj) && NodeObj && NodeObj->IsValid()
                    && (*NodeObj)->TryGetStringField(TEXT("id"), Id) && Id == NodeId
                    && (*NodeObj)->TryGetStringField(TEXT("name"), Name) && !Name.IsEmpty())
                {
                    return Name;
                }
            }
        }
        return TEXT("mine");
    }

    FString FillBlanks(FString Text, const FString& Creature, const FString& Item, const FString& Place)
    {
        Text.ReplaceInline(TEXT("{creature}"), *Creature);
        Text.ReplaceInline(TEXT("{node_name}"), *Place);
        Text.ReplaceInline(TEXT("{reward_item}"), *Item);
        Text.ReplaceInline(TEXT("{item}"), *Item);
        return Text;
    }
}

void ADDTownFigure::PressErrand(UDDGameStore* Store, const FString& CharacterId, bool bAlt)
{
    TSharedPtr<FJsonObject> Figure;
    if (!LoadFigureObject(Figure))
    {
        return;
    }
    const int32 Round = Store->ErrandRound(CharacterId);
    const int32 Phase = Store->ErrandPhase(CharacterId);
    const int32 Stage = Store->FigureStage(CharacterId);
    const FName BringItem = Store->ErrandBringItem(CharacterId);
    const bool bBring = BringItem != NAME_None;
    const FName ErrandMonster = Store->ErrandTarget(CharacterId);
    const FString Creature = CreatureName(ErrandMonster);
    const FString Place = PlaceNameFor(ErrandMonster);
    const FString ItemName = ItemNameOfHere(BringItem);
    const TSharedPtr<FJsonObject> Entry = bBring ? EntryById(Figure, TEXT("fig_bring_item_b")) : ErrandEntry(Figure, Round);

    // The ten-day withdrawal is decided on the daily update; here the figure only says it once.
    if (Store->ErrandTakeWithdrawNotice(CharacterId))
    {
        AddMessage(TEXT("Figure"), StrField(Figure, TEXT("withdrawn")));
        return;
    }
    if (!Entry.IsValid())
    {
        return;
    }

    if (Phase == 2)
    {
        // Report the kill.
        if (bAlt)
        {
            return;
        }
        if (bBring)
        {
            // Bring: only a spare copy in the bag is taken; an equipped or torch-held one is refused.
            const int32 Status = Store->ErrandBringStatus(CharacterId);
            if (Status == 2)
            {
                AddMessage(TEXT("Figure"), StrField(Figure, TEXT("bring_equipped_only")));
                return;
            }
            if (Status == 0)
            {
                AddMessage(TEXT("Figure"), FillBlanks(StrField(Entry, TEXT("not_done_yet")), Creature, ItemName, Place));
                return;
            }
            AddMessage(TEXT("Figure"), FillBlanks(StrField(Figure, TEXT("handover")), Creature, ItemName, Place));
        }
        FName Item = NAME_None;
        if (Store->ErrandReport(CharacterId, Item))
        {
            AddMessage(TEXT("Figure"), FillBlanks(StrField(Entry, TEXT("done")), Creature, ItemName, Place));
            if (!Item.IsNone())
            {
                AddMessage(TEXT("Figure"), FillBlanks(RewardLine(Figure, TEXT("item")), Creature, ItemNameOfHere(Item), Place));
            }
            else
            {
                AddMessage(TEXT("Figure"), FillBlanks(RewardLine(Figure, TEXT("none")), Creature, FString(), Place));
            }
        }
        else
        {
            AddMessage(TEXT("Figure"), FillBlanks(StrField(Entry, TEXT("not_done_yet")), Creature, FString(), Place));
        }
        return;
    }

    if (Phase == 1)
    {
        // The errand is on offer: accept it, or decline it (no line for a decline yet).
        if (bAlt)
        {
            Store->ErrandDecline(CharacterId);
            return;
        }
        Store->ErrandAccept(CharacterId);
        AddMessage(TEXT("Figure"), FillBlanks(StrField(Entry, TEXT("accepted_ack")), Creature, ItemName, Place));
        return;
    }

    // Phase 0: no errand out yet. Offer one, unless it is too soon or he is hostile.
    if (bAlt)
    {
        return;
    }
    if (!Store->ErrandMayOffer(CharacterId))
    {
        if (Stage <= -2)
        {
            AddMessage(TEXT("Figure"), RandomLine(Figure, TEXT("hostile_no_offer")));
        }
        else
        {
            AddMessage(TEXT("Figure"), RandomLine(Figure, TEXT("nothing_to_give")));
        }
        return;
    }
    Store->ErrandOffered(CharacterId);
    AddMessage(TEXT("Figure"), FillBlanks(OfferLine(Entry, Stage > 0), Creature, ItemName, Place));
}

// T008: the core quest record key for the active character's ore lift of the current round ("hero" in round 0).
FString ADDTownFigure::OreKeyHere() const
{
    UDDGameStore* Store = UDDGameStore::Get(GetWorld());
    return Store ? Store->ErrandOreLiftKey(Store->GetActiveCharacterId()) : FString(Hero);
}

int32 ADDTownFigure::ErrandPhaseHere() const
{
    UDDGameStore* Store = UDDGameStore::Get(GetWorld());
    return Store ? Store->ErrandPhase(Store->GetActiveCharacterId()) : 0;
}

void ADDTownFigure::SayFromDialogue()
{
    FDDTalkNpc Npc;
    if (!DDTalk::FindNpc(TEXT("mysterious_figure"), Npc) || Npc.Subjects.Num() == 0 || Npc.Subjects[0].Lines.Num() == 0)
    {
        return;
    }
    const TArray<FString>& Lines = Npc.Subjects[0].Lines;
    AddMessage(TEXT("Figure"), Lines[TalkCursor % Lines.Num()]);
    ++TalkCursor;
}

void ADDTownFigure::PressInteract(bool bAlt)
{
    Interact(bAlt);
}

FString ADDTownFigure::QuestStateText() const
{
    return Quest->GetRecord(OreKeyHere()).State;
}

FString ADDTownFigure::LastMessageText() const
{
    return Messages.Num() > 0 ? Messages.Last().Text : FString();
}
