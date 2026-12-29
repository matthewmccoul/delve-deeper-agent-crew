// T007 hands b: the player's first-person hands (STATIC parts; the build is NOT RUN until the Software Engineer's build line says so).
// Two static parts on the camera: RightHand and LeftHand. The right hand shows the worn weapon (hand_<Equipment.Weapon.Id>,
// or hand_wpn_fist when empty; a torch shows hand_torch_dark with its flame and light). The left hand shows the shield
// (hand_<Equipment.Shield.Id>, or nothing); during Cast it shows hand_cast. A missing model: bare fist (right) or nothing
// (left), and the log line DDEVENT missing_hand <id>. Places, tilts and every move number: the list at the top of DDViewArms.cpp.
// Moves and their numbers are written up in work/T007/tests/hands.md.
#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Subsystems/WorldSubsystem.h"
#include "dd/ddfloor_torches.h"
#include "DDGameTypes.h"
#include "DDViewArms.generated.h"

class UStaticMeshComponent;
class UWorld;

// The hands on the player's pawn. Made and attached by UDDViewArmsSubsystem; never placed by hand in a level.
UCLASS(ClassGroup = (DD), meta = (BlueprintSpawnableComponent))
class DELVEDEEPERTEST_API UDDViewArmsComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UDDViewArmsComponent();

	// Plays one move by name: Idle, Walk, Swing, Swing2, Cast, Block or Hurt. A name not in the list does nothing.
	// Idle and Walk loop; the others run once and then return to Walk (when the pawn moves) or Idle by themselves.
	// Block holds its last pose until the next PlayMove. Cast shows hand_cast in the left hand until it ends.
	UFUNCTION(BlueprintCallable, Category = "DD") void PlayMove(FName Clip);

	// Length of one move in seconds (0 for a name not in the list). Swing is longer with a hatchet or staff.
	UFUNCTION(BlueprintPure, Category = "DD") float MoveLength(FName Clip) const;

	// Shows the active character's worn weapon, shield, torch and body, and its skin and sleeve colours, from the store.
	// Bound to UDDGameStore::OnChanged in BeginPlay.
	UFUNCTION() void Refresh();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	// Picks the right and left hand models from the store's equipment, the body scale, and starts the weapon rise on a change.
	void ApplyHeldModels(const FDDCharacter& C);
	// Sets one hand part's static mesh to hand_<ModelId>. Missing: the bare fist when bFistFallback, else the part is hidden.
	// Logs DDEVENT missing_hand once per id.
	bool SetHandModel(UStaticMeshComponent* Part, FName ModelId, bool bFistFallback);
	// Works out the skin and cloth tints from the character and tints both hands (TintPart).
	void ApplyTints(const FDDCharacter& C);
	// Puts the stored skin and sleeve tints on one hand part's material slots.
	void TintPart(UStaticMeshComponent* Part);
	// Shows hand_cast while a Cast move plays, else the shield (or hides the left hand when there is none).
	void ShowLeft();
	// Moves both parts: rest place, idle breath or walk, the current move, the weapon rise and the wall pull.
	void PoseParts(float DeltaTime);
	// How far the hands are drawn back because of a wall nearer than the wall range (0 when none).
	float WallPull() const;
	// True while the pawn moves on the ground (for Walk versus Idle).
	bool PawnMoving() const;
	// Duration of one move, with the held weapon taken into account.
	float MoveDuration(FName Clip) const;

	UPROPERTY() TObjectPtr<UStaticMeshComponent> RightHand;   // the worn weapon, or the torch, or the bare fist
	UPROPERTY() TObjectPtr<UStaticMeshComponent> LeftHand;    // the shield, or hand_cast during Cast

	TArray<FDDTorchFlicker> TorchFlicker;                     // the torch flame and light (made once, on RightHand)
	TSet<FName> MissingLogged;                                // ids already logged as missing_hand
	FName ShownRight = NAME_None;                             // the right hand's model id now shown (after fallback)
	FName ShownLeft = NAME_None;                              // the left hand's model id now shown
	FName ShieldId = NAME_None;                               // the worn shield's id from the store (NAME_None: none)
	FLinearColor SkinTint = FLinearColor::White;              // chosen skin tone divided by the base skin colour
	FLinearColor ClothTint = FLinearColor::White;             // chosen cloth colour
	FName CurrentClip = NAME_None;
	float ClipStart = 0.f;
	float ClipEndTime = 0.f;
	bool bLooping = true;
	bool bHoldLast = false;                                   // Block: stays on its last pose
	bool bBodyFemale = false;
	bool bHasBody = false;
	bool bTorchLit = false;
	bool bHasRight = false;                                   // a right model has been shown once (for the rise)
	float RiseStart = -100.f;                                 // Clock time when the new weapon started to rise
	float BlockBlend = 0.f;                                   // 0 at rest place, 1 at the block place
	float WalkBlend = 0.f;                                    // 0 idle breath, 1 walk figure-eight
	float Clock = 0.f;
	float WalkPhase = 0.f;                                    // Walk figure-of-eight phase (radians), advanced by ground speed
	FName HeldWeaponId = NAME_None;                           // the equipped weapon's id (NAME_None: bare fist); its swing_s sets the Swing length
};

// Puts one UDDViewArmsComponent on the player's pawn (ADDDemoCharacter) when a world begins, and again when asked.
UCLASS()
class DELVEDEEPERTEST_API UDDViewArmsSubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;

	// The component on the player's pawn; makes it when the pawn exists and has none yet. Null when there is no pawn.
	UDDViewArmsComponent* EnsureOnPlayer();
};

namespace DDViewArms
{
	// The hands component of this world's player, or null. Makes it on first use when the pawn is there.
	UDDViewArmsComponent* Get(const UWorld* World);
}
