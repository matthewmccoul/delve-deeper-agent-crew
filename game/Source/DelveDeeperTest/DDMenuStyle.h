// Version 0.1 | Task T007 | sw-ui-frame | Software Engineer (development-software-engineer)
// Status: written, NOT built, NOT tested | Inputs read: work/T007/design/parts.md, work/T007/design/screens.md lines 8-22, 87-104, 151-181
// Evidence: STATIC (inspection only)
//
// The shared look of every menu page: colours (style guide hex values), sizes, and small builders.
// Fonts are the engine's own (FCoreStyle), so no font asset is needed yet.
// Pictures that are not in the project yet are looked up by name at run time; if missing, a plain shape is shown.

#pragma once

#include "CoreMinimal.h"
#include "Fonts/SlateFontInfo.h"
#include "Styling/SlateColor.h"
#include "Widgets/Input/SButton.h"

class SWidget;

namespace DDMenuStyle
{
	// ---- Colours (style guide, hex in sRGB; Bone is all body text) ----
	inline FLinearColor PitBlack()     { return FLinearColor::FromSRGBColor(FColor(0x14, 0x11, 0x0F)); } // scrim, backdrop
	inline FLinearColor DeepUmber()    { return FLinearColor::FromSRGBColor(FColor(0x2A, 0x21, 0x1B)); } // panels
	inline FLinearColor DungeonStone() { return FLinearColor::FromSRGBColor(FColor(0x4A, 0x45, 0x40)); } // 2 px panel border, disabled rows
	inline FLinearColor Bone()         { return FLinearColor::FromSRGBColor(FColor(0xD8, 0xCB, 0xB0)); } // body text
	inline FLinearColor TorchAmber()   { return FLinearColor::FromSRGBColor(FColor(0xE0, 0xA0, 0x40)); } // selection and focus outline only
	inline FLinearColor EmberRed()     { return FLinearColor::FromSRGBColor(FColor(0xA8, 0x38, 0x1F)); } // danger only
	inline FLinearColor OldGold()      { return FLinearColor::FromSRGBColor(FColor(0xC9, 0xA2, 0x4A)); } // gold, prices, loot
	inline FLinearColor RotGreen()     { return FLinearColor::FromSRGBColor(FColor(0x7F, 0xA0, 0x5A)); } // evil or poison only
	inline FLinearColor ArcaneTeal()   { return FLinearColor::FromSRGBColor(FColor(0x4F, 0x8A, 0x78)); } // magic: mana, spell text

	// ---- Sizes (screens.md conventions, 1920 x 1080 reference; no text below 22 px) ----
	constexpr int32 HeadingPx = 28;   // page titles, headings
	constexpr int32 BodyPx = 22;      // body text, dialogue, help
	constexpr int32 ButtonPx = 24;    // nav and button labels
	constexpr float FramePx = 2.0f;   // panel border and focus outline

	// Engine font at a size (Regular, or Bold for headings).
	FSlateFontInfo Font(int32 Size, bool bBold = false);

	// A panel: Deep umber fill inside a 2 px Dungeon stone border.
	TSharedRef<SWidget> Panel(TSharedRef<SWidget> Content);

	// A heading, 28 px, Bone.
	TSharedRef<SWidget> Title(const FText& Words);

	// Body text, 22 px, Bone (or any colour passed in).
	TSharedRef<SWidget> Text(const FText& Words, FLinearColor Colour = Bone());

	// A focusable button: Deep umber, Torch amber 2 px outline while the mouse hovers over it or it has keyboard focus.
	// Mouse click calls OnClicked. Keyboard: arrow keys move focus, Enter or E picks.
	TSharedRef<SWidget> Button(const FText& Label, FOnClicked OnClicked);
	// T007 part 2: the same button on a light bone bar, with dark writing in a larger size (the death page).
	TSharedRef<SWidget> LightButton(const FText& Label, FOnClicked OnClicked);
		// T008 haggle: a Button that is greyed (dim writing, no click, no key pick) when bGreyed is true.
		TSharedRef<SWidget> GreyableButton(const FText& Label, FOnClicked OnClicked, bool bGreyed);

	// Items side by side, each taking an equal share of the width.
	TSharedRef<SWidget> Row(const TArray<TSharedRef<SWidget>>& Items);

	// Items stacked top to bottom, each taking its own height.
	TSharedRef<SWidget> Column(const TArray<TSharedRef<SWidget>>& Items);

	// The object path tried for an item picture: icon_<id> inside the content folder. Look-up is by name at run time.
	FString IconPath(FName ItemId);

	// The item picture, Size x Size Slate units. If the picture is not in the project yet, a plain Old gold square is shown.
	TSharedRef<SWidget> ItemPicture(FName ItemId, float Size);
}
