// DDMinimap.cpp (T007, Software Engineer). Minimap and fog of war for one dungeon floor. See DDMinimap.h.
// Evidence: STATIC (written from the brief and the headers). NOT RUN: not compiled, not run in the editor.
#include "DDMinimap.h"

#include "GameFramework/HUD.h"
#include "Engine/Font.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "DDFloorMapActor.h"
#include "DDTraps.h"
#include "DDLoot.h"

namespace
{
    // ---- Colours and sizes (PROPOSAL values, tune in play) ----
    // Colours from the style guide palette (work/inputs/style_guide.md), T008 sw-map-marks-2.
    // The palette hex values are sRGB; FromSRGBColor turns them into the linear values the HUD expects
    // (typed as raw hex/255 they came out too light, measured by the Producer, 5:58 PM Eastern).
    const FLinearColor ColPanel = FLinearColor::FromSRGBColor(FColor(0x2A, 0x21, 0x1B)); // Deep umber #2A211B: panel
    const FLinearColor ColStone = FLinearColor::FromSRGBColor(FColor(0x4A, 0x45, 0x40)); // Dungeon stone #4A4540: big map border and unknown ground
    const FLinearColor ColIron(0.09f, 0.09f, 0.10f, 1.00f);    // iron edge of the small map
    const FLinearColor ColFloor(0.78f, 0.70f, 0.52f, 1.00f);   // floor: light (unchanged)
    const FLinearColor ColWall(0.08f, 0.06f, 0.05f, 1.00f);    // walls: dark lines (unchanged)
    const FLinearColor ColEdge = FLinearColor::FromSRGBColor(FColor(0x14, 0x11, 0x0F)); // Pit black #14110F: dark edge round marks and the arrow
    const FLinearColor ColDoorShut = FLinearColor::FromSRGBColor(FColor(0x2A, 0x21, 0x1B)); // Deep umber #2A211B: shut door bar
    const FLinearColor ColDoorOpen(0.92f, 0.86f, 0.70f, 1.00f);// open door: pale bar (unchanged)
    const FLinearColor ColChest = FLinearColor::FromSRGBColor(FColor(0xC9, 0xA2, 0x4A)); // Old gold #C9A24A: known chest
    const FLinearColor ColUp = FLinearColor::FromSRGBColor(FColor(0xD8, 0xCB, 0xB0));    // Bone #D8CBB0: way up and way down steps, and the shut door's line
    const FLinearColor ColHero = FLinearColor::FromSRGBColor(FColor(0xE0, 0xA0, 0x40));  // Torch amber #E0A040: the hero's arrow
    const FLinearColor ColText(0.92f, 0.88f, 0.76f, 1.00f);    // list and place name (unchanged)

    // Sizes are for a 1080-high screen; the caller passes Scale = screen height / 1080.
    constexpr float SmallSizePx = 190.f;     // small map square
    constexpr int32 SmallCells = 9;          // cells across the small map
    constexpr float PadPx = 6.f;             // inside the iron edge
    constexpr float IronPx = 2.f;            // iron edge width
    constexpr float WallT = 0.12f;           // wall line width, in cells
    constexpr float DoorSpan = 0.5f;         // door bar length, in cells
    constexpr float MarkSize = 0.7f;         // way up / way down mark, in cells
    constexpr float ChestSize = 0.6f;        // chest mark, in cells
    constexpr float GlyphEdgeCells = 0.08f;  // dark edge width round a mark, in cells
    constexpr float ArrowRadiusCells = 0.7f; // hero arrow: tip distance from the cell centre, in cells (T008: back to 0.7; a chest in the hero's square is drawn over the arrow instead)
    constexpr float KeyIconPx = 16.f;        // key icon size at 1080 high
    constexpr float KeyGapPx = 8.f;          // key icon to word, at 1080 high
    constexpr float KeyEdgePx = 1.5f;        // dark edge round key icons, at 1080 high
    constexpr float LargeFrac = 2.f / 3.f;   // large map: share of the screen width and height
    constexpr float LargeListFrac = 0.28f;   // list column: share of the panel width
    constexpr float LineHPx = 24.f;          // list line height at 1080 high
    constexpr int32 SightSteps = 3;          // fog: cells seen from the hero, in steps (not through walls or shut doors)

    // Labels: English PROPOSAL defaults until the words table keys (JOIN_minimap.md) are approved and wired.
    const TCHAR* LabelTitle = TEXT("Mine map");
    const TCHAR* LabelUp = TEXT("Way up");
    const TCHAR* LabelDown = TEXT("Way down");
    const TCHAR* LabelChest = TEXT("Chests known");
    const TCHAR* LabelNoPlace = TEXT("Unknown ground");
    // Key words beside each mark (T008 sw-map-marks). PROPOSAL English defaults, as above.
    const TCHAR* LabelKeyYou = TEXT("You");
    const TCHAR* LabelKeyChest = TEXT("Chest");
    const TCHAR* LabelKeyDoorway = TEXT("Doorway");
    const TCHAR* LabelKeyShut = TEXT("Shut door");
    const TCHAR* LabelKeyTrap = TEXT("Trap");
    const TCHAR* LabelKeyLoot = TEXT("Loot");

    const TCHAR* FogSep = TEXT(":");         // "floor_id:hex" in the save

    // ---- Glyphs (T008 sw-map-marks): each mark is a few rectangles, so one shape draws on both maps and in the key. ----
    enum class EGlyph : uint8
    {
        Up,       // way up: three steps, widest at the bottom
        Down,     // way down: the same three steps mirrored, widest at the top
        Chest,    // known chest: lid, body, seam and lock
        ShutDoor, // shut door: a dark bar with a bone line across it
        Trap,     // found trap still armed: a dark plate with a bone cross (T008 sw-map-marks)
        Loot,     // loot pile on the ground: a bone sack with a dark tie (T008 sw-map-marks)
    };

    struct FGlyphPart
    {
        float X = 0.f;
        float Y = 0.f;
        float W = 0.f;
        float H = 0.f;
        FLinearColor Colour = FLinearColor::White;
        bool bOutline = false;   // true: the part gets the dark edge
    };

    // Parts of a glyph in the box (X, Y, W, H). The caller passes cells or pixels; the parts scale to the box.
    void BuildGlyph(EGlyph Kind, float X, float Y, float W, float H, TArray<FGlyphPart>& Out)
    {
        Out.Reset();
        auto Abs = [&Out](float AX, float AY, float AW, float AH, const FLinearColor& C, bool bOutline)
        {
            FGlyphPart P;
            P.X = AX;
            P.Y = AY;
            P.W = AW;
            P.H = AH;
            P.Colour = C;
            P.bOutline = bOutline;
            Out.Add(P);
        };
        // Fractions of the box.
        auto Part = [&](float FX, float FY, float FW, float FH, const FLinearColor& C, bool bOutline)
        {
            Abs(X + W * FX, Y + H * FY, W * FW, H * FH, C, bOutline);
        };

        switch (Kind)
        {
        case EGlyph::Up:
            Part(0.00f, 0.66f, 1.00f, 0.34f, ColUp, true);
            Part(0.20f, 0.33f, 0.60f, 0.34f, ColUp, true);
            Part(0.38f, 0.00f, 0.24f, 0.34f, ColUp, true);
            break;

        case EGlyph::Down:
            Part(0.00f, 0.00f, 1.00f, 0.34f, ColUp, true);
            Part(0.20f, 0.33f, 0.60f, 0.34f, ColUp, true);
            Part(0.38f, 0.66f, 0.24f, 0.34f, ColUp, true);
            break;

        case EGlyph::Chest:
            Part(0.10f, 0.18f, 0.80f, 0.24f, ColChest, true);   // lid
            Part(0.10f, 0.42f, 0.80f, 0.46f, ColChest, true);   // body
            Part(0.10f, 0.40f, 0.80f, 0.05f, ColEdge, false);   // seam between lid and body
            Part(0.42f, 0.48f, 0.16f, 0.18f, ColEdge, false);   // lock
            break;

        case EGlyph::ShutDoor:
        {
            // The box is the bar. A bone line crosses it at right angles, a little past each side.
            Part(0.f, 0.f, 1.f, 1.f, ColDoorShut, true);
            const float Thin = FMath::Min(W, H);
            const float LineW = Thin * 0.45f;
            const float Ext = Thin * 0.3f;
            if (W >= H)
            {
                Abs(X + W * 0.5f - LineW * 0.5f, Y - Ext, LineW, H + 2.f * Ext, ColUp, false);
            }
            else
            {
                Abs(X - Ext, Y + H * 0.5f - LineW * 0.5f, W + 2.f * Ext, LineW, ColUp, false);
            }
            break;
        }

        case EGlyph::Trap:
            Part(0.00f, 0.00f, 1.00f, 1.00f, ColEdge, false);   // dark plate
            Part(0.44f, 0.16f, 0.12f, 0.68f, ColUp, false);     // bone cross, upright
            Part(0.16f, 0.44f, 0.68f, 0.12f, ColUp, false);     // bone cross, across
            break;

        case EGlyph::Loot:
            Part(0.18f, 0.40f, 0.64f, 0.56f, ColUp, true);      // sack body
            Part(0.36f, 0.18f, 0.28f, 0.24f, ColUp, true);      // sack neck
            Part(0.34f, 0.36f, 0.32f, 0.08f, ColEdge, false);   // tie across the neck
            break;
        }
    }

    // Draws the parts: the dark edge of every outlined part first, then the parts themselves.
    // Draw is called as Draw(X, Y, W, H, Colour).
    template <typename TDraw>
    void DrawParts(const TArray<FGlyphPart>& Parts, float Edge, TDraw&& Draw)
    {
        for (const FGlyphPart& P : Parts)
        {
            if (P.bOutline) Draw(P.X - Edge, P.Y - Edge, P.W + 2.f * Edge, P.H + 2.f * Edge, ColEdge);
        }
        for (const FGlyphPart& P : Parts)
        {
            Draw(P.X, P.Y, P.W, P.H, P.Colour);
        }
    }

    // Fills a triangle with one-pixel rows: AHUD has no triangle primitive.
    void FillTriangle(AHUD* Hud, FVector2D A, FVector2D B, FVector2D C, const FLinearColor& Colour)
    {
        const FVector2D P[3] = { A, B, C };
        const float MinY = FMath::Min3(A.Y, B.Y, C.Y);
        const float MaxY = FMath::Max3(A.Y, B.Y, C.Y);
        for (float Y = FMath::FloorToFloat(MinY); Y < MaxY; Y += 1.f)
        {
            const float YC = Y + 0.5f;
            bool bHit = false;
            float XL = 0.f;
            float XR = 0.f;
            for (int32 I = 0; I < 3; ++I)
            {
                const FVector2D& Pa = P[I];
                const FVector2D& Pb = P[(I + 1) % 3];
                if (FMath::Abs(Pb.Y - Pa.Y) < KINDA_SMALL_NUMBER) continue;
                if (YC < FMath::Min(Pa.Y, Pb.Y) || YC > FMath::Max(Pa.Y, Pb.Y)) continue;
                const float T = (YC - Pa.Y) / (Pb.Y - Pa.Y);
                const float X = Pa.X + T * (Pb.X - Pa.X);
                if (!bHit)
                {
                    XL = X;
                    XR = X;
                    bHit = true;
                }
                else
                {
                    XL = FMath::Min(XL, X);
                    XR = FMath::Max(XR, X);
                }
            }
            if (bHit && XR > XL)
            {
                Hud->DrawRect(Colour, XL, Y, XR - XL, 1.f);
            }
        }
    }

    // ---- Helpers ----
    int32 Opposite(int32 Side)
    {
        return (Side + 2) % 4;
    }

    int32 HexValue(TCHAR C)
    {
        if (C >= '0' && C <= '9') return C - '0';
        if (C >= 'a' && C <= 'f') return C - 'a' + 10;
        if (C >= 'A' && C <= 'F') return C - 'A' + 10;
        return 0;
    }

    TCHAR HexDigit(int32 V)
    {
        return V < 10 ? TCHAR('0' + V) : TCHAR('a' + V - 10);
    }

    // The first adjacent pair (one cell in each footprint, distance 1), in scan order: xa, ya, xb, yb.
    // Same order as ddsq FindHallCells (ddsquare_layout.h); STATIC check only.
    bool FindFirstAdjacent(FIntPoint AOrigin, FIntPoint ASpan, FIntPoint BOrigin, FIntPoint BSpan,
                           FIntPoint& OutA, FIntPoint& OutB)
    {
        for (int32 xa = AOrigin.X; xa < AOrigin.X + ASpan.X; ++xa)
        for (int32 ya = AOrigin.Y; ya < AOrigin.Y + ASpan.Y; ++ya)
        for (int32 xb = BOrigin.X; xb < BOrigin.X + BSpan.X; ++xb)
        for (int32 yb = BOrigin.Y; yb < BOrigin.Y + BSpan.Y; ++yb)
        {
            if (FMath::Abs(xa - xb) + FMath::Abs(ya - yb) == 1)
            {
                OutA = FIntPoint(xa, ya);
                OutB = FIntPoint(xb, yb);
                return true;
            }
        }
        return false;
    }

    // Rectangle of one cell side, in cell units. Side 0 east, 1 south, 2 west, 3 north.
    // Thick = line width; Along = length of the bar along the side, centred on it.
    void SideRect(int32 Side, float X, float Y, float Thick, float Along,
                  float& RX, float& RY, float& RW, float& RH)
    {
        const bool bVertical = (Side == 0 || Side == 2);   // east and west sides run up and down
        const float LineX = (Side == 0) ? X + 1.f : X;
        const float LineY = (Side == 1) ? Y + 1.f : Y;
        if (bVertical)
        {
            RX = LineX - Thick * 0.5f;
            RY = Y + 0.5f - Along * 0.5f;
            RW = Thick;
            RH = Along;
        }
        else
        {
            RX = X + 0.5f - Along * 0.5f;
            RY = LineY - Thick * 0.5f;
            RW = Along;
            RH = Thick;
        }
    }
}

// ---- Static floor ----

void FDDMinimap::BuildFloor(const FString& FloorId, const TArray<FDDMapNode>& Nodes, const TArray<FDDMapEdge>& Edges,
                            const TMap<FString, FIntPoint>& Spans)
{
    Floor = FDDMinimapFloor();
    Floor.FloorId = FloorId;
    Known.Reset();
    ChestCells.Reset();
    Shapes.Reset();
    ChestShapes.Reset();
    bDirty = true;

    // Span of each node (default 1 x 1) and the grid size that holds every footprint.
    TArray<FIntPoint> SpanOf;
    SpanOf.SetNum(Nodes.Num());
    TMap<FString, int32> NodeIndex;
    for (int32 i = 0; i < Nodes.Num(); ++i)
    {
        const FIntPoint* Span = Spans.Find(Nodes[i].Id);
        SpanOf[i] = Span ? *Span : FIntPoint(1, 1);
        Floor.W = FMath::Max(Floor.W, Nodes[i].X + SpanOf[i].X);
        Floor.H = FMath::Max(Floor.H, Nodes[i].Y + SpanOf[i].Y);
        NodeIndex.Add(Nodes[i].Id, i);
        Floor.NodeNames.Add(Nodes[i].Name);
    }
    if (!HasFloor())
    {
        UE_LOG(LogTemp, Warning, TEXT("DDEVENT minimap floor %s has no nodes; no map"), *FloorId);
        return;
    }

    const int32 Cells = Floor.W * Floor.H;
    Floor.Owner.Init(-1, Cells);
    Floor.SideDoor.Init(-1, Cells * 4);
    Known.Init(0, Cells);

    // Walkable cells: each node's footprint belongs to that node.
    // Pass 0: rooms and other ordinary nodes. Pass 1: puzzle sites (InsideRoom set). A site shares its
    // square with its host room, so a site takes only cells no room has claimed. The host room keeps its
    // name (T008 sw-map-marks: the square names the room, not the puzzle).
    for (int32 Pass = 0; Pass < 2; ++Pass)
    {
        for (int32 i = 0; i < Nodes.Num(); ++i)
        {
            const bool bSite = !Nodes[i].InsideRoom.IsEmpty();
            if (bSite != (Pass == 1)) continue;
            for (int32 y = Nodes[i].Y; y < Nodes[i].Y + SpanOf[i].Y; ++y)
            for (int32 x = Nodes[i].X; x < Nodes[i].X + SpanOf[i].X; ++x)
            {
                const int32 C = y * Floor.W + x;
                if (bSite)
                {
                    if (Floor.Owner[C] < 0) Floor.Owner[C] = i;   // a site on rock: its own cell
                    continue;
                }
                if (Floor.Owner[C] >= 0 && Floor.Owner[C] != i)
                {
                    UE_LOG(LogTemp, Warning, TEXT("DDEVENT minimap footprints overlap at %d,%d (%s, %s)"),
                           x, y, *Nodes[Floor.Owner[C]].Id, *Nodes[i].Id);
                }
                Floor.Owner[C] = i;
            }
        }
    }

    // Sets one side of a cell pair, both ends, to Value (the neighbour's opposite side gets the same).
    auto SetPair = [this](int32 C, int32 Side, int32 Value)
    {
        Floor.SideDoor[C * 4 + Side] = Value;
        const int32 N = Step(C, Side);
        if (N >= 0)
        {
            Floor.SideDoor[N * 4 + Opposite(Side)] = Value;
        }
    };

    // Open sides inside one node: neighbours with the same owner.
    for (int32 C = 0; C < Cells; ++C)
    {
        if (Floor.Owner[C] < 0) continue;
        for (int32 Side = 0; Side < 2; ++Side)   // east and south only; the pair sets the other end
        {
            const int32 N = Step(C, Side);
            if (N >= 0 && Floor.Owner[N] == Floor.Owner[C])
            {
                SetPair(C, Side, -2);
            }
        }
    }

    // Passages between nodes: one door per edge, at its first adjacent pair. Other adjacent cells stay walls.
    for (const FDDMapEdge& E : Edges)
    {
        const int32* A = NodeIndex.Find(E.From);
        const int32* B = NodeIndex.Find(E.To);
        if (!A || !B || *A == *B)
        {
            UE_LOG(LogTemp, Warning, TEXT("DDEVENT minimap edge %s skipped (missing node or self-edge)"), *E.Id);
            continue;
        }
        FIntPoint CA, CB;
        if (!FindFirstAdjacent(FIntPoint(Nodes[*A].X, Nodes[*A].Y), SpanOf[*A],
                               FIntPoint(Nodes[*B].X, Nodes[*B].Y), SpanOf[*B], CA, CB))
        {
            UE_LOG(LogTemp, Warning, TEXT("DDEVENT minimap edge %s has no adjacent cells; stays a wall"), *E.Id);
            continue;
        }
        FDDMinimapDoor D;
        D.Id = E.Id;
        D.Kind = E.Door;
        D.bSecret = E.Door.Equals(TEXT("secret"), ESearchCase::IgnoreCase);
        const int32 DoorIndex = Floor.Doors.Add(D);
        const int32 Dx = CB.X - CA.X;
        const int32 Dy = CB.Y - CA.Y;
        const int32 Side = (Dx == 1) ? 0 : (Dy == 1) ? 1 : (Dx == -1) ? 2 : 3;
        SetPair(CA.Y * Floor.W + CA.X, Side, DoorIndex);
    }

    // Way up and way down: the entrance and descent nodes.
    for (const FDDMapNode& N : Nodes)
    {
        if (N.Type == TEXT("entrance") || N.Type == TEXT("descent"))
        {
            FDDMinimapMark M;
            M.Kind = (N.Type == TEXT("entrance")) ? TEXT("up") : TEXT("down");
            M.Name = N.Name;
            M.Cell = FIntPoint(N.X, N.Y);
            Floor.Marks.Add(M);
        }
    }

    UE_LOG(LogTemp, Log, TEXT("DDEVENT minimap built floor=%s cells=%dx%d nodes=%d doors=%d marks=%d"),
           *FloorId, Floor.W, Floor.H, Nodes.Num(), Floor.Doors.Num(), Floor.Marks.Num());
}

void FDDMinimap::SetChests(const TArray<FIntPoint>& Cells)
{
    ChestCells = Cells;
    bDirty = true;
}

bool FDDMinimap::IsKnown(FIntPoint Cell) const
{
    return InGrid(Cell) && Known[Index(Cell)] != 0;
}

int32 FDDMinimap::KnownCount() const
{
    int32 Count = 0;
    for (uint8 K : Known)
    {
        Count += K ? 1 : 0;
    }
    return Count;
}

FString FDDMinimap::PlaceName(FIntPoint Cell) const
{
    if (!InGrid(Cell)) return FString();
    const int32 Owner = Floor.Owner[Index(Cell)];
    return (Owner >= 0 && Owner < Floor.NodeNames.Num()) ? Floor.NodeNames[Owner] : FString();
}

// ---- Fog: save and load ----

// One bit per cell, four cells per hex digit; cell 0 is the lowest bit of the first digit.
void FDDMinimap::LoadFog(const TArray<FString>& Store)
{
    const int32 Cells = Floor.W * Floor.H;
    Known.Init(0, Cells);
    const FString Prefix = Floor.FloorId + FogSep;
    for (const FString& Entry : Store)
    {
        if (!Entry.StartsWith(Prefix)) continue;
        const FString Hex = Entry.Mid(Prefix.Len());
        for (int32 C = 0; C < Cells; ++C)
        {
            const int32 Digit = C / 4;
            if (Digit >= Hex.Len()) break;
            const int32 V = HexValue(Hex[Digit]);
            Known[C] = ((V >> (C % 4)) & 1) != 0 ? 1 : 0;
        }
        break;
    }
    bDirty = true;
}

void FDDMinimap::SaveFog(TArray<FString>& Store) const
{
    const int32 Cells = Floor.W * Floor.H;
    if (Known.Num() != Cells) return;   // no floor built: nothing to save
    const FString Prefix = Floor.FloorId + FogSep;
    const int32 Digits = (Cells + 3) / 4;
    FString Hex;
    for (int32 D = 0; D < Digits; ++D)
    {
        int32 V = 0;
        for (int32 B = 0; B < 4; ++B)
        {
            const int32 C = D * 4 + B;
            if (C < Cells && Known[C]) V |= 1 << B;
        }
        Hex.AppendChar(HexDigit(V));
    }
    // Replace this floor's entry in place, or add one; other floors' entries are left alone.
    for (FString& Entry : Store)
    {
        if (Entry.StartsWith(Prefix))
        {
            Entry = Prefix + Hex;
            return;
        }
    }
    Store.Add(Prefix + Hex);
}

// ---- Fog: reveal ----

bool FDDMinimap::Reveal(FIntPoint Hero, TFunctionRef<bool(const FString&)> IsDoorOpen,
                        TFunctionRef<bool(const FString&)> IsSecretFound)
{
    if (!HasFloor() || !InGrid(Hero)) return false;
    bool bChanged = false;

    // Door states from the store first, so a door opened or a secret door found shows at once.
    for (FDDMinimapDoor& D : Floor.Doors)
    {
        const bool bFound = D.bSecret ? IsSecretFound(D.Id) : false;
        const bool bOpen = IsDoorOpen(D.Id) || D.Kind == TEXT("plain");
        if (bFound != D.bFound || bOpen != D.bOpen)
        {
            D.bFound = bFound;
            D.bOpen = bOpen;
            bChanged = true;
        }
    }

    // Breadth-first walk over open sides from the hero's cell, up to SightSteps steps.
    const int32 Cells = Floor.W * Floor.H;
    TArray<int32> Dist;
    Dist.Init(-1, Cells);
    TArray<int32> Queue;
    const int32 Start = Index(Hero);
    Dist[Start] = 0;
    Queue.Add(Start);
    for (int32 Q = 0; Q < Queue.Num(); ++Q)
    {
        const int32 C = Queue[Q];
        if (Dist[C] >= SightSteps) continue;
        for (int32 Side = 0; Side < 4; ++Side)
        {
            const int32 N = Step(C, Side);
            if (N < 0 || Dist[N] >= 0) continue;
            if (!SideOpen(C, Side, IsDoorOpen, IsSecretFound)) continue;
            Dist[N] = Dist[C] + 1;
            Queue.Add(N);
        }
    }

    for (int32 C = 0; C < Cells; ++C)
    {
        if (Dist[C] >= 0 && Known[C] == 0)
        {
            Known[C] = 1;
            bChanged = true;
        }
    }

    if (bChanged)
    {
        bDirty = true;
        UE_LOG(LogTemp, Log, TEXT("DDEVENT minimap fog floor=%s known=%d hero=%d,%d"),
               *Floor.FloorId, KnownCount(), Hero.X, Hero.Y);
    }
    return bChanged;
}

// ---- Grid helpers ----

int32 FDDMinimap::Step(int32 Cell, int32 Side) const
{
    int32 X = Cell % Floor.W;
    int32 Y = Cell / Floor.W;
    switch (Side)
    {
        case 0: X += 1; break;
        case 1: Y += 1; break;
        case 2: X -= 1; break;
        default: Y -= 1; break;
    }
    if (X < 0 || Y < 0 || X >= Floor.W || Y >= Floor.H) return -1;
    return Y * Floor.W + X;
}

// A side is open when it is a passage, or a door that is open or plain. A secret door is a wall until found.
bool FDDMinimap::SideOpen(int32 Cell, int32 Side, TFunctionRef<bool(const FString&)> IsDoorOpen,
                          TFunctionRef<bool(const FString&)> IsSecretFound) const
{
    const int32 V = Floor.SideDoor[Cell * 4 + Side];
    if (V == -1) return false;
    if (V == -2) return true;
    const FDDMinimapDoor& D = Floor.Doors[V];
    if (D.bSecret && !IsSecretFound(D.Id)) return false;
    return IsDoorOpen(D.Id) || D.Kind == TEXT("plain");
}

// ---- Drawing ----

// Builds the drawn shapes from the grid only. Called when bDirty is set, never per frame.
void FDDMinimap::Rebuild()
{
    Shapes.Reset();
    ChestShapes.Reset();
    bDirty = false;
    const int32 Cells = Floor.W * Floor.H;
    if (!HasFloor() || Known.Num() != Cells) return;

    auto AddRectTo = [](TArray<FDDMinimapShape>& Out, float X, float Y, float W, float H, const FLinearColor& Colour)
    {
        FDDMinimapShape S;
        S.X = X;
        S.Y = Y;
        S.W = W;
        S.H = H;
        S.Colour = Colour;
        Out.Add(S);
    };
    auto AddRect = [&](float X, float Y, float W, float H, const FLinearColor& Colour)
    {
        AddRectTo(Shapes, X, Y, W, H, Colour);
    };
    auto AddChestRect = [&](float X, float Y, float W, float H, const FLinearColor& Colour)
    {
        AddRectTo(ChestShapes, X, Y, W, H, Colour);
    };

    // Pass 1: floor of every uncovered cell that belongs to a node.
    for (int32 C = 0; C < Cells; ++C)
    {
        if (Known[C] == 0 || Floor.Owner[C] < 0) continue;
        AddRect(static_cast<float>(C % Floor.W), static_cast<float>(C / Floor.W), 1.f, 1.f, ColFloor);
    }

    // Pass 2: walls and doors on the sides of uncovered cells. Drawn after all floor, so no wall is covered.
    for (int32 C = 0; C < Cells; ++C)
    {
        if (Known[C] == 0 || Floor.Owner[C] < 0) continue;
        const float X = static_cast<float>(C % Floor.W);
        const float Y = static_cast<float>(C / Floor.W);
        for (int32 Side = 0; Side < 4; ++Side)
        {
            const int32 V = Floor.SideDoor[C * 4 + Side];
            if (V == -2) continue;   // open passage: nothing drawn
            float RX = 0.f, RY = 0.f, RW = 0.f, RH = 0.f;
            if (V == -1)
            {
                SideRect(Side, X, Y, WallT, 1.f, RX, RY, RW, RH);
                AddRect(RX, RY, RW, RH, ColWall);
                continue;
            }
            const FDDMinimapDoor& D = Floor.Doors[V];
            if (D.bSecret && !D.bFound)
            {
                // A secret door is drawn as a wall until it is found.
                SideRect(Side, X, Y, WallT, 1.f, RX, RY, RW, RH);
                AddRect(RX, RY, RW, RH, ColWall);
                continue;
            }
            if (D.bOpen)
            {
                // Open doorway: the pale bar, as before.
                SideRect(Side, X, Y, WallT * 1.5f, DoorSpan, RX, RY, RW, RH);
                AddRect(RX, RY, RW, RH, ColDoorOpen);
            }
            else
            {
                // Shut door: a dark bar with a bone line across it (T008: shape, not colour alone).
                SideRect(Side, X, Y, WallT * 2.f, DoorSpan, RX, RY, RW, RH);
                TArray<FGlyphPart> Parts;
                BuildGlyph(EGlyph::ShutDoor, RX, RY, RW, RH, Parts);
                DrawParts(Parts, GlyphEdgeCells, AddRect);
            }
        }
    }

    // Pass 3: the way up and the way down. Known chests go to ChestShapes (drawn after the hero arrow).
    for (const FIntPoint& Ch : ChestCells)
    {
        if (!IsKnown(Ch)) continue;
        TArray<FGlyphPart> Parts;
        BuildGlyph(EGlyph::Chest, Ch.X + 0.5f - ChestSize * 0.5f, Ch.Y + 0.5f - ChestSize * 0.5f,
                   ChestSize, ChestSize, Parts);
        DrawParts(Parts, GlyphEdgeCells, AddChestRect);
    }
    for (const FDDMinimapMark& M : Floor.Marks)
    {
        if (!IsKnown(M.Cell)) continue;
        const float MX = M.Cell.X + 0.5f - MarkSize * 0.5f;
        const float MY = M.Cell.Y + 0.5f - MarkSize * 0.5f;
        if (M.Kind == TEXT("up"))
        {
            TArray<FGlyphPart> Parts;
            BuildGlyph(EGlyph::Up, MX, MY, MarkSize, MarkSize, Parts);
            DrawParts(Parts, GlyphEdgeCells, AddRect);
        }
        else
        {
            // Way down: the way up's steps mirrored (T008 sw-map-marks-2).
            TArray<FGlyphPart> Parts;
            BuildGlyph(EGlyph::Down, MX, MY, MarkSize, MarkSize, Parts);
            DrawParts(Parts, GlyphEdgeCells, AddRect);
        }
    }
}

// Draws the shapes that fall inside the rectangle; the rest is clipped away.
void FDDMinimap::DrawShapes(AHUD* Hud, const TArray<FDDMinimapShape>& List, float Left, float Top, float Right,
                            float Bottom, float Ppc, float OriginX, float OriginY) const
{
    if (!Hud) return;
    for (const FDDMinimapShape& S : List)
    {
        float X0 = Left + (S.X - OriginX) * Ppc;
        float Y0 = Top + (S.Y - OriginY) * Ppc;
        float X1 = X0 + S.W * Ppc;
        float Y1 = Y0 + S.H * Ppc;
        X0 = FMath::Max(X0, Left);
        Y0 = FMath::Max(Y0, Top);
        X1 = FMath::Min(X1, Right);
        Y1 = FMath::Min(Y1, Bottom);
        if (X1 <= X0 || Y1 <= Y0) continue;
        Hud->DrawRect(S.Colour, X0, Y0, X1 - X0, Y1 - Y0);
    }
}

// The hero arrow: a filled Torch amber triangle with a dark edge. Deg 0 points up the screen (north).
// Drawn after the map shapes and before the known chests, so a chest in the same square shows over it.
void FDDMinimap::DrawArrow(AHUD* Hud, float Cx, float Cy, float Radius, float Deg) const
{
    if (!Hud) return;
    const float Rad = FMath::DegreesToRadians(Deg);
    const FVector2D Fwd(FMath::Sin(Rad), -FMath::Cos(Rad));
    const FVector2D Across(-Fwd.Y, Fwd.X);
    const FVector2D Centre(Cx, Cy);
    const FVector2D Tip = Centre + Fwd * Radius;
    const FVector2D Base = Centre - Fwd * (Radius * 0.5f);
    const FVector2D BaseA = Base + Across * (Radius * 0.6f);
    const FVector2D BaseB = Base - Across * (Radius * 0.6f);
    // Dark edge first: the same triangle grown by a fifth of the radius.
    const float E = Radius * 0.2f;
    const FVector2D TipE = Centre + Fwd * (Radius + E);
    const FVector2D BaseE = Centre - Fwd * (Radius * 0.5f + E);
    const FVector2D BaseAE = BaseE + Across * (Radius * 0.6f + E);
    const FVector2D BaseBE = BaseE - Across * (Radius * 0.6f + E);
    FillTriangle(Hud, TipE, BaseAE, BaseBE, ColEdge);
    FillTriangle(Hud, Tip, BaseA, BaseB, ColHero);
}

// Live marks (T008 sw-map-marks). A trap shows only once the hero has noticed it and it is still armed
// (not sprung, not disarmed). A loot pile shows while it is on the ground. Both need the cell to be known.
// The cell is found the way the director finds the hero's cell: RoundToInt((Pos - floor origin) / CellSize).
void FDDMinimap::AddLiveMarks(UWorld* World, TArray<FDDMinimapShape>& Out) const
{
    if (!World || !HasFloor()) return;

    const ADDFloorMapActor* FloorActor = nullptr;
    for (TActorIterator<ADDFloorMapActor> It(World); It; ++It)
    {
        FloorActor = *It;
        break;
    }
    if (!FloorActor || FloorActor->CellSize <= 0.f) return;

    const FVector Origin = FloorActor->GetActorLocation();
    const float CellSize = FloorActor->CellSize;
    auto CellOf = [&Origin, CellSize](const FVector& P) -> FIntPoint
    {
        return FIntPoint(FMath::RoundToInt((P.X - Origin.X) / CellSize),
                         FMath::RoundToInt((P.Y - Origin.Y) / CellSize));
    };
    auto AddTo = [&Out](float X, float Y, float W, float H, const FLinearColor& C)
    {
        FDDMinimapShape S;
        S.X = X;
        S.Y = Y;
        S.W = W;
        S.H = H;
        S.Colour = C;
        Out.Add(S);
    };
    auto AddGlyph = [&AddTo](EGlyph Kind, FIntPoint Cell)
    {
        TArray<FGlyphPart> Parts;
        BuildGlyph(Kind, Cell.X + 0.5f - MarkSize * 0.5f, Cell.Y + 0.5f - MarkSize * 0.5f, MarkSize, MarkSize, Parts);
        DrawParts(Parts, GlyphEdgeCells, AddTo);
    };

    for (TActorIterator<ADDTrapPlate> It(World); It; ++It)
    {
        const ADDTrapPlate* Plate = *It;
        if (!Plate || !Plate->IsNoticed() || !Plate->IsArmed()) continue;
        const FIntPoint Cell = CellOf(Plate->GetActorLocation());
        if (!InGrid(Cell) || !IsKnown(Cell)) continue;
        AddGlyph(EGlyph::Trap, Cell);
    }

    for (TActorIterator<ADDLootPile> It(World); It; ++It)
    {
        const FIntPoint Cell = CellOf((*It)->GetActorLocation());
        if (!InGrid(Cell) || !IsKnown(Cell)) continue;
        AddGlyph(EGlyph::Loot, Cell);
    }
}

// The small map: upper right of the HUD, centred on the hero, north up.
void FDDMinimap::DrawSmall(AHUD* Hud, float Scale, FIntPoint Hero, float ArrowDeg, float X, float Y)
{
    if (!Hud || !HasFloor()) return;
    if (bDirty) Rebuild();

    const float Size = SmallSizePx * Scale;
    const float Iron = IronPx * Scale;
    const float Pad = PadPx * Scale;

    Hud->DrawRect(ColIron, X, Y, Size, Size);
    Hud->DrawRect(ColPanel, X + Iron, Y + Iron, Size - 2.f * Iron, Size - 2.f * Iron);

    const float Inner = Size - 2.f * (Iron + Pad);
    const float Ppc = Inner / static_cast<float>(SmallCells);
    const float Left = X + Iron + Pad;
    const float Top = Y + Iron + Pad;
    const float OriginX = static_cast<float>(Hero.X) + 0.5f - SmallCells * 0.5f;
    const float OriginY = static_cast<float>(Hero.Y) + 0.5f - SmallCells * 0.5f;
    DrawShapes(Hud, Shapes, Left, Top, Left + Inner, Top + Inner, Ppc, OriginX, OriginY);
    DrawArrow(Hud, Left + Inner * 0.5f, Top + Inner * 0.5f, Ppc * ArrowRadiusCells, ArrowDeg);
    DrawShapes(Hud, ChestShapes, Left, Top, Left + Inner, Top + Inner, Ppc, OriginX, OriginY);
    TArray<FDDMinimapShape> LiveShapes;
    AddLiveMarks(Hud->GetWorld(), LiveShapes);
    DrawShapes(Hud, LiveShapes, Left, Top, Left + Inner, Top + Inner, Ppc, OriginX, OriginY);
}

// The large map: about two thirds of the screen, the whole known floor, and a list column on the right.
void FDDMinimap::DrawLarge(AHUD* Hud, UFont* Font, float Scale, float ScreenW, float ScreenH, FIntPoint Hero, float ArrowDeg)
{
    if (!Hud || !HasFloor()) return;
    if (bDirty) Rebuild();

    const float PanelW = ScreenW * LargeFrac;
    const float PanelH = ScreenH * LargeFrac;
    const float PanelX = (ScreenW - PanelW) * 0.5f;
    const float PanelY = (ScreenH - PanelH) * 0.5f;
    const float Iron = IronPx * Scale;
    const float Pad = PadPx * Scale;

    // Big map: a 2 px Dungeon stone border (style guide U1) on the Deep umber panel.
    Hud->DrawRect(ColStone, PanelX - Iron, PanelY - Iron, PanelW + 2.f * Iron, PanelH + 2.f * Iron);
    Hud->DrawRect(ColPanel, PanelX, PanelY, PanelW, PanelH);

    const float ListW = PanelW * LargeListFrac;
    const float MapLeft = PanelX + Pad;
    const float MapTop = PanelY + Pad;
    const float MapRight = PanelX + PanelW - ListW - Pad;
    const float MapBottom = PanelY + PanelH - Pad;
    const float MapWpx = MapRight - MapLeft;
    const float MapHpx = MapBottom - MapTop;

    // Bounds of everything uncovered on this floor, and of the hero.
    int32 MinX = Hero.X, MinY = Hero.Y, MaxX = Hero.X, MaxY = Hero.Y;
    const int32 Cells = Floor.W * Floor.H;
    for (int32 C = 0; C < Cells; ++C)
    {
        if (Known[C] == 0) continue;
        const int32 CX = C % Floor.W;
        const int32 CY = C / Floor.W;
        MinX = FMath::Min(MinX, CX);
        MinY = FMath::Min(MinY, CY);
        MaxX = FMath::Max(MaxX, CX);
        MaxY = FMath::Max(MaxY, CY);
    }
    const float BW = static_cast<float>(MaxX - MinX + 1);
    const float BH = static_cast<float>(MaxY - MinY + 1);
    const float Ppc = FMath::Min(MapWpx / BW, MapHpx / BH);
    const float OriginX = static_cast<float>(MinX) - (MapWpx - BW * Ppc) * 0.5f / Ppc;
    const float OriginY = static_cast<float>(MinY) - (MapHpx - BH * Ppc) * 0.5f / Ppc;
    // Unknown ground: Dungeon stone under the whole map area; known cells are drawn over it.
    Hud->DrawRect(ColStone, MapLeft, MapTop, MapWpx, MapHpx);
    DrawShapes(Hud, Shapes, MapLeft, MapTop, MapRight, MapBottom, Ppc, OriginX, OriginY);
    DrawArrow(Hud,
              MapLeft + (static_cast<float>(Hero.X) + 0.5f - OriginX) * Ppc,
              MapTop + (static_cast<float>(Hero.Y) + 0.5f - OriginY) * Ppc,
              Ppc * ArrowRadiusCells, ArrowDeg);
    DrawShapes(Hud, ChestShapes, MapLeft, MapTop, MapRight, MapBottom, Ppc, OriginX, OriginY);
    TArray<FDDMinimapShape> LiveShapes;
    AddLiveMarks(Hud->GetWorld(), LiveShapes);
    DrawShapes(Hud, LiveShapes, MapLeft, MapTop, MapRight, MapBottom, Ppc, OriginX, OriginY);

    // The list column: title, place name, known marks, known chest count.
    const float ListX = PanelX + PanelW - ListW + Pad;
    const float LineStep = LineHPx * Scale;
    float LineY = PanelY + Pad;
    auto Line = [&](const FString& Text)
    {
        Hud->DrawText(Text, ColText, ListX, LineY, Font, Scale);
        LineY += LineStep;
    };

    Line(FString(LabelTitle));
    FString Place = PlaceName(Hero);
    if (Place.IsEmpty()) Place = FString(LabelNoPlace);
    Line(Place);
    for (const FDDMinimapMark& M : Floor.Marks)
    {
        if (!IsKnown(M.Cell)) continue;
        Line(FString(M.Kind == TEXT("up") ? LabelUp : LabelDown) + TEXT(": ") + M.Name);
    }
    int32 KnownChests = 0;
    for (const FIntPoint& Ch : ChestCells)
    {
        if (IsKnown(Ch)) ++KnownChests;
    }
    Line(FString(LabelChest) + TEXT(": ") + FString::FromInt(KnownChests));

    // The key (T008 sw-map-marks): each mark beside its word, drawn with the same shapes as on the map.
    const float KeyIcon = KeyIconPx * Scale;
    const float KeyEdge = KeyEdgePx * Scale;
    const float KeyGap = KeyGapPx * Scale;
    const float KeyWordX = ListX + KeyIcon + KeyGap;
    auto KeyRect = [Hud](float X, float Y, float W, float H, const FLinearColor& C)
    {
        Hud->DrawRect(C, X, Y, W, H);
    };
    TArray<FGlyphPart> KeyParts;

    // You: the hero's arrow, pointing north as the map arrow does at zero turn.
    DrawArrow(Hud, ListX + KeyIcon * 0.5f, LineY + LineStep * 0.5f, KeyIcon * 0.45f, 0.f);
    Hud->DrawText(FString(LabelKeyYou), ColText, KeyWordX, LineY, Font, Scale);
    LineY += LineStep;

    // Way up: the same three steps.
    BuildGlyph(EGlyph::Up, ListX, LineY + (LineStep - KeyIcon) * 0.5f, KeyIcon, KeyIcon, KeyParts);
    DrawParts(KeyParts, KeyEdge, KeyRect);
    Hud->DrawText(FString(LabelUp), ColText, KeyWordX, LineY, Font, Scale);
    LineY += LineStep;

    // Way down: the same steps mirrored (PROPOSAL word "Way down", Narrative Designer to confirm).
    BuildGlyph(EGlyph::Down, ListX, LineY + (LineStep - KeyIcon) * 0.5f, KeyIcon, KeyIcon, KeyParts);
    DrawParts(KeyParts, KeyEdge, KeyRect);
    Hud->DrawText(FString(LabelDown), ColText, KeyWordX, LineY, Font, Scale);
    LineY += LineStep;

    // Chest: the same known-chest shape.
    BuildGlyph(EGlyph::Chest, ListX, LineY + (LineStep - KeyIcon) * 0.5f, KeyIcon, KeyIcon, KeyParts);
    DrawParts(KeyParts, KeyEdge, KeyRect);
    Hud->DrawText(FString(LabelKeyChest), ColText, KeyWordX, LineY, Font, Scale);
    LineY += LineStep;

    // Doorway: the pale open-door bar, with no edge, as on the map.
    Hud->DrawRect(ColDoorOpen, ListX, LineY + (LineStep - KeyIcon) * 0.5f + KeyIcon * 0.38f, KeyIcon, KeyIcon * 0.24f);
    Hud->DrawText(FString(LabelKeyDoorway), ColText, KeyWordX, LineY, Font, Scale);
    LineY += LineStep;

    // Shut door: the dark bar with the bone line across it.
    BuildGlyph(EGlyph::ShutDoor, ListX, LineY + (LineStep - KeyIcon) * 0.5f + KeyIcon * 0.38f, KeyIcon, KeyIcon * 0.24f, KeyParts);
    DrawParts(KeyParts, KeyEdge, KeyRect);
    Hud->DrawText(FString(LabelKeyShut), ColText, KeyWordX, LineY, Font, Scale);
    LineY += LineStep;

    // Trap: a found trap still armed (T008 sw-map-marks): the dark plate with the bone cross.
    BuildGlyph(EGlyph::Trap, ListX, LineY + (LineStep - KeyIcon) * 0.5f, KeyIcon, KeyIcon, KeyParts);
    DrawParts(KeyParts, KeyEdge, KeyRect);
    Hud->DrawText(FString(LabelKeyTrap), ColText, KeyWordX, LineY, Font, Scale);
    LineY += LineStep;

    // Loot: a pile on the ground (T008 sw-map-marks): the bone sack with a dark tie.
    BuildGlyph(EGlyph::Loot, ListX, LineY + (LineStep - KeyIcon) * 0.5f, KeyIcon, KeyIcon, KeyParts);
    DrawParts(KeyParts, KeyEdge, KeyRect);
    Hud->DrawText(FString(LabelKeyLoot), ColText, KeyWordX, LineY, Font, Scale);
    LineY += LineStep;
}
