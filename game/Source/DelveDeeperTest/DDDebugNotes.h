// Debug Notes: a small named box of test and debug lines (on screen: "Debug Notes"). It is a test aid, not a game rule.
// Code finds it by its name: UDDDebugNotes::Find(Owner), where Owner is the ADDDemoDirector that creates it at BeginPlay.
// Write it with AddLine / SetLine / SetLineColour / Clear, hide or show it with SetVisible.
#pragma once

#include "CoreMinimal.h"
#include "UObject/Object.h"

#include "DDDebugNotes.generated.h"

struct FDDDebugNoteLine
{
    FString Text;
    FLinearColor Colour = FLinearColor(0.85f, 0.9f, 1.f);
};

UCLASS()
class UDDDebugNotes : public UObject
{
    GENERATED_BODY()

public:
    // The object's name (its identity, used by Find) and the title the HUD draws above the lines.
    static constexpr const TCHAR* ObjectName = TEXT("DebugNotes");
    static constexpr const TCHAR* Title = TEXT("Debug Notes");

    // The box named DebugNotes under Owner, or null if it has not been created yet.
    static UDDDebugNotes* Find(UObject* Owner);

    // Adds a line and returns its index.
    int32 AddLine(const FString& Text, FLinearColor Colour = FLinearColor(0.85f, 0.9f, 1.f));
    // Replaces the text and colour of line Index. Does nothing if Index is out of range.
    void SetLine(int32 Index, const FString& Text, FLinearColor Colour);
    // Changes only the colour of line Index. Does nothing if Index is out of range.
    void SetLineColour(int32 Index, FLinearColor Colour);
    void Clear();

    void SetVisible(bool bShow) { bVisible = bShow; }
    bool IsVisible() const { return bVisible; }
    const TArray<FDDDebugNoteLine>& GetLines() const { return Lines; }

private:
    TArray<FDDDebugNoteLine> Lines;
    bool bVisible = true;
};
