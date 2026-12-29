// Version 0.1 | Task T007 | sw-ui-create | Software Engineer (development-software-engineer)
// Status: written, NOT built, NOT tested | Inputs read: work/T007/briefs/T007-sw-ui-create.md, work/T007/design/screens.md (creation page), work/T007/design/parts.md, work/T007/assets/looks.json, DDRules.h, DDGameTypes.h, DDMenu.h, DDMenuStyle.h, DDGameStore.h, DDCreatePreview.h
// Evidence: STATIC (inspection only)
//
// The Creation page: DDMenuPages::Creation(UWorld*). Name, gender, look, colours, points, class, alignment, Begin.
// Written in three pieces (250 lines each at most); this file is one piece set, in this order.
// Part 1: includes, the form state, rules helpers.
// Part 2: widget helpers (buttons, swatches, live text).
// Part 3: the sections, Begin, Back and the page itself.

#include "DDMenu.h"
#include "DDCreatePreview.h"
#include "DDMenuStyle.h"
#include "DDRules.h"
#include "DDGameStore.h"
#include "DDGameTypes.h"
#include "DDDemoGameMode.h"
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "Fonts/FontMeasure.h"
#include "Rendering/SlateRenderer.h"
#include "GameFramework/GameModeBase.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Input/SEditableTextBox.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

DEFINE_LOG_CATEGORY_STATIC(LogDDCreate, Log, All);

namespace
{
	// Stat bounds for the race in the demo (Human only). Stat bounds come from the race table; see ISSUES.
	// Stat bounds per race come from the race table (rules.json stats.races) through FDDRules::Race().
	// (Stat maximum for creation is also the race's StartMax.)

	// The six stat keys, in the order the rows show them (the same keys as FDDStats::Get).
	const TCHAR* const StatKey[6] = { TEXT("str"), TEXT("dex"), TEXT("con"), TEXT("int"), TEXT("wis"), TEXT("cha") };
	const TCHAR* const StatShort[6] = { TEXT("STR"), TEXT("DEX"), TEXT("CON"), TEXT("INT"), TEXT("WIS"), TEXT("CHA") };

	// The form the player fills in. Every widget reads and writes it through one shared pointer.
	struct FCreateForm
	{
		FString Name;
		FName Gender = TEXT("m");                 // m, f or o (FDDCharacter::Gender)
		FName Race = TEXT("human");               // human, elf, dwarf or yeti (rules.json stats.races)
		FDDAppearance Looks;                      // body, face, hair, beard, clothes and the three colour places
		TOptional<EDDAlign> Alignment;            // not chosen until the player picks one
		FName ClassId = NAME_None;                // not chosen until the player picks one
		FDDStats Stats;                           // each 6 at the start (point buy)
		TWeakObjectPtr<ADDCreatePreview> Preview; // the turning model; may be null
		TWeakObjectPtr<UWorld> World;             // the world the page was opened in
		FText Notice;                             // T008: the words of the last refused Begin; empty when none
	};

#if !UE_BUILD_SHIPPING
	// Test read-out only (the dd.form command): the form of the page now open. Nothing writes through it.
	TWeakPtr<FCreateForm> GDebugForm;
#endif

	// Shorthand for the rules singleton.
	const FDDRules& Rules()
	{
		return FDDRules::Get();
	}

	// The look ids for one part that fit the body, in list order. The beard list starts with NAME_None (no beard).
	TArray<FName> Options(const TCHAR* Part, FName Body)
	{
		TArray<FName> Out;
		if (FCString::Strcmp(Part, TEXT("beard")) == 0)
		{
			Out.Add(NAME_None);
		}
		for (const FDDLook& Look : Rules().Looks())
		{
			if (Look.Part == FName(Part) && Rules().LookFits(Look.Id, Body))
			{
				Out.Add(Look.Id);
			}
		}
		return Out;
	}

	// Moves a part choice by Step (+1 or -1), wrapping round. A value not in the list starts at the first entry.
	FName StepChoice(const TArray<FName>& List, FName Current, int32 Step)
	{
		if (List.Num() == 0)
		{
			return NAME_None;
		}
		const int32 Index = List.IndexOfByKey(Current);
		if (Index == INDEX_NONE)
		{
			return List[0];
		}
		return List[(Index + Step + List.Num()) % List.Num()];
	}

	// "2 of 3" for a part; "None" for no beard.
	FText ChoiceWords(const TArray<FName>& List, FName Current)
	{
		if (Current.IsNone())
		{
			return FText::FromString(TEXT("None"));
		}
		const int32 Index = List.IndexOfByKey(Current);
		if (Index == INDEX_NONE)
		{
			return FText::FromString(TEXT("-"));
		}
		return FText::FromString(FString::Printf(TEXT("%d of %d"), Index + 1, List.Num()));
	}

	// Keeps a part only when it fits the body; otherwise the first choice that fits.
	void FitPart(const TCHAR* Part, FName& Value, FName Body)
	{
		const TArray<FName> List = Options(Part, Body);
		if (!List.Contains(Value))
		{
			Value = List.Num() > 0 ? List[0] : NAME_None;
		}
	}

	// After a body change: every part is checked against the new body.
	void FitLooks(FCreateForm& Form)
	{
		FitPart(TEXT("face"), Form.Looks.Face, Form.Looks.Body);
		FitPart(TEXT("hair"), Form.Looks.Hair, Form.Looks.Body);
		FitPart(TEXT("beard"), Form.Looks.Beard, Form.Looks.Body);
		// T008: the loader's part name is "cloth" (looks.json clothes); "clothes" matched no look, so Clothes became None and NewCharacter refused the form.
		FitPart(TEXT("cloth"), Form.Looks.Clothes, Form.Looks.Body);
	}

	// Stat points spent so far: each stat above the race minimum costs one point per step (point buy).
	int32 SpentPoints(const FDDStats& Stats, const FDDRace& Race)
	{
		int32 Spent = 0;
		for (const TCHAR* Key : StatKey)
		{
			Spent += Stats.Get(FName(Key)) - Race.StartMin;
		}
		return Spent;
	}

	int32 PointsLeft(const FDDStats& Stats, const FDDRace& Race)
	{
		return Rules().Tuning().CreationPoints - SpentPoints(Stats, Race);
	}

	// After a race change: each stat is moved into the new race's creation range, and a class the race cannot take is cleared.
	// Points spent are counted from the race minimum, so a race change can leave the points left above or below
	// zero; the page shows that and Begin stays off until the player fixes it (need_points).
	void FitStatsToRace(FCreateForm& Form)
	{
		const FDDRace Race = Rules().Race(Form.Race);
		for (const TCHAR* Key : StatKey)
		{
			const FName Name(Key);
			Form.Stats.Set(Name, FMath::Clamp(Form.Stats.Get(Name), Race.StartMin, Race.StartMax));
		}
		if (!Form.ClassId.IsNone() && !Rules().RaceTakesClass(Form.Race, Form.ClassId))
		{
			Form.ClassId = NAME_None;
		}
	}

	// The first reason Begin is off, as a word key; empty when Begin may go. Gender and race are always set (Human, one of three genders).
	FString FirstProblem(const FCreateForm& Form)
	{
		if (Form.Name.TrimStartAndEnd().IsEmpty())
		{
			return TEXT("ui.create.need_name");
		}
		if (!Form.Alignment.IsSet())
		{
			return TEXT("ui.create.need_alignment");
		}
		if (Form.ClassId.IsNone())
		{
			return TEXT("ui.create.need_class");
		}
		if (!Rules().RaceTakesClass(Form.Race, Form.ClassId) || !Rules().CanTakeClass(Form.ClassId, Form.Stats, Form.Alignment.GetValue()))
		{
			return TEXT("ui.create.class_no");
		}
		int32 Spent = 0;
		if (!Rules().PointBuyLegal(Form.Stats, Form.Race, Spent))
		{
			return TEXT("ui.create.need_points");
		}
		return FString();
	}

	// Alignment as the word shown on its button.
	FString AlignmentName(EDDAlign Align)
	{
		switch (Align)
		{
		case EDDAlign::Good: return TEXT("Good");
		case EDDAlign::Neutral: return TEXT("Neutral");
		case EDDAlign::Evil: return TEXT("Evil");
		default: return TEXT("-");
		}
	}

	// A class id as a button label: "warrior" becomes "Warrior".
	FString ClassLabel(FName ClassId)
	{
		const FString Id = ClassId.ToString();
		return Id.Left(1).ToUpper() + Id.Mid(1);
	}

	// Pushes the form's looks to the turning model, if one exists.
	void ShowLooks(const FCreateForm& Form)
	{
		if (ADDCreatePreview* Preview = Form.Preview.Get())
		{
			Preview->SetLooks(Form.Looks);
		}
	}
}

// ---- Part 2: widget helpers ----

namespace
{
	FSlateFontInfo BodyFont()
	{
		return DDMenuStyle::Font(DDMenuStyle::BodyPx);
	}

	// T008 sw-menu-tidy-2 item 5: the height of two lines of the body font, measured, so a class note that wraps to two lines
	// never changes the block's height (the stat buttons below it stay put).
	float TwoNoteLinesPx()
	{
		const float Fallback = 2.0f * DDMenuStyle::BodyPx * 1.6f;
		if (!FSlateApplication::IsInitialized() || !FSlateApplication::Get().GetRenderer())
		{
			return Fallback;
		}
		const float LinePx = FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->GetMaxCharacterHeight(BodyFont(), 1.0f);
		return LinePx > 0.0f ? 2.0f * LinePx + 4.0f : Fallback;
	}

	TFunction<bool()> Always()
	{
		return []() -> bool { return true; };
	}

	// A click handler: runs Do, then reports the click handled.
	FOnClicked OnPress(TFunction<void()> Do)
	{
		return FOnClicked::CreateLambda([Do]() -> FReply
		{
			Do();
			return FReply::Handled();
		});
	}

	// Words that change with the form (read again every frame), in the colour given.
	TSharedRef<SWidget> Live(TFunction<FText()> Words, TFunction<FLinearColor()> Colour)
	{
		return SNew(STextBlock)
			.Font(BodyFont())
			.ColorAndOpacity_Lambda([Colour]() -> FSlateColor { return FSlateColor(Colour()); })
			.Text_Lambda([Words]() -> FText { return Words(); });
	}

	// Words that change with the form, in Bone.
	TSharedRef<SWidget> Live(TFunction<FText()> Words)
	{
		return Live(Words, []() -> FLinearColor { return DDMenuStyle::Bone(); });
	}

	// As Live, but the words wrap at the column edge instead of being cut off (sw-create-tidy-1).
	TSharedRef<SWidget> LiveWrap(TFunction<FText()> Words, TFunction<FLinearColor()> Colour)
	{
		return SNew(STextBlock)
			.Font(BodyFont())
			.AutoWrapText(true)
			.ColorAndOpacity_Lambda([Colour]() -> FSlateColor { return FSlateColor(Colour()); })
			.Text_Lambda([Words]() -> FText { return Words(); });
	}

	// A button with changing words. Lit (Torch amber, dark text) while Selected. Greyed and not clickable while not Enabled.
	// T008 sw-small-gaps item 6: the amber is painted by an inner border (as Swatch does), not by the button's own
	// tint, which drew the picked button dark and left its dark words unreadable.
	TSharedRef<SWidget> Pick(TFunction<FText()> Words, TFunction<bool()> Selected, TFunction<bool()> Enabled, FOnClicked Press)
	{
		return SNew(SButton)
			.OnClicked(Press)
			.IsEnabled_Lambda([Enabled]() -> bool { return Enabled(); })
			[
				SNew(SBorder)
				.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
				.BorderBackgroundColor_Lambda([Selected]() -> FSlateColor
				{
					return Selected() ? FSlateColor(DDMenuStyle::TorchAmber()) : FSlateColor(DDMenuStyle::DeepUmber());
				})
				[
					SNew(STextBlock)
					.Font(BodyFont())
					.AutoWrapText(true)
					.ColorAndOpacity_Lambda([Selected]() -> FSlateColor
					{
						return Selected() ? FSlateColor(DDMenuStyle::PitBlack()) : FSlateColor(DDMenuStyle::Bone());
					})
					.Text_Lambda([Words]() -> FText { return Words(); })
				]
			];
	}

	// A fixed-word variant of Pick, always enabled.
	TSharedRef<SWidget> PickPlain(const FText& Words, TFunction<bool()> Selected, FOnClicked Press)
	{
		return Pick([Words]() -> FText { return Words; }, Selected, Always(), Press);
	}

	// A colour swatch: the one chosen gets a Torch amber frame.
	TSharedRef<SWidget> Swatch(const FColor& Colour, TFunction<bool()> Selected, FOnClicked Press)
	{
		const FSlateColor Fill = FSlateColor(FLinearColor::FromSRGBColor(Colour));
		return SNew(SButton)
			.OnClicked(Press)
			.ContentPadding(FMargin(0.0f))
			[
				SNew(SBorder)
				.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
				.BorderBackgroundColor_Lambda([Selected]() -> FSlateColor
				{
					return Selected() ? FSlateColor(DDMenuStyle::TorchAmber()) : FSlateColor(DDMenuStyle::DungeonStone());
				})
				.Padding_Lambda([Selected]() -> FMargin { return FMargin(Selected() ? 4.0f : 2.0f); })
				[
					SNew(SBorder)
					.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
					.BorderBackgroundColor(Fill)
					[
						SNew(SBox).WidthOverride(44.0f).HeightOverride(44.0f)
					]
				]
			];
	}

	// One row of colour swatches. Which names the look field that holds the chosen place (0-based).
	TSharedRef<SWidget> SwatchRow(TSharedPtr<FCreateForm> F, int32 FDDAppearance::* Which, const TArray<FColor>& Colours)
	{
		TArray<TSharedRef<SWidget>> Items;
		for (int32 Place = 0; Place < Colours.Num(); ++Place)
		{
			Items.Add(Swatch(Colours[Place],
				[F, Which, Place]() -> bool { return F->Looks.*Which == Place; },
				OnPress([F, Which, Place]()
				{
					F->Looks.*Which = Place;
					ShowLooks(*F);
				})));
		}
		return DDMenuStyle::Row(Items);
	}

	// Defined further down this file (T008 sw-preview: the arrows use it, so they look like the other buttons).
	TFunction<bool()> Never();

	// A part with "<" and ">" buttons either side, and "k of n" (or None) between. Which names the look field; PartName is the part's name in the data.
	TSharedRef<SWidget> Stepper(const FText& Title, TSharedPtr<FCreateForm> F, FName FDDAppearance::* Which, const TCHAR* PartName)
	{
		auto Step = [F, Which, PartName](int32 Direction)
		{
			const TArray<FName> List = Options(PartName, F->Looks.Body);
			F->Looks.*Which = StepChoice(List, F->Looks.*Which, Direction);
			ShowLooks(*F);
		};
		auto Words = [F, Which, PartName]() -> FText
		{
			return ChoiceWords(Options(PartName, F->Looks.Body), F->Looks.*Which);
		};

		TArray<TSharedRef<SWidget>> Items;
		Items.Add(DDMenuStyle::Text(Title));
		Items.Add(DDMenuStyle::Row({
			PickPlain(FText::FromString(TEXT("<")), Never(), OnPress([Step]() { Step(-1); })),
			Live(Words),
			PickPlain(FText::FromString(TEXT(">")), Never(), OnPress([Step]() { Step(1); }))
		}));
		return DDMenuStyle::Column(Items);
	}
}

// ---- Part 3a: section builders ----

namespace
{
	TFunction<bool()> Never()
	{
		return []() -> bool { return false; };
	}

	// A button with fixed words (Label must be a string literal or otherwise live for the page).
	TSharedRef<SWidget> Fixed(const TCHAR* Label, TFunction<bool()> Selected, TFunction<bool()> Enabled, FOnClicked Press)
	{
		return Pick([Label]() -> FText { return FText::FromString(Label); }, Selected, Enabled, Press);
	}

	TSharedRef<SWidget> Heading(const TCHAR* Text)
	{
		return DDMenuStyle::Text(FText::FromString(Text));
	}

	bool IsGender(const TSharedPtr<FCreateForm>& F, const TCHAR* Gender)
	{
		return F->Gender == FName(Gender);
	}

	// Sets the gender; m and f also set the body. Other keeps the body the player picked.
	void SetGender(const TSharedPtr<FCreateForm>& F, const TCHAR* Gender)
	{
		F->Gender = FName(Gender);
		if (F->Race == FName(TEXT("human")) && IsGender(F, TEXT("m")))
		{
			F->Looks.Body = FName(TEXT("body_m"));
		}
		else if (F->Race == FName(TEXT("human")) && IsGender(F, TEXT("f")))
		{
			F->Looks.Body = FName(TEXT("body_f"));
		}
		FitLooks(*F);
		ShowLooks(*F);
	}

	void SetBody(const TSharedPtr<FCreateForm>& F, const TCHAR* Body)
	{
		F->Looks.Body = FName(Body);
		FitLooks(*F);
		ShowLooks(*F);
	}

	TSharedRef<SWidget> NameSection(TSharedPtr<FCreateForm> F)
	{
		TArray<TSharedRef<SWidget>> Items;
		Items.Add(Heading(TEXT("Name")));
		Items.Add(SNew(SEditableTextBox)
			.Font(BodyFont())
			.Text_Lambda([F]() -> FText { return FText::FromString(F->Name); })
			.OnTextChanged_Lambda([F](const FText& New) { F->Name = New.ToString(); }));
		return DDMenuStyle::Column(Items);
	}

	bool IsRace(const TSharedPtr<FCreateForm>& F, const TCHAR* Race)
	{
		return F->Race == FName(Race);
	}

	// Picks a race: its body (human bodies follow the gender), the stat range and the classes it can take.
	void SetRace(const TSharedPtr<FCreateForm>& F, const TCHAR* Race)
	{
		F->Race = FName(Race);
		if (IsRace(F, TEXT("human")))
		{
			// Other keeps the body the player picked; a race body falls back to the male one.
			if (IsGender(F, TEXT("f")))
			{
				F->Looks.Body = FName(TEXT("body_f"));
			}
			else if (IsGender(F, TEXT("m")) || (F->Looks.Body != FName(TEXT("body_m")) && F->Looks.Body != FName(TEXT("body_f"))))
			{
				F->Looks.Body = FName(TEXT("body_m"));
			}
		}
		else
		{
			F->Looks.Body = FName(*FString::Printf(TEXT("body_%s"), Race));
		}
		FitStatsToRace(*F);
		FitLooks(*F);
		ShowLooks(*F);
	}

	// Race: Human, Elf, Dwarf or Yeti. Each one sets the body, stat range and classes (rules.json stats.races).
	TSharedRef<SWidget> RaceSection(TSharedPtr<FCreateForm> F)
	{
		TArray<TSharedRef<SWidget>> Items;
		Items.Add(Heading(TEXT("Race")));
		// sw-create-tidy-1: two rows of two, so each name has room ("Human", "Dwarf" were cut to "Hum", "Dwa").
		Items.Add(DDMenuStyle::Row({
			Fixed(TEXT("Human"), [F]() -> bool { return IsRace(F, TEXT("human")); }, Always(), OnPress([F]() { SetRace(F, TEXT("human")); })),
			Fixed(TEXT("Elf"), [F]() -> bool { return IsRace(F, TEXT("elf")); }, Always(), OnPress([F]() { SetRace(F, TEXT("elf")); }))
		}));
		Items.Add(DDMenuStyle::Row({
			Fixed(TEXT("Dwarf"), [F]() -> bool { return IsRace(F, TEXT("dwarf")); }, Always(), OnPress([F]() { SetRace(F, TEXT("dwarf")); })),
			Fixed(TEXT("Yeti"), [F]() -> bool { return IsRace(F, TEXT("yeti")); }, Always(), OnPress([F]() { SetRace(F, TEXT("yeti")); }))
		}));
		// One plain line: what the chosen race is good at (rules.json stats.races good_at).
		// T008 menu tidy: the line wraps inside its column instead of running off it.
		Items.Add(SNew(STextBlock)
			.Font(BodyFont())
			.AutoWrapText(true)
			.ColorAndOpacity(FSlateColor(DDMenuStyle::Bone()))
			.Text_Lambda([F]() -> FText { return FText::FromString(Rules().Race(F->Race).GoodAt); }));
		return DDMenuStyle::Column(Items);
	}

	TSharedRef<SWidget> GenderSection(TSharedPtr<FCreateForm> F)
	{
		TArray<TSharedRef<SWidget>> Items;
		Items.Add(Heading(TEXT("Gender")));
		Items.Add(DDMenuStyle::Row({
			Fixed(TEXT("Male"), [F]() -> bool { return IsGender(F, TEXT("m")); }, Always(),
				OnPress([F]() { SetGender(F, TEXT("m")); })),
			Fixed(TEXT("Female"), [F]() -> bool { return IsGender(F, TEXT("f")); }, Always(),
				OnPress([F]() { SetGender(F, TEXT("f")); })),
			Fixed(TEXT("Other"), [F]() -> bool { return IsGender(F, TEXT("o")); }, Always(),
				OnPress([F]() { SetGender(F, TEXT("o")); }))
		}));

		// Other: the player picks which body to use. Shown only for Other.
		TSharedRef<SWidget> BodyRow = DDMenuStyle::Row({
			Fixed(TEXT("Body: Male"), [F]() -> bool { return F->Looks.Body == FName(TEXT("body_m")); }, Always(),
				OnPress([F]() { SetBody(F, TEXT("body_m")); })),
			Fixed(TEXT("Body: Female"), [F]() -> bool { return F->Looks.Body == FName(TEXT("body_f")); }, Always(),
				OnPress([F]() { SetBody(F, TEXT("body_f")); }))
		});
		Items.Add(SNew(SBox)
			.Visibility_Lambda([F]() -> EVisibility
			{
				return (IsGender(F, TEXT("o")) && F->Race == FName(TEXT("human"))) ? EVisibility::Visible : EVisibility::Collapsed;
			})
			[
				BodyRow
			]);
		return DDMenuStyle::Column(Items);
	}

	TSharedRef<SWidget> LookSection(TSharedPtr<FCreateForm> F)
	{
		TArray<TSharedRef<SWidget>> Items;
		Items.Add(Stepper(FText::FromString(TEXT("Face")), F, &FDDAppearance::Face, TEXT("face")));
		Items.Add(Stepper(FText::FromString(TEXT("Hair")), F, &FDDAppearance::Hair, TEXT("hair")));
		Items.Add(Stepper(FText::FromString(TEXT("Beard")), F, &FDDAppearance::Beard, TEXT("beard")));
		Items.Add(Stepper(FText::FromString(TEXT("Clothes")), F, &FDDAppearance::Clothes, TEXT("cloth")));
		return DDMenuStyle::Column(Items);
	}

	TSharedRef<SWidget> ColourSection(TSharedPtr<FCreateForm> F)
	{
		const FDDRules& R = Rules();
		TArray<TSharedRef<SWidget>> Items;
		Items.Add(Heading(TEXT("Skin")));
		Items.Add(SwatchRow(F, &FDDAppearance::SkinTone, R.SkinTones()));
		Items.Add(Heading(TEXT("Hair colour")));
		Items.Add(SwatchRow(F, &FDDAppearance::HairColour, R.HairColours()));
		Items.Add(Heading(TEXT("Clothes colour")));
		Items.Add(SwatchRow(F, &FDDAppearance::ClothColour, R.ClothColours()));
		return DDMenuStyle::Column(Items);
	}

	TSharedRef<SWidget> AlignButton(TSharedPtr<FCreateForm> F, EDDAlign Align)
	{
		return Pick([Align]() -> FText { return FText::FromString(AlignmentName(Align)); },
			[F, Align]() -> bool { return F->Alignment.IsSet() && F->Alignment.GetValue() == Align; },
			Always(),
			OnPress([F, Align]() { F->Alignment = Align; }));
	}

	TSharedRef<SWidget> AlignmentSection(TSharedPtr<FCreateForm> F)
	{
		TArray<TSharedRef<SWidget>> Items;
		Items.Add(Heading(TEXT("Alignment")));
		Items.Add(DDMenuStyle::Row({
			AlignButton(F, EDDAlign::Good),
			AlignButton(F, EDDAlign::Neutral),
			AlignButton(F, EDDAlign::Evil)
		}));
		return DDMenuStyle::Column(Items);
	}

	// "Needs: STR 12", or "Needs: no stat minimum" where the class table does not set it.
	FText NeedsWords(FName ClassId)
	{
		const FDDClass* Cls = Rules().FindClass(ClassId);
		if (!Cls || Cls->ReqStat.IsNone() || Cls->ReqMin <= 0)
		{
			return FText::FromString(TEXT("Needs: no stat minimum"));
		}
		for (int32 Index = 0; Index < 6; ++Index)
		{
			if (FName(StatKey[Index]) == Cls->ReqStat)
			{
				return FText::FromString(FString::Printf(TEXT("Needs: %s %d"), StatShort[Index], Cls->ReqMin));
			}
		}
		return FText::FromString(TEXT("Needs: no stat minimum"));
	}

	// True when an alignment is chosen and the class's requirements are met.
	bool ClassFits(const TSharedPtr<FCreateForm>& F, FName ClassId)
	{
		return Rules().RaceTakesClass(F->Race, ClassId) && F->Alignment.IsSet() && Rules().CanTakeClass(ClassId, F->Stats, F->Alignment.GetValue());
	}

	TSharedRef<SWidget> ClassBlock(TSharedPtr<FCreateForm> F, FName ClassId)
	{
		const FString Label = ClassLabel(ClassId);
		TArray<TSharedRef<SWidget>> Items;
		Items.Add(Pick([Label]() -> FText { return FText::FromString(Label); },
			[F, ClassId]() -> bool { return F->ClassId == ClassId; },
			Always(),
			OnPress([F, ClassId]() { F->ClassId = ClassId; })));
		// sw-create-tidy-1: the "Needs" words wrap, so a long reason is not cut at the column edge.
		// T008 sw-menu-tidy-2 item 5: room for two lines from the start, so a longer note does not push the stat buttons down.
		Items.Add(SNew(SBox).MinDesiredHeight(TwoNoteLinesPx())[LiveWrap(
			[F, ClassId]() -> FText
			{
				const FText Need = NeedsWords(ClassId);
				if (!F->Alignment.IsSet() || ClassFits(F, ClassId))
				{
					return Need;
				}
				const FString Reason = Rules().Word(FName(TEXT("ui.create.class_no")));
				return FText::FromString(FString::Printf(TEXT("%s  %s"), *Need.ToString(), *Reason));
			},
			[F, ClassId]() -> FLinearColor
			{
				return (!F->Alignment.IsSet() || ClassFits(F, ClassId)) ? DDMenuStyle::Bone() : DDMenuStyle::DungeonStone();
			})]);
		return DDMenuStyle::Column(Items);
	}

	TSharedRef<SWidget> ClassSection(TSharedPtr<FCreateForm> F)
	{
		TArray<TSharedRef<SWidget>> Items;
		Items.Add(Heading(TEXT("Class")));
		for (const FName ClassId : Rules().ClassIds())
		{
			// Only the classes the chosen race can take are offered; the list is rebuilt by visibility when the race changes.
				Items.Add(SNew(SBox)
					.Visibility_Lambda([F, ClassId]() -> EVisibility
					{
						return Rules().RaceTakesClass(F->Race, ClassId) ? EVisibility::Visible : EVisibility::Collapsed;
					})
					[
						ClassBlock(F, ClassId)
					]);
		}
		return DDMenuStyle::Column(Items);
	}

	// One stat: its name, "-", the value, "+". "-" stops at the race minimum; "+" stops at the race maximum or when no points are left.
	TSharedRef<SWidget> StatLine(TSharedPtr<FCreateForm> F, int32 Index)
	{
		const FName Key = FName(StatKey[Index]);
		return DDMenuStyle::Row({
			Heading(StatShort[Index]),
			Fixed(TEXT("-"), Never(), [F, Key]() -> bool { return F->Stats.Get(Key) > Rules().Race(F->Race).StartMin; },
				OnPress([F, Key]() { F->Stats.Set(Key, F->Stats.Get(Key) - 1); })),
			Live([F, Key]() -> FText { return FText::AsNumber(F->Stats.Get(Key)); }),
			Fixed(TEXT("+"), Never(),
				[F, Key]() -> bool { return F->Stats.Get(Key) < Rules().Race(F->Race).StartMax && PointsLeft(F->Stats, Rules().Race(F->Race)) > 0; },
				OnPress([F, Key]() { F->Stats.Set(Key, F->Stats.Get(Key) + 1); }))
		});
	}

	TSharedRef<SWidget> StatsSection(TSharedPtr<FCreateForm> F)
	{
		TArray<TSharedRef<SWidget>> Items;
		Items.Add(Live([F]() -> FText
		{
			return FText::FromString(FString::Printf(TEXT("Points left: %d"), PointsLeft(F->Stats, Rules().Race(F->Race))));
		}, []() -> FLinearColor { return DDMenuStyle::OldGold(); }));
		for (int32 Index = 0; Index < 6; ++Index)
		{
			Items.Add(StatLine(F, Index));
		}
		return DDMenuStyle::Column(Items);
	}
}

// ---- Part 3b: begin, back and the page ----

namespace
{
	// Leaves the page: removes the preview and closes the menu. Makes nothing.
	void CloseCreation(UWorld* World)
	{
		ADDCreatePreview::Remove(World);
		if (UDDMenu* Menu = UDDMenu::Get(World))
		{
			Menu->Close();
		}
	}

	// T008: a refused Begin says so on the page, in words, and makes nothing.
	void Refuse(const TSharedPtr<FCreateForm>& F, const TCHAR* ReasonKey)
	{
		const FString Cannot = Rules().Word(FName(TEXT("ui.create.cannot")));
		const FString Reason = Rules().Word(FName(ReasonKey));
		F->Notice = FText::FromString(FString::Printf(TEXT("%s %s"), *Cannot, *Reason));
	}

	// Begin: makes the character, saves, and closes the page. The game then starts in town.
	// If there is no game yet, Begin makes one first (NewCharacter does that once the form is accepted).
	void DoBegin(TSharedPtr<FCreateForm> F)
	{
		UWorld* World = F->World.Get();
		if (!World)
		{
			UE_LOG(LogDDCreate, Error, TEXT("Begin: no world"));
			return;
		}
		if (!F->Alignment.IsSet())
		{
			Refuse(F, TEXT("ui.create.need_alignment"));
			return;
		}
		const FString Problem = FirstProblem(*F);
		if (!Problem.IsEmpty())
		{
			Refuse(F, *Problem);
			return;
		}
		UDDGameStore* Store = UDDGameStore::Get(World);
		if (!Store)
		{
			UE_LOG(LogDDCreate, Error, TEXT("Begin: no game store"));
			F->Notice = FText::FromString(Rules().Word(FName(TEXT("ui.create.refused"))));
			return;
		}
		const FString Name = F->Name.TrimStartAndEnd();
		FString NewId;
		if (!Store->NewCharacter(Name, F->Gender, F->Looks, F->Alignment.GetValue(), F->ClassId, F->Stats, F->Race, NewId))
		{
			UE_LOG(LogDDCreate, Error, TEXT("Begin: NewCharacter refused the form"));
			F->Notice = FText::FromString(Rules().Word(FName(TEXT("ui.create.refused"))));
			return;
		}
		F->Notice = FText();
		// T007: the new character is now active; place their pawn (or travel to where they stand).
		if (ADDDemoGameMode* Mode = Cast<ADDDemoGameMode>(World->GetAuthGameMode()))
		{
			Mode->ApplyActiveCharacter();
		}
		if (!Store->AutosaveNow())
		{
			UE_LOG(LogDDCreate, Error, TEXT("Begin: character %s was made, but the autosave failed"), *NewId);
		}
		CloseCreation(World);
	}

	// The Begin button's words: "Begin", or the cannot-begin word and the first reason.
	FText BeginWords(const TSharedPtr<FCreateForm>& F)
	{
		const FString Problem = FirstProblem(*F);
		if (Problem.IsEmpty())
		{
			return FText::FromString(TEXT("Begin"));
		}
		const FString Cannot = Rules().Word(FName(TEXT("ui.create.cannot")));
		const FString Reason = Rules().Word(FName(*Problem));
		return FText::FromString(FString::Printf(TEXT("%s %s"), *Cannot, *Reason));
	}

	// T008 menu tidy: true when the active character is a hero that can be played.
	bool HasActiveHero(const UWorld* World)
	{
		UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;
		if (!Store)
		{
			return false;
		}
		const FString Id = Store->GetActiveCharacterId();
		FDDCharacter Hero;
		return !Id.IsEmpty() && Store->GetCharacter(Id, Hero);
	}

	// T008 menu tidy: true when at least one saved game exists.
	bool HasSavedGame(const UWorld* World)
	{
		UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;
		return Store && Store->ListGames().Num() > 0;
	}
}

// The character creation page. Opened by UDDMenu::Open(creation).
TSharedRef<SWidget> DDMenuPages::Creation(UWorld* World)
{
	TSharedPtr<FCreateForm> F = MakeShared<FCreateForm>();
#if !UE_BUILD_SHIPPING
	GDebugForm = F;
#endif
	F->World = World;
	F->Looks.Body = FName(TEXT("body_m"));
	F->Looks.SkinTone = 0;
	F->Looks.HairColour = 0;
	F->Looks.ClothColour = 0;
	FitLooks(*F);
	F->Preview = ADDCreatePreview::Ensure(World);
	ShowLooks(*F);

	// Left: the turning picture, with < and > (45 degrees each) and drag to turn.
	TArray<TSharedRef<SWidget>> LeftItems;
	LeftItems.Add(SNew(SBox)
		.WidthOverride(320.0f)
		.HeightOverride(480.0f)
		[
			DDCreatePreviewView(F->Preview.Get())
		]);
	LeftItems.Add(DDMenuStyle::Row({
		PickPlain(FText::FromString(TEXT("<")), Never(), OnPress([F]()
		{
			if (ADDCreatePreview* P = F->Preview.Get()) { P->TurnBy(-45.0f); }
		})),
		PickPlain(FText::FromString(TEXT(">")), Never(), OnPress([F]()
		{
			if (ADDCreatePreview* P = F->Preview.Get()) { P->TurnBy(45.0f); }
		}))
	}));
	LeftItems.Add(Heading(TEXT("Drag the picture to turn it.")));

	TArray<TSharedRef<SWidget>> MiddleItems;
	MiddleItems.Add(NameSection(F));
	MiddleItems.Add(RaceSection(F));
	MiddleItems.Add(GenderSection(F));
	MiddleItems.Add(LookSection(F));
	MiddleItems.Add(ColourSection(F));

	TArray<TSharedRef<SWidget>> RightItems;
	RightItems.Add(AlignmentSection(F));
	RightItems.Add(ClassSection(F));
	RightItems.Add(StatsSection(F));

	TArray<TSharedRef<SWidget>> Columns;
	Columns.Add(DDMenuStyle::Panel(DDMenuStyle::Column(LeftItems)));
	Columns.Add(DDMenuStyle::Panel(DDMenuStyle::Column(MiddleItems)));
	Columns.Add(DDMenuStyle::Panel(DDMenuStyle::Column(RightItems)));

	TSharedRef<SWidget> Buttons = DDMenuStyle::Row({
		// T008 menu tidy: Back is left out when there is no hero and no saved game to go back to.
		SNew(SBox)
		.Visibility_Lambda([F]() -> EVisibility
		{
			UWorld* W = F->World.Get();
			UDDMenu* Menu = W ? UDDMenu::Get(W) : nullptr;
			const bool bShow = Menu && (Menu->CreationWasOpenedFromDeath() || HasActiveHero(W) || HasSavedGame(W));
			return bShow ? EVisibility::Visible : EVisibility::Collapsed;
		})
		[
			Fixed(TEXT("Back"), Never(), Always(), OnPress([F]()
		{
			// T008 after-death: creation reached from a death returns to the death page (Wait or Switch),
				// because the dead hero is still the active one and closing would leave a black screen.
				if (UWorld* W = F->World.Get())
				{
					UDDMenu* Menu = UDDMenu::Get(W);
					if (Menu && Menu->CreationWasOpenedFromDeath())
					{
						ADDCreatePreview::Remove(W);
						Menu->Open(TEXT("death"));
					}
					else
					{
						// T008 menu tidy: with a hero, Back closes to the game; with saved games but no hero, Back opens Save & Load.
					// The empty town is never reached from here.
					if (HasActiveHero(W))
					{
						CloseCreation(W);
					}
					else if (Menu && HasSavedGame(W))
					{
						ADDCreatePreview::Remove(W);
						Menu->Open(TEXT("save"));
					}
					}
				}
		}))
		],
		// sw-create-tidy-1 item 1: with no hero, no saved game and not from a death there is nowhere to go back to,
		// so "Quit to desktop" takes the place of Back. Every other state shows Back as before.
		SNew(SBox)
		.Visibility_Lambda([F]() -> EVisibility
		{
			UWorld* W = F->World.Get();
			UDDMenu* Menu = W ? UDDMenu::Get(W) : nullptr;
			const bool bShowQuit = Menu && !(Menu->CreationWasOpenedFromDeath() || HasActiveHero(W) || HasSavedGame(W));
			return bShowQuit ? EVisibility::Visible : EVisibility::Collapsed;
		})
		[
			Fixed(TEXT("Quit to desktop"), Never(), Always(), OnPress([F]()
			{
				if (UWorld* W = F->World.Get())
				{
					if (UDDMenu* Menu = UDDMenu::Get(W))
					{
						Menu->PressQuit();
					}
				}
			}))
		],
		Pick([F]() -> FText { return BeginWords(F); }, Never(),
			[F]() -> bool { return FirstProblem(*F).IsEmpty(); },
			OnPress([F]() { DoBegin(F); }))
	});

	// T008: the three-panel row can be taller than the window. It scrolls in its own slot, and the
	// Buttons row sits in a slot of its own underneath, so Back and Begin stay on screen.
	return SNew(SVerticalBox)
		+ SVerticalBox::Slot()
		.AutoHeight()
		[
			// sw-create-tidy-1: the title sits on an opaque bar, so the HUD key row does not show through it.
			SNew(SBorder)
			.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
			.BorderBackgroundColor(FSlateColor(DDMenuStyle::PitBlack()))
			[
				DDMenuStyle::Title(FText::FromString(TEXT("Create a character")))
			]
		]
		+ SVerticalBox::Slot()
		.FillHeight(1.0f)
		[
			SNew(SScrollBox)
			+ SScrollBox::Slot()
			[
				DDMenuStyle::Row(Columns)
			]
		]
		+ SVerticalBox::Slot()
		.AutoHeight()
		[
			LiveWrap([F]() -> FText { return F->Notice; }, []() -> FLinearColor { return DDMenuStyle::TorchAmber(); })
		]
		+ SVerticalBox::Slot()
		.AutoHeight()
		[
			Buttons
		];
}

#if !UE_BUILD_SHIPPING
// dd.skin <n> (test only, T008 sw-preview-8): picks the open creation page's skin tone by its number.
// 0 is the palest and the last number the darkest (looks.json skin_tones). It changes only the look of the open page.
// A missing or out-of-range number is refused with a warning and nothing changes.
void DDSetCreationSkin(const TArray<FString>& Args)
{
	const TSharedPtr<FCreateForm> F = GDebugForm.Pin();
	if (!F.IsValid())
	{
		UE_LOG(LogDDCreate, Warning, TEXT("dd.skin: no creation page is open; nothing changed"));
		return;
	}
	const int32 Count = Rules().SkinTones().Num();
	if (Args.Num() < 1 || !Args[0].IsNumeric())
	{
		UE_LOG(LogDDCreate, Warning, TEXT("dd.skin: give a skin number from 0 to %d; nothing changed"), Count - 1);
		return;
	}
	const int32 Index = FCString::Atoi(*Args[0]);
	if (Index < 0 || Index >= Count)
	{
		UE_LOG(LogDDCreate, Warning, TEXT("dd.skin: %d is out of range 0 to %d; nothing changed"), Index, Count - 1);
		return;
	}
	F->Looks.SkinTone = Index;
	ShowLooks(*F);
	UE_LOG(LogDDCreate, Log, TEXT("dd.skin: skin tone set to %d"), Index);
}

FAutoConsoleCommand GDdSkinCommand(
	TEXT("dd.skin"),
	TEXT("dd.skin <n>: pick the creation page's skin tone by number, 0 palest to 4 darkest (test only)."),
	FConsoleCommandWithArgsDelegate::CreateStatic(&DDSetCreationSkin));
#endif

#if !UE_BUILD_SHIPPING
// dd.form (test only, read-only): logs the open creation page's form, the words its Begin button shows and the stat values.
void DDDumpCreationForm()
{
	const TSharedPtr<FCreateForm> F = GDebugForm.Pin();
	if (!F.IsValid())
	{
		UE_LOG(LogDDCreate, Log, TEXT("DD form: no creation page is open"));
		return;
	}
	const FString AlignmentWord = F->Alignment.IsSet() ? AlignmentName(F->Alignment.GetValue()) : FString(TEXT("not chosen"));
	const FString ClassWord = F->ClassId.IsNone() ? FString(TEXT("not chosen")) : F->ClassId.ToString();
	UE_LOG(LogDDCreate, Log, TEXT("DD form: name '%s', race %s, alignment %s, class %s"), *F->Name, *F->Race.ToString(), *AlignmentWord, *ClassWord);
	UE_LOG(LogDDCreate, Log, TEXT("DD form: Begin button reads '%s'"), *BeginWords(F).ToString());
	UE_LOG(LogDDCreate, Log, TEXT("DD form: first problem '%s'"), *FirstProblem(*F));
	UE_LOG(LogDDCreate, Log, TEXT("DD form: Points left: %d"), PointsLeft(F->Stats, Rules().Race(F->Race)));
	for (int32 Index = 0; Index < 6; ++Index)
	{
		UE_LOG(LogDDCreate, Log, TEXT("DD form: %s line value %d"), StatShort[Index], F->Stats.Get(FName(StatKey[Index])));
	}
}
#endif
