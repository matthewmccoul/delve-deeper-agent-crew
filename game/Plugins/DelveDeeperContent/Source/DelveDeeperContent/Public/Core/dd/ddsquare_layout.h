// Squares grid: one place per cell, rooms are rectangles of cells, halls join orthogonal neighbours.
// Constants and rules follow the reference grid (DDSquareLayout.h); they are the only copy of these values.
#pragma once

#include <cstdlib>

namespace ddsq
{
    constexpr double Pitch = 800.0;   // distance between cell centres
    constexpr double Room = 700.0;    // room footprint across one cell
    constexpr double HallLen = 100.0; // hall length along the joining axis
    constexpr double HallWid = 200.0; // hall width across the joining axis

    struct Cell
    {
        int x = 0;
        int y = 0;
    };

    struct Rect
    {
        double MinX = 0.0;
        double MinY = 0.0;
        double MaxX = 0.0;
        double MaxY = 0.0;

        double CenterX() const { return (MinX + MaxX) * 0.5; }
        double CenterY() const { return (MinY + MaxY) * 0.5; }
        double SizeX() const { return MaxX - MinX; }
        double SizeY() const { return MaxY - MinY; }
        bool Contains(double X, double Y) const { return X >= MinX && X <= MaxX && Y >= MinY && Y <= MaxY; }
    };

    // Room rectangle for a node at cell (x,y) spanning spanX by spanY cells.
    inline Rect RoomRect(int x, int y, int spanX, int spanY)
    {
        Rect R;
        R.MinX = x * Pitch - Room / 2.0;
        R.MaxX = (x + spanX - 1) * Pitch + Room / 2.0;
        R.MinY = y * Pitch - Room / 2.0;
        R.MaxY = (y + spanY - 1) * Pitch + Room / 2.0;
        return R;
    }

    // Finds the first pair of cells (A from the from-node, B from the to-node, row-major order)
    // with Manhattan distance 1. Returns false when a span is below 1 or no pair touches.
    inline bool FindHallCells(int ax, int ay, int aSpanX, int aSpanY, int bx, int by, int bSpanX, int bSpanY,
                              Cell& OutA, Cell& OutB)
    {
        if (aSpanX < 1 || aSpanY < 1 || bSpanX < 1 || bSpanY < 1)
        {
            return false;
        }
        for (int ya = ay; ya < ay + aSpanY; ++ya)
        {
            for (int xa = ax; xa < ax + aSpanX; ++xa)
            {
                for (int yb = by; yb < by + bSpanY; ++yb)
                {
                    for (int xb = bx; xb < bx + bSpanX; ++xb)
                    {
                        if (std::abs(xa - xb) + std::abs(ya - yb) == 1)
                        {
                            OutA.x = xa;
                            OutA.y = ya;
                            OutB.x = xb;
                            OutB.y = yb;
                            return true;
                        }
                    }
                }
            }
        }
        return false;
    }

    // Hall rectangle between two joined cells: centred between the cell centres.
    inline Rect HallRect(const Cell& A, const Cell& B)
    {
        const double CX = (A.x + B.x) * 0.5 * Pitch;
        const double CY = (A.y + B.y) * 0.5 * Pitch;
        const bool SideBySideX = (A.y == B.y);
        const double ExtX = SideBySideX ? HallLen : HallWid;
        const double ExtY = SideBySideX ? HallWid : HallLen;
        Rect R;
        R.MinX = CX - ExtX / 2.0;
        R.MaxX = CX + ExtX / 2.0;
        R.MinY = CY - ExtY / 2.0;
        R.MaxY = CY + ExtY / 2.0;
        return R;
    }
}
