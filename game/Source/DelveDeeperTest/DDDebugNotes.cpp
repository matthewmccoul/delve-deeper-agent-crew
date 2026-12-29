#include "DDDebugNotes.h"

UDDDebugNotes* UDDDebugNotes::Find(UObject* Owner)
{
    return Owner ? FindObject<UDDDebugNotes>(Owner, ObjectName) : nullptr;
}

int32 UDDDebugNotes::AddLine(const FString& Text, FLinearColor Colour)
{
    FDDDebugNoteLine Line;
    Line.Text = Text;
    Line.Colour = Colour;
    return Lines.Add(Line);
}

void UDDDebugNotes::SetLine(int32 Index, const FString& Text, FLinearColor Colour)
{
    if (Lines.IsValidIndex(Index))
    {
        Lines[Index].Text = Text;
        Lines[Index].Colour = Colour;
    }
}

void UDDDebugNotes::SetLineColour(int32 Index, FLinearColor Colour)
{
    if (Lines.IsValidIndex(Index))
    {
        Lines[Index].Colour = Colour;
    }
}

void UDDDebugNotes::Clear()
{
    Lines.Reset();
}
