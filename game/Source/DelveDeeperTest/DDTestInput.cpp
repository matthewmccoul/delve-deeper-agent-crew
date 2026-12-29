// Version 0.4 | task T008 | author development-software-engineer (sw-test-tools-1) | status: built (see the T008 software report); not run in full
// 0.4 (T008): dd.click looks only inside the game viewport (the editor's own buttons are never pressed);
//      a whole-text match is taken first, a part match only when there is no whole match (the log names the button);
//      two part matches click neither; beside:<word> and nth:<n> choose among repeated buttons.
// 0.3: the commands receive the world the console passes in (FConsoleCommandWithWorldAndArgsDelegate),
//      so dd.key reaches the play world when Python calls it from the editor tick (no PIE number set).
// Inputs read: DDMenu.h (page open or not); Slate application and PlayerController input APIs (engine headers).
// Test-only console commands, compiled out of shipping builds:
//   dd.key <Key> [seconds]   press, hold (default 0.1 s) and release a key or mouse button.
//   dd.click <text>          click the visible button in the open page whose text holds these words.
//   dd.type <text>           replace the text of the page's name box with <text>.
//   dd.form                  log the open creation page's form and Begin words (read-only).
//   dd.shot <name>           save a window picture that includes the menus (Saved/Screenshots/T008/).
// T008: dd.click logs why it rejected each matching text (zero size, or a shorter match first).
// Each command writes one log line (LogDDTestInput) saying what it did.
// Evidence: see work/T007/tests/arms-show.md for the build result.

#include "CoreMinimal.h"

#if !UE_BUILD_SHIPPING

#include "DDMenu.h"
#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerInput.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Layout/Visibility.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"
#include "Widgets/Input/SEditableTextBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/SWidget.h"
#include "Widgets/SWindow.h"
#include "Widgets/Text/STextBlock.h"

// Defined in DDMenuCreate.cpp: logs the open creation page's form (read-only).
void DDDumpCreationForm();

DEFINE_LOG_CATEGORY_STATIC(LogDDTestInput, Log, All);

namespace
{
	// The world to act in: the world the console handed in when it is a game or
	// play-in-editor world; otherwise the first such world among the engine's world contexts.
	// (GetCurrentPlayWorld() without a world returns null when the PIE number is unset,
	// which is the case for a Python test calling from the editor's own tick.)
	bool IsPlayingWorld(const UWorld* World)
	{
		return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
	}

	UWorld* ResolveTestWorld(UWorld* Given)
	{
		if (IsPlayingWorld(Given))
		{
			return Given;
		}
		if (GEngine)
		{
			for (const FWorldContext& Context : GEngine->GetWorldContexts())
			{
				if (IsPlayingWorld(Context.World()))
				{
					return Context.World();
				}
			}
		}
		return nullptr;
	}

	FString JoinArgs(const TArray<FString>& Args, int32 From)
	{
		FString Out;
		for (int32 i = From; i < Args.Num(); ++i)
		{
			if (!Out.IsEmpty())
			{
				Out += TEXT(" ");
			}
			Out += Args[i];
		}
		return Out;
	}

	// Slate stores the class name of each widget as its type name (SWidget::SetDebugInfo),
	// for example "STextBlock". Exact matches only: "SRichTextBlock" must not count as a text block.
	bool IsWidgetType(const TSharedRef<SWidget>& Widget, const TCHAR* ClassWithoutS)
	{
		const FString Type = Widget->GetTypeAsString();
		return Type == ClassWithoutS || Type == FString::Printf(TEXT("S%s"), ClassWithoutS);
	}

	// Every visible widget in every top-level window. Hidden subtrees are skipped.
	void WalkVisible(const TSharedRef<SWidget>& Widget, TArray<TSharedRef<SWidget>>& Out)
	{
		if (!Widget->GetVisibility().IsVisible())
		{
			return;
		}
		Out.Add(Widget);
		FChildren* Children = Widget->GetChildren();
		for (int32 i = 0; Children && i < Children->Num(); ++i)
		{
			WalkVisible(Children->GetChildAt(i), Out);
		}
	}

	TArray<TSharedRef<SWidget>> VisibleWidgets()
	{
		TArray<TSharedRef<SWidget>> All;
		for (const TSharedRef<SWindow>& Window : FSlateApplication::Get().GetTopLevelWindows())
		{
			WalkVisible(Window, All);
		}
		return All;
	}

	// The nearest button above a widget (SButton or a class ending in "Button"), or null.
	TSharedPtr<SWidget> ButtonAbove(const TSharedRef<SWidget>& Widget)
	{
		TSharedPtr<SWidget> Up = Widget->GetParentWidget();
		for (int32 Depth = 0; Up.IsValid() && Depth < 8; ++Depth)
		{
			if (Up->GetTypeAsString().EndsWith(TEXT("Button")))
			{
				return Up;
			}
			Up = Up->GetParentWidget();
		}
		return nullptr;
	}

	// T008: one text match that dd.click may press: the button (or the text itself) and the text it showed.
	struct FClickCandidate
	{
		TSharedPtr<SWidget> Target;
		FString Text;
	};

	// True when Widget is Root or sits inside it. Menu pages are added to the game viewport's overlay,
	// so the game viewport is the one place dd.click may press (the editor's own buttons are not in it).
	bool IsUnder(const TSharedRef<SWidget>& Widget, const TSharedPtr<SWidget>& Root)
	{
		TSharedPtr<SWidget> Up = Widget;
		for (int32 Depth = 0; Up.IsValid() && Depth < 64; ++Depth)
		{
			if (Up == Root)
			{
				return true;
			}
			Up = Up->GetParentWidget();
		}
		return false;
	}

	// T008 "beside": the text of the nearest row around a button, not counting the button's own text.
	// It climbs up to six parents and takes the first level that holds other text (for example the DEX row's
	// label and value beside its "+").
	FString RowText(const TSharedRef<SWidget>& Button)
	{
		TArray<TSharedRef<SWidget>> Own;
		WalkVisible(Button, Own);
		TSharedPtr<SWidget> Up = Button->GetParentWidget();
		for (int32 Depth = 0; Up.IsValid() && Depth < 6; ++Depth, Up = Up->GetParentWidget())
		{
			TArray<TSharedRef<SWidget>> Here;
			WalkVisible(Up.ToSharedRef(), Here);
			FString Text;
			for (const TSharedRef<SWidget>& W : Here)
			{
				if (IsWidgetType(W, TEXT("TextBlock")) && !Own.Contains(W))
				{
					Text += StaticCastSharedRef<STextBlock>(W)->GetText().ToString() + TEXT(" ");
				}
			}
			if (!Text.IsEmpty())
			{
				return Text;
			}
		}
		return FString();
	}

	// One key or mouse event through Slate (window is the open page) or through the player controller.
	void SendKey(FKey Key, bool bPressed, bool bSlate, APlayerController* PC)
	{
		if (bSlate)
		{
			FSlateApplication& App = FSlateApplication::Get();
			const FModifierKeysState Mods;
			if (Key.IsMouseButton())
			{
				const auto Pos = App.GetCursorPos();
				TSet<FKey> Pressed;
				if (bPressed)
				{
					Pressed.Add(Key);
				}
				const FPointerEvent Ev(0, Pos, Pos, Pressed, Key, 0.f, Mods);
				if (bPressed)
				{
					App.ProcessMouseButtonDownEvent(nullptr, Ev);
				}
				else
				{
					App.ProcessMouseButtonUpEvent(Ev);
				}
			}
			else
			{
				const FKeyEvent Ev(Key, Mods, 0, false, 0, 0);
				if (bPressed)
				{
					App.ProcessKeyDownEvent(Ev);
				}
				else
				{
					App.ProcessKeyUpEvent(Ev);
				}
			}
		}
		else if (PC)
		{
			PC->InputKey(FInputKeyParams(Key, bPressed ? IE_Pressed : IE_Released, 1.0, false));
		}
	}

	void DdKey(const TArray<FString>& Args, UWorld* Given)
	{
		if (Args.Num() < 1)
		{
			UE_LOG(LogDDTestInput, Log, TEXT("dd.key: usage dd.key <Key> [seconds]"));
			return;
		}
		const FKey Key{FName(*Args[0])};
		if (!Key.IsValid())
		{
			UE_LOG(LogDDTestInput, Log, TEXT("dd.key: unknown key '%s'"), *Args[0]);
			return;
		}
		float Seconds = 0.1f;
		if (Args.Num() > 1)
		{
			Seconds = FMath::Max(0.f, FCString::Atof(*Args[1]));
		}

		UWorld* World = ResolveTestWorld(Given);
		if (!World)
		{
			UE_LOG(LogDDTestInput, Log, TEXT("dd.key: no play world; %s not sent"), *Args[0]);
			return;
		}
		APlayerController* PC = UGameplayStatics::GetPlayerController(World, 0);
		UDDMenu* Menu = UDDMenu::Get(World);
		// The route is chosen once, at press, and the release uses the same route.
		const bool bSlate = Menu && Menu->IsOpen();

		UE_LOG(LogDDTestInput, Log, TEXT("dd.key: %s held %.2f s via %s; page open: %s (%s); world paused: %s"),
			*Key.ToString(), Seconds, bSlate ? TEXT("Slate (page open)") : TEXT("player controller InputKey"),
			(Menu && Menu->IsOpen()) ? TEXT("yes") : TEXT("no"),
			Menu ? *Menu->CurrentPage().ToString() : TEXT("none"),
			UGameplayStatics::IsGamePaused(World) ? TEXT("yes") : TEXT("no"));

		SendKey(Key, true, bSlate, PC);
		if (Seconds <= 0.f)
		{
			SendKey(Key, false, bSlate, PC);
			return;
		}
		const TWeakObjectPtr<APlayerController> WeakPC = PC;
		FTSTicker::GetCoreTicker().AddTicker(
			FTickerDelegate::CreateLambda([Key, bSlate, WeakPC](float) -> bool
			{
				SendKey(Key, false, bSlate, WeakPC.Get());
				return false;
			}),
			Seconds);
	}

	void DdClick(const TArray<FString>& Args, UWorld* Given)
	{
		const FString Needle = JoinArgs(Args, 0);
		// T008 selectors: beside:<word> keeps the matches whose row holds that word; nth:<n> keeps the n-th
		// match left (1 = first in walk order). Every other word is the text to look for.
		TArray<FString> Words;
		FString Beside;
		int32 Nth = 0;
		// strict: a step that asks for it clicks nothing when several part matches exist; other steps take the first, loudly.
		bool bStrict = false;
		TArray<FString> Tokens;
		Needle.ParseIntoArrayWS(Tokens);
		for (const FString& Token : Tokens)
		{
			if (Token.StartsWith(TEXT("beside:")))
			{
				Beside = Token.Mid(7).ToLower();
			}
			else if (Token.StartsWith(TEXT("nth:")))
			{
				Nth = FCString::Atoi(*Token.Mid(4));
			}
			else
			{
				if (Token.Equals(TEXT("strict"))) { bStrict = true; } else { Words.Add(Token.ToLower()); }
			}
		}
		FString Phrase;
		for (const FString& Word : Words)
		{
			if (!Phrase.IsEmpty())
			{
				Phrase += TEXT(" ");
			}
			Phrase += Word;
		}

		// Only the game viewport is searched: the menu pages sit in its overlay. The editor's buttons are never pressed.
		UWorld* World = ResolveTestWorld(Given);
		TSharedPtr<SWidget> Root;
		if (World && World->GetGameViewport())
		{
			Root = World->GetGameViewport()->GetGameViewportWidget();
		}
		if (!Root.IsValid())
		{
			UE_LOG(LogDDTestInput, Log, TEXT("dd.click: no game viewport; '%s' not clicked"), *Needle);
			return;
		}

		// Whole text first (Exact); part of the words only when no whole text matches (Part).
		TArray<FClickCandidate> Exact;
		TArray<FClickCandidate> Part;
		for (const TSharedRef<SWidget>& Widget : VisibleWidgets())
		{
			if (!IsWidgetType(Widget, TEXT("TextBlock")) || !IsUnder(Widget, Root))
			{
				continue;
			}
			const FString Text = StaticCastSharedRef<STextBlock>(Widget)->GetText().ToString();
			const FString Lower = Text.TrimStartAndEnd().ToLower();
			const bool bWhole = !Phrase.IsEmpty() && Lower == Phrase;
			bool bPart = Words.Num() > 0;
			for (const FString& Word : Words)
			{
				if (!Lower.Contains(*Word))
				{
					bPart = false;
					break;
				}
			}
			if (!bWhole && !bPart)
			{
				continue;
			}
			// T008: a widget that is clipped, hidden or not yet painted has zero size; dd.click cannot press it.
			if (Widget->GetTickSpaceGeometry().GetLocalSize().IsNearlyZero())
			{
				UE_LOG(LogDDTestInput, Log, TEXT("dd.click: rejected '%s' for '%s': zero size, not drawn (clipped, hidden or not yet painted)"), *Text, *Needle);
				continue;
			}
			TSharedPtr<SWidget> Target = ButtonAbove(Widget);
			if (!Target.IsValid())
			{
				Target = Widget;
			}
			TArray<FClickCandidate>& List = bWhole ? Exact : Part;
			bool bSeen = false;
			for (const FClickCandidate& C : List)
			{
				bSeen = bSeen || (C.Target == Target);
			}
			if (!bSeen)
			{
				FClickCandidate C;
				C.Target = Target;
				C.Text = Text;
				List.Add(C);
			}
		}

		const bool bWholeMode = Exact.Num() > 0;
		TArray<FClickCandidate>& Pool = bWholeMode ? Exact : Part;
		if (Pool.Num() == 0)
		{
			UE_LOG(LogDDTestInput, Log, TEXT("dd.click: no button '%s'"), *Needle);
			// T008 diagnostic (test only): what the walk saw inside the game viewport, so a missing button shows its cause.
			// The editor's own panels are not listed: only widgets under Root count.
			int32 Walked = 0;
			int32 TextCount = 0;
			FString Names;
			for (const TSharedRef<SWidget>& W : VisibleWidgets())
			{
				if (!IsUnder(W, Root))
				{
					continue;
				}
				++Walked;
				if (IsWidgetType(W, TEXT("TextBlock")))
				{
					++TextCount;
					if (TextCount <= 120)
					{
						Names += FString::Printf(TEXT(" [%s]"), *StaticCastSharedRef<STextBlock>(W)->GetText().ToString());
					}
				}
			}
			UE_LOG(LogDDTestInput, Log, TEXT("dd.click: diag game-viewport walked=%d textblocks=%d texts:%s"), Walked, TextCount, *Names);
			return;
		}

		// beside:<word> keeps the buttons whose row holds that word (the words beside the button).
		TArray<FClickCandidate> Chosen;
		for (const FClickCandidate& C : Pool)
		{
			const FString Row = RowText(C.Target.ToSharedRef());
			if (!Beside.IsEmpty() && !Row.ToLower().Contains(Beside))
			{
				continue;
			}
			Chosen.Add(C);
		}
		if (Chosen.Num() == 0)
		{
			UE_LOG(LogDDTestInput, Log, TEXT("dd.click: no button '%s' beside '%s' (%d matches, none beside it); clicked none"), *Needle, *Beside, Pool.Num());
			return;
		}

		TSharedPtr<SWidget> Best;
		FString BestText;
		const TCHAR* Mode = bWholeMode ? TEXT("whole") : TEXT("part");
		if (Nth > 0)
		{
			if (Nth > Chosen.Num())
			{
				UE_LOG(LogDDTestInput, Log, TEXT("dd.click: nth:%d asked for '%s' but only %d match(es); clicked none"), Nth, *Needle, Chosen.Num());
				return;
			}
			Best = Chosen[Nth - 1].Target;
			BestText = Chosen[Nth - 1].Text;
			UE_LOG(LogDDTestInput, Log, TEXT("dd.click: nth:%d of %d %s match(es) for '%s': took the button '%s' (row: '%s')"), Nth, Chosen.Num(), Mode, *Needle, *BestText, *RowText(Best.ToSharedRef()));
		}
		else if (Chosen.Num() > 1 && !bWholeMode && bStrict)
		{
			// Two or more part matches are ambiguous: click neither and say which ones they are.
			UE_LOG(LogDDTestInput, Log, TEXT("dd.click: strict part match: %d buttons hold '%s'; clicked none. Add beside:<word> or nth:<n> to choose."), Chosen.Num(), *Needle);
			for (int32 Index = 0; Index < Chosen.Num(); ++Index)
			{
				UE_LOG(LogDDTestInput, Log, TEXT("dd.click:   %d: '%s' (row: '%s')"), Index + 1, *Chosen[Index].Text, *RowText(Chosen[Index].Target.ToSharedRef()));
			}
			return;
		}
		else
		{
			// One match, or several whole-text matches (the first in walk order is taken, and the log says so).
			Best = Chosen[0].Target;
			BestText = Chosen[0].Text;
			if (Chosen.Num() > 1 && !bWholeMode)
			{
				// Old steps keep working: the first part match is taken, and the log names every button that matched.
				FString Others;
				for (int32 Index = 1; Index < Chosen.Num(); ++Index)
				{
					Others += FString::Printf(TEXT(" | '%s' (row: '%s')"), *Chosen[Index].Text, *RowText(Chosen[Index].Target.ToSharedRef()));
				}
				UE_LOG(LogDDTestInput, Warning, TEXT("dd.click: PART MATCH for '%s': %d buttons hold it; took the first '%s' (row: '%s')%s. Add beside:<word>, nth:<n> or strict to choose."), *Needle, Chosen.Num(), *BestText, *RowText(Best.ToSharedRef()), *Others);
			}
			else if (Chosen.Num() > 1)
			{
				UE_LOG(LogDDTestInput, Log, TEXT("dd.click: whole match '%s' for '%s': %d buttons share that text; took the first. Add beside:<word> or nth:<n> to choose."), *BestText, *Needle, Chosen.Num());
			}
			else
			{
				UE_LOG(LogDDTestInput, Log, TEXT("dd.click: %s match '%s' for '%s'"), Mode, *BestText, *Needle);
			}
		}

		const FGeometry& Geo = Best->GetTickSpaceGeometry();
		const auto Centre = Geo.LocalToAbsolute(Geo.GetLocalSize() * 0.5f);
		FSlateApplication& App = FSlateApplication::Get();
		const FModifierKeysState Mods;
		const TSharedPtr<SWindow> Window = App.FindWidgetWindow(Best.ToSharedRef());
		const TSharedPtr<FGenericWindow> Native = Window.IsValid()
			? ConstCastSharedPtr<FGenericWindow>(Window->GetNativeWindow())
			: nullptr;

		TSet<FKey> Pressed;
		Pressed.Add(EKeys::LeftMouseButton);
		// A real mouse moves onto the button before pressing it; Slate sets the hover state from that move,
	// and a button fires on release only while it is hovered. Send the move first, as a real mouse does.
	const TSet<FKey> NoKeys{};
	// T007 run 3: the move started and ended on the same point (hovered=no after it), so Slate may not
		// update the hover state. The move now starts at the widget's corner and travels to its centre.
		const auto Start = Geo.LocalToAbsolute(Geo.GetLocalSize() * 0.0f);
		// T007 mend-4: pointer 0 is touch finger 1 (ETouchIndex::Touch1); a real mouse is the cursor pointer.
		const FPointerEvent Move(FSlateApplicationBase::CursorPointerIndex, Centre, Start, NoKeys, EKeys::Invalid, 0.f, Mods);
	App.ProcessMouseMoveEvent(Move);
		// T007: Slate settles the hovered state on its tick; without it the press can miss the button.
		// T007 switch-2: the Tick that used to be here is removed; the hover is read straight after the move.
		{
			const FWidgetPath UnderPoint = App.LocateWindowUnderMouse(Centre, App.GetInteractiveTopLevelWindows());
			// T007 switch-3: the full path was omitted from the log (too long). Now: the count, the top six
			// widget types (the last is on top) and whether the button itself is in the path.
			const int32 PathCount = UnderPoint.Widgets.Num();
			FString TopText;
			// T007 switch-4 (LOG ONLY: no window is moved or brought forward). Logs the window titles, the button's
				// rectangle, every top-level window, and the whole path from the window down, one line per widget.
				const int32 PathCount0 = UnderPoint.Widgets.Num();
				const FString PathWindowTitle = PathCount0 > 0 ? UnderPoint.GetWindow()->GetTitle().ToString() : TEXT("none");
				const FString ButtonWindowTitle = Window.IsValid() ? Window->GetTitle().ToString() : TEXT("none");
				UE_LOG(LogDDTestInput, Log, TEXT("dd.click: titles: path window='%s'; button window='%s'; same=%s"),
					*PathWindowTitle, *ButtonWindowTitle, (PathWindowTitle == ButtonWindowTitle) ? TEXT("yes") : TEXT("no"));
				const auto BtnPos = Geo.GetAbsolutePosition();
				const auto BtnSize = Geo.GetAbsoluteSize();
				UE_LOG(LogDDTestInput, Log, TEXT("dd.click: button rect at %.0f,%.0f size %.0fx%.0f; centre %.0f,%.0f"),
					(double)BtnPos.X, (double)BtnPos.Y, (double)BtnSize.X, (double)BtnSize.Y, (double)Centre.X, (double)Centre.Y);
				const TArray<TSharedRef<SWindow>> TopWindows = App.GetInteractiveTopLevelWindows();
				for (const TSharedRef<SWindow>& Top : TopWindows)
				{
					const auto TopPos = Top->GetPositionInScreen();
					const auto TopSize = Top->GetSizeInScreen();
					UE_LOG(LogDDTestInput, Log, TEXT("dd.click: top window '%s' at %.0f,%.0f size %.0fx%.0f visible=%s"),
						*Top->GetTitle().ToString(), (double)TopPos.X, (double)TopPos.Y, (double)TopSize.X, (double)TopSize.Y,
						Top->IsVisible() ? TEXT("yes") : TEXT("no"));
				}
				bool bButtonInPath = false;
				for (int32 FullIndex = 0; FullIndex < PathCount0; ++FullIndex)
				{
					const TSharedRef<SWidget> Entry = UnderPoint.Widgets[FullIndex].Widget;
					const FGeometry& EntryGeo = Entry->GetTickSpaceGeometry();
					const auto EntryPos = EntryGeo.GetAbsolutePosition();
					const auto EntrySize = EntryGeo.GetAbsoluteSize();
					const bool bIsButton = (&Entry.Get() == Best.Get());
					bButtonInPath = bButtonInPath || bIsButton;
					UE_LOG(LogDDTestInput, Log, TEXT("dd.click: path %03d %s at %.0f,%.0f size %.0fx%.0f%s"),
						FullIndex, *Entry->GetWidgetClass().GetWidgetType().ToString(),
						(double)EntryPos.X, (double)EntryPos.Y, (double)EntrySize.X, (double)EntrySize.Y,
						bIsButton ? TEXT(" <- the button") : TEXT(""));
				}
			for (int32 Index = 0; Index < PathCount; ++Index)
			{
				bButtonInPath = bButtonInPath || (&UnderPoint.Widgets[Index].Widget.Get() == Best.Get());
				if (Index >= PathCount - 6)
				{
					TopText += UnderPoint.Widgets[Index].Widget->GetWidgetClass().GetWidgetType().ToString() + TEXT(" > ");
				}
			}
			UE_LOG(LogDDTestInput, Log, TEXT("dd.click: %d widgets under point; top six: %s; button in path=%s"),
				PathCount, *TopText, bButtonInPath ? TEXT("yes") : TEXT("no"));
		}
		UE_LOG(LogDDTestInput, Log, TEXT("dd.click: after move hovered=%s window=%s at %.0f,%.0f"),
			Best->IsHovered() ? TEXT("yes") : TEXT("no"), Window.IsValid() ? TEXT("found") : TEXT("none"),
			(double)Centre.X, (double)Centre.Y);
	const FPointerEvent Down(FSlateApplicationBase::CursorPointerIndex, Centre, Centre, Pressed, EKeys::LeftMouseButton, 0.f, Mods);
		const TSet<FKey> NoButtons{};
		const FPointerEvent Up(FSlateApplicationBase::CursorPointerIndex, Centre, Centre, NoButtons, EKeys::LeftMouseButton, 0.f, Mods);
		App.ProcessMouseButtonDownEvent(Native, Down);
			UE_LOG(LogDDTestInput, Log, TEXT("dd.click: after press hovered=%s"), Best->IsHovered() ? TEXT("yes") : TEXT("no"));
		App.ProcessMouseButtonUpEvent(Up);
			UE_LOG(LogDDTestInput, Log, TEXT("dd.click: after release hovered=%s"), Best->IsHovered() ? TEXT("yes") : TEXT("no"));

		UE_LOG(LogDDTestInput, Log, TEXT("dd.click: clicked '%s' for '%s'"), *BestText, *Needle);
	}

	void DdType(const TArray<FString>& Args, UWorld* /*Given*/)
	{
		const FString Text = JoinArgs(Args, 0);
		TSharedPtr<SWidget> Box;
		for (const TSharedRef<SWidget>& Widget : VisibleWidgets())
		{
			if (IsWidgetType(Widget, TEXT("EditableTextBox")))
			{
				Box = Widget;
				break;
			}
		}
		if (!Box.IsValid())
		{
			UE_LOG(LogDDTestInput, Log, TEXT("dd.type: no name box on this page; '%s' not typed"), *Text);
			return;
		}

		const FString Old = StaticCastSharedRef<SEditableTextBox>(Box.ToSharedRef())->GetText().ToString();
		FSlateApplication& App = FSlateApplication::Get();
		const FModifierKeysState Mods;
		App.SetKeyboardFocus(Box);
		for (int32 i = 0; i < Old.Len(); ++i)
		{
			App.ProcessKeyDownEvent(FKeyEvent(EKeys::BackSpace, Mods, 0, false, 0, 0));
		}
		for (const TCHAR Ch : Text)
		{
			App.ProcessKeyCharEvent(FCharacterEvent(Ch, Mods, 0, false));
		}

		UE_LOG(LogDDTestInput, Log, TEXT("dd.type: name box changed from '%s' to '%s'"), *Old, *Text);
	}

	// dd.form: reads the creation form and writes it to the log. It changes nothing.
	void DdForm(const TArray<FString>& /*Args*/, UWorld* /*Given*/)
	{
		UE_LOG(LogDDTestInput, Log, TEXT("dd.form: reading the open creation page (read-only)"));
		DDDumpCreationForm();
	}

	// dd.shot <name>: a picture of the whole window, menus included (HighResShot leaves the UI out).
	// Written to Saved/Screenshots/T008/<name>.png. It changes nothing in the game.
	void DdShot(const TArray<FString>& Args, UWorld* /*Given*/)
	{
		const FString Name = Args.Num() > 0 ? Args[0] : TEXT("shot");
		const FString Path = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Screenshots/T008"), Name + TEXT(".png"));
		FScreenshotRequest::RequestScreenshot(Path, /*bInShowUI=*/true, /*bAddFilenameSuffix=*/false);
		UE_LOG(LogDDTestInput, Log, TEXT("dd.shot: requested a window picture with the UI at '%s'"), *Path);
	}

	// dd.scroll: scrolls every visible scroll box to its end (sw-create-tidy-1 item 3 picture). Test only; changes no game state.
	void DdScroll(const TArray<FString>& /*Args*/, UWorld* /*Given*/)
	{
		int32 Count = 0;
		for (const TSharedRef<SWidget>& Widget : VisibleWidgets())
		{
			if (IsWidgetType(Widget, TEXT("ScrollBox")))
			{
				StaticCastSharedRef<SScrollBox>(Widget)->ScrollToEnd();
				++Count;
			}
		}
		UE_LOG(LogDDTestInput, Log, TEXT("dd.scroll: scrolled %d visible scroll box(es) to the end"), Count);
	}

	FAutoConsoleCommandWithWorldAndArgs GDdScrollCommand(
		TEXT("dd.scroll"),
		TEXT("dd.scroll: scroll the visible scroll boxes to their end (test only)."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&DdScroll));

	FAutoConsoleCommandWithWorldAndArgs GDdKeyCommand(
		TEXT("dd.key"),
		TEXT("dd.key <Key> [seconds]: press and hold a key or mouse button (test only)."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&DdKey));

	FAutoConsoleCommandWithWorldAndArgs GDdClickCommand(
		TEXT("dd.click"),
		TEXT("dd.click <text>: click the visible button whose text holds these words (test only)."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&DdClick));

	FAutoConsoleCommandWithWorldAndArgs GDdTypeCommand(
		TEXT("dd.type"),
		TEXT("dd.type <text>: put text into the open page's name box (test only)."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&DdType));

	FAutoConsoleCommandWithWorldAndArgs GDdFormCommand(
		TEXT("dd.form"),
		TEXT("dd.form: log the open creation page's form and Begin words (read-only, test only)."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&DdForm));

	FAutoConsoleCommandWithWorldAndArgs GDdShotCommand(
		TEXT("dd.shot"),
		TEXT("dd.shot <name>: save a picture of the window with the menus in it (test only)."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&DdShot));
}

#endif // !UE_BUILD_SHIPPING
