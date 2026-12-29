// DDSound.cpp
// T008 (sw-sound): plays the game's sounds by name. Sounds live in /Game/T008/Sounds (imported by Tests/t008_import_sounds.py).
// Version 0.1 | task T008 | author development-software-engineer (sw-sound) | status: written, not built
// Inputs read: work/T008/briefs/T008-sw-sound.md; work/T008/assets/sounds/sounds.md.
// Evidence: STATIC (inspection only; not built, not run).

#include "DDSound.h"

#include "Components/AudioComponent.h"
#include "Containers/Set.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"

namespace
{
	// Extra gain for the three sounds the audio check found quiet (peak-limited at the source, about 3 to 4 dB under the others).
	// Volume multipliers above 1 are allowed. Every other sound plays at 1.0.
	float GainFor(const FName& Name)
	{
		const FString Id = Name.ToString();
		if (Id == TEXT("snd_chest_open") || Id == TEXT("snd_torch_crackle_loop") || Id == TEXT("snd_town_loop"))
		{
			return 1.5f;
		}
		return 1.0f;
	}

	// The sound asset for a name, e.g. snd_hit -> /Game/T008/Sounds/snd_hit.snd_hit. nullptr when it is not there.
	USoundBase* Load(const FName& Name)
	{
		const FString Id = Name.ToString();
		const FString Path = FString::Printf(TEXT("/Game/T008/Sounds/%s.%s"), *Id, *Id);
		USoundBase* Sound = LoadObject<USoundBase>(nullptr, *Path);
		if (!Sound)
		{
			// One line per missing name, so a loop of calls does not fill the log.
			static TSet<FName> Reported;
			if (!Reported.Contains(Name))
			{
				Reported.Add(Name);
				UE_LOG(LogTemp, Warning, TEXT("DDEVENT missing_sound %s (no asset at %s)"), *Id, *Path);
			}
		}
		return Sound;
	}

	UWorld* WorldOf(const UObject* WorldContext)
	{
		return WorldContext ? WorldContext->GetWorld() : nullptr;
	}
}

namespace DDSound
{
	void PlayAt(const UObject* WorldContext, FName Name, const FVector& Location)
	{
		UWorld* World = WorldOf(WorldContext);
		USoundBase* Sound = Load(Name);
		if (!World || !Sound)
		{
			return;
		}
		UE_LOG(LogTemp, Display, TEXT("DDSOUND play %s at place"), *Name.ToString());
		UGameplayStatics::PlaySoundAtLocation(World, Sound, Location, FRotator::ZeroRotator, GainFor(Name));
	}

	void PlayForPlayer(const UObject* WorldContext, FName Name)
	{
		UWorld* World = WorldOf(WorldContext);
		USoundBase* Sound = Load(Name);
		if (!World || !Sound)
		{
			return;
		}
		UE_LOG(LogTemp, Display, TEXT("DDSOUND play %s for player"), *Name.ToString());
		UGameplayStatics::PlaySound2D(World, Sound, GainFor(Name));
	}

	UAudioComponent* StartLoop(const UObject* WorldContext, FName Name, bool bAtPlace, const FVector& Location)
	{
		UWorld* World = WorldOf(WorldContext);
		USoundBase* Sound = Load(Name);
		if (!World || !Sound)
		{
			return nullptr;
		}
		UE_LOG(LogTemp, Display, TEXT("DDSOUND loop %s %s"), *Name.ToString(), bAtPlace ? TEXT("at place") : TEXT("for player"));
		// The wave itself is marked looping in the asset, so it runs until StopLoop.
		if (bAtPlace)
		{
			return UGameplayStatics::SpawnSoundAtLocation(World, Sound, Location, FRotator::ZeroRotator, GainFor(Name));
		}
		return UGameplayStatics::SpawnSound2D(World, Sound, GainFor(Name));
	}

	void StopLoop(UAudioComponent*& Loop)
	{
		if (Loop)
		{
			Loop->Stop();
			Loop = nullptr;
		}
	}
}
