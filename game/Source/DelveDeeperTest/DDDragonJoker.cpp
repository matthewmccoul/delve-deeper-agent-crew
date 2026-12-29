// T009 dragon: a dragon in town that tells knock-knock jokes (one line per E press) and breathes fire after the punchline.
#include "DDDragonJoker.h"

#include "Animation/AnimSequence.h"
#include "Components/SkeletalMeshComponent.h"
#include "DDDemoDirector.h"
#include "DDGameStore.h"
#include "DDGameTypes.h"
#include "DDMapLibrary.h"
#include "DDTownFigure.h"
#include "Dom/JsonObject.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "TimerManager.h"

namespace
{
    // T009 dragon: the setup without its trailing . ! ? , and spaces (the "<setup> who?" line).
    FString StripTail(const FString& Setup)
    {
        FString Out = Setup;
        while (Out.Len() > 0)
        {
            const TCHAR C = Out[Out.Len() - 1];
            if (C == TEXT('.') || C == TEXT('!') || C == TEXT('?') || C == TEXT(',') || C == TEXT(' '))
            {
                Out.LeftChopInline(1);
            }
            else
            {
                break;
            }
        }
        return Out;
    }
}

ADDDragonJoker::ADDDragonJoker()
{
    DisplayName = TEXT("Dragon");
}

bool ADDDragonJoker::Configure(USkeletalMeshComponent* InFigure, UAnimSequence* InIdle, UAnimSequence* InFire)
{
    Figure = InFigure;
    Idle = InIdle;
    Fire = InFire;
    Jokes.Reset();
    DragonName = TEXT("Dragon");
    Step = 0;
    JokeIndex = -1;

    FString Text;
    FString Error;
    if (!UDDMapLibrary::ReadDataFile(TEXT("npc_dialogue.json"), Text, Error))
    {
        UE_LOG(LogTemp, Error, TEXT("T009 dragon: cannot read npc_dialogue.json: %s"), *Error);
        return false;
    }

    TSharedPtr<FJsonObject> Root;
    TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(Text);
    if (!FJsonSerializer::Deserialize(Reader, Root) || !Root.IsValid())
    {
        UE_LOG(LogTemp, Error, TEXT("T009 dragon: npc_dialogue.json is not valid JSON"));
        return false;
    }

    const TArray<TSharedPtr<FJsonValue>>* Npcs = nullptr;
    if (!Root->TryGetArrayField(TEXT("npcs"), Npcs))
    {
        UE_LOG(LogTemp, Error, TEXT("T009 dragon: npc_dialogue.json has no npcs array"));
        return false;
    }

    for (const TSharedPtr<FJsonValue>& NpcValue : *Npcs)
    {
        const TSharedPtr<FJsonObject> Npc = NpcValue.IsValid() ? NpcValue->AsObject() : nullptr;
        if (!Npc.IsValid())
        {
            continue;
        }
        FString NpcId;
        if (!Npc->TryGetStringField(TEXT("id"), NpcId) || NpcId != TEXT("dragon"))
        {
            continue;
        }

        FString Name;
        if (Npc->TryGetStringField(TEXT("name"), Name) && !Name.IsEmpty())
        {
            DragonName = Name;
        }

        const TArray<TSharedPtr<FJsonValue>>* JokeList = nullptr;
        if (Npc->TryGetArrayField(TEXT("jokes"), JokeList))
        {
            for (const TSharedPtr<FJsonValue>& JokeValue : *JokeList)
            {
                const TSharedPtr<FJsonObject> Joke = JokeValue.IsValid() ? JokeValue->AsObject() : nullptr;
                if (!Joke.IsValid())
                {
                    continue;
                }
                FString Setup;
                FString Punchline;
                Joke->TryGetStringField(TEXT("setup"), Setup);
                Joke->TryGetStringField(TEXT("punchline"), Punchline);
                if (!Setup.IsEmpty() && !Punchline.IsEmpty())
                {
                    Jokes.Add(TPair<FString, FString>(Setup, Punchline));
                }
            }
        }
        break;
    }

    DisplayName = DragonName;
    if (Jokes.Num() == 0)
    {
        UE_LOG(LogTemp, Error, TEXT("T009 dragon: no jokes for the dragon in npc_dialogue.json"));
        return false;
    }
    return true;
}

void ADDDragonJoker::Interact(bool bAlt)
{
    // T009 dragon: one step per press; bAlt is ignored.
    if (Jokes.Num() == 0)
    {
        return;
    }

    switch (Step)
    {
    case 0:
    {
        // A new joke, never the same one as last time when there are two or more.
        int32 Next = FMath::RandRange(0, Jokes.Num() - 1);
        if (Jokes.Num() >= 2)
        {
            while (Next == JokeIndex)
            {
                Next = FMath::RandRange(0, Jokes.Num() - 1);
            }
        }
        JokeIndex = Next;
        SayLine(DragonName, TEXT("Knock knock!"));
        Step = 1;
        break;
    }
    case 1:
        SayLine(HeroName(), TEXT("Who's there?"));
        Step = 2;
        break;
    case 2:
        SayLine(DragonName, Jokes[JokeIndex].Key);
        Step = 3;
        break;
    case 3:
        SayLine(HeroName(), StripTail(Jokes[JokeIndex].Key) + TEXT(" who?"));
        Step = 4;
        break;
    default:
    {
        // T009 dragon: the punchline; the fire follows 2 s later, even if the player walks away (timers belong to this actor).
        SayLine(DragonName, Jokes[JokeIndex].Value);
        Step = 0;
        StartFire(); // the FireBreath clip holds the 2 s wait itself (the flame comes at 2.0 s into the clip)
        break;
    }
    }
}

FString ADDDragonJoker::GetPrompt() const
{
    // T009 dragon: the E prompt names the dragon at the start of a joke.
    if (Step == 0)
    {
        return FString::Printf(TEXT("E  Talk to %s"), *DragonName);
    }
    return TEXT("E  Go on");
}

void ADDDragonJoker::SayLine(const FString& Speaker, const FString& Text)
{
    LastSpeaker = Speaker;
    LastSaid = Text;
    Post(Speaker, Text);
}

void ADDDragonJoker::Post(const FString& Speaker, const FString& Text) const
{
    UWorld* World = GetWorld();
    if (!World)
    {
        return;
    }
    // Same feed as ADDTalker: the director's in the dungeon, the town figure's in town.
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

FString ADDDragonJoker::HeroName() const
{
    UWorld* World = GetWorld();
    if (World)
    {
        if (UDDGameStore* Store = UDDGameStore::Get(World))
        {
            FDDCharacter Hero;
            if (Store->GetCharacter(Store->GetActiveCharacterId(), Hero) && !Hero.Name.IsEmpty())
            {
                return Hero.Name;
            }
        }
    }
    return TEXT("You");
}

void ADDDragonJoker::StartFire()
{
    // T009 dragon: the fire clip plays once; BackToIdle is queued for its length.
    USkeletalMeshComponent* SkelMesh = Figure.Get();
    if (!SkelMesh || !Fire)
    {
        UE_LOG(LogTemp, Warning, TEXT("T009 dragon: no figure or FireBreath clip, fire skipped"));
        return;
    }
    SkelMesh->PlayAnimation(Fire, false);
    ++FireCount;
    GetWorldTimerManager().SetTimer(IdleTimer, this, &ADDDragonJoker::BackToIdle, FMath::Max(Fire->GetPlayLength(), 0.05f), false);
}

void ADDDragonJoker::BackToIdle()
{
    // T009 dragon: back to the looping Idle clip after the fire.
    USkeletalMeshComponent* SkelMesh = Figure.Get();
    if (!SkelMesh || !Idle)
    {
        UE_LOG(LogTemp, Warning, TEXT("T009 dragon: no figure or Idle clip, back to idle skipped"));
        return;
    }
    SkelMesh->PlayAnimation(Idle, true);
}
