// DDMinimap.h (T007, Software Engineer). Minimap and fog of war for one dungeon floor.
//
// The floor is a grid (ddsq::Pitch = 800 cm per cell). The game knows which cells the adventurer has
// entered or seen; this class keeps that as fog, draws the small map (upper right of the HUD) and the
// large map (M), and rebuilds its drawing list only when the grid changes.
//
// Visibility rule (GDD: exploration clears minimap fog): a cell is uncovered when the hero stands in it,
// and when it can be seen from the hero's cell up to 3 steps away. Sight follows open passages only:
// walls and shut doors stop it, and a secret door is a wall until it is found.
//
// Walls are drawn at FULL reference height for every rule here. The 1/8th test walls do not change this.
//
// Colours and sizes are at the top of DDMinimap.cpp.
#pragma once

#include "CoreMinimal.h"
#include "DDTypes.h"

class AHUD;
class UFont;
class UWorld;

// One door side of a cell pair, as the floor map gives it.
struct FDDMinimapDoor
{
    FString Id;               // the map edge id (the door id used by UDDGameStore)
    FString Kind;             // plain, secret, locked or stuck (from the edge)
    bool bSecret = false;     // a secret door is drawn as a wall until found
    bool bFound = false;      // last value from the store (secret doors only)
    bool bOpen = false;       // last value from the store (IsDoorOpen)
};

// A way up, a way down: a node with a fixed place on the map.
struct FDDMinimapMark
{
    FString Kind;             // "up" or "down"
    FString Name;             // the node name (shown in the large map's list)
    FIntPoint Cell = FIntPoint::ZeroValue;
};

// One drawn piece, in cell units (1.0 = one floor cell). Built by Rebuild() from the grid only.
struct FDDMinimapShape
{
    float X = 0.f;
    float Y = 0.f;
    float W = 1.f;
    float H = 1.f;
    FLinearColor Colour = FLinearColor::White;
};

// The static floor: walkable cells, node per cell, passages and doors. Built once when the floor loads.
struct FDDMinimapFloor
{
    FString FloorId;          // the map file's id, e.g. "floor1_map_16"; the fog key
    int32 W = 0;
    int32 H = 0;
    TArray<int32> Owner;      // per cell: node index, or -1 for rock
    TArray<FString> NodeNames;// per node index
    // Per cell and side (cell*4 + side; side 0 = +x east, 1 = +y south, 2 = -x west, 3 = -y north):
    // -1 = wall, -2 = open passage, >= 0 = index into Doors.
    TArray<int32> SideDoor;
    TArray<FDDMinimapDoor> Doors;
    TArray<FDDMinimapMark> Marks;
};

class FDDMinimap
{
public:
    // Build the floor from the data the director loaded. Spans: node id -> span_x/span_y (default 1x1).
    // Fog is cleared; call LoadFog afterwards.
    void BuildFloor(const FString& FloorId, const TArray<FDDMapNode>& Nodes, const TArray<FDDMapEdge>& Edges,
                    const TMap<FString, FIntPoint>& Spans);

    bool HasFloor() const { return Floor.W > 0 && Floor.H > 0; }
    const FString& FloorId() const { return Floor.FloorId; }

    // Chest cells on this floor (grid cells). Shown on the map only when the cell is known.
    void SetChests(const TArray<FIntPoint>& Cells);

    // Fog from the save: one entry per floor, "floor_id:hex", one bit per cell (cell 0 = lowest bit of the first digit).
    void LoadFog(const TArray<FString>& Store);
    // Writes this floor's fog into Store (replaces its entry, or adds one).
    void SaveFog(TArray<FString>& Store) const;

    // Uncovers the hero's cell and the cells seen from it within 3 steps. Refreshes the door states from the
    // store first, so a door opened or a secret door found shows at once. Returns true when the picture changed.
    bool Reveal(FIntPoint Hero, TFunctionRef<bool(const FString&)> IsDoorOpen,
                TFunctionRef<bool(const FString&)> IsSecretFound);

    bool IsKnown(FIntPoint Cell) const;
    int32 KnownCount() const;
    // Node name of the cell the hero stands in, or empty on rock.
    FString PlaceName(FIntPoint Cell) const;

    // Small map: upper right of the HUD, centred on the hero, north up. X, Y = top-left corner, in pixels.
    // ArrowDeg: the hero's facing on the screen, degrees clockwise from up (north).
    void DrawSmall(AHUD* Hud, float Scale, FIntPoint Hero, float ArrowDeg, float X, float Y);

    // Large map (M): the whole known floor on a panel about two thirds of the screen; the list of marks
    // and the place name beside it. Escape closes it (the caller).
    // ScreenW and ScreenH: the HUD canvas size in pixels (AHUD::Canvas is protected, so the caller passes it).
    void DrawLarge(AHUD* Hud, UFont* Font, float Scale, float ScreenW, float ScreenH, FIntPoint Hero, float ArrowDeg);

private:
    void Rebuild();
    // Draws one shape list inside the rectangle, clipped. Called with Shapes, then the arrow, then ChestShapes,
    // so a known chest shows over the hero's arrow when both are in the same square (T008 sw-map-marks-4).
    void DrawShapes(AHUD* Hud, const TArray<FDDMinimapShape>& List, float Left, float Top, float Right,
                    float Bottom, float Ppc, float OriginX, float OriginY) const;
    void DrawArrow(AHUD* Hud, float Cx, float Cy, float Radius, float Deg) const;
    // Live marks (T008 sw-map-marks): found armed traps and loot piles, read from the world on each draw,
    // so a disarm, a spring or a take shows at once. Known cells only. Adds to Out; caches nothing.
    void AddLiveMarks(UWorld* World, TArray<FDDMinimapShape>& Out) const;
    bool InGrid(FIntPoint C) const { return C.X >= 0 && C.Y >= 0 && C.X < Floor.W && C.Y < Floor.H; }
    int32 Index(FIntPoint C) const { return C.Y * Floor.W + C.X; }
    int32 Step(int32 Cell, int32 Side) const;
    bool SideOpen(int32 Cell, int32 Side, TFunctionRef<bool(const FString&)> IsDoorOpen,
                  TFunctionRef<bool(const FString&)> IsSecretFound) const;

    FDDMinimapFloor Floor;
    TArray<uint8> Known;            // 1 per cell: uncovered
    TArray<FIntPoint> ChestCells;
    TArray<FDDMinimapShape> Shapes; // cache: rebuilt only when bDirty
    TArray<FDDMinimapShape> ChestShapes; // cache: known chests only, drawn after the hero arrow
    bool bDirty = true;
};
