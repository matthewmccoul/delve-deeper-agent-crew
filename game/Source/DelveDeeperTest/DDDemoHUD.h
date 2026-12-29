// Demo-only HUD: status (top left), Debug Notes box under it (DDDebugNotes.h), interaction prompt (centre), recent lines (bottom left).
#pragma once

#include "CoreMinimal.h"
#include "Engine/Texture2D.h"
#include "GameFramework/HUD.h"
#include "DDGameStore.h"
#include "DDMinimap.h"

#include "DDDemoHUD.generated.h"

class UFont;

// One line of the message list. The list joins the Director or town feed with the store's OnMessage lines.
struct FDDHudLine
{
    FString Text;
    FLinearColor Colour;
};

// Demo HUD (screens.md section 2): the adventurer's status, the six quick places, the worn gear, the torch block,
// the message list, the target panel, the Debug Notes box, the crosshair and the focus prompt.
UCLASS()
class ADDDemoHUD : public AHUD
{
    GENERATED_BODY()

public:
    virtual void DrawHUD() override;

    // Mine map (T007): set by the M key and Escape (DDDemoCharacter), and by the character or director each tick.
    bool bLargeMapOpen = false;
    FIntPoint MapHeroCell = FIntPoint::ZeroValue;
    float MapHeroDeg = 0.f;   // hero facing, degrees from grid north (0 = up)
    // T008: the Director's mine map (built and revealed there). The HUD only draws it. Set each tick by the Director.
    FDDMinimap* MapSource = nullptr;

private:
    // Store OnMessage handler: the line joins the message list.
    UFUNCTION()
    void OnStoreMessage(FString Line);

    // Store OnLogCleared handler: empties the store lines of the message list.
    UFUNCTION()
    void OnStoreLogCleared();

    void BindStore(UDDGameStore* Store);
    TArray<FString> WrapPx(const FString& Text, float MaxPx, UFont* Font, float Scale);
    void DrawBar(float X, float Y, float W, float H, float Fraction, const FLinearColor& Fill);
    UTexture2D* IconFor(FName ItemId);
    void DrawIconOrShape(FName ItemId, float X, float Y, float Size);
    void DrawStatPanel(const FDDCharacter& Hero, UFont* Font, float Scale, float LineH, float& OutBottom);
    void DrawGearBlock(const FDDCharacter& Hero, UFont* Font, float Scale, float LineH, float X, float Y);
    void DrawQuickBar(const FDDCharacter& Hero, UFont* Font, float Scale, float X, float Y, float SlotSize);
    void DrawTargetPanel(UFont* Font, float Scale, float LineH, float X, float Y);

    // Store lines from OnMessage, oldest first; they join the message list after the feed.
    TArray<FDDHudLine> LogLines;
    TWeakObjectPtr<UDDGameStore> BoundStore;

    UPROPERTY()
    TMap<FName, TObjectPtr<UTexture2D>> IconCache;
};
