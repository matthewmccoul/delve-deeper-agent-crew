// T008 ambush: a broken dungeon rest starts a fight with one group of one kind, placed in the hero's room.
// Rules are PROPOSAL values (work/T008/proposal): kind from the hero's area, one creature per hero level (at least 1,
// 3 at most, T008 fights change 4), 4-6 m away.
#include "DDAmbush.h"
#include "DDDemoDirector.h"
#include "DDFloorMapActor.h"
#include "DDGameStore.h"
#include "DDMapLibrary.h"
#include "DDSceneCreature.h"
#include "DDSceneLayout.h"
#include "Dom/JsonObject.h"
#include "EngineUtils.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
    constexpr int32 MaxCreatures = 3;        // "three creatures at most" (Producer rule); also the cap on the level count
    constexpr float MinDistCm = 400.f;       // 4 m (PROPOSAL)
    constexpr float MaxDistCm = 600.f;       // 6 m (PROPOSAL)
    constexpr float MinSpacingCm = 150.f;    // keeps the group apart
    constexpr float BodyRadiusCm = 45.f;     // wall test sphere at body height
    constexpr float NearMinCm = 150.f;       // nearer tier: 1.5 m to 4 m, still in the hero's room (T008 sw-ambush)
    constexpr float NearMaxCm = 400.f;
    constexpr float FarMaxCm = 900.f;        // next-room tier: spots up to 9 m from the hero, no sight needed through a door
    constexpr int32 NextRoomsTried = 4;      // the nearest rooms, by map cell, that are tried in the last tier
    constexpr int32 PlaceTries = 40;
    constexpr float OtherAreaPenalty = 1000.f;   // same-area rooms win over any other area

    // One room of the floor map, as the ambush reads it. Sites are folded into their host room.
    struct FAmbushRoom
    {
        FString Id;
        FString Area;
        FVector2D Cell = FVector2D::ZeroVector;   // grid x, y from the map
        TArray<FString> Kinds;                     // monster models the room holds, e.g. "mon_1"
    };

    // Reads the floor map: the rooms, and for every node the room that holds it (HostOf).
    bool ReadMap(const FString& MapFile, TMap<FString, FAmbushRoom>& Rooms, TMap<FString, FString>& HostOf)
    {
        FString Text;
        FString Error;
        if (!UDDMapLibrary::ReadDataFile(MapFile, Text, Error))
        {
            UE_LOG(LogTemp, Warning, TEXT("[T008 ambush] map unreadable: %s"), *Error);
            return false;
        }
        TSharedPtr<FJsonObject> Root;
        if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root.IsValid())
        {
            return false;
        }
        const TArray<TSharedPtr<FJsonValue>>* Nodes = nullptr;
        if (!Root->TryGetArrayField(TEXT("nodes"), Nodes))
        {
            return false;
        }
        // Pass 1: which node is a room, and which room holds each node.
        for (const TSharedPtr<FJsonValue>& Value : *Nodes)
        {
            const TSharedPtr<FJsonObject> Obj = Value.IsValid() ? Value->AsObject() : nullptr;
            FString Id;
            if (!Obj.IsValid() || !Obj->TryGetStringField(TEXT("id"), Id))
            {
                continue;
            }
            FString Inside;
            Obj->TryGetStringField(TEXT("inside_room"), Inside);
            HostOf.Add(Id, Inside.IsEmpty() ? Id : Inside);
            FString Type;
            if (Inside.IsEmpty() && Obj->TryGetStringField(TEXT("type"), Type) && Type == TEXT("room"))
            {
                FAmbushRoom& Room = Rooms.Add(Id);
                Room.Id = Id;
                Obj->TryGetStringField(TEXT("area"), Room.Area);
                double X = 0.0;
                double Y = 0.0;
                Obj->TryGetNumberField(TEXT("x"), X);
                Obj->TryGetNumberField(TEXT("y"), Y);
                Room.Cell = FVector2D((float)X, (float)Y);
            }
        }
        // Pass 2: the monster kinds in each node's encounters, filed under the host room. Bandits are not monsters
        // and are left out of the ambush.
        for (const TSharedPtr<FJsonValue>& Value : *Nodes)
        {
            const TSharedPtr<FJsonObject> Obj = Value.IsValid() ? Value->AsObject() : nullptr;
            FString Id;
            if (!Obj.IsValid() || !Obj->TryGetStringField(TEXT("id"), Id))
            {
                continue;
            }
            FAmbushRoom* Room = Rooms.Find(HostOf.FindRef(Id));
            const TArray<TSharedPtr<FJsonValue>>* Encounters = nullptr;
            if (!Room || !Obj->TryGetArrayField(TEXT("encounters"), Encounters))
            {
                continue;
            }
            for (const TSharedPtr<FJsonValue>& EncValue : *Encounters)
            {
                const TSharedPtr<FJsonObject> Enc = EncValue.IsValid() ? EncValue->AsObject() : nullptr;
                FString Kind;
                FString MonsterType;
                if (!Enc.IsValid() || !Enc->TryGetStringField(TEXT("kind"), Kind) || Kind != TEXT("monster"))
                {
                    continue;
                }
                if (Enc->TryGetStringField(TEXT("monster_type"), MonsterType))
                {
                    // mon_type_1 is the model mon_1 (dungeon_layout.json uses the same names).
                    Room->Kinds.AddUnique(MonsterType.Replace(TEXT("_type"), TEXT("")));
                }
            }
        }
        return Rooms.Num() > 0;
    }

    // The room that supplies the kind: the hero's own room if it holds one; else the nearest room of the hero's area
    // with one; else the nearest room on the floor with one. Distance is in map grid cells.
    const FAmbushRoom* PickSourceRoom(const TMap<FString, FAmbushRoom>& Rooms, const FAmbushRoom& Hero)
    {
        if (!Hero.Kinds.IsEmpty())
        {
            return &Hero;
        }
        const FAmbushRoom* Best = nullptr;
        float BestScore = 0.f;
        for (const TPair<FString, FAmbushRoom>& Pair : Rooms)
        {
            const FAmbushRoom& Room = Pair.Value;
            if (Room.Kinds.IsEmpty())
            {
                continue;
            }
            const float Score = FVector2D::Distance(Room.Cell, Hero.Cell) + (Room.Area == Hero.Area ? 0.f : OtherAreaPenalty);
            if (!Best || Score < BestScore)
            {
                Best = &Room;
                BestScore = Score;
            }
        }
        return Best;
    }

    // The hero's best held class level (GDD: highest value any held class gives). 1 when the hero cannot be read.
    int32 HeroLevel(UWorld* World)
    {
        UDDGameStore* Store = UDDGameStore::Get(World);
        FDDCharacter Hero;
        if (!Store || !Store->GetCharacter(Store->GetActiveCharacterId(), Hero))
        {
            return 1;
        }
        // GDD: the highest value any held class gives, each at its own level.
        return Store->BestHeldLevel(Hero);
    }

    // Why spots were refused, so a failed ambush says in its log where the room ran out of room.
    struct FSpotStats
    {
        int32 NoFloor = 0;
        int32 NotInRoom = 0;
        int32 NoSight = 0;
        int32 InWallOrProp = 0;
        int32 Crowded = 0;
    };

    // A free spot on a ring MinCm..MaxCm from the hero: on the floor, inside RoomId, not in a wall or prop, in clear
    // sight of the hero when bNeedSight, and apart from the spots already taken. OutFeet is the floor point under the
    // creature's feet.
    bool FindSpot(UWorld* World, const ADDDemoDirector* Director, const TMap<FString, FString>& HostOf,
                  const FString& RoomId, const FVector& HeroLoc, AActor* Hero, const TArray<FVector>& Taken,
                  float MinCm, float MaxCm, bool bNeedSight, FSpotStats& Stats, FVector& OutFeet)
    {
        FCollisionQueryParams Params(SCENE_QUERY_STAT(DDAmbushSpot), false);
        Params.AddIgnoredActor(Hero);
        for (int32 Try = 0; Try < PlaceTries; ++Try)
        {
            const float Angle = FMath::FRandRange(0.f, 2.f * PI);
            const float Dist = FMath::FRandRange(MinCm, MaxCm);
            const FVector Probe(HeroLoc.X + FMath::Cos(Angle) * Dist, HeroLoc.Y + FMath::Sin(Angle) * Dist, HeroLoc.Z);
            FHitResult Hit;
            if (!World->LineTraceSingleByChannel(Hit, Probe + FVector(0.f, 0.f, 300.f), Probe - FVector(0.f, 0.f, 400.f), ECC_Visibility, Params))
            {
                ++Stats.NoFloor;
                continue;   // no floor under this point
            }
            const FVector Feet = Hit.Location;
            const FVector Body = Feet + FVector(0.f, 0.f, 90.f);
            if (HostOf.FindRef(Director->NodeIdAt(Feet)) != RoomId)
            {
                ++Stats.NotInRoom;
                continue;   // outside the room
            }
            if (bNeedSight && World->LineTraceTestByChannel(HeroLoc, Body, ECC_Visibility, Params))
            {
                ++Stats.NoSight;
                continue;   // a wall or a prop stands between the hero and this spot
            }
            if (World->OverlapBlockingTestByChannel(Body, FQuat::Identity, ECC_Visibility, FCollisionShape::MakeSphere(BodyRadiusCm), Params))
            {
                ++Stats.InWallOrProp;
                continue;   // inside a wall or a prop
            }
            bool bTooClose = false;
            for (const FVector& T : Taken)
            {
                if (FVector::Dist2D(T, Feet) < MinSpacingCm)
                {
                    bTooClose = true;
                    break;
                }
            }
            if (bTooClose)
            {
                ++Stats.Crowded;
                continue;
            }
            OutFeet = Feet;
            return true;
        }
        return false;
    }
}

namespace DDAmbush
{
    void Begin(UWorld* World)
    {
        if (!World)
        {
            return;
        }
        static int32 Serial = 0;
        ++Serial;

        ADDDemoDirector* Director = nullptr;
        for (TActorIterator<ADDDemoDirector> It(World); It; ++It)
        {
            Director = *It;
            break;
        }
        ADDSceneLayout* Layout = nullptr;
        for (TActorIterator<ADDSceneLayout> It(World); It; ++It)
        {
            Layout = *It;
            break;
        }
        ADDFloorMapActor* Floor = nullptr;
        for (TActorIterator<ADDFloorMapActor> It(World); It; ++It)
        {
            Floor = *It;
            break;
        }
        APawn* Pawn = UGameplayStatics::GetPlayerPawn(World, 0);
        TMap<FString, FAmbushRoom> Rooms;
        TMap<FString, FString> HostOf;
        if (!Director || !Layout || !Floor || !Pawn || !ReadMap(Floor->MapFile, Rooms, HostOf))
        {
            UE_LOG(LogTemp, Warning, TEXT("[T008 ambush] %d: director, layout, floor, pawn or map missing; no ambush"), Serial);
            return;
        }

        const FVector HeroLoc = Pawn->GetActorLocation();
        const FString HeroRoomId = HostOf.FindRef(Director->NodeIdAt(HeroLoc));
        const FAmbushRoom* HeroRoom = Rooms.Find(HeroRoomId);
        if (!HeroRoom)
        {
            UE_LOG(LogTemp, Warning, TEXT("[T008 ambush] %d: hero is not in a room (node %s); no ambush"), Serial, *HeroRoomId);
            return;
        }

        const FAmbushRoom* Source = PickSourceRoom(Rooms, *HeroRoom);
        if (!Source)
        {
            UE_LOG(LogTemp, Warning, TEXT("[T008 ambush] %d: no monster kind on the floor; no ambush"), Serial);
            return;
        }
        const FString Model = Source->Kinds[FMath::RandRange(0, Source->Kinds.Num() - 1)];

        // T008 fights change 4: one creature per hero level, at least 1, at most MaxCreatures.
        const int32 Count = FMath::Clamp(HeroLevel(World), 1, MaxCreatures);
        TArray<FVector> Taken;
        TArray<ADDSceneCreature*> Made;
        for (int32 Index = 0; Index < Count; ++Index)
        {
            // Three tiers, so an ambush never comes to nothing: the 4-6 m ring with sight, then 1.5-4 m with sight,
            // then the 1.5-9 m ring in the nearest other rooms (no sight needed through a door).
            FSpotStats Stats;
            FVector Feet;
            FString Tier = TEXT("ring");
            bool bFound = FindSpot(World, Director, HostOf, HeroRoom->Id, HeroLoc, Pawn, Taken, MinDistCm, MaxDistCm, true, Stats, Feet);
            if (!bFound)
            {
                Tier = TEXT("near");
                bFound = FindSpot(World, Director, HostOf, HeroRoom->Id, HeroLoc, Pawn, Taken, NearMinCm, NearMaxCm, true, Stats, Feet);
            }
            if (!bFound)
            {
                TArray<const FAmbushRoom*> Others;
                for (const TPair<FString, FAmbushRoom>& Pair : Rooms)
                {
                    if (Pair.Key != HeroRoom->Id)
                    {
                        Others.Add(&Pair.Value);
                    }
                }
                Others.Sort([HeroRoom](const FAmbushRoom& A, const FAmbushRoom& B)
                {
                    return FVector2D::DistSquared(A.Cell, HeroRoom->Cell) < FVector2D::DistSquared(B.Cell, HeroRoom->Cell);
                });
                for (int32 Next = 0; Next < Others.Num() && Next < NextRoomsTried && !bFound; ++Next)
                {
                    Tier = FString::Printf(TEXT("next:%s"), *Others[Next]->Id);
                    bFound = FindSpot(World, Director, HostOf, Others[Next]->Id, HeroLoc, Pawn, Taken, NearMinCm, FarMaxCm, false, Stats, Feet);
                }
            }
            if (!bFound)
            {
                UE_LOG(LogTemp, Warning, TEXT("[T008 ambush] %d: no free spot for creature %d in %s or the next rooms (refused: no floor %d, not in room %d, no sight %d, wall or prop %d, crowded %d)"),
                       Serial, Index + 1, *HeroRoom->Id, Stats.NoFloor, Stats.NotInRoom, Stats.NoSight, Stats.InWallOrProp, Stats.Crowded);
                continue;
            }
            const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(HeroLoc.Y - Feet.Y, HeroLoc.X - Feet.X));
            const FString UniqueId = FString::Printf(TEXT("amb_%s_%d_%d"), *Model, Serial, Index + 1);
            UE_LOG(LogTemp, Log, TEXT("[T008 ambush] %d: creature %d placed by tier %s at (%.0f, %.0f)"), Serial, Index + 1, *Tier, Feet.X, Feet.Y);
            ADDSceneCreature* Creature = Layout->SpawnAmbushCreature(Model, Feet, Yaw, UniqueId);
            if (!Creature)
            {
                continue;
            }
            Taken.Add(Feet);
            Made.Add(Creature);
        }

        for (ADDSceneCreature* Creature : Made)
        {
            Creature->StartAmbush();
        }
        UE_LOG(LogTemp, Log, TEXT("[T008 ambush] %d: %d x %s from %s (source %s) into hero room %s"),
               Serial, Made.Num(), *Model, *HeroRoom->Area, *Source->Id, *HeroRoom->Id);
        if (Made.IsEmpty())
        {
            UE_LOG(LogTemp, Warning, TEXT("[T008 ambush] %d: no creature placed"), Serial);
        }
    }
}
