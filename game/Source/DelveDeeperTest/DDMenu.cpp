// Version 0.1 | Task T007 | sw-ui-frame | Software Engineer (development-software-engineer)
// Status: written, NOT built, NOT tested | Inputs read: DDMenu.h and DDMenuStyle.h (this run), work/T007/design/screens.md lines 8-22, 87-104, 151-181
// Evidence: STATIC (inspection only)

#include "DDMenu.h"

#include "DDMenuStyle.h"
#include "DDRules.h"
#include "DDGameStore.h"    // T007: Save & Load lists the other living characters
#include "DDGameTypes.h"    // T007
#include "DDDemoGameMode.h" // T007: ApplyActiveCharacter after a switch or load
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformMisc.h"
#include "Input/Events.h"
#include "Kismet/GameplayStatics.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SCompoundWidget.h"

DEFINE_LOG_CATEGORY(LogDDMenu);

namespace
{
	bool IsNamed(FName Name, const TCHAR* Expected)
	{
		return Name == FName(Expected);
	}

	// The key of the tab-column button for a tab, e.g. "nav_save".
	FName NavKey(FName Tab)
	{
		return FName(*FString::Printf(TEXT("nav_%s"), *Tab.ToString()));
	}
}

// The full-screen frame. It darkens the world (Pit black at 60 % alpha) and holds the current page.
// It takes the Esc key when no button has focus and passes it to the menu.
class SDDMenuFrame : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SDDMenuFrame) {}
		SLATE_ARGUMENT(TWeakObjectPtr<UDDMenu>, Menu)
	SLATE_END_ARGS()

	void Construct(const FArguments& InArgs)
	{
		Menu = InArgs._Menu;

		FLinearColor Scrim = DDMenuStyle::PitBlack();
		Scrim.A = 0.6f;

		ChildSlot
		[
			SNew(SBorder)
			.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
			.BorderBackgroundColor(Scrim)
			.Padding(0)
			[
				SAssignNew(PageHolder, SBorder)
				.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
				.BorderBackgroundColor(FLinearColor::Transparent)
				.Padding(0)
			]
		];
	}

	void SetPage(const TSharedRef<SWidget>& Page)
	{
		// The page that was showing stays alive one more page: its button may be the one Slate is still inside.
		Retired = Shown;
		Shown = Page;
		if (PageHolder.IsValid())
		{
			PageHolder->SetContent(Page);
		}
	}

	virtual bool SupportsKeyboardFocus() const override
	{
		return true;
	}

	virtual FReply OnKeyDown(const FGeometry& MyGeometry, const FKeyEvent& InKeyEvent) override
	{
		if (InKeyEvent.GetKey() == EKeys::Escape && Menu.IsValid() && Menu->IsOpen())
		{
			// T007: while a page is open the world is paused and the player controller does not process
			// input, so Esc never reached the character's EscapeKey and the page could not be closed. The
			// open page takes the key here, once: PressEscape decides (death does nothing). Handled also
			// stops the key falling through to the editor, which ended the play session.
			Menu->PressEscape();
			return FReply::Handled();
		}
		// Closed: Unhandled lets the key reach the character's EscapeKey, which opens the pause menu.
		return FReply::Unhandled();
	}

private:
	TWeakObjectPtr<UDDMenu> Menu;
	TSharedPtr<SBorder> PageHolder;
	TSharedPtr<SWidget> Shown;
	TSharedPtr<SWidget> Retired;
};

// T007: Save & Load links. Helpers for the bindings made in UDDMenu::Get below.
namespace
{
	// The Game store of a world, or null.
	UDDGameStore* StoreIn(const UWorld* World)
	{
		return World ? UDDGameStore::Get(World) : nullptr;
	}

	// "day 4, 14:20" from the day and the save time (SavedAt has the form %Y-%m-%dT%H:%M:%S).
	FString AutosaveLabelOf(int32 Day, const FString& SavedAt)
	{
		if (SavedAt.Len() >= 16)
		{
			return FString::Printf(TEXT("day %d, %s"), Day, *SavedAt.Mid(11, 5));
		}
		return FString::Printf(TEXT("day %d"), Day);
	}

	// Set by the LoadSave link; the Press functions read it right after the link runs.
	bool bLastLoadOk = false;

	// After a successful load. A living active character is placed (ApplyActiveCharacter) and the menu closes.
	// A dead active character is placed and gets the death page. No active character gets the creation page,
	// so the world is never left empty.
	void RouteAfterLoad(UDDMenu* Menu, UWorld* World)
	{
		UDDGameStore* Store = StoreIn(World);
		if (!Menu || !Store)
		{
			return;
		}
		const FString ActiveId = Store->GetActiveCharacterId();
		FDDCharacter Active;
		const bool bHasActive = !ActiveId.IsEmpty() && Store->GetCharacter(ActiveId, Active);
		// T008 after-death mend: ApplyActiveCharacter is the one clear point; it runs even with no active hero,
		// so a loaded game never leaves a fallen view behind the creation page.
		if (ADDDemoGameMode* Mode = World ? Cast<ADDDemoGameMode>(World->GetAuthGameMode()) : nullptr)
		{
			Mode->ApplyActiveCharacter();
		}
		if (!bHasActive)
		{
			Menu->Open(TEXT("creation"));
			return;
		}
		if (Active.bDead || Active.bPermanentlyDead)
		{
			Menu->Open(TEXT("death"));
		}
		else
		{
			Menu->Close();
		}
	}
}

UDDMenu* UDDMenu::Get(const UWorld* World)
{
	if (!World)
	{
		return nullptr;
	}
	UGameInstance* GameInstance = World->GetGameInstance();
	if (!GameInstance)
	{
		return nullptr;
	}
	UDDMenu* Menu = GameInstance->GetSubsystem<UDDMenu>();
	if (Menu)
	{
		// Remember the world, because Open and Close take no world argument.
		Menu->MenuWorld = const_cast<UWorld*>(World);

		// T007: bind the Save & Load links once. Each link fetches its store when it runs, so the
		// order in which the menu and the store start does not matter. QuitGame is left unbound.
		if (!Menu->Hooks.GetSaveRows)
		{
			TWeakObjectPtr<UDDMenu> WeakMenu(Menu);
			FDDMenuLinks& Links = Menu->Hooks;

			Links.GetSaveRows = [WeakMenu]() -> TArray<FDDMenuSaveRow>
			{
				TArray<FDDMenuSaveRow> Rows;
				UDDGameStore* Store = WeakMenu.IsValid() ? StoreIn(WeakMenu->MenuWorld.Get()) : nullptr;
				if (!Store)
				{
					return Rows;
				}
				for (const FDDGameSummary& S : Store->ListGames())
				{
					FDDMenuSaveRow Row;
					Row.GameId = S.Id;
					Row.GameName = S.Name;
					Row.Day = S.Day;
					Row.CharacterNames = S.CharacterNames;
					Row.bHasAutosave = S.bReadable;
					Row.AutosaveLabel = AutosaveLabelOf(S.Day, S.SavedAt);
					if (Store->HasDebugSave(S.Id, 1))
					{
						Row.DebugSaveCount = 1;
						Row.NewestDebugSaveId = TEXT("1");
					}
					Rows.Add(Row);
				}
				return Rows;
			};

			Links.CurrentGameId = [WeakMenu]() -> FString
			{
				UDDGameStore* Store = WeakMenu.IsValid() ? StoreIn(WeakMenu->MenuWorld.Get()) : nullptr;
				return (Store && Store->HasGame()) ? Store->GetCurrentGame().Id : FString();
			};

			// Only the Game being played can be saved, and only to debug save 1.
			Links.WriteDebugSave = [WeakMenu](const FString& GameId) -> bool
			{
				UDDGameStore* Store = WeakMenu.IsValid() ? StoreIn(WeakMenu->MenuWorld.Get()) : nullptr;
				if (!Store || !Store->HasGame() || GameId.IsEmpty() || Store->GetCurrentGame().Id != GameId)
				{
					return false;
				}
				return Store->DebugSave(1);
			};

			Links.LoadSave = [WeakMenu](const FString& GameId, bool bAutosave, const FString& SaveId)
			{
				UDDGameStore* Store = WeakMenu.IsValid() ? StoreIn(WeakMenu->MenuWorld.Get()) : nullptr;
				FString Message = TEXT("No save store in this world.");
				bool bOk = false;
				if (Store)
				{
					bOk = bAutosave
						? Store->LoadGame(GameId, Message)
						: Store->DebugLoad(GameId, FCString::Atoi(*SaveId), Message);
				}
				bLastLoadOk = bOk;
				if (!bOk)
				{
					UE_LOG(LogDDMenu, Warning, TEXT("Load of game '%s' failed: %s"), *GameId, *Message);
					if (Store)
					{
						Store->OnMessage.Broadcast(Message);
					}
				}
			};

			Links.StartNewGame = [WeakMenu]()
			{
				UDDGameStore* Store = WeakMenu.IsValid() ? StoreIn(WeakMenu->MenuWorld.Get()) : nullptr;
				if (!Store)
				{
					return;
				}
				FString NewId;
				Store->NewGame(FString::Printf(TEXT("Game %d"), Store->ListGames().Num() + 1), NewId);
				// T008 after-death mend: a new game ends any fallen view (the one clear point, ApplyActiveCharacter).
				if (UWorld* World = WeakMenu->MenuWorld.Get())
				{
					if (ADDDemoGameMode* Mode = Cast<ADDDemoGameMode>(World->GetAuthGameMode()))
					{
						Mode->ApplyActiveCharacter();
					}
				}
			};

			Links.HasActiveCharacter = [WeakMenu]() -> bool
			{
				UDDGameStore* Store = WeakMenu.IsValid() ? StoreIn(WeakMenu->MenuWorld.Get()) : nullptr;
				FDDCharacter Active;
				const FString ActiveId = Store ? Store->GetActiveCharacterId() : FString();
				return Store && Store->HasGame() && !ActiveId.IsEmpty() && Store->GetCharacter(ActiveId, Active);
			};
		}
	}
	return Menu;
}

void UDDMenu::Deinitialize()
{
	if (bOpen)
	{
		Close();
	}
	Frame.Reset();
	Super::Deinitialize();
}

void UDDMenu::Open(FName Name)
{
	if (!IsTabPage(Name) && !IsFullPage(Name))
	{
		UE_LOG(LogDDMenu, Warning, TEXT("Open: unknown page '%s'."), *Name.ToString());
		return;
	}

	UWorld* World = MenuWorld.Get();
	if (!World)
	{
		World = GetWorld();
	}
	if (!World)
	{
		UE_LOG(LogDDMenu, Warning, TEXT("Open: no world to show the menu in."));
		return;
	}
	// A page left open in another world (a level change) is closed first; its pause goes with its world.
	if (bOpen && PausedWorld.Get() != World)
	{
		Close();
	}
	MenuWorld = World;
	BindStoreChanged(World);

	if (!Frame.IsValid())
	{
		Frame = SNew(SDDMenuFrame).Menu(TWeakObjectPtr<UDDMenu>(this));
	}

	if (!bOpen)
	{
		bOpen = true;
		if (UGameViewportClient* Viewport = World->GetGameViewport())
		{
			Viewport->AddViewportWidgetContent(Frame.ToSharedRef(), 100);
		}
		if (APlayerController* PC = UGameplayStatics::GetPlayerController(World, 0))
		{
			FInputModeUIOnly Mode;
			Mode.SetWidgetToFocus(Frame);
			PC->SetInputMode(Mode);
			PC->bShowMouseCursor = true;
		}
		// While any page is open the world stands still: no combat timers, no torch, no daily update.
		UGameplayStatics::SetGamePaused(World, true);
		bPaused = true;
		PausedWorld = World;
	}

	Page = Name;
	BackupNotice = FText::GetEmpty(); // sw-create-tidy-1 item 7
	// T008 after-death: any page opened afresh is not "creation from death"; PressNewCharacter sets it again after Open.
	bCreationFromDeath = false;
	ReturnFocusKey = NAME_None;
	bQuestionOpen = false;
	QuestionYes = nullptr;
	Rebuild();
}

void UDDMenu::OpenPause()
{
	if (!bOpen)
	{
		Open(TEXT("character"));
	}
}

void UDDMenu::Close()
{
	if (!bOpen && !bPaused)
	{
		return;
	}

	UnbindStoreChanged();

	// Open and pause are cleared together, and the pause is lifted on the world that Open paused.
	const bool bWasPaused = bPaused;
	UWorld* PausedNow = PausedWorld.Get();
	PausedWorld.Reset();
	bOpen = false;
	bPaused = false;
	bQuestionOpen = false;
	QuestionYes = nullptr;
	Page = NAME_None;
	bCreationFromDeath = false;
	ReturnFocusKey = NAME_None;

	if (UWorld* World = MenuWorld.Get())
	{
		if (UGameViewportClient* Viewport = World->GetGameViewport())
		{
			if (Frame.IsValid())
			{
				Viewport->RemoveViewportWidgetContent(Frame.ToSharedRef());
			}
		}
		if (APlayerController* PC = UGameplayStatics::GetPlayerController(World, 0))
		{
			PC->SetInputMode(FInputModeGameOnly());
			PC->bShowMouseCursor = false;
		}
	}
	if (bWasPaused && PausedNow)
	{
		UGameplayStatics::SetGamePaused(PausedNow, false);
	}
	Buttons.Reset();
}

// T008 sw-xp-button-3: bind the store's OnChanged for as long as a page is open. Safe to call again: it unbinds first.
void UDDMenu::BindStoreChanged(UWorld* World)
{
	UnbindStoreChanged();
	UDDGameStore* Store = World ? UDDGameStore::Get(World) : nullptr;
	if (Store)
	{
		Store->OnChanged.AddUniqueDynamic(this, &UDDMenu::HandleStoreChanged);
		BoundStore = Store;
	}
}

void UDDMenu::UnbindStoreChanged()
{
	if (UDDGameStore* Store = BoundStore.Get())
	{
		Store->OnChanged.RemoveDynamic(this, &UDDMenu::HandleStoreChanged);
	}
	BoundStore.Reset();
}

// The store changed while a page is open. Only the Character page is rebuilt here: it shows levels, XP and stats that
// change under it. The other pages keep their existing rebuild, so their focus does not jump.
void UDDMenu::HandleStoreChanged()
{
	if (bOpen && IsNamed(Page, TEXT("character")))
	{
		Rebuild();
	}
}

bool UDDMenu::IsOpen() const
{
	// A page whose world has gone (a level change) is not open: input must not stay blocked by it.
	return bOpen && MenuWorld.IsValid();
}

FName UDDMenu::CurrentPage() const
{
	return bOpen ? Page : NAME_None;
}

namespace
{
	// The rows for the Save & Load list, from the game. Empty when the link is not bound.
	TArray<FDDMenuSaveRow> RowsFrom(const FDDMenuLinks& Links)
	{
		return Links.GetSaveRows ? Links.GetSaveRows() : TArray<FDDMenuSaveRow>();
	}

	// The id of the Game being played. Empty when the link is not bound.
	FString CurrentGame(const FDDMenuLinks& Links)
	{
		return Links.CurrentGameId ? Links.CurrentGameId() : FString();
	}

	const FDDMenuSaveRow* FindRow(const TArray<FDDMenuSaveRow>& Rows, const FString& GameId)
	{
		for (const FDDMenuSaveRow& Row : Rows)
		{
			if (Row.GameId == GameId)
			{
				return &Row;
			}
		}
		return nullptr;
	}
}

// Esc. Closed: opens the pause menu. Open: answers No to a question first; then closes a full page
// (death never closes; creation closes only when a character exists); on a tab page, goes from the
// page to the tab column, and from the tab column resumes.
void UDDMenu::PressEscape()
{
	if (!bOpen)
	{
		OpenPause();
		return;
	}
	if (bQuestionOpen)
	{
		AnswerQuestion(false);
		return;
	}
	if (IsNamed(Page, TEXT("death")))
	{
		return;
	}
	if (IsNamed(Page, TEXT("creation")))
	{
		// T008 after-death: creation reached from a death keeps the dead hero active; Esc must not close onto black.
		if (bCreationFromDeath)
		{
			return;
		}
		if (Hooks.HasActiveCharacter && Hooks.HasActiveCharacter())
		{
			Close();
		}
		return;
	}
	if (IsFullPage(Page))
	{
		Close();
		return;
	}
	if (NavHasFocus())
	{
		PressResume();
	}
	else
	{
		FocusNav();
	}
}

void UDDMenu::PressNavTab(FName Tab)
{
	if (IsNamed(Tab, TEXT("resume")))
	{
		PressResume();
	}
	else if (IsNamed(Tab, TEXT("quit")))
	{
		PressQuit();
	}
	else
	{
		Open(Tab);
	}
}

void UDDMenu::PressResume()
{
	// T008 first start: the save page can open at start with no hero yet; Resume must not close onto an empty town.
	if (IsNamed(Page, TEXT("save")) && !(Hooks.HasActiveCharacter && Hooks.HasActiveCharacter()))
	{
		return;
	}
	Close();
}

void UDDMenu::PressQuit()
{
	Quit();
}

void UDDMenu::PressBack()
{
	FocusNav();
}

void UDDMenu::PressHelpTab(FName Tab)
{
	HelpTab = Tab;
	Rebuild();
}

void UDDMenu::PressDebugSave()
{
	const FString GameId = CurrentGame(Hooks);
	const TArray<FDDMenuSaveRow> Rows = RowsFrom(Hooks);
	const FDDMenuSaveRow* Row = FindRow(Rows, GameId);
	if (Row && Row->DebugSaveCount > 0)
	{
		Ask(FText::FromString(TEXT("Replace this debug save?")), [this, GameId]() { DoDebugSave(GameId); });
	}
	else
	{
		DoDebugSave(GameId);
	}
}

void UDDMenu::DoDebugSave(const FString& GameId)
{
	if (Hooks.WriteDebugSave)
	{
		const bool bWritten = Hooks.WriteDebugSave(GameId);
		UE_LOG(LogDDMenu, Log, TEXT("debugSAVE of game '%s': %s."), *GameId, bWritten ? TEXT("written") : TEXT("failed"));
	}
	else
	{
		UE_LOG(LogDDMenu, Warning, TEXT("debugSAVE: no save link is bound; nothing was written."));
	}
	Rebuild();
}

void UDDMenu::PressDebugLoad()
{
	// The Games list is already on this page; pressing the button shows it again.
	Rebuild();
}

void UDDMenu::PressNewCharacter()
{
	// Same Game: no question.
	// T008 after-death: remember that this creation came from the death page, so Back can return there.
	const bool bFromDeath = IsNamed(Page, TEXT("death"));
	Open(TEXT("creation"));
	bCreationFromDeath = bFromDeath;
}

void UDDMenu::PressNewGame()
{
	Ask(FText::FromString(TEXT("Start a new Game? The current Game stays in the list.")), [this]()
	{
		if (Hooks.StartNewGame)
		{
			Hooks.StartNewGame();
		}
		Open(TEXT("creation"));
	});
}

void UDDMenu::PressLoadAutosave(const FString& GameId)
{
	Ask(FText::FromString(TEXT("Load this save? Your current progress since the last save will be lost.")), [this, GameId]()
	{
		// T007: a failed load moves nobody; the store's message is shown and the list stays.
		bLastLoadOk = false;
		if (Hooks.LoadSave)
		{
			Hooks.LoadSave(GameId, true, FString());
		}
		if (bLastLoadOk)
		{
			RouteAfterLoad(this, MenuWorld.Get());
		}
		else
		{
			Rebuild();
		}
	});
}

void UDDMenu::PressLoadDebugSave(const FString& GameId)
{
	const TArray<FDDMenuSaveRow> Rows = RowsFrom(Hooks);
	const FDDMenuSaveRow* Row = FindRow(Rows, GameId);
	if (!Row || Row->NewestDebugSaveId.IsEmpty())
	{
		UE_LOG(LogDDMenu, Warning, TEXT("Load debug save: game '%s' has no debug save."), *GameId);
		Rebuild();
		return;
	}
	const FString SaveId = Row->NewestDebugSaveId;
	Ask(FText::FromString(TEXT("Load this save? Your current progress since the last save will be lost.")), [this, GameId, SaveId]()
	{
		// T007: a failed load moves nobody; the store's message is shown and the list stays.
		bLastLoadOk = false;
		if (Hooks.LoadSave)
		{
			Hooks.LoadSave(GameId, false, SaveId);
		}
		if (bLastLoadOk)
		{
			RouteAfterLoad(this, MenuWorld.Get());
		}
		else
		{
			Rebuild();
		}
	});
}

void UDDMenu::AnswerQuestion(bool bYes)
{
	if (!bQuestionOpen)
	{
		return;
	}
	TFunction<void()> Yes = QuestionYes;
	bQuestionOpen = false;
	QuestionYes = nullptr;
	QuestionText = FText::GetEmpty();

	if (bYes && Yes)
	{
		// Every yes-work ends in Rebuild or Close, so the page is rebuilt once per answer.
		Yes();
	}
	else
	{
		Rebuild();
	}
}

// T008: backups. Clunky on purpose: two questions to restore, and the rows sit under the title, not on the quick load rows.
void UDDMenu::PressMakeBackup()
{
	const FString GameId = CurrentGame(Hooks);
	UDDGameStore* Store = StoreIn(MenuWorld.Get());
	const bool bReplaces = Store && !GameId.IsEmpty() && Store->HasBackup(GameId);
	auto DoBackup = [this]()
	{
		UDDGameStore* Now = StoreIn(MenuWorld.Get());
		FString Message;
		const bool bMade = Now && Now->MakeBackup(Message);
		UE_LOG(LogDDMenu, Log, TEXT("backup: %s"), *Message);
		(void)bMade;
		// sw-create-tidy-1 item 7: say the result on the page too, not only in the log.
		BackupNotice = FText::FromString(Message);
		Rebuild();
	};
	if (bReplaces)
	{
		Ask(FText::FromString(TEXT("Replace the backup of this Game? Backups are for recovering from glitches.")), DoBackup);
	}
	else
	{
		Ask(FText::FromString(TEXT("Make a backup of this Game now? Backups are for recovering from glitches.")), DoBackup);
	}
}

void UDDMenu::PressRestoreBackup()
{
	const FString GameId = CurrentGame(Hooks);
	Ask(FText::FromString(TEXT("Restore the backup? The world goes back to the backup's state; progress since then is lost.")), [this, GameId]()
	{
		Ask(FText::FromString(TEXT("Are you sure? This is for catastrophic glitches. Restore the backup now?")), [this, GameId]()
		{
			UDDGameStore* Store = StoreIn(MenuWorld.Get());
			FString Message;
			const bool bRestored = Store && Store->RestoreBackup(GameId, Message);
			UE_LOG(LogDDMenu, Log, TEXT("restore backup: %s"), *Message);
			if (bRestored)
			{
				RouteAfterLoad(this, MenuWorld.Get());
			}
			else
			{
				// T008 sw-night-resume: show the plain reason (e.g. a night's judgments still running) to the player.
				Ask(FText::FromString(Message), []() {});
			}
		});
	});
}

void UDDMenu::Ask(const FText& Question, TFunction<void()> OnYes)
{
	QuestionText = Question;
	QuestionYes = OnYes;
	bQuestionOpen = true;
	Rebuild();
}

void UDDMenu::Rebuild()
{
	if (!bOpen || !Frame.IsValid())
	{
		return;
	}
	Buttons.Reset();
	Frame->SetPage(BuildPage());

	if (bQuestionOpen)
	{
		RestoreFocus(FName(TEXT("question_no")));
	}
	else if (ReturnFocusKey != NAME_None)
	{
		RestoreFocus(ReturnFocusKey);
	}
	else if (IsTabPage(Page))
	{
		FocusNav();
	}
	else
	{
		RestoreFocus(NAME_None);
	}
}

void UDDMenu::RestoreFocus(FName Key)
{
	TSharedPtr<SWidget> Target;
	if (const TWeakPtr<SWidget>* Found = Buttons.Find(Key))
	{
		Target = Found->Pin();
	}
	if (!Target.IsValid() && Frame.IsValid())
	{
		Target = Frame;
	}
	if (Target.IsValid())
	{
		FSlateApplication::Get().SetKeyboardFocus(Target, EFocusCause::SetDirectly);
	}
}

void UDDMenu::FocusNav()
{
	RestoreFocus(NavKey(Page));
}

bool UDDMenu::NavHasFocus() const
{
	const TSharedPtr<SWidget> Focused = FSlateApplication::Get().GetKeyboardFocusedWidget();
	if (!Focused.IsValid())
	{
		return false;
	}
	for (const TPair<FName, TWeakPtr<SWidget>>& Pair : Buttons)
	{
		if (Pair.Key.ToString().StartsWith(TEXT("nav_")) && Pair.Value.Pin() == Focused)
		{
			return true;
		}
	}
	return false;
}

bool UDDMenu::IsTabPage(FName Name) const
{
	return IsNamed(Name, TEXT("character")) || IsNamed(Name, TEXT("pack")) || IsNamed(Name, TEXT("spells"))
		|| IsNamed(Name, TEXT("save")) || IsNamed(Name, TEXT("help"));
}

bool UDDMenu::IsFullPage(FName Name) const
{
	return IsNamed(Name, TEXT("creation")) || IsNamed(Name, TEXT("shop")) || IsNamed(Name, TEXT("inn"))
		|| IsNamed(Name, TEXT("death")) || IsNamed(Name, TEXT("rest"));
}

// One button. The work runs after the button remembers its key, so the focus can come back to it.
// While a question is open, only its Yes and No buttons respond.
TSharedRef<SWidget> UDDMenu::Btn(FName Key, const FText& Label, TFunction<void()> Work)
{
	TSharedRef<SWidget> Button = DDMenuStyle::Button(Label, FOnClicked::CreateLambda([this, Key, Work]()
	{
		const bool bQuestionKey = IsNamed(Key, TEXT("question_yes")) || IsNamed(Key, TEXT("question_no"));
		if (bQuestionOpen && !bQuestionKey)
		{
			return FReply::Handled();
		}
		if (!bQuestionKey)
		{
			ReturnFocusKey = Key;
		}
		if (Work)
		{
			Work();
		}
		return FReply::Handled();
	}));
	Buttons.Add(Key, Button);
	return Button;
}

void UDDMenu::Quit()
{
	if (Hooks.QuitGame)
	{
		Hooks.QuitGame();
	}
	else
	{
		FPlatformMisc::RequestExit(false);
	}
}

// The page for the current Page name: the pause tabs for tab pages, the full screen for full pages.
TSharedRef<SWidget> UDDMenu::BuildPage()
{
	UWorld* World = MenuWorld.Get();
	TSharedRef<SWidget> Content = SNew(SBox);

	if (IsNamed(Page, TEXT("character")))
	{
		Content = BuildTabPage(DDMenuPages::Character(World));
	}
	else if (IsNamed(Page, TEXT("pack")))
	{
		Content = BuildTabPage(DDMenuPages::Pack(World));
	}
	else if (IsNamed(Page, TEXT("spells")))
	{
		Content = BuildTabPage(DDMenuPages::Spells(World));
	}
	else if (IsNamed(Page, TEXT("save")))
	{
		Content = BuildTabPage(BuildSavePage());
	}
	else if (IsNamed(Page, TEXT("help")))
	{
		Content = BuildTabPage(BuildHelpPage());
	}
	else if (IsNamed(Page, TEXT("creation")))
	{
		Content = DDMenuPages::Creation(World);
	}
	else if (IsNamed(Page, TEXT("shop")))
	{
		Content = DDMenuPages::Shop(World);
	}
	else if (IsNamed(Page, TEXT("inn")))
	{
		Content = DDMenuPages::Inn(World);
	}
	else if (IsNamed(Page, TEXT("rest")))
	{
		Content = DDMenuPages::Rest(World);
	}
	else if (IsNamed(Page, TEXT("death")))
	{
		Content = DDMenuPages::Death(World);
	}

	if (!bQuestionOpen)
	{
		return Content;
	}
	return SNew(SOverlay)
		+ SOverlay::Slot()
		[
			Content
		]
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
		[
			BuildQuestion()
		];
}

// The pause layout: the tab column on the left (x3, sized to its longest label so nothing is cut off, T008 menu tidy),
// the page on the right (width 75 of the rest), both 80 % of the height and centred vertically.
// The page widths are relative, so the layout follows the screen.
TSharedRef<SWidget> UDDMenu::BuildTabPage(TSharedRef<SWidget> Body)
{
	TSharedRef<SVerticalBox> Nav = SNew(SVerticalBox);

	auto AddTab = [this, &Nav](FName Tab, const TCHAR* Label)
	{
		Nav->AddSlot()
			.AutoHeight()
			.Padding(0.0f, 4.0f)
			[
				Btn(NavKey(Tab), FText::FromString(Label), [this, Tab]() { PressNavTab(Tab); })
			];
	};
	AddTab(TEXT("character"), TEXT("Character"));
	AddTab(TEXT("pack"), TEXT("Pack & Equipment"));
	AddTab(TEXT("spells"), TEXT("Spells"));
	AddTab(TEXT("save"), TEXT("Save & Load"));
	AddTab(TEXT("help"), TEXT("Help"));
	AddTab(TEXT("resume"), TEXT("Resume"));
	AddTab(TEXT("quit"), TEXT("Quit to desktop"));

	return SNew(SVerticalBox)
		+ SVerticalBox::Slot().FillHeight(10.0f)
		[
			SNew(SBox)
		]
		+ SVerticalBox::Slot().FillHeight(80.0f)
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().FillWidth(3.0f)
			[
				SNew(SBox)
			]
			+ SHorizontalBox::Slot().AutoWidth()
			[
				DDMenuStyle::Panel(Nav)
			]
			+ SHorizontalBox::Slot().FillWidth(2.0f)
			[
				SNew(SBox)
			]
			+ SHorizontalBox::Slot().FillWidth(75.0f)
			[
				DDMenuStyle::Panel(Body)
			]
			+ SHorizontalBox::Slot().FillWidth(3.0f)
			[
				SNew(SBox)
			]
		]
		+ SVerticalBox::Slot().FillHeight(10.0f)
		[
			SNew(SBox)
		];
}

// The question box: the text, then Yes and No. No has the focus when the question opens (see Rebuild).
TSharedRef<SWidget> UDDMenu::BuildQuestion()
{
	return SNew(SBox)
		.WidthOverride(640.0f)
		[
			DDMenuStyle::Panel(DDMenuStyle::Column({
				DDMenuStyle::Text(QuestionText),
				DDMenuStyle::Row({
					Btn(FName(TEXT("question_yes")), FText::FromString(TEXT("Yes")), [this]() { AnswerQuestion(true); }),
					Btn(FName(TEXT("question_no")), FText::FromString(TEXT("No")), [this]() { AnswerQuestion(false); })
				})
			}))
		];
}

// The Save & Load page (screens 3d): the two debug buttons, the two New buttons, the Games list, then Back.
// Layout is relative (VerticalBox fill), so it follows the screen; the list scrolls when it is long.
TSharedRef<SWidget> UDDMenu::BuildSavePage()
{
	const TArray<FDDMenuSaveRow> Rows = RowsFrom(Hooks);

	// T007: the Game's other living characters, by name and level, under New Character. A click makes one the active
	// character (SwitchCharacter), then places the pawn where that character stands (ApplyActiveCharacter).
	TArray<TSharedRef<SWidget>> OtherButtons;
	OtherButtons.Add(DDMenuStyle::Text(FText::FromString(TEXT("Switch to another living character:"))));
	int32 OtherCount = 0;
	UWorld* SaveWorld = MenuWorld.Get();
	UDDGameStore* SaveStore = SaveWorld ? UDDGameStore::Get(SaveWorld) : nullptr;
	if (SaveStore && SaveStore->HasGame())
	{
		const FString ActiveId = SaveStore->GetActiveCharacterId();
		for (const FDDCharacter& Other : SaveStore->GetCharacters())
		{
			if (Other.bDead || Other.bPermanentlyDead || Other.Id == ActiveId)
			{
				continue;
			}
			int32 Level = 0;
			for (const FDDClassProgress& Progress : Other.Classes)
			{
				if (Progress.ClassId == Other.SelectedClass)
				{
					Level = Progress.Level;
				}
			}
			const FString OtherId = Other.Id;
			OtherButtons.Add(Btn(FName(*FString::Printf(TEXT("save_switch_%s"), *OtherId)),
				FText::FromString(FString::Printf(TEXT("%s, level %d"), *Other.Name, Level)),
				[this, OtherId]()
				{
					UWorld* W = MenuWorld.Get();
					UDDGameStore* Now = W ? UDDGameStore::Get(W) : nullptr;
					if (Now && Now->SwitchCharacter(OtherId))
					{
						if (ADDDemoGameMode* Mode = W ? Cast<ADDDemoGameMode>(W->GetAuthGameMode()) : nullptr)
						{
							Mode->ApplyActiveCharacter();
						}
						Close();
					}
					else
					{
						Rebuild();
					}
				}));
			++OtherCount;
		}
	}
	if (OtherCount == 0)
	{
		OtherButtons.Add(DDMenuStyle::Text(FText::FromString(TEXT("No other living character."))));
	}

	TSharedRef<SVerticalBox> List = SNew(SVerticalBox);
	if (Rows.Num() == 0)
	{
		List->AddSlot()
			.AutoHeight()
			[
				DDMenuStyle::Text(FText::FromString(TEXT("No Games yet.")))
			];
	}

	for (const FDDMenuSaveRow& Row : Rows)
	{
		const FString GameId = Row.GameId;

		FString Names;
		for (const FString& Name : Row.CharacterNames)
		{
			if (!Names.IsEmpty())
			{
				Names += TEXT(", ");
			}
			Names += Name;
		}

		const FString AutosaveLine = Row.bHasAutosave
			? FString::Printf(TEXT("Autosave: %s"), *Row.AutosaveLabel)
			: FString(TEXT("No autosave"));

		List->AddSlot()
			.AutoHeight()
			.Padding(0.0f, 4.0f)
			[
				DDMenuStyle::Panel(DDMenuStyle::Column({
					DDMenuStyle::Text(FText::FromString(FString::Printf(TEXT("%s, day %d"), *Row.GameName, Row.Day))),
					DDMenuStyle::Text(FText::FromString(Names)),
					DDMenuStyle::Text(FText::FromString(AutosaveLine)),
#if !UE_BUILD_SHIPPING
					DDMenuStyle::Text(FText::FromString(FString::Printf(TEXT("Debug saves: %d"), Row.DebugSaveCount))),
#endif // !UE_BUILD_SHIPPING
					DDMenuStyle::Row({
						Btn(FName(*FString::Printf(TEXT("save_auto_%s"), *GameId)), FText::FromString(TEXT("Load autosave")),
							[this, GameId]() { PressLoadAutosave(GameId); }),
#if !UE_BUILD_SHIPPING
						Btn(FName(*FString::Printf(TEXT("save_load_%s"), *GameId)), FText::FromString(TEXT("Load debug save")),
							[this, GameId]() { PressLoadDebugSave(GameId); })
#endif // !UE_BUILD_SHIPPING
					})
				}))
			];
	}

	return SNew(SVerticalBox)
		+ SVerticalBox::Slot()
			.AutoHeight()
			[
				DDMenuStyle::Title(FText::FromString(TEXT("Save & Load")))
				]
			+ SVerticalBox::Slot()
				.AutoHeight()
				[
					// T008 backups: under the title, away from the quick rows. Restore appears only when a backup exists.
					DDMenuStyle::Row({
						Btn(FName(TEXT("save_backup")), FText::FromString(TEXT("Backup (glitches only)")), [this]() { PressMakeBackup(); }),
						(SaveStore && SaveStore->HasBackup(CurrentGame(Hooks)))
							? Btn(FName(TEXT("save_restore")), FText::FromString(TEXT("Restore backup")), [this]() { PressRestoreBackup(); })
							: DDMenuStyle::Text(FText::FromString(TEXT("No backup yet.")))
					})
			]
		// sw-create-tidy-1 item 7: what the last backup said. Empty until a backup is asked for.
		+ SVerticalBox::Slot()
			.AutoHeight()
			[
				DDMenuStyle::Text(BackupNotice)
			]
#if !UE_BUILD_SHIPPING
		// T008 done-list 18: developer buttons. Not in a shipping build; the editor and test builds keep them.
		+ SVerticalBox::Slot()
			.AutoHeight()
			[
				DDMenuStyle::Row({
					Btn(FName(TEXT("save_debugsave")), FText::FromString(TEXT("debugSAVE")), [this]() { PressDebugSave(); }),
					Btn(FName(TEXT("save_debugload")), FText::FromString(TEXT("debugLOAD")), [this]() { PressDebugLoad(); })
				})
			]
#endif // !UE_BUILD_SHIPPING
		+ SVerticalBox::Slot()
			.AutoHeight()
			[
				DDMenuStyle::Row({
					Btn(FName(TEXT("save_newcharacter")), FText::FromString(TEXT("New Character")), [this]() { PressNewCharacter(); }),
					Btn(FName(TEXT("save_newgame")), FText::FromString(TEXT("New Game")), [this]() { PressNewGame(); })
				})
			]
		+ SVerticalBox::Slot()
			.AutoHeight()
			[
				DDMenuStyle::Column(OtherButtons) // T007: the other living characters
			]
		+ SVerticalBox::Slot()
			.FillHeight(1.0f)
			[
				SNew(SScrollBox)
				+ SScrollBox::Slot()
				[
					List
				]
			]
		+ SVerticalBox::Slot()
			.AutoHeight()
			[
				Btn(FName(TEXT("save_back")), FText::FromString(TEXT("Back")), [this]() { PressBack(); })
			];
}

// The Help page (screens 3e): the sub-tab buttons on top, then the scrolling text box.
// The help text of each sub-tab is not written here. It is the line [ui.help.<tab>] in words.json, read by the
// same lookup as the other pages (FDDRules::Get().Word). A \n in that line makes a new line. If the key is
// missing, Word returns the key itself, so the box shows the key instead of an empty page.
static FString HelpTabBody(FName Tab)
{
	return FDDRules::Get().Word(FName(*(TEXT("ui.help.") + Tab.ToString())));
}

TSharedRef<SWidget> UDDMenu::BuildHelpPage()
{
	const FString Body = HelpTabBody(HelpTab);

	return SNew(SVerticalBox)
		+ SVerticalBox::Slot()
			.AutoHeight()
			[
				DDMenuStyle::Title(FText::FromString(TEXT("Help")))
			]
		+ SVerticalBox::Slot()
			.AutoHeight()
			[
				DDMenuStyle::Row({
					Btn(FName(TEXT("help_keys")), FText::FromString(TEXT("Keys")), [this]() { PressHelpTab(FName(TEXT("keys"))); }),
					Btn(FName(TEXT("help_game")), FText::FromString(TEXT("The game")), [this]() { PressHelpTab(FName(TEXT("game"))); }),
					Btn(FName(TEXT("help_town")), FText::FromString(TEXT("Town")), [this]() { PressHelpTab(FName(TEXT("town"))); }),
					Btn(FName(TEXT("help_dungeon")), FText::FromString(TEXT("Dungeon")), [this]() { PressHelpTab(FName(TEXT("dungeon"))); }),
					Btn(FName(TEXT("help_death")), FText::FromString(TEXT("Death")), [this]() { PressHelpTab(FName(TEXT("death"))); })
				})
			]
		+ SVerticalBox::Slot()
			.FillHeight(1.0f)
			[
				SNew(SScrollBox)
				+ SScrollBox::Slot()
				[
					DDMenuStyle::Text(FText::FromString(Body))
				]
			];
}

// The page builders named in DDMenu.h. They are the entry points for the Save and Help pages.
TSharedRef<SWidget> DDMenuPages::Save(UWorld* World)
{
	if (UDDMenu* Menu = UDDMenu::Get(World))
	{
		return Menu->BuildSavePage();
	}
	return SNew(SBox);
}

TSharedRef<SWidget> DDMenuPages::Help(UWorld* World)
{
	if (UDDMenu* Menu = UDDMenu::Get(World))
	{
		return Menu->BuildHelpPage();
	}
	return SNew(SBox);
}
