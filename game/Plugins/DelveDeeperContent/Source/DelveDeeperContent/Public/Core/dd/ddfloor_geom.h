// Shared plain-data header for the T003 room-and-hall shell (contracts section 11).
// Units: centimetres, world space. Contains structs and constants only; no functions.

#ifndef DDFLOOR_GEOM_H
#define DDFLOOR_GEOM_H

#include "CoreMinimal.h"

struct FDDRect
{
	double MinX;
	double MaxX;
	double MinY;
	double MaxY;
	// Hidden-until-found reveal id (ui-shell.md v0.3 section 1a, 2a; CD-94). NAME_None = visible.
	FName HideId;
};

struct FDDGap
{
	FDDRect Span;
	int32 Side;
	// Reveal id of the hall this gap belongs to when the hall is hidden (CD-94); NAME_None = visible.
	FName HideId;
};

inline constexpr double WALL_THICKNESS = 50.0;
// Wall top at the reference's full wall height (+410). The 1/8th test walls are over (user, 2026-12-21).
inline constexpr double WALL_TOP_Z = 410.0;
inline constexpr double SLAB_TOP_Z = 10.0;
inline constexpr double SLAB_BOTTOM_Z = -10.0;
// Nominal ceiling slab: from the reference's full wall top (+410, reference WallTop) to +430 (CeilingThick 20).
// The spawner grows it by 2 on every side, as the reference PieceZ does (ddfloor_floors.cpp), giving 408..432.
inline constexpr double CEIL_Z_BOTTOM = 410.0;
inline constexpr double CEIL_Z_TOP = 430.0;
inline constexpr double TORCH_MOUNT_Z = 37.25;
// Door opening height above the slab top (T004 door part A; part B uses the same constant). Lintels span
// SLAB_TOP_Z + DOOR_HEIGHT (210) up to WALL_TOP_Z (410) over every cut opening.
inline constexpr double DOOR_HEIGHT = 200.0;

#endif // DDFLOOR_GEOM_H
