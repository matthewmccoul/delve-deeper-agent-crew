// Stone palette and worn-stone colours for the T003 room-and-hall shell (style_guide.md lines 17 to 25).
// Units: centimetres. Colours are linear, made from the sRGB hex values of the palette.
// Header only. PROPOSAL values are marked where they are new.

#ifndef DDFLOOR_STONE_H
#define DDFLOOR_STONE_H

#include "CoreMinimal.h"

namespace DDStone
{
	// Palette.
	inline FLinearColor Dungeon() { return FLinearColor(FColor(0x4A, 0x45, 0x40)); }    // Dungeon stone #4A4540
	inline FLinearColor Umber() { return FLinearColor(FColor(0x2A, 0x21, 0x1B)); }      // Deep umber #2A211B
	inline FLinearColor PitBlack() { return FLinearColor(FColor(0x14, 0x11, 0x0F)); }   // Pit black #14110F
	inline FLinearColor TorchAmber() { return FLinearColor(FColor(0xE0, 0xA0, 0x40)); } // Torch amber #E0A040
	inline FLinearColor OldGold() { return FLinearColor(FColor(0xC9, 0xA2, 0x4A)); }    // Old gold #C9A24A
	inline FLinearColor RotGreen() { return FLinearColor(FColor(0x7F, 0xA0, 0x5A)); }   // Rot green #7FA05A

	// PROPOSAL: height of the darker base band on each wall, measured up from the wall's bottom.
	constexpr double WallBandHeight = 12.0;

	inline FLinearColor Mix(const FLinearColor& A, const FLinearColor& B, float T)
	{
		return A * (1.0f - T) + B * T;
	}

	// Deterministic 32-bit hash of a position and a salt, so the same piece always gets the same tint.
	inline uint32 Hash(double X, double Y, double Z, uint32 Salt)
	{
		uint32 H = 2166136261u ^ Salt;
		const int32 Parts[3] = {
			FMath::RoundToInt(static_cast<float>(X)),
			FMath::RoundToInt(static_cast<float>(Y)),
			FMath::RoundToInt(static_cast<float>(Z))};
		for (int32 Part : Parts)
		{
			H ^= static_cast<uint32>(Part);
			H *= 16777619u;
			H ^= H >> 13;
		}
		H *= 0x5bd1e995u;
		H ^= H >> 15;
		return H;
	}

	// Worn cut stone: a tint between Deep umber and Dungeon stone for each piece. PROPOSAL: about one piece in five
	// gets a darker fleck (35 percent toward Pit black).
	inline FLinearColor WornStone(double X, double Y, double Z, uint32 Salt)
	{
		const uint32 H = Hash(X, Y, Z, Salt);
		const float T = static_cast<float>(H & 0xFFFFu) / 65535.0f;
		FLinearColor Colour = Mix(Umber(), Dungeon(), T);
		if (((H >> 16) % 5u) == 0u)
		{
			Colour = Mix(Colour, PitBlack(), 0.35f);
		}
		return Colour;
	}

	// PROPOSAL: a little dust or moss. About one piece in six gets 20 percent Rot green.
	inline FLinearColor WithMoss(const FLinearColor& Colour, double X, double Y, double Z, uint32 Salt)
	{
		const uint32 H = Hash(X, Y, Z, Salt ^ 0x9E3779B9u);
		if (((H >> 16) % 6u) == 0u)
		{
			return Mix(Colour, RotGreen(), 0.2f);
		}
		return Colour;
	}
}

#endif // DDFLOOR_STONE_H
