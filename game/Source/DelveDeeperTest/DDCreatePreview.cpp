// Version 0.1 | Task T007 | sw-ui-create | Software Engineer (development-software-engineer)
// Status: written, NOT built, NOT tested | Inputs read: work/T007/design/parts.md, work/T007/briefs/T007-sw-ui-create.md, DDCreatePreview.h, DDRules.h, work/T007/assets/looks.json
// Evidence: STATIC (inspection only)

#include "DDCreatePreview.h"

#include "CoreMinimal.h"
#include "DDAssets.h"
#include "DDRules.h"
#include "Components/PointLightComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/Texture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "UObject/UObjectIterator.h"
#include "TimerManager.h"
#include "TextureResource.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/KismetRenderingLibrary.h"
#include "Materials/MaterialInstance.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/SBoxPanel.h"

DEFINE_LOG_CATEGORY_STATIC(LogDDCreatePreview, Log, All);

namespace
{
	// The part slots, in the order of ADDCreatePreview::PartMeshes.
	constexpr int32 SlotFace = 0;
	constexpr int32 SlotHair = 1;
	constexpr int32 SlotBeard = 2;
	constexpr int32 SlotClothes = 3;
	constexpr int32 SlotCount = 4;

	// Where the picture is drawn, in pixels.
	constexpr int32 PictureWidth = 512;
	constexpr int32 PictureHeight = 768;

	// The body's yaw at the start, so it faces the camera (which looks at it from +X). The model's forward is taken
	// to be +Y, so -90 turns it to +X. T008 sw-preview: the sign is to be confirmed on the picture.
	constexpr float FacingYaw = -90.0f;

	// The redraw run (T008 sw-preview-7): about ten draws a second, at least three seconds, and at most thirty while the
	// materials are still compiling. Grey at first is compiling, not the colour, so the picture is drawn until it settles.
	constexpr float RedrawPeriodSeconds = 0.1f;
	constexpr float RedrawMinSeconds = 3.0f;
	constexpr float RedrawMaxSeconds = 30.0f;

	// The fill light is half the key light, as it was (1500 against 3000).
	constexpr float FillRatio = 0.5f;

	// Light brightness per square of the camera distance (T008 sw-preview-7). The old 3000 and 1500 were far too strong.
	// T008 sw-preview-8: the sweep (0.0005, 0.002, 0.01, 0.05) showed 0.05 as the only value where the palest skin keeps colour and shading and the darkest stays visible. 0.002 and below left the figure nearly black; 0.01 left pale skin charcoal.
		// T008 sw-create-tidy-1 (earlier): the default was 0.15 then. Superseded by sw-package-assets-1 below (0.1).
	TAutoConsoleVariable<float> CVarPreviewLightScale(
		TEXT("dd.preview.lightscale"),
		// T008 sw-package-assets-1: default 0.1 (Producer measurements: palest face (211,186,167) at 0.1; at 0.15 red reached 255 over half the face).
		0.1f,
		TEXT("Creation preview: key light brightness per square centimetre of camera distance. The fill light is half of it."));

	FAutoConsoleCommand CmdPreviewRedraw(
		TEXT("dd.preview.redraw"),
		TEXT("Redraws the creation preview now, in a redraw run (T008 sw-preview-7)."),
		FConsoleCommandDelegate::CreateStatic(&ADDCreatePreview::RedrawAll));

	// A colour as a multiplier: the value divided by the base, per channel (looks.json: "tone/base_hex per channel").
	// The material multiplies in linear light, so both colours are turned to linear first (T008 sw-preview-7).
	FLinearColor Ratio(const FColor& Value, const FColor& Base)
	{
		const FLinearColor V = FLinearColor::FromSRGBColor(Value);
		const FLinearColor B = FLinearColor::FromSRGBColor(Base);
		return FLinearColor(
			B.R > 0.0f ? V.R / B.R : 1.0f,
			B.G > 0.0f ? V.G / B.G : 1.0f,
			B.B > 0.0f ? V.B / B.B : 1.0f,
			1.0f);
	}

	// The colour list entry, or the first one when the place is out of range.
	FColor PickColour(const TArray<FColor>& List, int32 Place)
	{
		if (List.Num() == 0)
		{
			return FColor::White;
		}
		return List[FMath::Clamp(Place, 0, List.Num() - 1)];
	}

	// The folder of one body: /Game/T007/<body_m|body_f>. DDAssets::Skeletal finds the part inside it.
	FString BodyFolder(FName Body)
	{
		return FDDRules::Get().BodyFolder(Body);
	}
}

ADDCreatePreview::ADDCreatePreview()
{
	PrimaryActorTick.bCanEverTick = false;

	USceneComponent* Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);

	BodyMesh = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("BodyMesh"));
	BodyMesh->SetupAttachment(Root);
	// The world is paused while the page is open, so the meshes must still take their pose then (T008 sw-preview-5).
	BodyMesh->SetTickableWhenPaused(true);
	// T008 sw-preview-8: the preview's meshes and lights are on lighting channel 1 only, so no light of the level (its sun,
	// for one, which reaches far below) lights the model. The preview's own lights are on channel 1 too.
	BodyMesh->SetLightingChannels(false, true, false);
	// The body turns on its own; the camera and the lights are fixed to the root (T008 sw-preview).
	BodyMesh->SetRelativeRotation(FRotator(0.0f, FacingYaw, 0.0f));

	for (int32 Slot = 0; Slot < SlotCount; ++Slot)
	{
		USkeletalMeshComponent* Part = CreateDefaultSubobject<USkeletalMeshComponent>(*FString::Printf(TEXT("Part%d"), Slot));
		Part->SetupAttachment(BodyMesh);
		Part->SetTickableWhenPaused(true);
		Part->SetLightingChannels(false, true, false); // T008 sw-preview-8: every part mesh, new or old, is on channel 1
		PartMeshes.Add(Part);
	}

	// Own lights, so the preview does not depend on the level's lights (which are not there far below it).
	// White, not warm: the skin and cloth colours must come out true (T008 sw-preview).
	Light = CreateDefaultSubobject<UPointLightComponent>(TEXT("PreviewLight"));
	Light->SetupAttachment(Root);
	Light->SetRelativeLocation(FVector(160.0f, -140.0f, 200.0f));
	// Brightness is set by ApplyLights, from the model's distance (T008 sw-preview-7).
	Light->SetLightColor(FLinearColor::White);
	Light->SetAttenuationRadius(2000.0f);
	Light->SetLightingChannels(false, true, false); // T008 sw-preview-8: only the preview's own light, on channel 1

	FillLight = CreateDefaultSubobject<UPointLightComponent>(TEXT("PreviewFill"));
	FillLight->SetupAttachment(Root);
	FillLight->SetRelativeLocation(FVector(160.0f, 140.0f, 100.0f));
	// The fill light's brightness is set by ApplyLights too.
	FillLight->SetLightColor(FLinearColor::White);
	FillLight->SetAttenuationRadius(2000.0f);
	FillLight->SetLightingChannels(false, true, false); // T008 sw-preview-8

	// The camera: in front of the model, looking straight at it. FrameBody sets its distance and height.
	Capture = CreateDefaultSubobject<USceneCaptureComponent2D>(TEXT("PreviewCapture"));
	Capture->SetupAttachment(Root);
	Capture->SetRelativeLocation(FVector(320.0f, 0.0f, 100.0f));
	Capture->SetRelativeRotation(FRotator(0.0f, 180.0f, 0.0f));
	Capture->FOVAngle = 35.0f;
	Capture->CaptureSource = ESceneCaptureSource::SCS_FinalColorLDR;
	Capture->bCaptureEveryFrame = false;
	Capture->bCaptureOnMovement = false;
}

FVector ADDCreatePreview::PreviewLocation()
{
	// Far below the level: nothing of the game lies there, so the picture shows only the model.
	return FVector(0.0f, 0.0f, -50000.0f);
}

ADDCreatePreview* ADDCreatePreview::Ensure(UWorld* World)
{
	if (!World)
	{
		return nullptr;
	}
	for (TActorIterator<ADDCreatePreview> It(World); It; ++It)
	{
		return *It;
	}

	FActorSpawnParameters Params;
	Params.ObjectFlags |= RF_Transient;
	ADDCreatePreview* Preview = World->SpawnActor<ADDCreatePreview>(PreviewLocation(), FRotator::ZeroRotator, Params);
	if (!Preview)
	{
		UE_LOG(LogDDCreatePreview, Warning, TEXT("The creation preview could not be spawned."));
		return nullptr;
	}

	// The render target is made here, not in the constructor, so the class default object makes none.
	Preview->RenderTarget = NewObject<UTextureRenderTarget2D>(Preview);
	Preview->RenderTarget->InitAutoFormat(PictureWidth, PictureHeight);
	// The plain dark backdrop: the colour the picture is cleared to (PitBlack #14110F, DDMenuStyle.h).
	// T008 sw-preview-2: a little lighter than black (#2A2624, was #14110F), so the dark backdrop reads as a backdrop.
	Preview->RenderTarget->ClearColor = FLinearColor::FromSRGBColor(FColor(0x2A, 0x26, 0x24));
	Preview->Capture->TextureTarget = Preview->RenderTarget;
	Preview->ConfigureCapture();
	return Preview;
}

void ADDCreatePreview::Remove(UWorld* World)
{
	if (!World)
	{
		return;
	}
	TArray<ADDCreatePreview*> Found;
	for (TActorIterator<ADDCreatePreview> It(World); It; ++It)
	{
		Found.Add(*It);
	}
	for (ADDCreatePreview* Preview : Found)
	{
		// A second redraw still waiting on the core ticker is cancelled with the preview.
		FTSTicker::GetCoreTicker().RemoveTicker(Preview->RedrawTicker);
		Preview->RedrawTicker.Reset();
		Preview->Destroy();
	}
}

void ADDCreatePreview::SetLooks(const FDDAppearance& Looks)
{
	Current = Looks;
	const FDDRules& Rules = FDDRules::Get();

	// The body is the leader: the parts are posed by it. A missing body mesh leaves the model empty.
	USkeletalMesh* BodyAsset = DDAssets::Skeletal(BodyFolder(Looks.Body), FName(TEXT("body")));
	BodyMesh->SetSkeletalMesh(BodyAsset);
	FrameBody(BodyAsset);
	// T007 sw-tints: the body's skin takes the skin tone (see DDAssets::Tint).
	DDAssets::Tint(BodyMesh, TArray<FName>{ FName(TEXT("skin")) }, Ratio(PickColour(Rules.SkinTones(), Looks.SkinTone), Rules.SkinBase()));

	// Skin: the face takes the skin tone too. Hair and beard take the hair colour; clothes take the cloth colour.
	const FLinearColor SkinTint = Ratio(PickColour(Rules.SkinTones(), Looks.SkinTone), Rules.SkinBase());
	const FLinearColor HairTint = Ratio(PickColour(Rules.HairColours(), Looks.HairColour), Rules.HairBase());
	const FLinearColor ClothTint = Ratio(PickColour(Rules.ClothColours(), Looks.ClothColour), FColor::White);

	SetSlotMesh(SlotFace, Looks.Body, Looks.Face, true, SkinTint);
	SetSlotMesh(SlotHair, Looks.Body, Looks.Hair, true, HairTint);
	SetSlotMesh(SlotBeard, Looks.Body, Looks.Beard, true, HairTint);
	SetSlotMesh(SlotClothes, Looks.Body, Looks.Clothes, true, ClothTint);

	// The new looks take a few draws to show their colours (the materials compile): start the redraw run (T008 sw-preview-7).
	StartRedrawRun();
}

void ADDCreatePreview::SetSlotMesh(int32 Slot, FName Body, FName Part, bool bTint, const FLinearColor& Tint)
{
	if (!PartMeshes.IsValidIndex(Slot))
	{
		return;
	}
	USkeletalMeshComponent* Mesh = PartMeshes[Slot];
	Mesh->SetLeaderPoseComponent(BodyMesh);

	if (Part.IsNone())
	{
		Mesh->SetSkeletalMesh(nullptr);
		return;
	}

	USkeletalMesh* Asset = DDAssets::Skeletal(BodyFolder(Body), Part);
	Mesh->SetSkeletalMesh(Asset);
	if (bTint && Asset)
	{
		// T007 sw-tints: the face's skin takes the skin tone; hair and beard take the hair colour on hair and cloth;
		// clothes take the cloth colour on cloth only (see DDAssets::Tint).
		const TArray<FName> Materials = Slot == SlotFace ? TArray<FName>{ FName(TEXT("skin")) }
			: Slot == SlotClothes ? TArray<FName>{ FName(TEXT("cloth")) }
			: TArray<FName>{ FName(TEXT("hair")), FName(TEXT("cloth")) };
		DDAssets::Tint(Mesh, Materials, Tint);
	}
}

void ADDCreatePreview::ConfigureCapture()
{
	// Only this preview's own meshes are drawn, so nothing else of the world reaches the picture.
	Capture->ClearShowOnlyComponents();
	Capture->ShowOnlyComponent(BodyMesh);
	for (USkeletalMeshComponent* Part : PartMeshes)
	{
		Capture->ShowOnlyComponent(Part);
	}

	// The level's fog, sky, clouds and atmosphere would tint the far-below model (the purple of T008). Off for this picture.
	FEngineShowFlags& Flags = Capture->ShowFlags;
	Flags.SetFog(false);
	Flags.SetAtmosphere(false);
	Flags.SetVolumetricFog(false);
	Flags.SetSkyLighting(false);
	Flags.SetCloud(false);
	Flags.SetLightShafts(false);
	Flags.SetBloom(false);
	// T008 sw-preview: the level's post-process volumes (unbound ones reach this capture) tinted the picture purple.
	// Post-processing is off for this capture, so no level colour grading or tint is applied to the model.
	Flags.SetPostProcessing(false);
}

void ADDCreatePreview::FrameBody(const USkeletalMesh* Body)
{
	// Head to foot: the camera stands back far enough for the whole body and looks at its middle.
	float Height = 180.0f;
	float MiddleZ = 90.0f;
	if (Body)
	{
		const FBoxSphereBounds Bounds = Body->GetBounds();
		Height = FMath::Max(1.0f, Bounds.BoxExtent.Z * 2.0f);
		MiddleZ = Bounds.Origin.Z;
	}

	// At distance d, the picture's full height spans 2 * d * tan(half the horizontal FOV) * (height / width).
	// The body is set to fill about five-eighths of that span: at 1.2 the head was cut off, so the margin is wider
	// (T008 sw-preview).
	const float Aspect = float(PictureHeight) / float(PictureWidth);
	const float TanHalf = FMath::Tan(FMath::DegreesToRadians(Capture->FOVAngle * 0.5f));
	const float Distance = Height * 1.6f / (2.0f * TanHalf * Aspect);
	// The lights are brightened with the square of this distance, so a bigger model is lit the same way (T008 sw-preview-7).
	LightDistanceSquared = Distance * Distance;

	Capture->SetRelativeLocation(FVector(Distance, 0.0f, MiddleZ));
	Light->SetRelativeLocation(FVector(Distance * 0.6f, -Distance * 0.5f, MiddleZ + Height * 0.4f));
	FillLight->SetRelativeLocation(FVector(Distance * 0.6f, Distance * 0.5f, MiddleZ));
}

void ADDCreatePreview::TurnBy(float Degrees)
{
	// Only the body turns: the camera and the lights stay on the root, so the turn shows in the picture.
	Yaw += Degrees;
	BodyMesh->SetRelativeRotation(FRotator(0.0f, FacingYaw + Yaw, 0.0f));
	Redraw();
}

void ADDCreatePreview::Redraw()
{
	if (!Capture)
	{
		return;
	}
	ApplyLights();
	Capture->CaptureScene();
}

void ADDCreatePreview::RedrawAll()
{
	// The editor and the game may hold several previews' objects; only a live one (not the class default) is drawn.
	for (TObjectIterator<ADDCreatePreview> It; It; ++It)
	{
		if (!It->IsTemplate() && It->Capture)
		{
			It->StartRedrawRun();
		}
	}
}

void ADDCreatePreview::StartRedrawRun()
{
	if (!Capture)
	{
		return;
	}
	// One run at a time: a new run (after new looks, or the console command) replaces the one going.
	StopRedrawRun();
	RedrawElapsed = 0.0f;
	Redraw();

	// The core ticker keeps running while the menu pauses the world, so the run goes on there (T008 sw-preview-7).
	TWeakObjectPtr<ADDCreatePreview> WeakThis(this);
	RedrawTicker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([WeakThis](float DeltaSeconds) -> bool
	{
		ADDCreatePreview* Preview = WeakThis.Get();
		return Preview ? Preview->RedrawStep(DeltaSeconds) : false;
	}), RedrawPeriodSeconds);
}

void ADDCreatePreview::StopRedrawRun()
{
	if (RedrawTicker.IsValid())
	{
		FTSTicker::GetCoreTicker().RemoveTicker(RedrawTicker);
	}
	RedrawTicker.Reset();
}

bool ADDCreatePreview::RedrawStep(float DeltaSeconds)
{
	RedrawElapsed += DeltaSeconds;
	Redraw();

	// Stop once the materials are ready and at least three seconds have passed, or at thirty seconds whatever happens.
	const bool bDone = (RedrawElapsed >= RedrawMinSeconds && !MaterialsBusy()) || RedrawElapsed >= RedrawMaxSeconds;
	if (bDone)
	{
		// Returning false removes the ticker entry; the handle is only cleared here.
		RedrawTicker.Reset();
		return false;
	}
	return true;
}

bool ADDCreatePreview::MaterialsBusy() const
{
	auto MeshBusy = [](const USkeletalMeshComponent* Mesh) -> bool
	{
		if (!Mesh)
		{
			return false;
		}
		const int32 Count = Mesh->GetNumMaterials();
		for (int32 Index = 0; Index < Count; ++Index)
		{
			const UMaterialInterface* Material = Mesh->GetMaterial(Index);
			if (!Material)
			{
				continue;
			}
			// Both the interface and its base material are asked: a dynamic instance reports through either.
			if (Material->IsCompiling() || (Material->GetMaterial() && Material->GetMaterial()->IsCompiling()))
			{
				return true;
			}
		}
		return false;
	};

	if (MeshBusy(BodyMesh))
	{
		return true;
	}
	for (const USkeletalMeshComponent* Part : PartMeshes)
	{
		if (MeshBusy(Part))
		{
			return true;
		}
	}
	return false;
}

void ADDCreatePreview::ApplyLights()
{
	// Brightness = console scale x distance squared (see FrameBody): every race is lit at the same strength on the picture.
	const float Key = CVarPreviewLightScale.GetValueOnGameThread() * LightDistanceSquared;
	if (Light)
	{
		Light->SetIntensity(Key);
	}
	if (FillLight)
	{
		FillLight->SetIntensity(Key * FillRatio);
	}
}

// ---- The picture as a Slate widget ----

namespace
{
	class SDDTurnView : public SImage
	{
	public:
		SLATE_BEGIN_ARGS(SDDTurnView) {}
			SLATE_ARGUMENT(ADDCreatePreview*, Preview)
		SLATE_END_ARGS()

		void Construct(const FArguments& InArgs)
		{
			PreviewObj = InArgs._Preview;
			if (ADDCreatePreview* PreviewActor = PreviewObj.Get())
			{
				if (PreviewActor->Target())
				{
					Brush.SetResourceObject(PreviewActor->Target());
				}
			}
			Brush.ImageSize = FVector2D(PictureWidth, PictureHeight);
			SetImage(&Brush);
			// SImage multiplies the picture by this colour; the default is magenta, which turned the hero magenta.
			SetColorAndOpacity(FLinearColor::White);
		}

		virtual FReply OnMouseButtonDown(const FGeometry& MyGeometry, const FPointerEvent& MouseEvent) override
		{
			if (MouseEvent.GetEffectingButton() == EKeys::LeftMouseButton)
			{
				bDragging = true;
				LastX = MouseEvent.GetScreenSpacePosition().X;
				return FReply::Handled().CaptureMouse(SharedThis(this));
			}
			return FReply::Unhandled();
		}

		virtual FReply OnMouseMove(const FGeometry& MyGeometry, const FPointerEvent& MouseEvent) override
		{
			if (bDragging && PreviewObj.IsValid())
			{
				const float X = MouseEvent.GetScreenSpacePosition().X;
				PreviewObj->TurnBy((X - LastX) * 0.5f); // half a degree per pixel
				LastX = X;
				return FReply::Handled();
			}
			return FReply::Unhandled();
		}

		virtual FReply OnMouseButtonUp(const FGeometry& MyGeometry, const FPointerEvent& MouseEvent) override
		{
			if (MouseEvent.GetEffectingButton() == EKeys::LeftMouseButton)
			{
				bDragging = false;
				return FReply::Handled().ReleaseMouseCapture();
			}
			return FReply::Unhandled();
		}

	private:
		TWeakObjectPtr<ADDCreatePreview> PreviewObj;
		FSlateBrush Brush;
		bool bDragging = false;
		float LastX = 0.0f;
	};
}

TSharedRef<SWidget> DDCreatePreviewView(ADDCreatePreview* Preview)
{
	return SNew(SDDTurnView).Preview(Preview);
}
