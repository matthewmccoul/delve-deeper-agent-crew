// Hand-written. PROPOSAL, NOT RUN - Unreal missing.
#include "DDFloorMapActor.h"

#include "DDText.h"

#include "dd/map.h"
#include "dd/json.h"
#include "dd/ddsquare_layout.h"
#include "dd/ddfloor_floors.h"
#include "dd/ddfloor_walls.h"
#include "dd/ddfloor_torches.h"
#include "dd/ddfloor_stone.h"
#include "dd/ddfloor_doors.h"
#include "DDFloorDoor.h"

#include "Components/StaticMeshComponent.h"
#include "ProceduralMeshComponent.h"
#include "EngineUtils.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"

#if WITH_EDITOR
#include "Editor.h"
#include "Framework/Notifications/NotificationManager.h"
#include "Widgets/Notifications/SNotificationList.h"
#endif

DEFINE_LOG_CATEGORY_STATIC(LogDDFloor, Log, All);

namespace
{
// Colour from the text of a type or door name, so no name is listed in code.
// PROPOSAL (T003 stone look): the hash now picks from the style-guide palette instead of a saturated hue,
// so these pieces (node slabs, slot markers, door slabs) no longer paint mint.
FLinearColor ColorFromText(const FString& Text)
{
    const FLinearColor Palette[] = {DDStone::Dungeon(), DDStone::Umber(), DDStone::OldGold(), DDStone::RotGreen()};
    return Palette[GetTypeHash(Text) % 4];
}

AStaticMeshActor* SpawnPiece(UWorld* World, AActor* Owner, UStaticMesh* Mesh, const FVector& Location,
                             const FRotator& Rotation, const FVector& Scale, const FLinearColor& Color,
                             const FString& Label, const TArray<FName>& Tags)
{
    FActorSpawnParameters Params;
    Params.Owner = Owner;
    AStaticMeshActor* Piece = World->SpawnActor<AStaticMeshActor>(Location, Rotation, Params);
    if (!Piece)
    {
        return nullptr;
    }
    Piece->SetMobility(EComponentMobility::Movable);
    Piece->SetActorTickEnabled(false);  // T006: pieces do not tick (speed)
    UStaticMeshComponent* Component = Piece->GetStaticMeshComponent();
    Component->SetStaticMesh(Mesh);
    Piece->SetActorScale3D(Scale);
    UMaterialInterface* Base =
        LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
    if (Base)
    {
        UMaterialInstanceDynamic* Material = Component->CreateDynamicMaterialInstance(0, Base);
        if (Material)
        {
            Material->SetVectorParameterValue(TEXT("Color"), Color);
        }
    }
    Piece->Tags = Tags;
    Piece->AttachToActor(Owner, FAttachmentTransformRules::KeepWorldTransform);
#if WITH_EDITOR
    Piece->SetActorLabel(Label);
#endif
    return Piece;
}
// Shell geometry (world-shell-s1 sections 4, 6, 7, 9). Rects are owner-relative.
constexpr double ShellPitch = ddsq::Pitch;   // one source for the pitch (ddsquare_layout.h)
constexpr double RoomHalf = 350.0;     // REFERENCE: room footprint 700 (floor1_map.json room_footprint)
constexpr double HallHalfLong = 50.0;  // hall 100 long between room faces (world-shell-s1 section 4)

// Room footprint of a node that spans SpanX by SpanY cells (CD-71): the outer faces of its first and last cells.
FDDRect NodeRoom(int32 CellX, int32 CellY, int32 SpanX, int32 SpanY)
{
    return FDDRect{ShellPitch * CellX - RoomHalf, ShellPitch * (CellX + SpanX - 1) + RoomHalf,
                   ShellPitch * CellY - RoomHalf, ShellPitch * (CellY + SpanY - 1) + RoomHalf};
}

FDDRect ExpandRect(const FDDRect& Rect, double By)
{
    return FDDRect{Rect.MinX - By, Rect.MaxX + By, Rect.MinY - By, Rect.MaxY + By};
}

// Hidden-until-found rooms (ui-shell.md v0.3 sections 1a, 2a; CD-47). The map marks hidden_cache with
// "hidden": true; new_room is behind the secret door e09 and is named here as well (CD-47).
bool IsHiddenRoom(const dd::map::Node& N)
{
    return N.hidden || N.id == "new_room";
}

// True when a gap's along-range lies inside the face of its room (the walls spawner drops gaps that do not).
bool GapInsideFace(const FDDRect& Room, const FDDGap& Gap)
{
    if (Gap.Side <= 1)
    {
        return Gap.Span.MinX >= Room.MinX && Gap.Span.MaxX <= Room.MaxX;
    }
    return Gap.Span.MinY >= Room.MinY && Gap.Span.MaxY <= Room.MaxY;
}

// Gap side rule (contracts section 2; world-shell-s1 section 6): 0 = -Y, 1 = +Y, 2 = -X, 3 = +X.
int32 SideOf(const FDDRect& Room, double Cx, double Cy)
{
    if (Cy >= Room.MaxY) return 1;
    if (Cy <= Room.MinY) return 0;
    if (Cx >= Room.MaxX) return 3;
    return 2;
}

// Opening on one face of a room (reference BuildWalls): the along range is the hall rect's own extent
// (grid rule, ddsquare_layout.h HallRect), not a fixed width. Side 0 = -Y, 1 = +Y, 2 = -X, 3 = +X.
// The face line is the room's edge on that side. No hiding: walls are never hidden by a hall.
FDDGap MakeGap(const FDDRect& Room, int32 Side, const FDDRect& Hall)
{
    FDDGap Gap{};
    Gap.Side = Side;
    Gap.HideId = FName();
    if (Side == 0 || Side == 1)
    {
        const double Face = (Side == 0) ? Room.MinY : Room.MaxY;
        Gap.Span.MinX = Hall.MinX;
        Gap.Span.MaxX = Hall.MaxX;
        Gap.Span.MinY = Face;
        Gap.Span.MaxY = Face;
    }
    else
    {
        const double Face = (Side == 2) ? Room.MinX : Room.MaxX;
        Gap.Span.MinY = Hall.MinY;
        Gap.Span.MaxY = Hall.MaxY;
        Gap.Span.MinX = Face;
        Gap.Span.MaxX = Face;
    }
    return Gap;
}

// T006 halls (brief T006-sw-halls): a corridor node is a 300 by 300 square. Each join with a corridor gets an arm
// (a strip between its two bridges) and two bridges, one at each end. Real rooms keep the 700 footprint.
constexpr double CorridorHalf = 150.0;    // corridor square 300 by 300
constexpr double ArmWide = 300.0;         // arm width, every corridor join
constexpr double BridgeLong = 100.0;      // each bridge runs 100 from its end rectangle to the arm
constexpr double BridgeWide = 260.0;      // bridge with no door
constexpr double DoorBridgeWide = 200.0;  // bridge carrying the join's door (dd_doors::DOOR_WIDTH)
// Debug marks (site balls, slot balls) are not spawned in play; the map checks do not read them.
constexpr bool bShowDebugMarks = false;

// A corridor node: no insideRoom and type "corridor" (the map's corridor cells are 1 by 1).
bool IsCorridor(const dd::map::Node& N)
{
    return N.insideRoom.empty() && N.type == "corridor";
}

// Corridor square (owner-relative), centred on its cell.
FDDRect CorridorRect(int32 CellX, int32 CellY)
{
    return FDDRect{ShellPitch * CellX - CorridorHalf, ShellPitch * CellX + CorridorHalf,
                   ShellPitch * CellY - CorridorHalf, ShellPitch * CellY + CorridorHalf};
}

// A rectangle from one along-range to another, centred on a cross line. bAlongX: the run is along X.
FDDRect HallStrip(double Start, double Finish, double Cross, double Wide, bool bAlongX)
{
    if (bAlongX)
    {
        return FDDRect{Start, Finish, Cross - Wide / 2.0, Cross + Wide / 2.0};
    }
    return FDDRect{Cross - Wide / 2.0, Cross + Wide / 2.0, Start, Finish};
}

// An arm: the 300-wide strip between the two bridges of one corridor join.
struct FHallArm
{
    FDDRect Rect;
    FString Id;
    bool bAlongX;  // the join's direction (a 300 by 300 arm has no shape to tell it by)
};

// A bridge: 100 long, from an end rectangle to an arm. It has a gap in the end's face (EndSide) and in the arm's
// face (ArmSide). A door bridge (bDoor) carries the join's door; bAlongX is the join's direction.
struct FHallBridge
{
    FDDRect Rect;
    FDDRect End;
    int32 EndSide;
    FDDRect Arm;
    int32 ArmSide;
    FString Id;
    FString Door;
    bool bDoor;     // a door call goes here (200 wide)
    bool bTagged;   // this bridge carries the join's DDDoor tag (one tag per join)
    bool bAlongX;
};

// Shell pieces carry one of these tags; ClearFloor removes them by tag (they are owned, not attached).
bool IsShellPiece(const AActor* Actor)
{
    static const FName ShellTags[] = {FName(TEXT("DDType:floor")), FName(TEXT("DDType:ceiling")),
                                      FName(TEXT("DDType:wall")), FName(TEXT("DDType:wall_band"))};
    for (const FName& Tag : Actor->Tags)
    {
        for (const FName& Shell : ShellTags)
        {
            if (Tag == Shell)
            {
                return true;
            }
        }
    }
    return false;
}
}  // namespace

ADDFloorMapActor::ADDFloorMapActor()
{
    PrimaryActorTick.bCanEverTick = true;  // T004 round 2: torch flicker (play only, see Tick)
    MapFile = TEXT("floor1_map_16.json");  // T006 step 1: 16 by 16 floor (old floor1_map_squares.json kept)
    CellSize = static_cast<float>(ddsq::Pitch);
    USceneComponent* Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
    SetRootComponent(Root);
}

// Shows again the pieces hidden under one id (tag DDHidden:<id>, ui-shell.md v0.3 sections 1a, 2a). Pieces are
// not destroyed, so the counts are unchanged. Nothing calls this yet: the game copy has no minimap reveal trigger.
void ADDFloorMapActor::RevealPieces(FName RevealId)
{
    UWorld* World = GetWorld();
    if (!World || RevealId.IsNone())
    {
        return;
    }
    const FName RevealTag(*FString::Printf(TEXT("DDHidden:%s"), *RevealId.ToString()));
    for (TActorIterator<AActor> It(World); It; ++It)
    {
        AActor* Actor = *It;
        if (Actor && Actor->GetOwner() == this && Actor->Tags.Contains(RevealTag))
        {
            Actor->SetActorHiddenInGame(false);
#if WITH_EDITOR
            Actor->SetIsTemporarilyHiddenInEditor(false);
#endif
        }
    }
}

// T004 round 2: torch flicker, reference DDDemoDirector.cpp 1460-1472. TorchClock advances with game time.
void ADDFloorMapActor::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    TorchClock += DeltaSeconds;
    DDUpdateTorchFlicker(TorchFlicker, TorchClock, bTorchesOn, TorchScale);
}

// Reference DDDemoDirector.cpp 1222-1253: on/off, and brightness doubles or halves (clamp 1/1024..1024).
void ADDFloorMapActor::ToggleTorches()
{
    bTorchesOn = !bTorchesOn;
}

void ADDFloorMapActor::ScaleTorchBrightness(bool bBrighter)
{
    TorchScale = bBrighter ? TorchScale * 2.f : TorchScale * 0.5f;
    TorchScale = FMath::Clamp(TorchScale, 1.f / 1024.f, 1024.f);
}

void ADDFloorMapActor::ClearFloor()
{
    ClearThemedSurfaces();
    TorchFlicker.Reset();
    TArray<AActor*> Attached;
    GetAttachedActors(Attached);
    for (AActor* Piece : Attached)
    {
        if (Piece)
        {
            Piece->Destroy();
        }
    }

    // Shell pieces are owned by this actor, not attached to it: remove them by tag.
    UWorld* World = GetWorld();
    if (!World)
    {
        return;
    }
    TArray<AActor*> Owned;
    for (TActorIterator<AActor> It(World); It; ++It)
    {
        AActor* Actor = *It;
        if (Actor && Actor->GetOwner() == this && IsShellPiece(Actor))
        {
            Owned.Add(Actor);
        }
    }
    for (AActor* Actor : Owned)
    {
        Actor->Destroy();
    }
}

void ADDFloorMapActor::BuildFloor()
{
    ClearThemedSurfaces();
    UWorld* World = GetWorld();
    if (!World)
    {
        return;
    }

    FString Text;
    FString Error;
    if (!DDText::LoadDataFile(MapFile, Text, Error))
    {
        ReportProblem(TEXT("LOAD"), Error);
        return;
    }
    dd::map::FloorMap Map;
    dd::map::Issue Issue;
    if (!dd::map::fromText(DDText::ToStd(Text), Map, Issue))
    {
        ReportProblem(DDText::FromStd(Issue.code), DDText::FromStd(Issue.detail));
        return;
    }
    for (const dd::map::Issue& Found : dd::map::validate(Map))
    {
        ReportProblem(DDText::FromStd(Found.code), DDText::FromStd(Found.detail));
    }

    // Spans are read from the map text (F1; CD-71, ISSUE 4): the map struct has no span fields.
    // An absent span_x or span_y reads as 1. Unreadable text is reported. Hall rects are not read from the file:
    // the reference derives them from the grid (ddsq::HallRect), and so does the edge loop.
    TMap<FString, FIntPoint> NodeSpans;
    dd::json::Value Doc;
    dd::json::Error JsonError;
    if (!dd::json::parse(DDText::ToStd(Text), Doc, JsonError))
    {
        ReportProblem(TEXT("SPAN_READ"), DDText::FromStd(JsonError.describe()));
    }
    else
    {
        if (const dd::json::Value* Nodes = Doc.find("nodes"))
        {
            for (const dd::json::Value& Item : Nodes->items)
            {
                const dd::json::Value* Id = Item.find("id");
                const dd::json::Value* SpanX = Item.find("span_x");
                const dd::json::Value* SpanY = Item.find("span_y");
                if (!Id || !Id->isString())
                {
                    continue;
                }
                const int32 SpanCountX = (SpanX && SpanX->isNumber()) ? static_cast<int32>(SpanX->number) : 1;
                const int32 SpanCountY = (SpanY && SpanY->isNumber()) ? static_cast<int32>(SpanY->number) : 1;
                NodeSpans.Add(DDText::FromStd(Id->string), FIntPoint(SpanCountX, SpanCountY));
            }
        }
    }

    UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
    UStaticMesh* Sphere = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    if (!Cube || !Sphere)
    {
        ReportProblem(TEXT("MESH"), TEXT("engine basic shape meshes not found"));
        return;
    }

    ClearFloor();
    const FVector Origin = GetActorLocation();
    int32 NodeCount = 0;
    int32 EdgeCount = 0;

    // Squares grid (ddsquare_layout.h): a cell centre is Pitch apart; CellSize no longer moves geometry.
    auto NodeLocation = [&](const dd::map::Node& N) {
        return Origin + FVector(static_cast<float>(N.x * ddsq::Pitch), static_cast<float>(N.y * ddsq::Pitch), 0.f);
    };
    // Span of a node from the map text (default 1x1); a room is its own host.
    auto SpanOf = [&](const dd::map::Node& N) {
        const FString Key = DDText::FromStd(N.id);
        return NodeSpans.Contains(Key) ? NodeSpans[Key] : FIntPoint(1, 1);
    };
    // Site inside a room: its host node decides where the site sits.
    auto HostOf = [&](const dd::map::Node& N) -> const dd::map::Node* {
        if (N.insideRoom.empty())
        {
            return &N;
        }
        const dd::map::Node* Host = Map.node(N.insideRoom);
        return Host ? Host : &N;
    };
    // Centre of the host's room rectangle, in world space.
    auto HostCentre = [&](const dd::map::Node& N) {
        const dd::map::Node* Host = HostOf(N);
        const FIntPoint S = SpanOf(*Host);
        const ddsq::Rect Room = ddsq::RoomRect(Host->x, Host->y, S.X, S.Y);
        return Origin + FVector(static_cast<float>(Room.CenterX()), static_cast<float>(Room.CenterY()), 0.f);
    };

    // T006: a join with a corridor at one or both ends gets an arm and two bridges (plan below); the piece loop,
    // the hall loop and the shell loops all read the same lists.
    auto CorridorJoin = [&](const dd::map::Edge& E) {
        const dd::map::Node* From = Map.node(E.from);
        const dd::map::Node* To = Map.node(E.to);
        return From && To && (IsCorridor(*HostOf(*From)) || IsCorridor(*HostOf(*To)));
    };
    TArray<FHallArm> CorridorArms;
    TArray<FHallBridge> CorridorBridges;
    for (const dd::map::Edge& E : Map.edges)
    {
        if (!CorridorJoin(E))
        {
            continue;
        }
        const dd::map::Node* From = Map.node(E.from);
        const dd::map::Node* To = Map.node(E.to);
        const dd::map::Node* FromHost = HostOf(*From);
        const dd::map::Node* ToHost = HostOf(*To);
        const FIntPoint FromSpan = SpanOf(*FromHost);
        const FIntPoint ToSpan = SpanOf(*ToHost);
        ddsq::Cell CellA;
        ddsq::Cell CellB;
        if (!ddsq::FindHallCells(FromHost->x, FromHost->y, FromSpan.X, FromSpan.Y, ToHost->x, ToHost->y, ToSpan.X,
                                 ToSpan.Y, CellA, CellB))
        {
            ReportProblem(TEXT("EDGE_NOT_ORTHOGONAL"), DDText::FromStd(E.id));
            continue;
        }
        const bool bAlongX = CellA.y == CellB.y;
        const bool bFromCorr = IsCorridor(*FromHost);
        const bool bToCorr = IsCorridor(*ToHost);
        const bool bBothCorr = bFromCorr && bToCorr;
        // The cross line runs through the corridor's centre, so the arm and both bridges are centred on it.
        const dd::map::Node* CorrHost = bFromCorr ? FromHost : ToHost;
        const double Cross = ShellPitch * static_cast<double>(bAlongX ? CorrHost->y : CorrHost->x);
        // Each end's rectangle: a corridor square, or a real room's footprint.
        const FDDRect FromEnd = bFromCorr ? CorridorRect(FromHost->x, FromHost->y)
                                          : NodeRoom(FromHost->x, FromHost->y, FromSpan.X, FromSpan.Y);
        const FDDRect ToEnd = bToCorr ? CorridorRect(ToHost->x, ToHost->y)
                                      : NodeRoom(ToHost->x, ToHost->y, ToSpan.X, ToSpan.Y);
        auto AlongLo = [&](const FDDRect& R) { return bAlongX ? R.MinX : R.MinY; };
        auto AlongHi = [&](const FDDRect& R) { return bAlongX ? R.MaxX : R.MaxY; };
        auto AlongCentre = [&](const FDDRect& R) { return bAlongX ? (R.MinX + R.MaxX) * 0.5 : (R.MinY + R.MaxY) * 0.5; };
        // Low end is the one with the smaller along-axis centre.
        const bool bFromIsLo = AlongCentre(FromEnd) < AlongCentre(ToEnd);
        const FDDRect LoEnd = bFromIsLo ? FromEnd : ToEnd;
        const FDDRect HiEnd = bFromIsLo ? ToEnd : FromEnd;
        // Door rules: a corridor-corridor join puts its door in the from-end bridge (a plain one has none, and is
        // tagged only); a corridor-room join puts its door in the room-end bridge, plain doors included as on every hall.
        const bool bFromPlain = E.door == "plain";
        const bool bFromDoor = bBothCorr ? !bFromPlain : !bFromCorr;
        const bool bToDoor = !bBothCorr && !bToCorr;
        const bool bFromTag = bBothCorr || !bFromCorr;
        const bool bToTag = !bBothCorr && !bToCorr;
        const bool bLoDoor = bFromIsLo ? bFromDoor : bToDoor;
        const bool bHiDoor = bFromIsLo ? bToDoor : bFromDoor;
        const bool bLoTag = bFromIsLo ? bFromTag : bToTag;
        const bool bHiTag = bFromIsLo ? bToTag : bFromTag;
        // Arm between the two bridges: each bridge is 100 long, so the arm is the gap less 200.
        const double LoFace = AlongHi(LoEnd);
        const double HiFace = AlongLo(HiEnd);
        const double ArmLo = LoFace + BridgeLong;
        const double ArmHi = HiFace - BridgeLong;
        if (ArmHi <= ArmLo)
        {
            ReportProblem(TEXT("EDGE_TOO_SHORT"), DDText::FromStd(E.id));
            continue;
        }
        const FString Id = DDText::FromStd(E.id);
        const FString Door = DDText::FromStd(E.door);
        const FDDRect ArmRect = HallStrip(ArmLo, ArmHi, Cross, ArmWide, bAlongX);
        CorridorArms.Add(FHallArm{ArmRect, Id, bAlongX});

        FHallBridge Lo;
        Lo.Rect = HallStrip(LoFace, ArmLo, Cross, bLoDoor ? DoorBridgeWide : BridgeWide, bAlongX);
        Lo.End = LoEnd;
        Lo.EndSide = bAlongX ? 3 : 1;  // +X or +Y: the end's face toward the arm
        Lo.Arm = ArmRect;
        Lo.ArmSide = bAlongX ? 2 : 0;  // -X or -Y: the arm's low face
        Lo.Id = Id;
        Lo.Door = Door;
        Lo.bDoor = bLoDoor;
        Lo.bTagged = bLoTag;
        Lo.bAlongX = bAlongX;
        CorridorBridges.Add(Lo);

        FHallBridge Hi;
        Hi.Rect = HallStrip(ArmHi, HiFace, Cross, bHiDoor ? DoorBridgeWide : BridgeWide, bAlongX);
        Hi.End = HiEnd;
        Hi.EndSide = bAlongX ? 2 : 0;  // -X or -Y: the end's face toward the arm
        Hi.Arm = ArmRect;
        Hi.ArmSide = bAlongX ? 3 : 1;  // +X or +Y: the arm's high face
        Hi.Id = Id;
        Hi.Door = Door;
        Hi.bDoor = bHiDoor;
        Hi.bTagged = bHiTag;
        Hi.bAlongX = bAlongX;
        CorridorBridges.Add(Hi);
    }

    for (const dd::map::Node& N : Map.nodes)
    {
        const FString Id = DDText::FromStd(N.id);
        const FString Type = DDText::FromStd(N.type);
        const FLinearColor Color = ColorFromText(Type);
        TArray<FName> PieceTags;
        PieceTags.Add(FName(*FString::Printf(TEXT("DDId:%s"), *Id)));
        PieceTags.Add(FName(*FString::Printf(TEXT("DDType:%s"), *Type)));
        const FString Label = FString::Printf(TEXT("%s (%s)"), *Id, *Type);

        if (N.insideRoom.empty())
        {
            // A room (or place) is one flat slab over its whole rectangle, 20 thick, centred on z=0.
            const FIntPoint S = SpanOf(N);
            const ddsq::Rect Room = ddsq::RoomRect(N.x, N.y, S.X, S.Y);
            // T006: a corridor node's slab is the 300 by 300 corridor square; a real room keeps its footprint.
            const double SlabX = IsCorridor(N) ? 2.0 * CorridorHalf : Room.SizeX();
            const double SlabY = IsCorridor(N) ? 2.0 * CorridorHalf : Room.SizeY();
            // T004 round 2: the grid's slab is the room's one floor piece (the shell's room floors are no longer spawned).
            PieceTags.Add(FName(TEXT("DDSurface:floor")));
            // T004 round 5: every room slab is spawned visible, as in the reference (no hiding of floor pieces).
            SpawnPiece(World, this, Cube, HostCentre(N), FRotator::ZeroRotator,
                       FVector(static_cast<float>(SlabX / 100.0), static_cast<float>(SlabY / 100.0), 0.2f),
                       Color, Label, PieceTags);
        }
        else if (bShowDebugMarks)
        {
            // A site sits over its host room's centre (debug mark; off in play, T006).
            SpawnPiece(World, this, Sphere, HostCentre(N) + FVector(0.f, 0.f, 120.f), FRotator::ZeroRotator,
                       FVector(0.8f), Color, Label, PieceTags);
        }
        ++NodeCount;

        // Slots (encounters, traps, loot) as small markers in a row above the host room.
        float Offset = -100.f;
        auto AddSlot = [&](const std::string& Slot, const TCHAR* Kind) {
            if (!bShowDebugMarks)
            {
                return;  // T006: slot markers are debug marks; not spawned in play
            }
            TArray<FName> SlotTags;
            const FString SlotId = DDText::FromStd(Slot);
            SlotTags.Add(FName(*FString::Printf(TEXT("DDId:%s"), *SlotId)));
            SlotTags.Add(FName(*FString::Printf(TEXT("DDSlot:%s"), Kind)));
            SpawnPiece(World, this, Sphere, HostCentre(N) + FVector(Offset, 0.f, 260.f), FRotator::ZeroRotator,
                       FVector(0.4f), ColorFromText(FString(Kind)), SlotId, SlotTags);
            Offset += 90.f;
        };
        for (const dd::map::Encounter& E : N.encounters)
        {
            AddSlot(E.slot, TEXT("encounter"));
        }
        for (const dd::map::Trap& T : N.traps)
        {
            AddSlot(T.slot, TEXT("trap"));
        }
        for (const std::string& L : N.lootSlots)
        {
            AddSlot(L, TEXT("loot"));
        }
    }

    for (const dd::map::Edge& E : Map.edges)
    {
        const dd::map::Node* From = Map.node(E.from);
        const dd::map::Node* To = Map.node(E.to);
        if (!From || !To)
        {
            ReportProblem(TEXT("EDGE_NODE"), DDText::FromStd(E.id));
            continue;
        }
        if (CorridorJoin(E))
        {
            continue;  // T006: corridor joins are arms and bridges (built below), not a hall strip
        }
        // One hall strip per join (plain doors included), from the squares grid: the hall between the two
        // host rooms' touching cells. Reference: DDFloorMapActor.cpp squares edge path.
        const dd::map::Node* FromHost = HostOf(*From);
        const dd::map::Node* ToHost = HostOf(*To);
        const FIntPoint FromSpan = SpanOf(*FromHost);
        const FIntPoint ToSpan = SpanOf(*ToHost);
        ddsq::Cell CellA;
        ddsq::Cell CellB;
        if (!ddsq::FindHallCells(FromHost->x, FromHost->y, FromSpan.X, FromSpan.Y, ToHost->x, ToHost->y, ToSpan.X,
                                 ToSpan.Y, CellA, CellB))
        {
            ReportProblem(TEXT("EDGE_NOT_ORTHOGONAL"), DDText::FromStd(E.id));
            continue;
        }
        const ddsq::Rect Hall = ddsq::HallRect(CellA, CellB);
        const FString Id = DDText::FromStd(E.id);
        const FString Door = DDText::FromStd(E.door);
        // T004 door part A: the hall strip overlaps each room slab by 2 at both ends, so no zero-width seam lies on the
        // room face. Growth runs along the hall length (the short side) only. The reference's hall strip does not grow;
        // its room and pattern boxes grow by ExpandBy(2.f) instead, which this port does not copy (sizes are fixed).
        constexpr double HallEndGrow = 2.0;
        const bool bLengthX = Hall.SizeX() < Hall.SizeY();
        const double StripSizeX = Hall.SizeX() + (bLengthX ? 2.0 * HallEndGrow : 0.0);
        const double StripSizeY = Hall.SizeY() + (bLengthX ? 0.0 : 2.0 * HallEndGrow);
        TArray<FName> PieceTags;
        PieceTags.Add(FName(*FString::Printf(TEXT("DDId:%s"), *Id)));
        PieceTags.Add(FName(TEXT("DDSurface:floor")));  // T004 round 2: the grid's hall strip is the hall's one floor piece
        PieceTags.Add(FName(*FString::Printf(TEXT("DDDoor:%s"), *Door)));
        // T004 round 5: every hall strip is spawned visible, as in the reference (no hiding of floor pieces).
        SpawnPiece(World, this, Cube,
                   Origin + FVector(static_cast<float>(Hall.CenterX()), static_cast<float>(Hall.CenterY()), 0.f),
                   FRotator::ZeroRotator,
                   // T004 round 2 (critic finding 2): strip top back at the reference's Z +10 (Z scale 0.2 of a 100-unit
                   // cube, centre at Z 0, so the top is at +10 and the bottom at -10, as the room slab). The 2-unit end
                   // overlap with each room slab is kept (HallEndGrow above).
                   FVector(static_cast<float>(StripSizeX / 100.0), static_cast<float>(StripSizeY / 100.0), 0.2f),
                   ColorFromText(Door), FString::Printf(TEXT("%s [%s]"), *Id, *Door), PieceTags);
        // T004 door part B: one door model per hall, at the hall centre, under the lintel. Edges are the only
        // source of doors; the town entrance's open outer side has no edge, so it gets no door.
        DDSpawnFloorDoor(World, this,
                         Origin + FVector(static_cast<float>(Hall.CenterX()), static_cast<float>(Hall.CenterY()), 0.f),
                         bLengthX, Id, Door);
        ++EdgeCount;
    }

    // T006: arms and bridges are floor strips like the hall strips (DDId and DDSurface:floor; DDDoor on the tagged
    // bridge). A door bridge gets one door call. bAlongX means the run is along X, and DDSpawnFloorDoor's bWalkAlongX
    // true means walk along X (yaw 0), so the door is passed bAlongX unchanged (T006: was !bAlongX, which turned it sideways).
    auto SpawnStrip = [&](const FDDRect& Rect, bool bAlongX, const FString& Id, const FString& Door, bool bTagged,
                          const FString& Label) {
        TArray<FName> StripTags;
        StripTags.Add(FName(*FString::Printf(TEXT("DDId:%s"), *Id)));
        StripTags.Add(FName(TEXT("DDSurface:floor")));
        if (bTagged)
        {
            StripTags.Add(FName(*FString::Printf(TEXT("DDDoor:%s"), *Door)));
        }
        // Same 2-unit overlap at both ends as the hall strips (HallEndGrow), so no seam lies on a face.
        const double Grow = 2.0;
        const double SizeX = (Rect.MaxX - Rect.MinX) + (bAlongX ? 2.0 * Grow : 0.0);
        const double SizeY = (Rect.MaxY - Rect.MinY) + (bAlongX ? 0.0 : 2.0 * Grow);
        const double CentreX = (Rect.MinX + Rect.MaxX) * 0.5;
        const double CentreY = (Rect.MinY + Rect.MaxY) * 0.5;
        SpawnPiece(World, this, Cube,
                   Origin + FVector(static_cast<float>(CentreX), static_cast<float>(CentreY), 0.f),
                   FRotator::ZeroRotator,
                   FVector(static_cast<float>(SizeX / 100.0), static_cast<float>(SizeY / 100.0), 0.2f),
                   ColorFromText(Door.IsEmpty() ? Id : Door), Label, StripTags);
    };
    for (const FHallArm& Arm : CorridorArms)
    {
        SpawnStrip(Arm.Rect, Arm.bAlongX, Arm.Id, FString(), false, FString::Printf(TEXT("%s arm"), *Arm.Id));
        ++EdgeCount;  // one count per corridor join (the arm stands for the join)
    }
    for (const FHallBridge& Bridge : CorridorBridges)
    {
        SpawnStrip(Bridge.Rect, Bridge.bAlongX, Bridge.Id, Bridge.Door, Bridge.bTagged,
                   FString::Printf(TEXT("%s bridge [%s]"), *Bridge.Id, *Bridge.Door));
        if (Bridge.bDoor)
        {
            DDSpawnFloorDoor(World, this,
                             Origin + FVector(static_cast<float>((Bridge.Rect.MinX + Bridge.Rect.MaxX) * 0.5),
                                              static_cast<float>((Bridge.Rect.MinY + Bridge.Rect.MaxY) * 0.5), 0.f),
                             Bridge.bAlongX, Bridge.Id, Bridge.Door);
        }
    }

    // Shell pieces (world-shell-s1 sections 4, 6, 7, 9). Rooms are the nodes without insideRoom.
    // Spanning rooms (entry_hall, span 1 by 2) use the spans read above (F1; CD-71, ISSUE 4).
    TArray<FDDRect> Rooms;
    TArray<FDDRect> Floors;
    TArray<FDDRect> Ceilings;
    TArray<FDDGap> Gaps;
    TMap<FString, FDDRect> RoomRects;
    TArray<FDDRect> TorchRooms;  // T006: real rooms, and the centre square of every third corridor (arms get none)
    TArray<FDDRect> DarkRooms;   // T006 point 1: corridor squares with no lit torch (they get an empty holder)
    int32 CorridorCount = 0;
    for (const dd::map::Node& N : Map.nodes)
    {
        if (!N.insideRoom.empty())
        {
            continue;
        }
        const FString NodeKey = DDText::FromStd(N.id);
        if (IsCorridor(N))
        {
            // T006: a corridor is its 300 by 300 square: walls and ceiling like a room, no hidden rule, no room gap.
            const FDDRect Square = CorridorRect(N.x, N.y);
            Rooms.Add(Square);
            Ceilings.Add(ExpandRect(Square, WALL_THICKNESS));
            if (CorridorCount % 3 == 0)
            {
                TorchRooms.Add(Square);
            }
            else
            {
                DarkRooms.Add(Square);
            }
            ++CorridorCount;
            continue;
        }
        const FIntPoint Span = NodeSpans.Contains(NodeKey) ? NodeSpans[NodeKey] : FIntPoint(1, 1);
        FDDRect Room = NodeRoom(N.x, N.y, Span.X, Span.Y);
        if (IsHiddenRoom(N))
        {
            Room.HideId = FName(*NodeKey);  // floor of a hidden room; ceilings stay drawn (CD-97)
        }
        RoomRects.Add(NodeKey, Room);
        Rooms.Add(Room);
        TorchRooms.Add(Room);
        Ceilings.Add(ExpandRect(Room, WALL_THICKNESS));  // reference Thick (DDDemoDirector.cpp line 1163); the spawner adds the 2-unit grow
    }
    // T006: arms are rooms for walls and ceilings; each bridge adds its two gaps (end face and arm face).
    for (const FHallArm& Arm : CorridorArms)
    {
        Rooms.Add(Arm.Rect);
        Ceilings.Add(ExpandRect(Arm.Rect, WALL_THICKNESS));
    }
    for (const FHallBridge& Bridge : CorridorBridges)
    {
        const FDDGap EndGap = MakeGap(Bridge.End, Bridge.EndSide, Bridge.Rect);
        const FDDGap ArmGap = MakeGap(Bridge.Arm, Bridge.ArmSide, Bridge.Rect);
        if (!GapInsideFace(Bridge.End, EndGap) || !GapInsideFace(Bridge.Arm, ArmGap))
        {
            ReportProblem(TEXT("GAP_OUTSIDE_FACE"), Bridge.Id);
        }
        Gaps.Add(EndGap);
        Gaps.Add(ArmGap);
    }
    for (const dd::map::Edge& E : Map.edges)
    {
        const dd::map::Node* From = Map.node(E.from);
        const dd::map::Node* To = Map.node(E.to);
        if (!From || !To)
        {
            continue;  // already reported in the edge loop above
        }
        if (CorridorJoin(E))
        {
            continue;  // T006: corridor joins get their gaps from the bridges above
        }
        const FString EdgeId = DDText::FromStd(E.id);
        // Reference BuildWalls: a site endpoint joins through its host room (HostOf), and the hall rect is the
        // grid's rule (ddsquare_layout.h HallRect) on the two hosts' spans. Hall rects are not read from the map.
        const dd::map::Node* FromHost = HostOf(*From);
        const dd::map::Node* ToHost = HostOf(*To);
        const FIntPoint FromCells = SpanOf(*FromHost);
        const FIntPoint ToCells = SpanOf(*ToHost);
        ddsq::Cell CellA;
        ddsq::Cell CellB;
        if (!ddsq::FindHallCells(FromHost->x, FromHost->y, FromCells.X, FromCells.Y, ToHost->x, ToHost->y,
                                 ToCells.X, ToCells.Y, CellA, CellB))
        {
            ReportProblem(TEXT("SHELL_HALL"), EdgeId);
            continue;
        }
        const ddsq::Rect Grid = ddsq::HallRect(CellA, CellB);
        const FDDRect Hall{Grid.MinX, Grid.MaxX, Grid.MinY, Grid.MaxY};
        const double Cx = (Hall.MinX + Hall.MaxX) * 0.5;
        const double Cy = (Hall.MinY + Hall.MaxY) * 0.5;

        // Each host that is a room gets an opening on the face the hall leaves from (reference: side from the
        // hall centre against that room's rect). A host that is not a room has no wall face (ISSUE 10).
        const FDDRect* FromRoom = RoomRects.Find(DDText::FromStd(FromHost->id));
        const FDDRect* ToRoom = RoomRects.Find(DDText::FromStd(ToHost->id));
        if (!FromRoom || !ToRoom)
        {
            ReportProblem(TEXT("GAP_UNMATCHED"), EdgeId);
        }
        if (FromRoom)
        {
            const FDDGap FromGap = MakeGap(*FromRoom, SideOf(*FromRoom, Cx, Cy), Hall);
            if (!GapInsideFace(*FromRoom, FromGap))
            {
                ReportProblem(TEXT("GAP_OUTSIDE_FACE"), EdgeId);  // the hall does not reach along the room face
            }
            Gaps.Add(FromGap);
        }
        if (ToRoom)
        {
            const FDDGap ToGap = MakeGap(*ToRoom, SideOf(*ToRoom, Cx, Cy), Hall);
            if (!GapInsideFace(*ToRoom, ToGap))
            {
                ReportProblem(TEXT("GAP_OUTSIDE_FACE"), EdgeId);
            }
            Gaps.Add(ToGap);
        }
    }
    // Each spawner returns false when a piece could not be made or attached; the failure is reported (D1, T1).
    const bool bFloorsOk = DDSpawnFloorSlabs(World, this, Floors, Ceilings);
    if (!bFloorsOk)
    {
        ReportProblem(TEXT("SHELL_FLOORS"), TEXT("a floor or ceiling piece was not spawned"));
    }
    // town_entrance is the only room whose -Y face is not built (reference BuildWalls, side 0 skipped).
    const FDDRect* TownEntrance = RoomRects.Find(FString(TEXT("town_entrance")));
    const bool bWallsOk = DDSpawnWalls(World, this, Rooms, Gaps, TownEntrance);
    if (!bWallsOk)
    {
        ReportProblem(TEXT("SHELL_WALLS"), TEXT("a wall piece was not spawned"));
    }
    // Torches follow the walls (reference AddTorch rule); counts come back from the spawner, not from tags.
    int32 TorchPieces = 0;
    int32 LightPieces = 0;
    // T004 round 2: DDSpawnTorches fills TorchFlicker (one record per torch) for the Tick flicker.
    const bool bTorchesOk = DDSpawnTorches(World, this, TorchRooms, Gaps, TownEntrance, TorchPieces, LightPieces, TorchFlicker);
    if (!bTorchesOk)
    {
        ReportProblem(TEXT("SHELL_TORCHES"), TEXT("a torch piece was not spawned"));
    }
    // T006 point 1: the empty holder places, from the same rooms and walls as the lit torches.
    DDFindHolderPlaces(GetActorLocation(), TorchRooms, DarkRooms, Gaps, TownEntrance, HolderPlaces);

    // T003 piece 5: register the themed surfaces (after the shell pieces exist, before the load line).
    RegisterThemedSurfaces(World);

    TArray<AActor*> Spawned;
    GetAttachedActors(Spawned);

    // Walk counts by tag (D1): every actor this floor owns, so pieces that are not attached still show up.
    auto CountOwned = [World, this](const TCHAR* Tag) {
        const FName TagName(Tag);
        int32 Count = 0;
        for (TActorIterator<AActor> It(World); It; ++It)
        {
            if (It->GetOwner() == this && It->Tags.Contains(TagName))
            {
                ++Count;
            }
        }
        return Count;
    };
    const int32 FloorPieces = CountOwned(TEXT("DDType:floor"));
    const int32 CeilingPieces = CountOwned(TEXT("DDType:ceiling"));
    const int32 WallPieces = CountOwned(TEXT("DDType:wall"));
    const bool bCountsMatch = FloorPieces == Floors.Num() && CeilingPieces == Ceilings.Num();
    if (!bCountsMatch)
    {
        ReportProblem(TEXT("SHELL_COUNT"), FString::Printf(TEXT("floors %d of %d, ceilings %d of %d"), FloorPieces,
                                                           Floors.Num(), CeilingPieces, Ceilings.Num()));
    }
    const bool bShellOk = bFloorsOk && bWallsOk && bTorchesOk && bCountsMatch;
    ReportMessage(FString::Printf(TEXT("Build Floor: %d places, %d doors, %d pieces spawned around %s; shell: %d floors, "
                                       "%d ceilings, %d walls, %d torches, %d torch lights"),
                                  NodeCount, EdgeCount, Spawned.Num(), *GetActorLocation().ToCompactString(),
                                  FloorPieces, CeilingPieces, WallPieces, TorchPieces, LightPieces),
                  Spawned.Num() == 0 || !bShellOk);
    // T003 piece 5: one load line with the themed-surface count and the starting state.
    // T004 floor stone: floors show M_FloorStone by default when the material loaded.
    // T004 wall stone: walls, ceilings and wall bands show M_WallStone by default when the material loaded (T006: ceilings
    // and wall bands were left on the test checker; now the checker shows only after the T key).
    UE_LOG(LogDDFloor, Display, TEXT("Build Floor themed surfaces: %d, starting state: %s, floor look: %s, wall look: %s."),
           ThemePatterns.Num(), bStoneTheme ? TEXT("stone") : TEXT("checker"),
           ThemeFloorStone ? TEXT("M_FloorStone") : TEXT("checker (fallback)"),
           ThemeWallStone ? TEXT("M_WallStone") : TEXT("checker (fallback)"));
#if WITH_EDITOR
    // Bring the new floor into view in the editor viewports.
    if (GEditor && !World->IsGameWorld() && Spawned.Num() > 0)
    {
        FBox Bounds(ForceInit);
        for (AActor* Piece : Spawned)
        {
            Bounds += Piece->GetComponentsBoundingBox();
        }
        GEditor->MoveViewportCamerasToBox(Bounds, true);
    }
#endif
    OnFloorBuilt(NodeCount, EdgeCount);
}

// T004 round 4 / T004 grid fix 1: the theme switch. Stone is the cube's own look (the spawner's material and its
// collision). The checker is M_TintedGrid (our own material: the engine grid texture times a Tint parameter; it has no
// UVs of its own, so the mesh supplies them). Each registered surface gets a pattern component: a closed procedural box
// laid over the cube, with UVs in world distance (one checker square = 400 units), carrying one dynamic instance of
// M_TintedGrid. Checker mode shows the pattern and hides the cube; stone mode shows the cube and hides the pattern.
// T004 floor stone: room floors and hall strips (DDSurface:floor) use M_FloorStone as their default look instead. Their
// pattern always shows and carries M_FloorStone until the theme toggle is pressed (bStoneTheme true), then the checker;
// their cube stays hidden. If M_FloorStone is missing, floors keep the walls' behaviour (checker / cube).
// T004 wall stone: walls (DDType:wall, lintels included) take M_WallStone the same way, so the T key toggles walls like
// floors. T006: wall bands and ceilings take M_WallStone the same way, so no registered surface shows the test checker
// unless the T key is pressed. Torches, torch lights and the start platform are not registered.
namespace
{
    const TCHAR* ThemeCheckerPath = TEXT("/Game/Materials/M_TintedGrid.M_TintedGrid");
    // T004 floor stone: the Curator's material (import_floor_material.py). Its UVs are the pattern's world-distance UVs
    // (one repeat per 100 cm, tiling 4 on 400-unit UV units).
    const TCHAR* FloorStonePath = TEXT("/Game/T004/Floor/M_FloorStone.M_FloorStone");
    // T004 wall stone: the Curator's material (import_wall_material.py, /Game/T004/Wall/). Same UV scheme as the floor: the
    // pattern's world-distance UVs (tiling 4 on 400-unit UV units, one repeat per 100 cm).
    const TCHAR* WallStonePath = TEXT("/Game/T004/Wall/M_WallStone.M_WallStone");
    // Average brightness of the engine grid under the reference's grid look (0.5 * lerp(0.295, 0.66, 0.75)).
    // Tint = surface colour / this value, so the checker's average colour matches the stone colour of the surface type.
    constexpr float ThemeLightAverage = 0.1421875f;
    // One checker square is 400 units, as the reference's grid (UV = world distance / 400).
    constexpr double ThemeGridUnit = 400.0;

    // Adds one quad with corners A, B, C, D in order around its edge (world units) and the given outward normal. The UV
    // is the world distance along UAxis and VAxis (0 = X, 1 = Y, 2 = Z) divided by ThemeGridUnit. The corners are swapped
    // when needed so the first triangle runs against the normal: Unreal front faces are clockwise.
    void AddThemeQuad(const FVector& Origin, FVector A, FVector B, FVector C, FVector D, const FVector& Normal,
                      int32 UAxis, int32 VAxis, TArray<FVector>& Verts, TArray<int32>& Tris,
                      TArray<FVector>& Normals, TArray<FVector2D>& UVs)
    {
        FVector P[4] = {A, B, C, D};
        if (FVector::CrossProduct(P[1] - P[0], P[2] - P[0]).Dot(Normal) > 0.0)
        {
            const FVector Swapped = P[1];
            P[1] = P[3];
            P[3] = Swapped;
        }
        const int32 Base = Verts.Num();
        for (const FVector& Point : P)
        {
            Verts.Add(Point - Origin);
            Normals.Add(Normal);
            UVs.Add(FVector2D(Point[UAxis] / ThemeGridUnit, Point[VAxis] / ThemeGridUnit));
        }
        const int32 Quad[6] = {Base, Base + 1, Base + 2, Base, Base + 2, Base + 3};
        Tris.Append(Quad, 6);
    }

    // Builds a closed box (six quads) over the world box Box. Vertices are relative to Origin, the centre of the box.
    void BuildThemeBox(const FBox& Box, const FVector& Origin, TArray<FVector>& Verts, TArray<int32>& Tris,
                       TArray<FVector>& Normals, TArray<FVector2D>& UVs)
    {
        const FVector Lo = Box.Min;
        const FVector Hi = Box.Max;
        // Top and bottom: the UV runs over X and Y.
        AddThemeQuad(Origin, FVector(Lo.X, Lo.Y, Hi.Z), FVector(Hi.X, Lo.Y, Hi.Z), FVector(Hi.X, Hi.Y, Hi.Z),
                     FVector(Lo.X, Hi.Y, Hi.Z), FVector(0.0, 0.0, 1.0), 0, 1, Verts, Tris, Normals, UVs);
        AddThemeQuad(Origin, FVector(Lo.X, Lo.Y, Lo.Z), FVector(Lo.X, Hi.Y, Lo.Z), FVector(Hi.X, Hi.Y, Lo.Z),
                     FVector(Hi.X, Lo.Y, Lo.Z), FVector(0.0, 0.0, -1.0), 0, 1, Verts, Tris, Normals, UVs);
        // Sides facing X: the UV runs over Y and Z.
        AddThemeQuad(Origin, FVector(Hi.X, Lo.Y, Lo.Z), FVector(Hi.X, Hi.Y, Lo.Z), FVector(Hi.X, Hi.Y, Hi.Z),
                     FVector(Hi.X, Lo.Y, Hi.Z), FVector(1.0, 0.0, 0.0), 1, 2, Verts, Tris, Normals, UVs);
        AddThemeQuad(Origin, FVector(Lo.X, Lo.Y, Lo.Z), FVector(Lo.X, Lo.Y, Hi.Z), FVector(Lo.X, Hi.Y, Hi.Z),
                     FVector(Lo.X, Hi.Y, Lo.Z), FVector(-1.0, 0.0, 0.0), 1, 2, Verts, Tris, Normals, UVs);
        // Sides facing Y: the UV runs over X and Z.
        AddThemeQuad(Origin, FVector(Lo.X, Hi.Y, Lo.Z), FVector(Lo.X, Hi.Y, Hi.Z), FVector(Hi.X, Hi.Y, Hi.Z),
                     FVector(Hi.X, Hi.Y, Lo.Z), FVector(0.0, 1.0, 0.0), 0, 2, Verts, Tris, Normals, UVs);
        AddThemeQuad(Origin, FVector(Lo.X, Lo.Y, Lo.Z), FVector(Hi.X, Lo.Y, Lo.Z), FVector(Hi.X, Lo.Y, Hi.Z),
                     FVector(Lo.X, Lo.Y, Hi.Z), FVector(0.0, -1.0, 0.0), 0, 2, Verts, Tris, Normals, UVs);
    }

    // Checker mode: the pattern shows and the cube (kept for its collision) is hidden. Stone mode: the reverse.
    void SetSurfaceLook(UMeshComponent* Pattern, UMeshComponent* Cube, bool bChecker)
    {
        if (IsValid(Pattern))
        {
            Pattern->SetVisibility(bChecker);
        }
        if (IsValid(Cube))
        {
            Cube->SetVisibility(!bChecker);
        }
    }

    FLinearColor ThemeCheckerTint(const FName& Tag)
    {
        if (Tag == FName(TEXT("DDType:wall")))
        {
            return DDStone::Umber();
        }
        if (Tag == FName(TEXT("DDType:ceiling")) || Tag == FName(TEXT("DDType:wall_band")))
        {
            return DDStone::PitBlack();
        }
        return DDStone::Dungeon();  // floor
    }
}

void ADDFloorMapActor::ApplySurfaceLook(int32 Index)
{
    if (!ThemePatterns.IsValidIndex(Index) || !ThemeCubes.IsValidIndex(Index))
    {
        return;
    }
    UMeshComponent* Pattern = ThemePatterns[Index];
    UMeshComponent* Cube = ThemeCubes[Index];
    UMaterialInterface* DefaultStone = ThemeDefaultStones.IsValidIndex(Index) ? ThemeDefaultStones[Index].Get() : nullptr;
    if (IsValid(DefaultStone) && ThemeCheckers.IsValidIndex(Index))
    {
        // Room floors, hall strips and walls: the pattern always shows. Its material is the default stone (M_FloorStone or
        // M_WallStone) until the theme toggle is pressed, then the checker. The cube stays hidden: it keeps the collision only.
        if (IsValid(Pattern))
        {
            UMaterialInterface* Checker = ThemeCheckers[Index].Get();
            UMaterialInterface* ShownMaterial = bStoneTheme ? Checker : DefaultStone;
            Pattern->SetMaterial(0, ShownMaterial);
            Pattern->SetVisibility(true);
        }
        if (IsValid(Cube))
        {
            Cube->SetVisibility(false);
        }
        return;
    }
    // Surfaces whose default stone is missing (only when M_WallStone or M_FloorStone did not load): stone (cube) or checker (pattern).
    if (IsValid(Pattern) && ThemeCheckers.IsValidIndex(Index))
    {
        UMaterialInterface* Checker = ThemeCheckers[Index].Get();
        Pattern->SetMaterial(0, Checker);
    }
    SetSurfaceLook(Pattern, Cube, !bStoneTheme);
}

bool ADDFloorMapActor::ToggleSurfaceTheme()
{
    bStoneTheme = !bStoneTheme;
    for (int32 Index = 0; Index < ThemePatterns.Num() && Index < ThemeCubes.Num(); ++Index)
    {
        ApplySurfaceLook(Index);
    }
    return bStoneTheme;
}

void ADDFloorMapActor::ClearThemedSurfaces()
{
    // The cubes belong to this floor and are cleared with it; put the stone back and remove the pattern components,
    // so no surface is left on the checker.
    for (int32 Index = 0; Index < ThemeCubes.Num(); ++Index)
    {
        if (IsValid(ThemeCubes[Index]))
        {
            ThemeCubes[Index]->SetVisibility(true);
        }
    }
    for (int32 Index = 0; Index < ThemePatterns.Num(); ++Index)
    {
        if (IsValid(ThemePatterns[Index]))
        {
            ThemePatterns[Index]->DestroyComponent();
        }
    }
    ThemePatterns.Empty();
    ThemeCubes.Empty();
    ThemeCheckers.Empty();
    ThemeDefaultStones.Empty();
    ThemeFloorStone = nullptr;
    ThemeWallStone = nullptr;
    bStoneTheme = false;
}

void ADDFloorMapActor::RegisterThemedSurfaces(UWorld* World)
{
    ClearThemedSurfaces();
    if (!World)
    {
        return;
    }
    UMaterialInterface* CheckerBase = LoadObject<UMaterialInterface>(nullptr, ThemeCheckerPath);
    if (!CheckerBase)
    {
        ReportProblem(TEXT("THEME_CHECKER"), TEXT("the checker material was not found; surfaces stay on stone"));
        bStoneTheme = true;  // nothing is registered, so the stone look stays on
        return;
    }
    // T004 floor stone: room floors and hall strips start on M_FloorStone. If it is missing they keep the checker.
    ThemeFloorStone = LoadObject<UMaterialInterface>(nullptr, FloorStonePath);
    if (!ThemeFloorStone)
    {
        ReportProblem(TEXT("THEME_FLOOR_STONE"), TEXT("M_FloorStone was not found; room floors and hall strips use the checker/stone toggle like walls"));
    }
    // T004 wall stone: walls start on M_WallStone. If it is missing they keep the checker / cube behaviour.
    ThemeWallStone = LoadObject<UMaterialInterface>(nullptr, WallStonePath);
    if (!ThemeWallStone)
    {
        ReportProblem(TEXT("THEME_WALL_STONE"), TEXT("M_WallStone was not found; walls use the checker/stone toggle like wall bands"));
    }

    static const FName ThemedTags[] = {FName(TEXT("DDType:floor")), FName(TEXT("DDType:ceiling")),
                                       FName(TEXT("DDType:wall")), FName(TEXT("DDType:wall_band")),
                                       FName(TEXT("DDSurface:floor"))};
    for (TActorIterator<AActor> It(World); It; ++It)
    {
        AActor* Actor = *It;
        if (!Actor || Actor->GetOwner() != this || Actor->IsHidden())  // hidden pieces are never revealed by the checker
        {
            continue;
        }
        const FName* Matched = nullptr;
        for (const FName& Tag : ThemedTags)
        {
            if (Actor->Tags.Contains(Tag))
            {
                Matched = &Tag;
                break;
            }
        }
        if (!Matched)
        {
            continue;
        }
        UStaticMeshComponent* Cube = Actor->FindComponentByClass<UStaticMeshComponent>();
        if (!Cube || !Cube->GetMaterial(0))
        {
            continue;
        }
        // The checker goes on a pattern component laid over the cube, so the cube keeps its stone material and collision.
        // The pattern is a closed box with the cube's own world bounds; its UVs are in world distance (AddThemeQuad).
        const FBox Box = Cube->Bounds.GetBox();
        const FVector Origin = Box.GetCenter();
        TArray<FVector> Verts;
        TArray<int32> Tris;
        TArray<FVector> Normals;
        TArray<FVector2D> UVs;
        BuildThemeBox(Box, Origin, Verts, Tris, Normals, UVs);

        UProceduralMeshComponent* Pattern = NewObject<UProceduralMeshComponent>(Actor);
        Actor->AddInstanceComponent(Pattern);
        Pattern->SetupAttachment(Cube);
        Pattern->RegisterComponent();
        // Vertices are relative to Origin, so the pattern sits at Origin at world scale.
        Pattern->SetWorldLocation(Origin);
        Pattern->SetWorldRotation(FQuat::Identity);
        Pattern->SetWorldScale3D(FVector::OneVector);
        Pattern->CreateMeshSection(0, Verts, Tris, Normals, UVs, TArray<FColor>(), TArray<FProcMeshTangent>(), false);
        Pattern->SetCollisionEnabled(ECollisionEnabled::NoCollision);

        // The checker is a per-surface instance of M_TintedGrid on the pattern's slot 0.
        UMaterialInstanceDynamic* Checker = Pattern->CreateDynamicMaterialInstance(0, CheckerBase);
        if (!Checker)
        {
            ReportProblem(TEXT("THEME_CHECKER"), FString::Printf(TEXT("no checker instance for %s"), *Actor->GetName()));
            Pattern->DestroyComponent();
            continue;
        }
        const FLinearColor Surface = ThemeCheckerTint(*Matched);
        Checker->SetVectorParameterValue(TEXT("Tint"), FLinearColor(Surface.R / ThemeLightAverage,
                                                                    Surface.G / ThemeLightAverage,
                                                                    Surface.B / ThemeLightAverage, 1.f));
        ThemePatterns.Add(Pattern);
        ThemeCubes.Add(Cube);
        ThemeCheckers.Add(Checker);
        // The default stone: room floors and hall strips (DDSurface:floor, DDType:floor) take M_FloorStone; walls
        // (DDType:wall, lintels included), wall bands and ceilings take M_WallStone (T006: wall bands and ceilings were
        // left with no stone, so the test checker showed on them).
        UMaterialInterface* DefaultStone = nullptr;
        if (*Matched == FName(TEXT("DDSurface:floor")) || *Matched == FName(TEXT("DDType:floor")))
        {
            DefaultStone = ThemeFloorStone;
        }
        else if (*Matched == FName(TEXT("DDType:wall")) || *Matched == FName(TEXT("DDType:wall_band"))
                 || *Matched == FName(TEXT("DDType:ceiling")))
        {
            DefaultStone = ThemeWallStone;
        }
        ThemeDefaultStones.Add(DefaultStone);
    }

    // The spawners leave the stone material on every surface. The starting state is bStoneTheme false: room floors, hall
    // strips, walls, wall bands and ceilings show their default stone (M_FloorStone / M_WallStone) and hide their cube,
    // so no test pattern shows unless the T key is pressed. The cubes stay there for the T key and collision.
    // With no surface registered there is nothing to switch, so the look is stone.
    if (ThemePatterns.Num() == 0)
    {
        bStoneTheme = true;
    }
    else
    {
        for (int32 Index = 0; Index < ThemePatterns.Num() && Index < ThemeCubes.Num(); ++Index)
        {
            ApplySurfaceLook(Index);
        }
    }
}

void ADDFloorMapActor::ReportProblem(const FString& Code, const FString& Detail)
{
    ReportMessage(FString::Printf(TEXT("Build Floor problem %s: %s"), *Code, *Detail), true);
    OnFloorProblem(Code, Detail);
}

void ADDFloorMapActor::ReportMessage(const FString& Message, bool bProblem)
{
    if (bProblem)
    {
        UE_LOG(LogDDFloor, Warning, TEXT("%s"), *Message);
    }
    else
    {
        UE_LOG(LogDDFloor, Display, TEXT("%s"), *Message);
    }
#if WITH_EDITOR
    if (GEditor && FSlateApplication::IsInitialized())
    {
        FNotificationInfo Info(FText::FromString(Message));
        Info.ExpireDuration = bProblem ? 10.f : 5.f;
        if (TSharedPtr<SNotificationItem> Item = FSlateNotificationManager::Get().AddNotification(Info))
        {
            Item->SetCompletionState(bProblem ? SNotificationItem::CS_Fail : SNotificationItem::CS_Success);
        }
    }
#endif
}

