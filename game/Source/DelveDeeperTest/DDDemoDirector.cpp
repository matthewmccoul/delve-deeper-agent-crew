#include "DDDemoDirector.h"
#include "DDTalker.h"

#include "DDDebugNotes.h"
#include "DDDemoInteractable.h"
#include "DDDoors.h"
#include "DDSound.h" // T008 sound
#include "DDFloorDoor.h"
#include "DDChest.h"
#include "DDDemoHUD.h"
#include "DDGameStore.h"
#include "DDRules.h"
#include "DDTraps.h"
#include "DDFloorMapActor.h"
#include "DDMapLibrary.h"
#include "DDPuzzleComponent.h"
#include "DDQuestComponent.h"
#include "DDTorchHolder.h"
#include "dd/ddsquare_layout.h"

#include "Dom/JsonObject.h"
#include "EngineUtils.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Dom/JsonValue.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

// Errands (sw-errands-4): the core quest key for the active character's ore lift this round ("hero" in round 0, "hero#r<round>" after).
static FString ErrandFigureKey(UWorld* World)
{
    UDDGameStore* Store = UDDGameStore::Get(World);
    return Store ? Store->ErrandOreLiftKey(Store->GetActiveCharacterId()) : FString(TEXT("hero"));
}

// T008 minimap: reveals from the hero's cell, then writes the fog back into the Game (saved with it) only when it changed.
static void RevealMapFog(FDDMinimap& Map, UDDGameStore* Store, FIntPoint Hero)
{
    if (!Store || !Store->HasGame() || !Map.HasFloor())
    {
        return;
    }
    if (Map.Reveal(Hero,
            [Store](const FString& Id) { return Store->IsDoorOpen(Id); },
            [Store](const FString& Id) { return Store->IsHiddenFound(Id); }))
    {
        TArray<FString> Fog;
        Map.SaveFog(Fog);
        Store->SetMapFog(Fog);
    }
}

static const TCHAR* CubePath = TEXT("/Engine/BasicShapes/Cube.Cube");
static const TCHAR* CylinderPath = TEXT("/Engine/BasicShapes/Cylinder.Cylinder");

// T007 gold: purses and the toll move the active character's gold in the game store (UDDGameStore::AddGold).
// Returns that character's gold, or -1 when there is no store or no active character.
static int32 ActiveGold(const UWorld* World)
{
    UDDGameStore* Store = UDDGameStore::Get(World);
    FDDCharacter Hero;
    if (!Store || !Store->GetCharacter(Store->GetActiveCharacterId(), Hero))
    {
        return -1;
    }
    return Hero.Gold;
}

// sw-doors (T007): the magic key is an item in the active character's pack (id con_key, items.json).
// Its prompt shows only when that pack holds at least one.
static bool ActiveHasMagicKey(const UWorld* World)
{
    UDDGameStore* Store = UDDGameStore::Get(World);
    if (!Store)
    {
        return false;
    }
    FDDCharacter Hero;
    if (!Store->GetCharacter(Store->GetActiveCharacterId(), Hero))
    {
        return false;
    }
    for (const FDDItemStack& Stack : Hero.Pack)
    {
        if (Stack.Id == FName(TEXT("con_key")) && Stack.Count > 0)
        {
            return true;
        }
    }
    return false;
}

ADDDemoDirector::ADDDemoDirector()
{
    PrimaryActorTick.bCanEverTick = true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
    Puzzle = CreateDefaultSubobject<UDDPuzzleComponent>(TEXT("Puzzle"));
    Quest = CreateDefaultSubobject<UDDQuestComponent>(TEXT("Quest"));
    Puzzle->bLoadOnBeginPlay = false;
    Quest->bLoadOnBeginPlay = false;
}

// The toll for the active character: the bandit stage the crew holds them in (the same score the watchers judge
// each night). The same number is shown and charged. -1 = no toll is offered (hostile).
int32 ADDDemoDirector::TollNow() const
{
    UDDGameStore* Store = UDDGameStore::Get(GetWorld());
    if (!Store)
    {
        return -1;
    }
    const int32 Band = FMath::Clamp(Store->TalkStage(Store->GetActiveCharacterId(), FName(TEXT("bandits"))), 0, 4);
    return TollByBand[Band];
}

// The bandit stage band the active character is in: 0 hostile .. 4 allied (the same score the watchers judge).
int32 ADDDemoDirector::BanditBand() const
{
    UDDGameStore* Store = UDDGameStore::Get(GetWorld());
    if (!Store)
    {
        return 0;
    }
    return FMath::Clamp(Store->TalkStage(Store->GetActiveCharacterId(), FName(TEXT("bandits"))), 0, 4);
}

// The bandit_strings.csv id of the boss's line for the active character's stage (PROPOSAL text, see the CSV).
FString ADDDemoDirector::StageLineId() const
{
    static const TCHAR* const StageLines[5] = {
        TEXT("bandit_boss_stage_hostile_01"),
        TEXT("bandit_boss_stage_threatening_01"),
        TEXT("bandit_boss_stage_neutral_01"),
        TEXT("bandit_boss_stage_friendly_01"),
        TEXT("bandit_boss_stage_allied_01"),
    };
    return StageLines[BanditBand()];
}

// The win page, one line per row. Only the descent's route and the day are filled from the run (see WinRoute, WinDay).
// PROPOSAL wording: flagged for Narrative Designer review.
TArray<FString> ADDDemoDirector::WinPageLines() const
{
    TArray<FString> Lines;
    Lines.Add(TEXT("YOU WIN"));
    Lines.Add(FString::Printf(TEXT("%s went down the descent on day %d."), *WinHeroName, WinDay));
    switch (WinRoute)
    {
    case EDDBossRoute::Paid:
        Lines.Add(TEXT("You paid the bandit boss his toll, and he let you by."));
        break;
    case EDDBossRoute::Free:
        Lines.Add(TEXT("The bandit boss let you through for nothing."));
        break;
    case EDDBossRoute::Fought:
        Lines.Add(TEXT("You struck the bandit boss down and went down the way he guarded."));
        break;
    default:
        Lines.Add(TEXT("You went down the descent."));
        break;
    }
    Lines.Add(TEXT("Going down the descent wins the demo, however you got past him."));
    Lines.Add(TEXT("Press E to go back to the town."));
    return Lines;
}

// Back to the town after the win. There is no title screen in the project yet (flagged in the report), so the town
// is the return. The guard value stops a second press from reopening the level during the same travel.
void ADDDemoDirector::ReturnFromWin()
{
    static const TCHAR* const ReturnMap = TEXT("/Game/Maps/TownLevel");
    WinElapsed = -1000.f;
    UGameplayStatics::OpenLevel(this, FName(ReturnMap));
}

// The way past the boss for the active character. Paid first, then the allied free passage, then a boss struck down.
ADDDemoDirector::EDDBossRoute ADDDemoDirector::BossRoute() const
{
    if (bTollPaid)
    {
        return EDDBossRoute::Paid;
    }
    UDDGameStore* Store = UDDGameStore::Get(GetWorld());
    if (!Store)
    {
        return EDDBossRoute::Barred;
    }
    if (Store->TalkStage(Store->GetActiveCharacterId(), FName(TEXT("bandits"))) == 4)
    {
        return EDDBossRoute::Free;
    }
    if (Store->IsMonsterDead(FName(TEXT("boss_room_bandit_boss"))))
    {
        return EDDBossRoute::Fought;
    }
    return EDDBossRoute::Barred;
}

void ADDDemoDirector::BeginPlay()
{
    Super::BeginPlay();
    UWorld* World = GetWorld();

    // 0. The Debug Notes box, named DebugNotes under this director (DDDebugNotes.h). Filled every tick.
    DebugNotes = NewObject<UDDDebugNotes>(this, UDDDebugNotes::StaticClass(), FName(UDDDebugNotes::ObjectName));

    // 1. The floor, built from floor1_map_squares.json by the plugin's floor actor.
    // T004 round 3: the play world holds one floor only. A DDFloorMapActor already in this world (the editor test
    // places one in the edit world, and play copies it) is cleared and removed first, so the single floor below is the
    // one this director builds and toggles.
    TArray<ADDFloorMapActor*> OldFloors;
    for (TActorIterator<ADDFloorMapActor> It(World); It; ++It)
    {
        OldFloors.Add(*It);
    }
    for (ADDFloorMapActor* OldFloor : OldFloors)
    {
        if (OldFloor)
        {
            OldFloor->ClearFloor();
            OldFloor->Destroy();
        }
    }
    Floor = World->SpawnActor<ADDFloorMapActor>(FVector::ZeroVector, FRotator::ZeroRotator);
    CellSize = Floor->CellSize;
    Floor->BuildFloor();

    // T006 torch walls: one empty wall torch holder per place the floor found (DDFindHolderPlaces).
    // T006 wall test fix: the floor places holders from its gaps and does not know the door actors, so a place could sit in
    // a door's swing. The doors exist now (BuildFloor spawned them), so each place is checked against every door here, with
    // the PROPOSAL geometry of t006_torch_wall_test.py: at least 60 cm from the opening (hinge to hinge + 110 along the
    // door's forward vector) and at least 170 cm from the hinge. A place that fails is not spawned.
    TArray<ADDFloorDoor*> DoorActors;
    for (TActorIterator<ADDFloorDoor> It(World); It; ++It)
    {
        DoorActors.Add(*It);
    }
    auto HolderClearOfDoors = [&DoorActors](const FVector& P) -> bool
    {
        const FVector2D Q(P.X, P.Y);
        for (const ADDFloorDoor* Door : DoorActors)
        {
            if (!Door)
            {
                continue;
            }
            const FVector O = Door->GetActorLocation();
            const FVector F = Door->GetActorForwardVector();
            const FVector2D A(O.X, O.Y);
            const FVector2D B(O.X + 110.0 * F.X, O.Y + 110.0 * F.Y);
            const FVector2D D = B - A;
            const double L2 = D.SizeSquared();
            const double T = (L2 > 0.0) ? FMath::Clamp(FVector2D::DotProduct(Q - A, D) / L2, 0.0, 1.0) : 0.0;
            const double EdgeDist = (Q - (A + T * D)).Size();
            const double HingeDist = (Q - A).Size();
            if (EdgeDist < 60.0 || HingeDist < 170.0)
            {
                return false;
            }
        }
        return true;
    };

    int32 HolderCount = 0;
    int32 HolderDropped = 0;
    for (const auto& Place : Floor->GetHolderPlaces())
    {
        if (!HolderClearOfDoors(Place.Location))
        {
            ++HolderDropped;
            continue;
        }
        FActorSpawnParameters HolderParams;
        HolderParams.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        ADDTorchHolder* Holder = World->SpawnActor<ADDTorchHolder>(Place.Location, FRotator(0.f, Place.Yaw, 0.f), HolderParams);
        if (Holder)
        {
            Holder->SetPlace(Place.Id);
            ++HolderCount;
        }
    }
    UE_LOG(LogTemp, Display, TEXT("[Demo] torch holders: %d (%d places dropped for door clearance)"), HolderCount, HolderDropped);

    // Every component reads the same map file as the floor (rule: 07-puzzle-and-quest-data.md, line 56).
    Puzzle->MapFile = Floor->MapFile;
    Quest->MapFile = Floor->MapFile;

    TArray<FDDMapNode> Nodes;
    TArray<FDDMapEdge> Edges;
    FString Error;
    if (!UDDMapLibrary::LoadFloor(Floor->MapFile, Nodes, Edges, Error))
    {
        AddMessage(TEXT("Error"), TEXT("Map load failed: ") + Error);
        return;
    }
    for (const FDDMapNode& N : Nodes)
    {
        NodeGrid.Add(N.Id, FVector2D(N.X, N.Y));
        NodeNames.Add(N.Id, N.Name.IsEmpty() ? N.Id : N.Name);
    }

    // Spans (span_x, span_y) are not in FDDMapNode; read them from the nodes array of the same map file.
    // An absent span reads as 1 (as the plugin does).
    FString MapText;
    if (UDDMapLibrary::ReadDataFile(Floor->MapFile, MapText, Error))
    {
        TSharedPtr<FJsonObject> MapRoot;
        if (FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(MapText), MapRoot) && MapRoot.IsValid())
        {
            const TArray<TSharedPtr<FJsonValue>>* MapNodes = nullptr;
            if (MapRoot->TryGetArrayField(TEXT("nodes"), MapNodes))
            {
                for (const TSharedPtr<FJsonValue>& Value : *MapNodes)
                {
                    const TSharedPtr<FJsonObject> Obj = Value.IsValid() ? Value->AsObject() : nullptr;
                    FString Id;
                    if (!Obj.IsValid() || !Obj->TryGetStringField(TEXT("id"), Id))
                    {
                        continue;
                    }
                    double SpanX = 1.0;
                    double SpanY = 1.0;
                    Obj->TryGetNumberField(TEXT("span_x"), SpanX);
                    Obj->TryGetNumberField(TEXT("span_y"), SpanY);
                    NodeSpans.Add(Id, FIntPoint((int32)SpanX, (int32)SpanY));
                }
            }
        }
    }

    // T008 minimap (JOIN section 6a): the floor's grid, the chest cells and the Game's saved fog, once at floor load.
    // Chest cells are the placed chests' world positions (the chest subsystem spawns them before the director begins play).
    Minimap.BuildFloor(Floor->MapFile, Nodes, Edges, NodeSpans);
    if (CellSize > 0.f)
    {
        TArray<FIntPoint> ChestCells;
        if (UDDChestSubsystem* ChestSystem = GetWorld()->GetSubsystem<UDDChestSubsystem>())
        {
            for (const FDDChestPlace& Place : ChestSystem->ListPlaces())
            {
                ChestCells.Add(FIntPoint(FMath::RoundToInt((Place.Position.X - Floor->GetActorLocation().X) / CellSize),
                                         FMath::RoundToInt((Place.Position.Y - Floor->GetActorLocation().Y) / CellSize)));
            }
        }
        Minimap.SetChests(ChestCells);
    }
    if (UDDGameStore* MapStore = UDDGameStore::Get(GetWorld()))
    {
        if (MapStore->HasGame())
        {
            Minimap.LoadFog(MapStore->GetCurrentGame().MapFog);
        }
    }

    // Footprint of each node in the squares layout (reference lines 332-356). A site takes its inside_room host's footprint.
    for (const FDDMapNode& N : Nodes)
    {
        const FDDMapNode* Host = &N;
        if (!N.InsideRoom.IsEmpty())
        {
            Host = nullptr;
            for (const FDDMapNode& H : Nodes)
            {
                if (H.Id == N.InsideRoom)
                {
                    Host = &H;
                    break;
                }
            }
            if (!Host)
            {
                UE_LOG(LogTemp, Warning, TEXT("[Demo] Site %s names unknown room %s"), *N.Id, *N.InsideRoom);
                continue;
            }
        }
        const FIntPoint Span = NodeSpans.Contains(Host->Id) ? NodeSpans[Host->Id] : FIntPoint(1, 1);
        const ddsq::Rect R = ddsq::RoomRect(Host->X, Host->Y, Span.X, Span.Y);
        NodeRects.Add(N.Id, FBox2D(FVector2D((float)R.MinX, (float)R.MinY), FVector2D((float)R.MaxX, (float)R.MaxY)));
    }

    // 2. The puzzle and quest, loaded by the plugin's components.
    TArray<FString> Problems;
    if (!Puzzle->LoadPuzzle(Error, Problems))
    {
        AddMessage(TEXT("Error"), TEXT("Puzzle load failed: ") + Error + TEXT(" ") + FString::Join(Problems, TEXT("; ")));
    }
    if (!Quest->LoadQuest(Error, Problems))
    {
        AddMessage(TEXT("Error"), TEXT("Quest load failed: ") + Error + TEXT(" ") + FString::Join(Problems, TEXT("; ")));
    }
    Puzzle->OnDoorOpened.AddDynamic(this, &ADDDemoDirector::HandleDoorOpened);

    FString PuzzleText;
    if (UDDMapLibrary::ReadDataFile(Puzzle->PuzzleFile, PuzzleText, Error))
    {
        TSharedPtr<FJsonObject> Root;
        if (FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(PuzzleText), Root) && Root.IsValid())
        {
            const TSharedPtr<FJsonObject>* Strings = nullptr;
            if (Root->TryGetObjectField(TEXT("strings"), Strings))
            {
                for (const auto& Pair : (*Strings)->Values)
                {
                    PuzzleStrings.Add(FString(Pair.Key), FString(Pair.Value->AsString()));
                }
            }
        }
    }

    // 3. Interactables placed on the floor's places (ids from the map data).
    // T006 point 1: every plain shape below is hidden (SpawnInteractable calls HideStandIn). Each press-E spot
    // sits on the real imported model's layout position; the shape is never shown.
    const FVector FloorOrigin = Floor ? Floor->GetActorLocation() : FVector::ZeroVector;
    auto At = [&FloorOrigin](float X, float Y, float Z) { return FloorOrigin + FVector(X, Y, Z); };

    // Carving: real model (layout carving, foreman_office) against the south wall, slid west, clear of door e19's frame.
    const FLinearColor Stone(0.55f, 0.5f, 0.42f);
    ADDDemoInteractable* CarvingMarker = SpawnInteractable(EDDDemoKind::Carving, TEXT("obj_carving"), TEXT("Carving"),
                                                           At(3760.f, 1262.f, 80.f), CubePath, FVector(1.2f, 0.15f, 1.2f), Stone);
    // T008 sw-puzzle option A: the layout slab foreman_office_carving_3 is part of the carving for the sight test,
    // so the slab in front of the carving does not hide it from the player (DDTargetInSight reads this tag).
    if (CarvingMarker)
    {
        CarvingMarker->Tags.AddUnique(TEXT("DDSightPiece:foreman_office_carving_3"));
    }

    // Levers: real models control_lever at smelter_hall (layout smelter_hall_control_lever, _2, _3).
    const TCHAR* ControlIds[] = {TEXT("ctl_pick"), TEXT("ctl_cart"), TEXT("ctl_furnace")};
    // T008 puzzle (sw-puzzle): spots follow places.md section 5: pick rack, ore cart, furnace.
    const FVector ControlSpots[] = {At(4550.f, 2950.f, 40.f), At(4600.f, 3200.f, 40.f), At(4800.f, 3200.f, 40.f)};
    const FLinearColor ControlColors[] = {FLinearColor(0.6f, 0.6f, 0.65f), FLinearColor(0.45f, 0.3f, 0.15f),
                                          FLinearColor(0.9f, 0.35f, 0.05f)};
    for (int32 i = 0; i < 3; ++i)
    {
        const FString ControlId = ControlIds[i];
        FString Name = PuzzleString(TEXT("str.label.") + ControlId.RightChop(4));
        if (Name.IsEmpty())
        {
            Name = ControlId;
        }
        SpawnInteractable(EDDDemoKind::Control, ControlId, Name, ControlSpots[i], CubePath, FVector(0.6f),
                          ControlColors[i]);
    }

    // T006 last fixes: the Mysterious Figure lives in town now; no press-E spot stays at sewer_grate.

    // Gold purse in the bandit barracks (demo fixture, DD-GOLD-01): real imported purse piece barracks_purse.
    // T008 sw-purse-taken: a purse taken once stays taken across reloads. It is not spawned again; its layout piece is hidden on the first frame.
    UDDGameStore* PurseStore = UDDGameStore::Get(World);
    if (PurseStore && PurseStore->IsPurseTaken(TEXT("gold_purse")))
    {
        bPurseHidePending = true;
    }
    else
    {
        GoldPurse = SpawnInteractable(EDDDemoKind::Purse, TEXT("gold_purse"), TEXT("Gold purse"), At(6400.f, 3080.f, 40.f),
                                      CubePath, FVector(0.3f, 0.3f, 0.25f), FLinearColor(0.9f, 0.7f, 0.1f));
    }

    // Bandit boss at boss_room (DD-TOLL-01): real model bandit_boss at (6400, 4800).
    LoadBanditData();
    Boss = SpawnInteractable(EDDDemoKind::Boss, TEXT("bandit_boss"), TEXT("Bandit boss"), At(6400.f, 4800.f, 100.f),
                             CylinderPath, FVector(0.8f, 0.8f, 2.0f), FLinearColor(0.5f, 0.05f, 0.05f));

    // Descent at node "descent" (DD-DESC-01), placed in the descent cell, off the boss room's centre.
    Descent = SpawnInteractable(EDDDemoKind::Descent, TEXT("descent"), TEXT("Descent"),
                                NodeLocation(TEXT("descent")) + FVector(0.f, 0.f, 60.f), CubePath,
                                FVector(1.5f, 1.5f, 1.2f), FLinearColor(0.05f, 0.05f, 0.08f));

    // Storeroom: sealed until the puzzle (or a bypass) opens door e08.
    // T006 point 1: the seal is the real imported storeroom_seal piece (layout id storeroom_storeroom_seal_2),
    // hidden by HideLayoutPiece when e08 opens. No plain cube is spawned here any more.
    const FVector Store = NodeLocation(TEXT("storeroom"));
    // Door e08 sits on the hall cell pair that joins smelter_hall and storeroom (reference lines 444-486).
    // T004 part B: the door model is the floor's ADDFloorDoor (spawned by the floor actor, one per hall).
    // The storeroom marker below only carries the E, Q and M prompts; it draws no slab.
    const FVector Smelter = NodeLocation(TEXT("smelter_hall"));
    FVector DoorPos = Store + (Smelter - Store) * 0.48f + FVector(0.f, 0.f, 110.f);
    const FDDMapNode* FromNode = nullptr;
    const FDDMapNode* ToNode = nullptr;
    for (const FDDMapNode& N : Nodes)
    {
        if (N.Id == TEXT("smelter_hall"))
        {
            FromNode = &N;
        }
        else if (N.Id == TEXT("storeroom"))
        {
            ToNode = &N;
        }
    }
    auto SpanOf = [this](const FString& Id) { return NodeSpans.Contains(Id) ? NodeSpans[Id] : FIntPoint(1, 1); };
    ddsq::Cell HallA;
    ddsq::Cell HallB;
    if (FromNode && ToNode &&
        ddsq::FindHallCells(FromNode->X, FromNode->Y, SpanOf(FromNode->Id).X, SpanOf(FromNode->Id).Y,
                            ToNode->X, ToNode->Y, SpanOf(ToNode->Id).X, SpanOf(ToNode->Id).Y, HallA, HallB))
    {
        const ddsq::Rect Hall = ddsq::HallRect(HallA, HallB);
        DoorPos = FVector((float)Hall.CenterX(), (float)Hall.CenterY(), Store.Z + 110.f);
    }
    else
    {
        AddMessage(TEXT("Error"), TEXT("Storeroom door e08: smelter_hall and storeroom are not orthogonal neighbours."));
    }
    StoreroomDoor = SpawnInteractable(EDDDemoKind::StoreroomDoor, TEXT("e08"), TEXT("Storeroom door"), DoorPos,
                                      CubePath, FVector(0.05f, 0.05f, 0.05f), FLinearColor(0.3f, 0.18f, 0.08f));
    // T008 look-2: link e08 to its door as e13 is linked, so the marker is the door's focus and its prompt shows.
    if (StoreroomDoor)
    {
        StoreroomDoor->LinkedDoor = FindFloorDoor(TEXT("e08"));
        if (StoreroomDoor->LinkedDoor.IsValid())
        {
            StoreroomDoor->SetActorLocation(StoreroomDoor->LinkedDoor->GetActorLocation() + FVector(0.f, 0.f, 110.f));
        }
    }

    // T003 D4/D5. The slabs for e09 and e13 are solid until found or broken. These interactables are the
    // search and break points: small markers at the middle of each edge (the same middle the floor uses for the slab),
    // raised to the same height as the storeroom door marker.
    const FVector SecretMid = (Smelter + NodeLocation(TEXT("new_room"))) * 0.5f + FVector(0.f, 0.f, 110.f);
    SecretDoor = SpawnInteractable(EDDDemoKind::SecretDoor, TEXT("e09"), TEXT("Wall"), SecretMid, CubePath,
                                   FVector(0.05f, 0.05f, 0.05f), FLinearColor(0.3f, 0.3f, 0.3f));
    const FVector StuckMid = (NodeLocation(TEXT("hidden_cache")) + NodeLocation(TEXT("toll_hall"))) * 0.5f
                             + FVector(0.f, 0.f, 110.f);
    StuckDoor = SpawnInteractable(EDDDemoKind::StuckDoor, TEXT("e13"), TEXT("Stuck door"), StuckMid, CubePath,
                                  FVector(0.05f, 0.05f, 0.05f), FLinearColor(0.3f, 0.18f, 0.08f));
    // T008 sw-locks-2: the marker sits inside the slab's door leaf, so the leaf blocked its own sight line and E
    // never focused it. Linking the marker to its floor door makes the sight test aim at the door (as for e45).
    // The Kind check in GetPrompt and BreakTarget is unchanged, so the prompt and the break are the same as before.
    if (StuckDoor)
    {
        StuckDoor->LinkedDoor = FindFloorDoor(TEXT("e13"));
        // The marker stands at the door itself, so being at the door is being in reach of it.
        if (StuckDoor->LinkedDoor.IsValid())
        {
            StuckDoor->SetActorLocation(StuckDoor->LinkedDoor->GetActorLocation() + FVector(0.f, 0.f, 110.f));
        }
    }

    // T004 part B: a plain E marker for each plain floor door (13 of 16). The four other doors are handled above or below.
    SpawnPlainDoorMarkers();

    // T006 point 1: the ore lift is the real imported ore_lift piece in the layout; the plain pillars and drum
    // that stood beside it are gone.

    // Start platform and two stepping stones (reference lines 528-641). Cube actors with the wall stone material
    // M_WallStone (T006 last fixes; the stone material used by the walls).
    if (NodeRects.Num() > 0)
    {
        float RMinX = TNumericLimits<float>::Max();
        float RMinY = TNumericLimits<float>::Max();
        float RMaxX = -TNumericLimits<float>::Max();
        float RMaxY = -TNumericLimits<float>::Max();
        for (const TPair<FString, FBox2D>& Pair : NodeRects)
        {
            RMinX = FMath::Min(RMinX, Pair.Value.Min.X);
            RMinY = FMath::Min(RMinY, Pair.Value.Min.Y);
            RMaxX = FMath::Max(RMaxX, Pair.Value.Max.X);
            RMaxY = FMath::Max(RMaxY, Pair.Value.Max.Y);
        }
        const float Gap = 1200.f;
        const float Width = RMaxX - RMinX;
        const float Length = RMaxY - RMinY;
        const float CenterX = (RMinX + RMaxX) * 0.5f;
        const float NearEdgeY = RMinY - Gap;

        UStaticMesh* PlatformCube = LoadObject<UStaticMesh>(nullptr, CubePath);
        // T006 last fixes: the wall stone material M_WallStone for the platform and stones.
        UMaterialInterface* FloorMat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/T004/Wall/M_WallStone.M_WallStone"));
        if (!FloorMat)
        {
            UE_LOG(LogTemp, Warning, TEXT("[Demo] Material /Game/T004/Wall/M_WallStone is missing; the start platform and stones keep the default material."));
        }
        auto SpawnStoneCube = [World, PlatformCube, FloorMat](const FVector& Centre, const FVector& Scale) {
            AStaticMeshActor* Piece = World->SpawnActor<AStaticMeshActor>(Centre, FRotator::ZeroRotator);
            if (!Piece || !PlatformCube)
            {
                return;
            }
            Piece->SetMobility(EComponentMobility::Movable);
            Piece->GetStaticMeshComponent()->SetStaticMesh(PlatformCube);
            Piece->SetActorScale3D(Scale);
            if (FloorMat)
            {
                Piece->GetStaticMeshComponent()->SetMaterial(0, FloorMat);
            }
        };

        // Platform: 20 thick, its near edge 1200 short of the floor's near edge, running away from the dungeon.
        SpawnStoneCube(FVector(CenterX, NearEdgeY - Length * 0.5f, 0.f), FVector(Width / 100.f, Length / 100.f, 0.2f));

        // Two 400 square stepping stones, evenly spaced across the gap, drifting toward the town entrance.
        const float StoneSize = 400.f;
        const int32 StoneCount = 2;
        const float StoneGap = (Gap - StoneCount * StoneSize) / (StoneCount + 1);
        const float EntranceX = NodeLocation(TEXT("town_entrance")).X;
        for (int32 i = 0; i < StoneCount; ++i)
        {
            const float StoneY0 = NearEdgeY + StoneGap * (i + 1) + StoneSize * i;
            const float StoneX = FMath::Lerp(CenterX, EntranceX, float(i + 1) / StoneCount);
            SpawnStoneCube(FVector(StoneX, StoneY0 + StoneSize * 0.5f, 0.f), FVector(4.f, 4.f, 0.2f));
        }

        // Player start on the platform, 110 above it (reference Tick, start is StartPlatformSpawn).
        StartPlatformSpawn = FVector(CenterX, NearEdgeY - 500.f, 110.f);
        bHasStartPlatform = true;
    }

    // T004 placement read-back (log lines only, no hook): one "[DemoPlace]" line per placed interactable and static
    // mesh actor with its name, id (interactables), world position and scale. Read from the editor log by Tests/place_match_test.py.
    for (TActorIterator<AActor> It(World); It; ++It)
    {
        if (ADDDemoInteractable* Item = Cast<ADDDemoInteractable>(*It))
        {
            const UStaticMeshComponent* ItemMesh = Item->FindComponentByClass<UStaticMeshComponent>();
            UE_LOG(LogTemp, Log, TEXT("[DemoPlace] %s id=%s pos=%s scale=%s"), *Item->GetName(), *Item->Id,
                   *Item->GetActorLocation().ToString(), ItemMesh ? *ItemMesh->GetComponentScale().ToString() : TEXT("none"));
        }
        else if (AStaticMeshActor* Piece = Cast<AStaticMeshActor>(*It))
        {
            UE_LOG(LogTemp, Log, TEXT("[DemoPlace] %s id=- pos=%s scale=%s"), *Piece->GetName(),
                   *Piece->GetActorLocation().ToString(), *Piece->GetActorScale3D().ToString());
        }
    }

    // T008: no longer shown to the player; the editor log keeps the line.
    UE_LOG(LogTemp, Log, TEXT("Demo: Floor 1, the storeroom puzzle and the Mysterious Figure quest, running through the DelveDeeperContent plugin."));

    // T007 (join-save): a secret door the store knows as found stays found after a load: its room is
    // revealed again, with no second message (FindSecretDoor skips the message for "load").
    if (UDDGameStore* SaveStore = UDDGameStore::Get(GetWorld()))
    {
        if (SaveStore->IsSecretDoorFound(TEXT("e09")))
        {
            FindSecretDoor(TEXT("load"));
        }
    }
    // sw-doors (T007): the three traps are placed at the end of BeginPlay.
    DDTraps::PlaceTraps(GetWorld());
}

// T003 piece 5 (PROPOSAL): one press flips every themed surface and posts one message.
void ADDDemoDirector::ToggleSurfaceTheme()
{
    if (!Floor)
    {
        AddMessage(TEXT("Demo"), TEXT("Surfaces: no floor is built."));
        return;
    }
    const bool bStone = Floor->ToggleSurfaceTheme();
    AddMessage(TEXT("Demo"), bStone ? TEXT("Surfaces: stone.") : TEXT("Surfaces: checker."));
}

ADDDemoInteractable* ADDDemoDirector::SpawnInteractable(EDDDemoKind Kind, const FString& Id, const FString& Name,
                                                         const FVector& Location, const TCHAR* MeshPath,
                                                         const FVector& Scale, const FLinearColor& Color)
{
    ADDDemoInteractable* Item = GetWorld()->SpawnActor<ADDDemoInteractable>(Location, FRotator::ZeroRotator);
    if (Item)
    {
        Item->Setup(this, Kind, Id, Name, LoadObject<UStaticMesh>(nullptr, MeshPath), Scale, Color);
        // T006 point 1: the plain cube/cylinder is hidden; the press-E spot (Item) stays and is found by distance.
        Item->HideStandIn();
    }
    return Item;
}

void ADDDemoDirector::HideLayoutPiece(const FString& PieceId)
{
    if (!GetWorld() || PieceId.IsEmpty())
    {
        return;
    }
    const FName Tag(*PieceId);
    int32 Hidden = 0;
    for (TActorIterator<AActor> It(GetWorld()); It; ++It)
    {
        AActor* Actor = *It;
        if (!Actor || Actor == this)
        {
            continue;
        }
        TArray<UStaticMeshComponent*> Comps;
        Actor->GetComponents(Comps);
        for (UStaticMeshComponent* Comp : Comps)
        {
            if (Comp && Comp->ComponentHasTag(Tag))
            {
                Comp->SetHiddenInGame(true);
                Comp->SetVisibility(false);
                Comp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
                ++Hidden;
            }
        }
    }
    UE_LOG(LogTemp, Log, TEXT("[T006] HideLayoutPiece %s: %d component(s) hidden."), *PieceId, Hidden);
}

FVector ADDDemoDirector::NodeLocation(const FString& NodeId) const
{
    const FVector Origin = Floor ? Floor->GetActorLocation() : FVector::ZeroVector;
    if (const FBox2D* Rect = NodeRects.Find(NodeId))
    {
        const FVector2D Centre = Rect->GetCenter();
        return Origin + FVector(Centre.X, Centre.Y, 0.f);
    }
    if (const FVector2D* Cell = NodeGrid.Find(NodeId))
    {
        return Origin + FVector(Cell->X * CellSize, Cell->Y * CellSize, 0.f);
    }
    return Origin;
}

// T008 ambush: the node whose footprint holds the point. Sites share their host room's rectangle, so either id is
// enough for the caller to resolve the room. Where two rectangles touch, the one whose centre is nearest wins.
FString ADDDemoDirector::NodeIdAt(const FVector& WorldPoint) const
{
    const FVector Origin = Floor ? Floor->GetActorLocation() : FVector::ZeroVector;
    const FVector2D Local(WorldPoint.X - Origin.X, WorldPoint.Y - Origin.Y);
    FString Best;
    float BestDist = TNumericLimits<float>::Max();
    for (const TPair<FString, FBox2D>& Pair : NodeRects)
    {
        if (!Pair.Value.IsInside(Local))
        {
            continue;
        }
        const float Dist = FVector2D::DistSquared(Pair.Value.GetCenter(), Local);
        if (Dist < BestDist)
        {
            BestDist = Dist;
            Best = Pair.Key;
        }
    }
    return Best;
}

void ADDDemoDirector::LoadBanditData()
{
    FString Text;
    FString Error;
    // Strings: bandit_strings.csv, columns string_id,speaker,context,text,status (quoted fields may hold commas).
    if (UDDMapLibrary::ReadDataFile(TEXT("bandit_strings.csv"), Text, Error))
    {
        TArray<FString> Lines;
        Text.ParseIntoArrayLines(Lines);
        for (int32 i = 1; i < Lines.Num(); ++i)
        {
            TArray<FString> Fields;
            FString Current;
            bool bQuoted = false;
            const FString& Line = Lines[i];
            for (int32 k = 0; k < Line.Len(); ++k)
            {
                const TCHAR Ch = Line[k];
                if (Ch == TEXT('"'))
                {
                    if (bQuoted && k + 1 < Line.Len() && Line[k + 1] == TEXT('"'))
                    {
                        Current.AppendChar(TEXT('"'));
                        ++k;
                    }
                    else
                    {
                        bQuoted = !bQuoted;
                    }
                }
                else if (Ch == TEXT(',') && !bQuoted)
                {
                    Fields.Add(Current);
                    Current.Reset();
                }
                else
                {
                    Current.AppendChar(Ch);
                }
            }
            Fields.Add(Current);
            if (Fields.Num() >= 4)
            {
                BanditStrings.Add(Fields[0], Fields[3]);
            }
        }
    }
    else
    {
        AddMessage(TEXT("Error"), TEXT("Bandit strings load failed: ") + Error);
    }

    // Toll per bandit stage band: toll_gold of each stage. A null or missing toll_gold means no toll is offered (-1),
    // never zero: zero is the allied free passage.
    TollByBand[0] = -1;
    TollByBand[1] = -1;
    TollByBand[2] = -1;
    TollByBand[3] = -1;
    TollByBand[4] = -1;
    if (UDDMapLibrary::ReadDataFile(TEXT("faction_stages.json"), Text, Error))
    {
        TArray<TSharedPtr<FJsonValue>> Stages;
        if (FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Stages))
        {
            for (const TSharedPtr<FJsonValue>& V : Stages)
            {
                const TSharedPtr<FJsonObject> Obj = V.IsValid() ? V->AsObject() : nullptr;
                if (!Obj.IsValid())
                {
                    continue;
                }
                const FString Stage = Obj->GetStringField(TEXT("stage"));
                int32 Band = -1;
                if (Stage == TEXT("hostile")) { Band = 0; }
                else if (Stage == TEXT("threatening")) { Band = 1; }
                else if (Stage == TEXT("neutral")) { Band = 2; }
                else if (Stage == TEXT("friendly")) { Band = 3; }
                else if (Stage == TEXT("allied")) { Band = 4; }
                if (Band < 0)
                {
                    continue;
                }
                double TollValue = 0.0;
                if (Obj->TryGetNumberField(TEXT("toll_gold"), TollValue))
                {
                    TollByBand[Band] = static_cast<int32>(TollValue);
                }
                else
                {
                    TollByBand[Band] = -1;
                }
            }
        }
    }
    else
    {
        AddMessage(TEXT("Error"), TEXT("Faction stages load failed: ") + Error);
    }
}

FString ADDDemoDirector::BossLine(const FString& StringId) const
{
    const FString* Found = BanditStrings.Find(StringId);
    if (!Found)
    {
        return FString();
    }
    // Demo value: the adventurer has no name yet in the demo, so the generic "adventurer" is used.
    return Found->Replace(TEXT("{adventurer_name}"), TEXT("adventurer"))
        .Replace(TEXT("{toll_amount}"), *FString::FromInt(FMath::Max(TollNow(), 0)));
}

FString ADDDemoDirector::PuzzleString(const FString& Key) const
{
    const FString* Found = PuzzleStrings.Find(Key);
    return Found ? *Found : FString();
}

void ADDDemoDirector::AddMessage(const FString& Speaker, const FString& Text)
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

void ADDDemoDirector::AddQuestStep(const FDDQuestStep& Step)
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
    ++Day;
}

FString ADDDemoDirector::PromptFor(const ADDDemoInteractable* Target) const
{
    // T006 point 3: a target with an action list (doors, boss, figure) shows its current action, and R when there is more than one.
    const FString ListPrompt = Target->BuildActionPrompt();
    if (!ListPrompt.IsEmpty())
    {
        return ListPrompt;
    }
    switch (Target->Kind)
    {
    case EDDDemoKind::Carving:
        return TEXT("E  Read the carving");
    case EDDDemoKind::Control:
        return TEXT("E  Use ") + Target->DisplayName;
    case EDDDemoKind::StoreroomDoor:
        // T003 D6 (PROPOSAL CD-122): E break, Q pick the lock, M magic key. Wording for UI/UX review.
        // sw-doors (T007): the M part shows only with a magic key in the pack.
        if (Puzzle->IsDoorOpen())
        {
            return FString();
        }
        return ActiveHasMagicKey(GetWorld())
            ? TEXT("Storeroom door (locked)      E  Break it      Q  Pick the lock      M  Use the magic key")
            : TEXT("Storeroom door (locked)      E  Break it      Q  Pick the lock");
    case EDDDemoKind::SecretDoor:
        // sw-doors (T007): a hidden secret door gives no prompt; F searches (FindSecretDoor).
        return FString();
    case EDDDemoKind::StuckDoor:
        // T003 D5 (PROPOSAL): no strength check; the break strength is TBD in the GDD.
        // T004 part B: the door will not open by E; the E break is the only route, as before.
        return TEXT("stuck: it will not budge      E  Break it");
    case EDDDemoKind::Door:
        // T004 part B: the linked floor door says what E does (open, close, locked, or stuck).
        return Target->LinkedDoor.IsValid() ? Target->LinkedDoor->GetInteractPrompt() : FString();
    case EDDDemoKind::Chest:
        // T007 chests: ADDChest::GetPrompt has the lock state and the actions (DDChest.cpp).
        return Target->GetPrompt();
    case EDDDemoKind::Purse:
        // T008 sw-purse-taken: the store says whether the purse was taken already.
        return (GetWorld() && UDDGameStore::Get(GetWorld()) && UDDGameStore::Get(GetWorld())->IsPurseTaken(TEXT("gold_purse")))
            ? FString() : TEXT("E  Take the gold purse");
    case EDDDemoKind::Boss:
        // Q is the pay key (crew rule TOLL-03). The toll is the bandit stage's toll (talk_rules.json boss_toll).
        {
            if (bTollPaid)
            {
                // T006 talk: after the toll, E talks to the boss (see ActionsFor and HandleInteract).
                return TEXT("E  Talk to the boss");
            }
            const int32 Toll = TollNow();
            if (Toll < 0)
            {
                // Hostile: he attacks on sight and offers no toll.
                return TEXT("E  Speak to the bandit boss (hostile: no toll)");
            }
            if (Toll == 0)
            {
                // Allied: free passage, no payment step.
                return TEXT("E  Speak to the bandit boss (allied: free passage)");
            }
            return FString::Printf(TEXT("E  Speak to the bandit boss      Q  Pay the toll (%d gold)"), Toll);
        }
    case EDDDemoKind::Descent:
        if (bDemoOver)
        {
            return FString();
        }
        return BossRoute() == EDDBossRoute::Barred ? TEXT("E  Go down the descent (barred)") : TEXT("E  Go down the descent");
    case EDDDemoKind::Figure:
    {
        const FString State = Quest->GetRecord(ErrandFigureKey(GetWorld())).State;
        if ((State == TEXT("not_offered") && bOfferHeard) || State == TEXT("declined"))
        {
            return TEXT("E  Accept the task      Q  Decline");
        }
        if (State.StartsWith(TEXT("observed")))
        {
            return TEXT("E  Report what you saw");
        }
        return TEXT("E  Talk to the figure");
    }
    }
    return FString();
}

// T006 point 2: the action table. The first entry is what E does; R cycles through the rest.
void ADDDemoDirector::ActionsFor(const ADDDemoInteractable* Target, TArray<FDDDemoActionEntry>& Out) const
{
    Out.Reset();
    if (!Target || bDemoOver)
    {
        return;
    }
    auto Add = [&Out](EDDDemoAction Action, const FString& Label)
    {
        FDDDemoActionEntry Entry;
        Entry.Action = Action;
        Entry.Label = Label;
        Out.Add(Entry);
    };
    switch (Target->Kind)
    {
    case EDDDemoKind::StoreroomDoor:
        if (!Puzzle->IsDoorOpen())
        {
            Add(EDDDemoAction::Break, TEXT("Break it down"));
            Add(EDDDemoAction::Pick, TEXT("Pick the lock"));
            if (ActiveHasMagicKey(GetWorld()))
            {
                Add(EDDDemoAction::Magic, TEXT("Use the magic key"));
            }
        }
        return;
    case EDDDemoKind::SecretDoor:
        // sw-doors (T007): no action on a hidden secret door; F searches it.
        return;
    case EDDDemoKind::StuckDoor:
        Add(EDDDemoAction::Break, TEXT("Break it down"));
        return;
    case EDDDemoKind::Boss:
        if (!bTollPaid)
        {
            Add(EDDDemoAction::Use, TEXT("Speak to the bandit boss"));
            // A toll is offered only at threatening to friendly (TollNow above 0). Hostile offers none; allied passes free.
            if (TollNow() > 0)
            {
                Add(EDDDemoAction::Alt, FString::Printf(TEXT("Pay the toll (%d gold)"), TollNow()));
            }
        }
        else
        {
            // T006 talk: the one action after the toll.
            Add(EDDDemoAction::Use, TEXT("Talk to the boss"));
        }
        return;
    case EDDDemoKind::Figure:
    {
        const FString State = Quest->GetRecord(ErrandFigureKey(GetWorld())).State;
        if ((State == TEXT("not_offered") && bOfferHeard) || State == TEXT("declined"))
        {
            Add(EDDDemoAction::Use, TEXT("Accept the task"));
            Add(EDDDemoAction::Alt, TEXT("Decline"));
        }
        return;
    }
    case EDDDemoKind::Chest:
        // T007 chests: the chest's own action list (locked, unlocked, open or emptied).
        Target->GetActions(Out);
        return;
    case EDDDemoKind::Door:
    {
        ADDFloorDoor* Door = DoorOf(Target);
        if (!Door || Door->IsForced())
        {
            // A forced door stays open for good: no prompt (T006 point 1).
            return;
        }
        switch (Door->GetKind())
        {
        case dd_doors::EKind::Secret:
            if (!Door->IsRevealed())
            {
                // sw-doors (T007): no action on a hidden secret door; F searches it.
                return;
            }
            break;
        case dd_doors::EKind::Locked:
            if (!Door->IsUnlocked())
            {
                Add(EDDDemoAction::Pick, TEXT("Pick the lock"));
                Add(EDDDemoAction::Break, TEXT("Break it down"));
                if (ActiveHasMagicKey(GetWorld()))
                {
                    Add(EDDDemoAction::Magic, TEXT("Use the magic key"));
                }
                return;
            }
            break;
        case dd_doors::EKind::Stuck:
            if (!Door->IsBroken())
            {
                Add(EDDDemoAction::Break, TEXT("Break it down"));
                return;
            }
            break;
        default:
            break;
        }
        Add(EDDDemoAction::Use, Door->IsTargetOpen() ? TEXT("Close door") : TEXT("Open door"));
        return;
    }
    default:
        return;
    }
}

// T006 point 4: E performs the action R has chosen. Use and Alt go to the legacy handlers, unchanged.
void ADDDemoDirector::PerformAction(ADDDemoInteractable* Target, EDDDemoAction Action)
{
    if (!Target || bDemoOver)
    {
        return;
    }
    switch (Action)
    {
    case EDDDemoAction::Use:
        Target->Interact(false);
        break;
    case EDDDemoAction::Alt:
        Target->Interact(true);
        break;
    case EDDDemoAction::Pick:
        StartPick(Target);
        break;
    case EDDDemoAction::Break:
        BreakTarget(Target);
        break;
    case EDDDemoAction::Magic:
        MagicTarget(Target);
        break;
    case EDDDemoAction::Search:
        // sw-doors (T007): F searches through the character (FindSecretDoor); no action here.
        break;
    }
}

ADDFloorDoor* ADDDemoDirector::DoorOf(const ADDDemoInteractable* Target) const
{
    if (!Target)
    {
        return nullptr;
    }
    switch (Target->Kind)
    {
    case EDDDemoKind::Door:
        return Target->LinkedDoor.Get();
    case EDDDemoKind::StoreroomDoor:
        return FindFloorDoor(TEXT("e08"));
    case EDDDemoKind::SecretDoor:
        return FindFloorDoor(TEXT("e09"));
    case EDDDemoKind::StuckDoor:
        return FindFloorDoor(TEXT("e13"));
    default:
        return nullptr;
    }
}

void ADDDemoDirector::StartPick(ADDDemoInteractable* Target)
{
    // The timed pick and its roll live in DDDoors (sw-doors). The result is seen in TickDoors.
    ADDFloorDoor* Door = DoorOf(Target);
    if (!Door)
    {
        return;
    }
    // T008: only a can_pick class (the Thief) picks a door lock; others hear one sentence and no job starts.
    if (UDDGameStore* PickStore = UDDGameStore::Get(GetWorld()))
    {
        if (!PickStore->CanPick(PickStore->GetActiveCharacterId()))
        {
            AddMessage(TEXT("Demo"), FDDRules::Get().Word(FName(TEXT("chest_cannot_pick"))));
            return;
        }
    }
    if (DDDoors::Pick(GetWorld(), Door->GetDoorId()))
    {
        AddMessage(TEXT("Demo"), TEXT("You work at the lock..."));
    }
}

// sw-doors (T007): called four times a second. A pick or blow resolves later in DDDoors, so the director looks at the doors.
void ADDDemoDirector::TickDoors()
{
    if (ADDFloorDoor* E08 = FindFloorDoor(TEXT("e08")))
    {
        if (E08->IsTargetOpen() && !Puzzle->IsDoorOpen())
        {
            // Runs HandleDoorOpened: clears the seal and sets the marker.
            // The label is the puzzle's own mark, not how the door was opened: rules read the store's door:<method> deed.
            Puzzle->OpenOther(TEXT("pick_lock"));
        }
    }
    if (StuckDoor)
    {
        ADDFloorDoor* E13 = FindFloorDoor(TEXT("e13"));
        // The open test stays IsTargetOpen(), as before T007. IsForced() also exists (ActionsFor uses it): see ISSUES.
        if (E13 && E13->IsTargetOpen())
        {
            BreakStuckDoor();
        }
    }
}

void ADDDemoDirector::BreakTarget(ADDDemoInteractable* Target)
{
    // sw-doors (T007): one timed blow; DDDoors rolls it when the time is up.
    ADDFloorDoor* Door = DoorOf(Target);
    if (!Door)
    {
        return;
    }
    // A strength roll, then the door opens or it does not. No timer and no reach test (the lead, Dec 26).
    UDDGameStore* BreakStore = UDDGameStore::Get(GetWorld());
    if (!BreakStore || !BreakStore->AttemptDoor(BreakStore->GetActiveCharacterId(), Door->GetDoorId(), FName(TEXT("break"))))
    {
        return;
    }
    if (Target == StuckDoor)
    {
        BreakStuckDoor();
        return;
    }
    if (Target->Kind == EDDDemoKind::StoreroomDoor)
    {
        // e08 is a locked door; Break() opens only stuck doors, so a won break forces it open (as DDDoors does).
        Door->ForceOpen();
        return;
    }
    Door->Break();
}

void ADDDemoDirector::MagicTarget(ADDDemoInteractable* Target)
{
    // sw-doors (T007): the magic key opens the door at once through DDDoors.
    ADDFloorDoor* Door = DoorOf(Target);
    if (!Door)
    {
        return;
    }
    DDDoors::Key(GetWorld(), Door->GetDoorId());
}

void ADDDemoDirector::HandleInteract(ADDDemoInteractable* Target, bool bAlt)
{
    if (bDemoOver)
    {
        return;
    }
    switch (Target->Kind)
    {
    case EDDDemoKind::Descent:
        if (!bAlt)
        {
            const EDDBossRoute Route = BossRoute();
            if (Route == EDDBossRoute::Barred)
            {
                AddMessage(TEXT("Demo"), TEXT("The bandit boss bars the way down."));
            }
            else
            {
                // Going down wins the demo however the boss was passed (GDD line 390). Input stops; the win page shows.
                UDDGameStore* Store = UDDGameStore::Get(GetWorld());
                FDDCharacter WinHero;
                WinHeroName = (Store && Store->GetCharacter(Store->GetActiveCharacterId(), WinHero)) ? WinHero.Name : FString(TEXT("Adventurer"));
                WinRoute = Route;
                WinDay = Store ? Store->GetDay() : 0;
                WinElapsed = 0.f;
                bDemoOver = true;
                AddMessage(TEXT("Demo"), TEXT("You go down the descent. YOU WIN - the demo is over."));
                if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
                {
                    if (APawn* Pawn = PC->GetPawn())
                    {
                        Pawn->DisableInput(PC);
                    }
                }
            }
        }
        break;

    case EDDDemoKind::Chest:
        // T007 chests: ADDChest::Interact does the work itself; nothing to add here.
        break;

    case EDDDemoKind::Carving:
        if (!bAlt)
        {
            AddMessage(TEXT("Carving"), PuzzleString(TEXT("str.carving.text")));
        }
        break;

    case EDDDemoKind::Control:
        if (!bAlt)
        {
            const FDDUseOutcome Outcome = Puzzle->UseControl(Target->Id);
            AddMessage(Target->DisplayName, Outcome.Text.IsEmpty() ? Outcome.ResultKey : Outcome.Text);
            if (Outcome.Result == EDDUseResult::Solved)
            {
                const FString Xp = Puzzle->ClaimXp();
                if (!Xp.IsEmpty())
                {
                    AddMessage(TEXT("XP"), FString::Printf(TEXT("%s XP, given once"), *Xp));
                }
            }
        }
        break;

    case EDDDemoKind::Purse:
        if (!bAlt && !(UDDGameStore::Get(GetWorld()) && UDDGameStore::Get(GetWorld())->IsPurseTaken(TEXT("gold_purse"))))
        {
            UDDGameStore* Store = UDDGameStore::Get(GetWorld());
            if (Store && Store->AddGold(Store->GetActiveCharacterId(), PurseGold))
            {
                Store->MarkPurseTaken(TEXT("gold_purse")); // T008 sw-purse-taken: saved with the game
                AddMessage(TEXT("Loot"), FString::Printf(TEXT("You take %d gold. You now have %d gold."), PurseGold, ActiveGold(GetWorld())));
                DDSound::PlayForPlayer(GetWorld(), FName(TEXT("snd_coin"))); // T008 sound
                if (GoldPurse)
                {
                    GoldPurse->Destroy();
                    GoldPurse = nullptr;
                }
                // T006 point 1: the real purse model is the imported barracks_purse piece; it goes when taken.
                HideLayoutPiece(TEXT("barracks_purse"));
            }
            else
            {
                AddMessage(TEXT("Loot"), TEXT("The purse stays where it is: no active character to take the gold."));
            }
        }
        break;

    case EDDDemoKind::Boss:
        // The boss's line follows the bandit stage band. Q pays the toll (crew rule TOLL-03) only where a toll is offered
        // (threatening to friendly). Hostile: no toll offered. Allied: free passage. No walk-away lines (by design).
        if (bAlt)
        {
            const int32 TollHere = TollNow();
            if (bTollPaid)
            {
                AddMessage(TEXT("Bandit boss"), TEXT("You have already paid. The way is open."));
            }
            else if (TollHere <= 0)
            {
                AddMessage(TEXT("Bandit boss"), BossLine(StageLineId()));
            }
            else if (ActiveGold(GetWorld()) >= TollHere)
            {
                if (UDDGameStore* Store = UDDGameStore::Get(GetWorld()))
                {
                    Store->AddGold(Store->GetActiveCharacterId(), -TollNow());
                    DDSound::PlayForPlayer(GetWorld(), FName(TEXT("snd_coin"))); // T008 sound
                }
                bTollPaid = true;
                // Paying changes no faction favor.
                AddMessage(TEXT("Bandit boss"), BossLine(TEXT("bandit_boss_toll_paid_01")));
                AddMessage(TEXT("Log"), BossLine(TEXT("log_toll_paid")));
            }
            else
            {
                // T008 negotiate: the boss's "come back richer" line is removed (no turning-back promise).
                // The shortfall is stated with the authored hint (ui_shortfall_hint), not a boss line.
                AddMessage(TEXT("Demo"), FString::Printf(TEXT("You are %d gold short."), TollHere - ActiveGold(GetWorld())));
            }
        }
        else if (bTollPaid)
        {
            // T006 talk: the boss says the next line of his talk from npc_dialogue.json.
            FDDTalkNpc Npc;
            if (DDTalk::FindNpc(TEXT("bandit_boss"), Npc) && Npc.Subjects.Num() > 0 && Npc.Subjects[0].Lines.Num() > 0)
            {
                const TArray<FString>& Lines = Npc.Subjects[0].Lines;
                AddMessage(TEXT("Bandit boss"), Lines[BossTalkCursor % Lines.Num()]);
                ++BossTalkCursor;
            }
        }
        else
        {
            AddMessage(TEXT("Bandit boss"), BossLine(StageLineId()));
            // Tell the player how to pay, only where a toll is offered (Q while facing the boss).
            if (TollNow() > 0)
            {
                AddMessage(TEXT("Demo"), FString::Printf(TEXT("Press Q facing the boss to pay the toll (%d gold)."), TollNow()));
            }
        }
        break;

    case EDDDemoKind::StoreroomDoor:
        // T003 D6 (PROPOSAL CD-122): E = break, Q = pick_lock. Both only while the door is closed.
        // T008 old-door: both go through AttemptDoor like every other door (a roll, a thief check, the deed).
        // No reward; the door never re-locks.
        if (!Puzzle->IsDoorOpen())
        {
            if (bAlt)
            {
                StartPick(Target);
            }
            else
            {
                BreakTarget(Target);
            }
        }
        break;

    case EDDDemoKind::SecretDoor:
        // sw-doors (T007): a hidden secret door has no E or Q action; F searches (FindSecretDoor).
        break;

    case EDDDemoKind::StuckDoor:
        // T003 D5: E is the break. Q does nothing here. T006 point 6: the same three-press count as BreakTarget.
        if (!bAlt && StuckDoor == Target)
        {
            BreakTarget(Target);
        }
        break;

    case EDDDemoKind::Door:
        // T004 part B: E toggles the linked floor door (plain, or a found, unlocked or broken one). Q does nothing.
        if (!bAlt && Target->LinkedDoor.IsValid())
        {
            // T008 sound: only when the door accepted the toggle (ToggleDoor returns false when it refuses).
            if (Target->LinkedDoor->ToggleDoor())
            {
                DDSound::PlayAt(GetWorld(), FName(TEXT("snd_door_open")), Target->LinkedDoor->GetActorLocation()); // T008 sound
            }
        }
        break;

    case EDDDemoKind::Figure:
    {
        const FString OreKey = ErrandFigureKey(GetWorld());
        const FString State = Quest->GetRecord(OreKey).State;
        if (State == TEXT("not_offered") && !bOfferHeard)
        {
            AddQuestStep(Quest->Offer(OreKey, 0, Day));
            bOfferHeard = true;
        }
        else if (State == TEXT("not_offered") || State == TEXT("declined"))
        {
            AddQuestStep(bAlt ? Quest->Decline(OreKey, 0, Day) : Quest->Accept(OreKey, 0, Day));
        }
        else if (!bAlt)
        {
            AddQuestStep(Quest->Report(OreKey, TEXT("sewer_grate"), 0, Day, FMath::FRand() * 0.999f));
        }
        break;
    }
    }
}

void ADDDemoDirector::HandleDoorOpened(const FString& OpenedVia)
{
    // T006 point 1: the storeroom seal is the imported storeroom_seal layout piece; it goes when the door opens.
    HideLayoutPiece(TEXT("storeroom_storeroom_seal_2"));
    if (StoreroomDoor)
    {
        StoreroomDoor->Destroy();
        StoreroomDoor = nullptr;
    }
    // T004 part B: the locked floor door (e08) opens with the lock, and its E marker then toggles it.
    if (ADDFloorDoor* E08 = FindFloorDoor(TEXT("e08")))
    {
        E08->OpenFromUnlock();
        SpawnDoorMarker(E08);
    }
    // sw-doors (T007): the store is the authority that SyncDoors reads, so e08 is recorded open there (idempotent).
    if (UDDGameStore* Store = UDDGameStore::Get(GetWorld()))
    {
        Store->MarkDoorOpen(TEXT("e08"));
    }
    if (OpenedVia != TEXT("puzzle"))
    {
        AddMessage(TEXT("Log"), PuzzleString(TEXT("str.log.door_other")));
    }
    AddMessage(TEXT("Demo"), FDDRules::Get().Word(FName(TEXT("storeroom_door_opens"))));
}

void ADDDemoDirector::HandleMagicInteract(ADDDemoInteractable* Target)
{
    // T003 D6 (PROPOSAL CD-122, CD-120): M = magic_key route on the storeroom door, only while it is closed.
    // T008 look-2 (team decision, see work/T008/design/decisions-look-2.md): the magic key is used up.
    // T008 old-door: M goes through AttemptDoor "key" (MagicTarget -> DDDoors::Key), which uses up the key and records the deed.
    if (bDemoOver || !Target)
    {
        return;
    }
    if (Target->Kind == EDDDemoKind::StoreroomDoor && !Puzzle->IsDoorOpen())
    {
        MagicTarget(Target);
    }
}

void ADDDemoDirector::FindSecretDoor(const FString& FoundVia)
{
    // T003 D4: once only. T004 part B: the e09 door stops looking like stone, becomes a door, and gets its E marker.
    // Reveals new_room. RevealPieces("e09") is never called.
    if (!SecretDoor)
    {
        return;
    }
    if (ADDFloorDoor* E09 = FindFloorDoor(TEXT("e09")))
    {
        E09->Reveal();
        SpawnDoorMarker(E09);
    }
    if (Floor)
    {
        Floor->RevealPieces(FName(TEXT("new_room")));
    }
    // PROPOSAL text for the Narrative Designer to replace.
    // T007: a load reveals the room again without a second message.
    if (FoundVia != TEXT("load"))
    {
        AddMessage(TEXT("Log"), FDDRules::Get().Word(FName(TEXT("hidden_door_found"))));
    }
    SecretDoor->Destroy();
    SecretDoor = nullptr;
}

void ADDDemoDirector::BreakStuckDoor()
{
    // T003 D5: once only. T004 part B: the break opens the e13 door model and gives it an E marker. No strength check (PROPOSAL).
    if (!StuckDoor)
    {
        return;
    }
    if (ADDFloorDoor* E13 = FindFloorDoor(TEXT("e13")))
    {
        E13->Break();
        DDSound::PlayAt(GetWorld(), FName(TEXT("snd_door_stuck")), E13->GetActorLocation()); // T008 sound
        SpawnDoorMarker(E13);
    }
    // PROPOSAL text for the Narrative Designer to replace.
    AddMessage(TEXT("Log"), FDDRules::Get().Word(FName(TEXT("stuck_door_breaks"))));
    StuckDoor->Destroy();
    StuckDoor = nullptr;
}

ADDFloorDoor* ADDDemoDirector::FindFloorDoor(const FString& DoorId) const
{
    // Floor doors carry DDType:door and DDId:<id> (set by DDSpawnFloorDoor). The hall strip under the door does not.
    const FName TypeTag(TEXT("DDType:door"));
    const FName IdTag(*FString::Printf(TEXT("DDId:%s"), *DoorId));
    for (TActorIterator<ADDFloorDoor> It(GetWorld()); It; ++It)
    {
        if (It->ActorHasTag(TypeTag) && It->ActorHasTag(IdTag))
        {
            return *It;
        }
    }
    return nullptr;
}

void ADDDemoDirector::SpawnDoorMarker(ADDFloorDoor* Door)
{
    if (!Door)
    {
        return;
    }
    // The marker sits above the door's centre. Its E key toggles the linked door (PromptFor and HandleInteract, kind Door).
    ADDDemoInteractable* Marker = SpawnInteractable(EDDDemoKind::Door, Door->GetDoorId(), TEXT("Door"),
                                                    Door->GetActorLocation() + FVector(0.f, 0.f, 110.f), CubePath,
                                                    FVector(0.05f, 0.05f, 0.05f), FLinearColor(0.3f, 0.18f, 0.08f));
    if (Marker)
    {
        Marker->LinkedDoor = Door;
    }
}

void ADDDemoDirector::SpawnPlainDoorMarkers()
{
    // T006 point 5: a marker for every floor door except e08, e09 and e13, which have their own markers.
    // Collect first, then spawn: spawning markers while iterating the floor doors would be unsafe.
    TArray<ADDFloorDoor*> Plain;
    for (TActorIterator<ADDFloorDoor> It(GetWorld()); It; ++It)
    {
        const FString Id = It->GetDoorId();
        if (Id == TEXT("e08") || Id == TEXT("e09") || Id == TEXT("e13"))
        {
            continue;
        }
        Plain.Add(*It);
    }
    for (ADDFloorDoor* Door : Plain)
    {
        SpawnDoorMarker(Door);
    }
}

void ADDDemoDirector::RefreshDebugNotes()
{
    if (!DebugNotes)
    {
        return;
    }
    // Refresh only this director's two lines (indices 0 and 1). Lines written by other code are kept until that code
    // changes or removes them; this function never calls Clear().
    FString Door = Puzzle->IsDoorOpen() ? FString::Printf(TEXT("open (via %s)"), *Puzzle->GetOpenedVia()) : TEXT("sealed");
    const FString PuzzleText = FString::Printf(TEXT("Storeroom puzzle: %s   door: %s   progress: %s"), *Puzzle->GetStateName(), *Door,
                                               *FString::Join(Puzzle->GetProgress(), TEXT(" > ")));
    const FDDQuestRecord Rec = Quest->GetRecord(Hero);
    FString QuestText = TEXT("Quest (Mysterious Figure): ") + Rec.State;
    if (!Rec.Chain.IsEmpty())
    {
        QuestText += TEXT("   chain: ") + Rec.Chain;
    }
    const FLinearColor DefaultColour(0.85f, 0.9f, 1.f);
    const int32 Count = DebugNotes->GetLines().Num();
    if (Count > 0)
    {
        DebugNotes->SetLine(0, PuzzleText, DefaultColour);
    }
    else
    {
        DebugNotes->AddLine(PuzzleText, DefaultColour);
    }
    if (Count > 1)
    {
        DebugNotes->SetLine(1, QuestText, DefaultColour);
    }
    else
    {
        DebugNotes->AddLine(QuestText, DefaultColour);
    }
}

TArray<FString> ADDDemoDirector::GetStatusLines() const
{
    TArray<FString> Lines;
    // T008 (sw-map-marks): the place is the whole room under the hero, by the map's PlaceName rule,
    // not only a site near the room's centre.
    FString Where = TEXT("-");
    APlayerController* LocPC = UGameplayStatics::GetPlayerController(this, 0);
    APawn* LocPawn = LocPC ? LocPC->GetPawn() : nullptr;
    if (LocPawn && Minimap.HasFloor() && CellSize > 0.f)
    {
        const FVector LocOrigin = Floor ? Floor->GetActorLocation() : FVector::ZeroVector;
        const FVector LocP = LocPawn->GetActorLocation();
        const FIntPoint LocCell(FMath::RoundToInt((LocP.X - LocOrigin.X) / CellSize),
                                FMath::RoundToInt((LocP.Y - LocOrigin.Y) / CellSize));
        const FString LocName = Minimap.PlaceName(LocCell);
        if (!LocName.IsEmpty())
        {
            Where = LocName;
        }
    }
    Lines.Add(TEXT("Location: ") + Where);
    return Lines;
}

void ADDDemoDirector::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    // T008 sw-purse-taken: a purse already taken in an earlier session has its layout piece hidden here, once the
    // layout has placed its pieces (every BeginPlay has run before the first Tick).
    if (bPurseHidePending)
    {
        bPurseHidePending = false;
        HideLayoutPiece(TEXT("barracks_purse"));
    }
    RefreshDebugNotes();
    // sw-doors (T007): four checks a second are enough for a door result.
    DoorCheckTimer += DeltaSeconds;
    if (DoorCheckTimer >= 0.25f)
    {
        DoorCheckTimer = 0.f;
        TickDoors();
    }
    // The win page (after the descent): after 1.5 s, E goes back to the town. There is no title screen yet, so the town
    // is the return. The raw key is polled because the pawn's input is off at the win.
    if (bDemoOver)
    {
        WinElapsed += DeltaSeconds;
        APlayerController* WinPC = UGameplayStatics::GetPlayerController(this, 0);
        if (WinElapsed > 1.5f && WinPC && WinPC->WasInputKeyJustPressed(EKeys::E))
        {
            ReturnFromWin();
        }
    }
    APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
    APawn* Pawn = PC ? PC->GetPawn() : nullptr;
    if (!Pawn || NodeGrid.Num() == 0)
    {
        return;
    }

    if (!bPlayerPlaced)
    {
        const FVector Start = bHasStartPlatform ? StartPlatformSpawn : NodeLocation(TEXT("town_entrance")) + FVector(0.f, 0.f, 110.f);
        Pawn->SetActorLocation(Start, false, nullptr, ETeleportType::TeleportPhysics);
        PC->SetControlRotation(FRotator(-10.f, 90.f, 0.f));
        SafeLocation = Start;
        bPlayerPlaced = true;
        return;
    }

    const FVector P = Pawn->GetActorLocation();
    if (P.Z < -800.f)
    {
        Pawn->SetActorLocation(SafeLocation, false, nullptr, ETeleportType::TeleportPhysics);
        return;
    }

    // T008 minimap: the hero's cell and facing go to the HUD every frame; the fog is revealed from the hero's cell.
    // Revealing every frame also picks up a door opened or a secret found elsewhere, at once.
    if (Minimap.HasFloor() && CellSize > 0.f)
    {
        const FVector MapOrigin = Floor ? Floor->GetActorLocation() : FVector::ZeroVector;
        const FIntPoint HeroCell(FMath::RoundToInt((P.X - MapOrigin.X) / CellSize),
                                 FMath::RoundToInt((P.Y - MapOrigin.Y) / CellSize));
        if (ADDDemoHUD* MapHud = Cast<ADDDemoHUD>(PC->GetHUD()))
        {
            MapHud->MapSource = &Minimap;   // T008: the HUD draws this map, the one that holds the fog
            MapHud->MapHeroCell = HeroCell;
            // T008: the arrow angle is measured from screen-up. Grid x is world X (right), grid y is world Y (down),
            // so world yaw 0 (facing +X) must point right: angle = yaw + 90. Confirmed in the run-6 picture only after the next run.
            MapHud->MapHeroDeg = PC->GetControlRotation().Yaw + 90.f;
        }
        RevealMapFog(Minimap, UDDGameStore::Get(GetWorld()), HeroCell);
    }

    // Solid ground under the hero is where a fall puts them back. A short downward trace finds the floor;
    // a pawn in the air (jump, fall, ledge) does not move the safe place.
    {
        FHitResult GroundHit;
        FCollisionQueryParams GroundQuery;
        GroundQuery.AddIgnoredActor(Pawn);
        const bool bOnGround = GetWorld() && GetWorld()->LineTraceSingleByChannel(
            GroundHit, P + FVector(0.f, 0.f, 50.f), P - FVector(0.f, 0.f, 150.f), ECC_Visibility, GroundQuery);
        if (bOnGround)
        {
            SafeLocation = P;
        }
    }

    // Arrival at map places: the quest core decides what (if anything) an arrival means.
    TSet<FString> Now;
    const float Radius = CellSize * 0.42f;
    for (const auto& Pair : NodeGrid)
    {
        const FVector L = NodeLocation(Pair.Key);
        if (FVector::Dist2D(L, P) < Radius && FMath::Abs(P.Z - L.Z) < 300.f)
        {
            Now.Add(Pair.Key);
        }
    }
    const FString OreKey = ErrandFigureKey(GetWorld());
    for (const FString& Id : Now)
    {
        if (!OccupiedNodes.Contains(Id))
        {
            const FDDQuestStep Step = Quest->Observe(OreKey, Id, TEXT(""), Day);
            if (Step.Lines.Num() > 0)
            {
                AddQuestStep(Step);
            }
        }
    }
    OccupiedNodes = MoveTemp(Now);
}
