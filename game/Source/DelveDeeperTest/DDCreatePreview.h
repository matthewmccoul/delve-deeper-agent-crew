// Version 0.1 | Task T007 | sw-ui-create | Software Engineer (development-software-engineer)
// Status: written, NOT built, NOT tested | Inputs read: work/T007/design/parts.md, work/T007/briefs/T007-sw-ui-create.md, DDGameTypes.h (FDDAppearance), DDRules.h (SkinTones, HairColours, ClothColours, SkinBase, HairBase), work/T007/assets/looks.json
// Evidence: STATIC (inspection only)
//
// The turning model on the creation page. The actor sits far below the level with its own light. Its parts are
// skeletal meshes posed by the leader (body) mesh. A scene capture draws it into a render target, which the page
// shows as a picture. Drag on the picture (or use the < and > buttons) to turn the model.
// Missing meshes are skipped (the slot stays empty). Colours go to the imported materials' BaseColorFactor (DDAssets::Tint, T007 sw-tints).

#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "GameFramework/Actor.h"
#include "TimerManager.h"
#include "DDGameTypes.h"
#include "DDCreatePreview.generated.h"

class SWidget;
class USkeletalMeshComponent;
class USceneCaptureComponent2D;
class UPointLightComponent;
class UTextureRenderTarget2D;
class USkeletalMesh;
class UTexture2D;

UCLASS()
class DELVEDEEPERTEST_API ADDCreatePreview : public AActor
{
	GENERATED_BODY()

public:
	ADDCreatePreview();

	// The preview in this world: the one already there, or a new one spawned far below the level.
	static ADDCreatePreview* Ensure(UWorld* World);

	// Removes the preview from this world (Begin, Back). Safe when there is none.
	static void Remove(UWorld* World);

	// Shows these looks: body, face, hair, beard, clothes and the three colours. Rebuilds the meshes and tints, then draws.
	// A look whose mesh is not in the project yet is left empty.
	void SetLooks(const FDDAppearance& Looks);

	// Turns the model about its up axis by Degrees (positive turns right, seen from above), then draws.
	void TurnBy(float Degrees);

	// Draws the model into the render target now. The scene capture does not run by itself (saves frame time).
	void Redraw();

	// Starts a redraw run on every preview in the session (console command dd.preview.redraw, used by the tests).
	static void RedrawAll();

	// The render target the page shows.
	UTextureRenderTarget2D* Target() const { return RenderTarget; }

	// Where the preview stands: far below the level, so nothing of the game is in its picture.
	static FVector PreviewLocation();

private:
	// Puts the mesh /Game/T007/<Body>/<Part>/<Part> into a slot (NAME_None Part empties it), tinted when bTint.
	void SetSlotMesh(int32 Slot, FName Body, FName Part, bool bTint, const FLinearColor& Tint);

	// Draws only this preview's own meshes, with the level's fog, sky and atmosphere switched off (T008 sw-preview).
	void ConfigureCapture();

	// Sets the camera and the two lights so the whole body, head to foot, fills the picture (T008 sw-preview).
	void FrameBody(const USkeletalMesh* Body);

	// Starts a run of redraws on the core ticker: about ten a second, for at least three seconds, then on until the
	// materials report ready (30 seconds at most). The core ticker keeps running while the world is paused (T008 sw-preview-7).
	// Starts on page open and after every change of looks. Starting a run ends any run already going.
	void StartRedrawRun();

	// Ends the redraw run, if one is going.
	void StopRedrawRun();

	// One step of the run, called by the core ticker. Returns true to keep going.
	bool RedrawStep(float DeltaSeconds);

	// True while a material of the model is still compiling.
	bool MaterialsBusy() const;

	// Sets both lights' brightness from the model's distance: brightness = console scale x distance squared, so a bigger
	// model gets a proportionally brighter light and every race is lit alike (T008 sw-preview-7).
	void ApplyLights();

	UPROPERTY()
	USkeletalMeshComponent* BodyMesh = nullptr;

	// Slots: 0 face, 1 hair, 2 beard, 3 clothes. The leader is BodyMesh.
	UPROPERTY()
	TArray<USkeletalMeshComponent*> PartMeshes;

	UPROPERTY()
	UPointLightComponent* Light = nullptr;

	// A second, softer light from the other side, so the front of the model is not in shadow.
	UPROPERTY()
	UPointLightComponent* FillLight = nullptr;

	UPROPERTY()
	USceneCaptureComponent2D* Capture = nullptr;

	UPROPERTY()
	UTextureRenderTarget2D* RenderTarget = nullptr;

	FDDAppearance Current;

	// The total turn the player has made, in degrees. Only the body turns; the camera and lights stay put.
	float Yaw = 0.0f;

	// Seconds since the current redraw run began.
	float RedrawElapsed = 0.0f;

	// The squared distance from the model to the camera, set by FrameBody. The light brightness is the console scale times this.
	float LightDistanceSquared = 0.0f;

	// The core-ticker entry of the current redraw run. Removed when the run ends and at Remove.
	FTSTicker::FDelegateHandle RedrawTicker;
};

// The picture of the preview as a Slate widget. Drag on it to turn the model. Lives on the creation page.
TSharedRef<SWidget> DDCreatePreviewView(ADDCreatePreview* Preview);
