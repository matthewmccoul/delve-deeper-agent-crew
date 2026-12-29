// DDSeer.h
// T007 seer piece (PROPOSAL, STATIC only: not compiled, not run).
// The seer sells one rough reading for gold. She picks one thing that is really
// on the floor and not yet found, reads its true direction and walking distance
// from the dungeon entrance, and may blur one of them by one step.
// Lines come from Data/seer_lines.json (Narrative PROPOSAL). Positions come from
// Data/dungeon_layout.json (world cm) and Data/floor1_map_16.json (grid graph).
// Save and gold go through UDDGameStore. Words are read from seer_lines.json.

#pragma once

#include "CoreMinimal.h"

class UWorld;

// One thing the seer can point at.
struct FDDSeerThing
{
	FName Kind;                       // "ore_lift", "hidden", "boss", "body", "monster", "chest", "god_standing", "faction_standing"
	FString Id;                       // node id, hidden spot id ("hid_01"), figure id, chest id, body character id,
	                                  // or for standing: the band key ("hostile" ... "allied")
	FVector Position = FVector::ZeroVector; // world position, cm
	bool bHasPlace = true;            // false for standing: the line has no direction or distance
};

// One finished hint, ready to show or to write to the journal.
struct FDDHint
{
	bool bOk = false;                 // false: no line could be built (no template or no data)
	FName Kind;                       // what the hint is about
	FString Direction;                // compass word after the blur, for example "north_east"
	FString Distance;                 // distance word, for example "not_far"
	int32 BlurSteps = 0;              // -1, 0 or +1 compass steps applied
	FString Text;                     // the finished line
};

class DDSeer
{
public:
	// Dialogue lines from seer_lines.json for one key ("offer", "no_money", ...).
	static TArray<FString> Lines(const FString& Key);

	// Gold asked for one reading: base price, moved by the hero's Charisma as the shop does.
	static int32 PriceFor(const UWorld* World, const FString& CharacterId);

	// The offer line (with the price filled in), then the last three hints if any.
	static FString Offer(const UWorld* World, const FString& CharacterId);

	// Accept the offer: one reading, paid and recorded. Returns the line she says.
	static FString Read(UWorld* World, const FString& CharacterId);

	// Last three hints this hero has been given (newest last).
	static TArray<FString> Recent(const UWorld* World, const FString& CharacterId);

	// Things truly on the floor that this hero has not yet found.
	static TArray<FDDSeerThing> Pool(const UWorld* World, const FString& CharacterId);

	// Build one hint about What. BlurSteps is -1, 0 or +1 compass steps.
	// TemplateKey selects the hint lines; empty means What.Kind (seer "hints" table).
	// Hobb's rumours pass their own key here.
	static FDDHint MakeHint(const UWorld* World, const FDDSeerThing& What, int32 BlurSteps, const FString& TemplateKey = FString());

	// T008: fill the blanks of a Hobb "useful" rumour line from one placed thing on the floor that this hero has not
	// found. The subject comes from the thing's kind (seer_lines.json "hobb_rumour_nouns"); {direction} comes from
	// the same compass rules as a reading, and {distance} from "hobb_rumour_distance" (the seer's own distance_words are not used). bBlurred: a reading may be blurred one step (kBlurPercent),
	// as the seer's readings are. Returns false when nothing placed can be named (no data, nothing left to point at).
	// Rumours cost nothing and write nothing: no gold, no journal, no seer_read deed.
	static bool FillRumour(const UWorld* World, const FString& CharacterId, const FString& Raw, bool bBlurred, FString& OutText);

	// Walking steps on the grid from the target to the dungeon entrance; -1 if unknown.
	static int32 WalkSteps(const FVector& Target);

	// The dungeon entrance in world cm (town_entrance in the layout, else the origin).
	static FVector Entrance();

private:
	// Compass index 0..7 (north, north_east, east, ... north_west) for a bearing from From to To.
	static int32 CompassIndex(const FVector& From, const FVector& To);

	// Distance word for a step count.
	static FString DistanceWord(int32 Steps);

	// Fill {direction} and {distance} into a template line.
	static FString Fill(const FString& Line, const FString& Direction, const FString& Distance);

	// Load seer_lines.json, dungeon_layout.json and floor1_map_16.json once.
	static bool EnsureData();
};
