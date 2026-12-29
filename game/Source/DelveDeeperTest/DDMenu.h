// Version 0.1 | Task T007 | sw-ui-frame | Software Engineer (development-software-engineer)
// Status: written, NOT built, NOT tested | Inputs read: work/T007/design/parts.md, work/T007/design/screens.md lines 8-22, 87-104, 151-181
// Evidence: STATIC (inspection only)
//
// The menu frame: a game instance subsystem (UDDMenu) that opens and closes every menu page.
// Pause pages (character, pack, spells, save, help) show the tab column on the left and the page on the right.
// Full pages (creation, shop, inn, death) fill the screen without tabs.
// The menu never touches the game store itself: the join job fills FDDMenuLinks once, at start.
// Each button's work is a UFUNCTION(BlueprintCallable) on UDDMenu, so a test can press it.

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "DDMenu.generated.h"

class SWidget;
class SDDMenuFrame;
class UDDGameStore;

DECLARE_LOG_CATEGORY_EXTERN(LogDDMenu, Log, All);

// One row of the Save & Load page: one Game in this world.
struct FDDMenuSaveRow
{
	FString GameId;
	FString GameName;             // placeholder shape: "Game 1"
	int32 Day = 1;                // the in-game day
	TArray<FString> CharacterNames;
	bool bHasAutosave = false;
	FString AutosaveLabel;        // shape: "day 4, 14:20"
	int32 DebugSaveCount = 0;
	FString NewestDebugSaveId;    // what "Load debug save" loads for this Game
};

// What the menu asks of the rest of the game. The join job (DDDemoGameMode or the store owner) binds these once.
// A missing link does nothing; the menu still works and shows an empty list.
struct FDDMenuLinks
{
	// The rows for the Save & Load list: one per Game.
	TFunction<TArray<FDDMenuSaveRow>()> GetSaveRows;

	// The id of the Game being played now.
	TFunction<FString()> CurrentGameId;

	// debugSAVE: write a debug save of this Game. Returns true on success.
	TFunction<bool(const FString& GameId)> WriteDebugSave;

	// Load a save. bAutosave true loads the autosave of GameId; false loads the debug save SaveId of GameId.
	TFunction<void(const FString& GameId, bool bAutosave, const FString& SaveId)> LoadSave;

	// New Game: start a new Game with its own autosave. The menu then opens the creation page.
	TFunction<void()> StartNewGame;

	// Creation page: may Esc close it? Only when a character exists. Default (unbound): false.
	TFunction<bool()> HasActiveCharacter;

	// Quit to desktop. Default (unbound): quit the program.
	TFunction<void()> QuitGame;
};

// The page builders. Save and Help are built in DDMenu.cpp. The others are declared here and written by the
// page owners; they are not written by the menu frame.
namespace DDMenuPages
{
	TSharedRef<SWidget> Character(UWorld* World);
	TSharedRef<SWidget> Pack(UWorld* World);
	TSharedRef<SWidget> Spells(UWorld* World);
	TSharedRef<SWidget> Save(UWorld* World);
	TSharedRef<SWidget> Help(UWorld* World);
	TSharedRef<SWidget> Creation(UWorld* World);
	TSharedRef<SWidget> Shop(UWorld* World);
	TSharedRef<SWidget> Inn(UWorld* World);
	// T008 dungeon rest: the question page for the Z key.
	TSharedRef<SWidget> Rest(UWorld* World);
	TSharedRef<SWidget> Death(UWorld* World);
}

UCLASS()
class DELVEDEEPERTEST_API UDDMenu : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	// The menu for this world's game instance. The world is remembered for the pages and the pause.
	static UDDMenu* Get(const UWorld* World);

	virtual void Deinitialize() override;

	// Pages. Tab pages: character, pack, spells, save, help. Full pages: creation, shop, inn, death.
	// Opening a page while the world runs pauses the world; closing the last page resumes it.
	UFUNCTION(BlueprintCallable, Category = "DD|Menu")
	void Open(FName Page);

	// Open the pause menu on its first tab (character). The game calls this on Esc.
	UFUNCTION(BlueprintCallable, Category = "DD|Menu")
	void OpenPause();

	UFUNCTION(BlueprintCallable, Category = "DD|Menu")
	void Close();

	UFUNCTION(BlueprintPure, Category = "DD|Menu")
	bool IsOpen() const;

	UFUNCTION(BlueprintPure, Category = "DD|Menu")
	FName CurrentPage() const;

	// Esc: when the menu is closed, opens the pause menu. Otherwise: answers No to a question; closes a full page
	// (not death, not creation without a character); on a tab page, goes from the page back to the tab column;
	// on the tab column, Resumes.
	UFUNCTION(BlueprintCallable, Category = "DD|Menu")
	void PressEscape();

	// The buttons. Each one does the same work as its button on the screen.
	UFUNCTION(BlueprintCallable, Category = "DD|Menu")
	void PressNavTab(FName Tab);          // character, pack, spells, save, help

	UFUNCTION(BlueprintCallable, Category = "DD|Menu")
	void PressResume();

	UFUNCTION(BlueprintCallable, Category = "DD|Menu")
	void PressQuit();                     // quits to desktop with no question (no confirm wording is written yet)

	UFUNCTION(BlueprintCallable, Category = "DD|Menu")
	void PressBack();                     // from a page back to the tab column

	UFUNCTION(BlueprintCallable, Category = "DD|Menu")
	void PressDebugSave();                // asks Replace if this Game already has a debug save

	UFUNCTION(BlueprintCallable, Category = "DD|Menu")
	void PressDebugLoad();                // opens the list of Games below

	UFUNCTION(BlueprintCallable, Category = "DD|Menu")
	void PressNewCharacter();             // opens creation in the same Game, no question

	UFUNCTION(BlueprintCallable, Category = "DD|Menu")
	void PressNewGame();                  // asks first, then opens creation for a new Game

	UFUNCTION(BlueprintCallable, Category = "DD|Menu")
	void PressLoadAutosave(const FString& GameId);   // asks first

	UFUNCTION(BlueprintCallable, Category = "DD|Menu")
	void PressMakeBackup();               // T008: asks first (asks again when it replaces a backup)
	void PressRestoreBackup();            // T008: asks twice; shown only when the Game has a backup
	void PressLoadDebugSave(const FString& GameId);  // asks first

	UFUNCTION(BlueprintCallable, Category = "DD|Menu")
	void PressHelpTab(FName Tab);         // keys, game, town, dungeon

	// Yes (true) or No (false) on the open question. No is the default.
	UFUNCTION(BlueprintCallable, Category = "DD|Menu")
	void AnswerQuestion(bool bYes);

	// The links to the game. Bound once by the join job.
	FDDMenuLinks& Links() { return Hooks; }

	// T008 after-death: true while the creation page is open because New Character was pressed on the death page.
	// Back on that creation page returns to the death page (Wait or Switch); Esc does nothing there.
	bool CreationWasOpenedFromDeath() const { return bCreationFromDeath; }

	// Built by DDMenuPages::Save and DDMenuPages::Help.
	TSharedRef<SWidget> BuildSavePage();
	TSharedRef<SWidget> BuildHelpPage();

private:
	TSharedRef<SWidget> BuildPage();
	TSharedRef<SWidget> BuildTabPage(TSharedRef<SWidget> Body);
	TSharedRef<SWidget> BuildQuestion();
	TSharedRef<SWidget> Btn(FName Key, const FText& Label, TFunction<void()> Work);

	void Rebuild();
	void RestoreFocus(FName Key);
	void FocusNav();
	bool NavHasFocus() const;
	bool IsTabPage(FName Name) const;
	bool IsFullPage(FName Name) const;
	void Ask(const FText& Question, TFunction<void()> OnYes);
	void DoDebugSave(const FString& GameId);
	void Quit();

	// T008 sw-xp-button-3: the Character page is a snapshot, so it must be rebuilt when the store changes while it is open
	// (a level from a rest, XP from the DEV button, a stat press). Bound in Open, unbound in Close.
	void BindStoreChanged(UWorld* World);
	void UnbindStoreChanged();
	UFUNCTION()
	void HandleStoreChanged();

	FDDMenuLinks Hooks;
	TWeakObjectPtr<UWorld> MenuWorld;
	TSharedPtr<SDDMenuFrame> Frame;
	TMap<FName, TWeakPtr<SWidget>> Buttons;
	TWeakObjectPtr<UDDGameStore> BoundStore;	// T008: the store whose OnChanged this menu is bound to, while open

	bool bOpen = false;
	bool bPaused = false;
	// The world that Open paused. Close unpauses this same world, whatever MenuWorld says now.
	TWeakObjectPtr<UWorld> PausedWorld;
	FName Page;
	FName HelpTab = TEXT("keys");
	bool bCreationFromDeath = false; // T008 after-death: see CreationWasOpenedFromDeath

	bool bQuestionOpen = false;
	FText QuestionText;
	TFunction<void()> QuestionYes;
	FName ReturnFocusKey;
	// sw-create-tidy-1 item 7: what the last backup said (for example "No Game is loaded"), shown on Save & Load.
	FText BackupNotice;
};
