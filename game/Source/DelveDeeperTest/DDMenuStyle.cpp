// Version 0.1 | Task T007 | sw-ui-frame | Software Engineer (development-software-engineer)
// Status: written, NOT built, NOT tested | Inputs read: work/T007/design/parts.md, work/T007/design/screens.md lines 8-22, 87-104, 151-181
// Evidence: STATIC (inspection only)

#include "DDMenuStyle.h"

#include "Brushes/SlateColorBrush.h"
#include "Brushes/SlateImageBrush.h"
#include "Brushes/SlateNoResource.h"
#include "Styling/SlateTypes.h"
#include "Engine/Texture2D.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SCompoundWidget.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
	// Solid colour brushes. They live as long as the program, so widgets may keep the pointers.
	const FSlateBrush* StoneBrush() { static FSlateColorBrush Brush(DDMenuStyle::DungeonStone()); return &Brush; }
	const FSlateBrush* UmberBrush() { static FSlateColorBrush Brush(DDMenuStyle::DeepUmber()); return &Brush; }
	const FSlateBrush* AmberBrush() { static FSlateColorBrush Brush(DDMenuStyle::TorchAmber()); return &Brush; }
	const FSlateBrush* GoldBrush() { static FSlateColorBrush Brush(DDMenuStyle::OldGold()); return &Brush; }
	const FSlateBrush* BoneBrush() { static FSlateColorBrush Brush(DDMenuStyle::Bone()); return &Brush; }

	// A 2 px frame of one colour around a Deep umber fill.
	TSharedRef<SWidget> Framed(const FSlateBrush* FrameBrush, TSharedRef<SWidget> Content, float InnerPadding)
	{
		return SNew(SBorder)
			.BorderImage(FrameBrush)
			.Padding(DDMenuStyle::FramePx)
			[
				SNew(SBorder)
				.BorderImage(UmberBrush())
				.Padding(InnerPadding)
				[
					Content
				]
			];
	}

	// The clear style for a button: the frame around it does the drawing.
	const FButtonStyle* ClearButtonStyle()
	{
		// T007: the old blank style left every brush at its default, which has an image, so Slate drew a white box.
			// Now every state draws nothing and the umber frame around the button does the drawing.
			static FButtonStyle Style = FButtonStyle()
				.SetNormal(FSlateNoResource()).SetHovered(FSlateNoResource())
				.SetPressed(FSlateNoResource()).SetDisabled(FSlateNoResource())
				.SetNormalPadding(FMargin(0.0f)).SetPressedPadding(FMargin(0.0f));
		return &Style;
	}

	// A focusable button. It draws the Torch amber 2 px outline while the mouse hovers over it or it has keyboard focus.
	// Enter or E on the keyboard picks it; a mouse click picks it too. The inner button is not focusable, so the
	// focus always sits on this widget, and Esc from it is handled by the menu frame.
	class SDDMenuButton : public SCompoundWidget
	{
	public:
		// T008: both start false. Without a starting value a button could come up greyed by chance, and a click fell through it.
		SLATE_BEGIN_ARGS(SDDMenuButton) : _Light(false), _Greyed(false) {}
			SLATE_ARGUMENT(FText, Label)
			SLATE_EVENT(FOnClicked, OnClicked)
				SLATE_ARGUMENT(bool, Light)
				// T008 haggle: a greyed button shows dim writing and does nothing when clicked or picked from the keyboard.
				SLATE_ARGUMENT(bool, Greyed)
		SLATE_END_ARGS()

		void Construct(const FArguments& InArgs)
		{
			Picked = InArgs._OnClicked;
				bGreyedNow = InArgs._Greyed;
				// T007 part 2: a light button has a bone bar, dark writing and a larger size.
				const bool bLight = InArgs._Light;
				const FLinearColor Ink = bGreyedNow ? FLinearColor(0.45f, 0.43f, 0.40f, 1.0f) : (bLight ? DDMenuStyle::PitBlack() : DDMenuStyle::Bone());
				const int32 InkPx = bLight ? 30 : DDMenuStyle::ButtonPx;

			ChildSlot
			[
				SNew(SBorder)
				.BorderImage(TAttribute<const FSlateBrush*>::Create(
					TAttribute<const FSlateBrush*>::FGetter::CreateRaw(this, &SDDMenuButton::CurrentFrame)))
				.Padding(DDMenuStyle::FramePx)
				[
					SNew(SBorder)
					.BorderImage(bLight ? BoneBrush() : UmberBrush())
					.Padding(FMargin(12.0f, 6.0f))
					[
						SNew(SButton)
						.IsFocusable(false)
							.IsEnabled(!bGreyedNow)
						.ButtonStyle(ClearButtonStyle())
						.OnClicked(InArgs._OnClicked)
						[
							SNew(STextBlock)
							.Text(InArgs._Label)
							.Font(DDMenuStyle::Font(InkPx))
							.ColorAndOpacity(Ink)
							.Justification(ETextJustify::Center)
						]
					]
				]
			];
		}

		virtual bool SupportsKeyboardFocus() const override { return true; }

		virtual FReply OnKeyDown(const FGeometry& MyGeometry, const FKeyEvent& InKeyEvent) override
		{
			const FKey Key = InKeyEvent.GetKey();
			if ((Key == EKeys::Enter || Key == EKeys::E) && !bGreyedNow)
			{
				return Picked.IsBound() ? Picked.Execute() : FReply::Unhandled();
			}
			return SCompoundWidget::OnKeyDown(MyGeometry, InKeyEvent);
		}

	private:
		const FSlateBrush* CurrentFrame() const
		{
			return (HasKeyboardFocus() || IsHovered()) ? AmberBrush() : StoneBrush();
		}

		FOnClicked Picked;
			bool bGreyedNow = false;
	};
}

namespace DDMenuStyle
{
	FSlateFontInfo Font(int32 Size, bool bBold)
	{
		return FCoreStyle::GetDefaultFontStyle(bBold ? "Bold" : "Regular", Size);
	}

	TSharedRef<SWidget> Panel(TSharedRef<SWidget> Content)
	{
		return Framed(StoneBrush(), Content, 12.0f);
	}

	TSharedRef<SWidget> Title(const FText& Words)
	{
		return SNew(STextBlock)
			.Text(Words)
			.Font(Font(HeadingPx, true))
			.ColorAndOpacity(Bone());
	}

	TSharedRef<SWidget> Text(const FText& Words, FLinearColor Colour)
	{
		return SNew(STextBlock)
			.Text(Words)
			.Font(Font(BodyPx))
			.ColorAndOpacity(Colour)
			.AutoWrapText(true);
	}

	TSharedRef<SWidget> LightButton(const FText& Label, FOnClicked OnClicked)
	{
		return SNew(SDDMenuButton)
			.Label(Label)
			.OnClicked(OnClicked)
			.Light(true);
	}

	TSharedRef<SWidget> Button(const FText& Label, FOnClicked OnClicked)
	{
		return SNew(SDDMenuButton)
			.Label(Label)
			.OnClicked(OnClicked);
	}

	// T008 haggle: a button that can be greyed (dim, not clickable); the same frame and size as Button.
	TSharedRef<SWidget> GreyableButton(const FText& Label, FOnClicked OnClicked, bool bGreyed)
	{
		return SNew(SDDMenuButton)
			.Label(Label)
			.OnClicked(OnClicked)
			.Greyed(bGreyed);
	}

	TSharedRef<SWidget> Row(const TArray<TSharedRef<SWidget>>& Items)
	{
		TSharedRef<SHorizontalBox> Box = SNew(SHorizontalBox);
		for (const TSharedRef<SWidget>& Item : Items)
		{
			Box->AddSlot()
				.FillWidth(1.0f)
				.Padding(FMargin(4.0f))
				[
					Item
				];
		}
		return Box;
	}

	TSharedRef<SWidget> Column(const TArray<TSharedRef<SWidget>>& Items)
	{
		TSharedRef<SVerticalBox> Box = SNew(SVerticalBox);
		for (const TSharedRef<SWidget>& Item : Items)
		{
			Box->AddSlot()
				.AutoHeight()
				.Padding(FMargin(4.0f))
				[
					Item
				];
		}
		return Box;
	}

	FString IconPath(FName ItemId)
	{
		// Content folder /DelveDeeperContent/Icons/, object icon_<id>. The Asset Curator's picture is imported under this name.
		const FString Name = FString::Printf(TEXT("icon_%s"), *ItemId.ToString());
		return FString::Printf(TEXT("/DelveDeeperContent/Icons/%s.%s"), *Name, *Name);
	}

	TSharedRef<SWidget> ItemPicture(FName ItemId, float Size)
	{
		// Look the picture up by its name now. If it is not in the project, show the plain shape instead.
		UTexture2D* Texture = LoadObject<UTexture2D>(nullptr, *IconPath(ItemId));
		if (Texture != nullptr)
		{
			TSharedPtr<FSlateImageBrush> Picture = MakeShared<FSlateImageBrush>(Texture, FVector2D(Size, Size));
			return SNew(SBox)
				.WidthOverride(Size)
				.HeightOverride(Size)
				[
					SNew(SImage)
					.Image(TAttribute<const FSlateBrush*>::Create(
						TAttribute<const FSlateBrush*>::FGetter::CreateLambda([Picture]() -> const FSlateBrush* { return Picture.Get(); })))
				];
		}

		return SNew(SBox)
			.WidthOverride(Size)
			.HeightOverride(Size)
			[
				SNew(SBorder)
				.BorderImage(StoneBrush())
				.Padding(FramePx)
				[
					SNew(SBorder)
					.BorderImage(GoldBrush())
				]
			];
	}
}
