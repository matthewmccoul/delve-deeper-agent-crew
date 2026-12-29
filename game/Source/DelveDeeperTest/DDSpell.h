// DDSpell.h
// Spells and effects, task T007, Software Engineer piece sw-spells.
// Status: written, not built or run. Lives in parts_in until the Producer moves it into Source/DelveDeeperTest/.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DDSpell.generated.h"

class UStaticMeshComponent;
class UPointLightComponent;
class UMaterialInstanceDynamic;
class UTexture2D;
class ADDSceneCreature;

// Free functions. Spell rows come from FDDRules (spells.json); casting goes through UDDGameStore.
namespace DDSpell
{
	// Reach of the Unlock trace in cm. The brief says 3 m. spells.json gives range_cm 200 for spell_unlock; see ISSUES.
	constexpr float UnlockReachCm = 300.f;

	// Casts SpellId for CharacterId from From along Direction. Returns true when the cast went off.
	//   bolt:      spawns an ADDSpellBolt that flies, hits the first creature or wall, and bursts.
	//   self_heal: UDDGameStore::CastSelfHeal, then fx_heal_motes and a "+N" number.
	//   door:      traces UnlockReachCm ahead, calls DDDoors::Magic on the door hit, then fx_unlock_ring. T008: an unfound secret door is found by the spell (aimed hit, else nearest within 4 m); a miss says "Nothing answers."
	bool Cast(UWorld* World, const FString& CharacterId, FName SpellId, const FVector& From, const FVector& Direction);

		// T008 sw-secret-magic: the first door spell (kind "door") the active character knows, or NAME_None.
		FName KnownDoorSpell(UWorld* World);

	// Plays the strip /Game/T007/Effects/<EffectId> once over Seconds, on a flat square SizeCm wide that faces the camera.
	// The square removes itself when the strip ends.
	void PlayEffect(UWorld* World, FName EffectId, const FVector& Place, float SizeCm, float Seconds);
}

// A bolt in flight. Moves each tick, resolves the first living creature or blocking wall it reaches, then bursts.
UCLASS()
class DELVEDEEPERTEST_API ADDSpellBolt : public AActor
{
	GENERATED_BODY()

public:
	ADDSpellBolt();

	// Called once, right after SpawnActor. Dir must be normalised.
	void Launch(const FString& InCharacterId, FName InSpellId, const FVector& InDir, float InRangeCm, float InSpeedCms, bool bInFrost, AActor* InCaster);

	virtual void Tick(float DeltaSeconds) override;

private:
	// Resolves one hit on a creature: ResolveSpellBolt, then TakeBlow and the number, or "miss".
	void HitCreature(ADDSceneCreature* Target, const FVector& At);

	// Plays the burst strip at At and removes the bolt.
	void Burst(const FVector& At);

	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UStaticMeshComponent> Model;

	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UPointLightComponent> Glow;

	FString CharacterId;
	FName SpellId = NAME_None;
	FVector Dir = FVector::ForwardVector;
	float RangeCm = 0.f;
	float SpeedCms = 0.f;
	float Travelled = 0.f;
	bool bFrost = false;
	bool bDone = false;
	TWeakObjectPtr<AActor> Caster;
};

// One strip played once on a camera-facing square, then removed.
UCLASS()
class DELVEDEEPERTEST_API ADDSpellEffect : public AActor
{
	GENERATED_BODY()

public:
	ADDSpellEffect();

	// Called once, right after SpawnActor. Strip may be null, in which case the square shows the fallback material.
	void Play(UTexture2D* Strip, float SizeCm, float Seconds);

	virtual void Tick(float DeltaSeconds) override;

private:
	// The strip is laid out as 8 frames: a 4 x 2 grid of 128 x 128 cells, read left to right, top to bottom.
	static constexpr int32 FrameCount = 8;

	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UStaticMeshComponent> Square;

	UPROPERTY()
	TObjectPtr<UMaterialInstanceDynamic> Mat;

	float Age = 0.f;
	float Lifetime = 1.f;
	int32 LastFrame = -1;
};
