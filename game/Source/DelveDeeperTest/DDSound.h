// DDSound.h
// T008 (sw-sound): plays the game's sounds by name. See DDSound.cpp.
// Version 0.1 | task T008 | author development-software-engineer (sw-sound) | status: written, not built
// Inputs read: work/T008/briefs/T008-sw-sound.md; work/T008/assets/sounds/sounds.md (names and events).
// Evidence: STATIC (inspection only; not built, not run).

#pragma once

#include "CoreMinimal.h"

class UAudioComponent;
class UObject;

namespace DDSound
{
	// One sound at a place in the world, e.g. FName(TEXT("snd_hit")) at the creature's location.
	// A missing sound writes one DDEVENT missing_sound line to the log and does nothing else.
	void PlayAt(const UObject* WorldContext, FName Name, const FVector& Location);

	// One sound for the player alone (no place), e.g. a chest opening or a rest.
	void PlayForPlayer(const UObject* WorldContext, FName Name);

	// A looping sound (torch crackle, town or dungeon ambience) for the player alone, or at a place when bAtPlace is true.
	// Returns the component so the caller can stop it with StopLoop. nullptr when the sound is missing.
	UAudioComponent* StartLoop(const UObject* WorldContext, FName Name, bool bAtPlace, const FVector& Location);

	// Stops a loop started by StartLoop and clears the pointer. Safe with nullptr.
	void StopLoop(UAudioComponent*& Loop);
}
