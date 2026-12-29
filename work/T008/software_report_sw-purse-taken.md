version: 1
task: T008
label: T008-sw-purse-taken
piece: whole-game
author role: development-software-engineer
status: built (build and one focused editor run; not QA-tested)
inputs read: work/T008/briefs/T008-sw-purse-taken.md; work/T008/qa_report_qa-road-purse.md; Tests/dd_moves.py; Tests/t008_road_purse_test.py (read only, not run); project Source files named in the brief
evidence label: EXECUTED (build and one editor run, logs below); STATIC for code reading

## What was wrong
The barracks purse is a director-only spawn. `ADDDemoDirector::BeginPlay` spawned `gold_purse` on every level load, and the taken flag (`bPurseTaken`) lived only in the director, so it was lost when the dungeon reloaded. Nothing was saved for it.

## What changed (project `Source/DelveDeeperTest/`, small Edits only)
- `DDGameTypes.h`: `FDDGameState::PursesTaken` (`TArray<FString>`), saved as JSON `purses_taken`.
- `DDGameStore.cpp`: save writes `purses_taken` (`JStrArray`); load reads it (`JStrings`).
- `DDGameStore.h` / `DDGameStore_World.cpp`: `IsPurseTaken(id)` (BlueprintPure) and `MarkPurseTaken(id)` (BlueprintCallable). `MarkPurseTaken` adds once, then `MarkChanged(true)` and `OnChanged.Broadcast()` so the autosave runs. Same pattern as `HiddenTaken`.
- `DDDemoDirector.h`: `bPurseTaken` replaced by `bPurseHidePending`.
- `DDDemoDirector.cpp`:
  - BeginPlay: if the store says `gold_purse` is taken, the purse is not spawned and the barracks piece is hidden on the first Tick (`bPurseHidePending`, `HideLayoutPiece(barracks_purse)`).
  - PromptFor: no "E Take the gold purse" prompt once taken.
  - Take handler: refuses a second take; after `AddGold` succeeds, calls `MarkPurseTaken`. Gold amount, message and sound are unchanged.
- No balance value changed (purse stays 100 gold).

## Shop message question (brief asks: does a refused potion buy show a shop message?)
- From code (STATIC): yes, the store posts a line for each refusal. `UDDGameStore::ShopBuy` (`DDGameStore_World.cpp` about 688-735) calls `Say(...)` for: stock empty (`shop_nothing_left`), not enough gold (`shop_not_enough_gold`), pack full (`shop_pack_full`); the torch limit posts `TorchLimitLine` directly. `Say` (`DDGameStore.cpp` about 1318) broadcasts `OnMessage`.
- `ShopBuy` returns false with no message when the character is dead, not in Town, or missing (about 691-693). That is a silent path.
- The Buy button in the shop menu (`DDMenuShop.cpp` about 355-368) sets a separate in-menu reason (`ui.shop.no_buy`).
- Runtime (NOT RUN): QA saw no shop line in the log for the fourth potion buy. My focused run did not buy potions, so I did not check it. The likely causes are the silent early return or a line that does not reach the log or HUD. This is not settled; see ISSUES.

## Build
- `orchestration/unreal_build.sh`: EXIT=0, "Result: Succeeded", 39 actions, `UnrealEditor-DelveDeeperTest` linked, no error lines. Log: `work/unreal_logs/build_20261227T053957Z.log`. EXECUTED (build only).

## Editor run (one focused script: `Tests/t008_purse_save_test.py`)
- First attempt: import error (`dd_moves` not found, `work/unreal_logs/test_t008_purse_save_test_20261227T054651Z.log`). Fixed by adding the same `sys.path` fallback QA's script uses. No game code involved.
- Second attempt (the run that counts): `work/unreal_logs/test_t008_purse_save_test_20261227T055117Z.log`, EXIT=0. Results: `work/unreal_logs/shots/test_t008_purse_save_test_20261227T055117Z/t008_purse_save_test_results.txt` (also in `Saved/Screenshots/T008/`).
  - go_down to Dungeon: PASS
  - gold_purse present on first dungeon load: PASS
  - take purse adds 100 gold (gold 20 to 120): PASS. Step used a SCRIPT MOVE (teleport beside the purse) and the E key.
  - go_up to Town: PASS
  - go_down again: PASS
  - taken purse stays gone after dungeon reload (gold_purse absent): PASS
  - gold kept after reload (120): PASS
- Screenshot `shot_00-51-47.png` is in the same folder. I did NOT inspect it, so no visual claim is made. The barracks piece being hidden is not verified by this run.
- Hero: one human warrior "Ada" made through the store (`SETUP` row NOT RUN, scripted setup). Save slot is the test's own new game.

## Editor log (new warnings/errors in run 055117Z; read, not caused by this change as far as I can tell)
- `LogTemp: Warning: DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)` (x2)
- `LogTemp: Warning: DDEVENT minimap footprints overlap at 6,4 (smelter_hall, puzzle_controls_site)` (x2)
- `LogCharacterMovement: Warning: GetSimulationTimeStep() - Max iterations 8 hit ... 'DDDemoCharacter_0', movement 'Walking'`
- `LogD3D12RHI` TSR 16-bit warning: driver notice, ignore.
- The import error from the first attempt is in the earlier log above.

## NOT RUN
- QA's 812-line `Tests/t008_road_purse_test.py`: not run. It covers the whole road, far more than the purse fix. Its end check (go_up/go_down) is the same idea as my run.
- Refused potion buy at runtime (the shop message question): NOT RUN, no potion buys in this script.
- Barracks purse piece visibly hidden after reload: NOT RUN (no picture inspected).
- Stand-in test steps: `stand_at` teleport is a script move, not a player walk.
- Not tested: QA owns the test verdict.

## ISSUES
- Owner: Software Engineer (the crew's owner of this code), via Producer. Storeroom seal on reload: `DDDemoDirector.cpp` (about 1401, `HandleDoorOpened`) hides the seal only when the door is opened. If the game reloads with the door already open, the seal may not be hidden. Observed in my reading of the code; NOT RUN, not fixed here (outside the purse brief).
- Owner: Systems Designer / World Designer: the two minimap footprint overlaps (foreman_office / puzzle_clue_site; smelter_hall / puzzle_controls_site) are new warnings in the log. Not mine to change.
- Owner: QA Tester: confirm the refused potion buy at runtime, and whether the silent `ShopBuy` early return (dead, not in Town, missing character) is the cause of the missing shop line.
- FACT-FINDERS: Systems Analyst or QA - please check whether a refused potion buy shows any shop line (`ShopBuy` early return vs `OnMessage` not reaching log or HUD). It matters because the brief asks it directly and the QA report saw no line.
- Software Engineer: `work/unreal_logs/shots/...` copy could not be made from the Windows project path (outside the allowed working directories); the harness already kept the results file in the run folder, so nothing is missing.
- Producer: the run is one focused check of the purse fix only. Full QA pass is QA's call.

## Ledger
- `agent_design/tests/run_ledger.csv`: rows with label prefix `T008-sw-purse-taken`.

STATUS: built
OUTPUTS: work/T008/software_report_sw-purse-taken.md; work/unreal_logs/build_20261227T053957Z.log; work/unreal_logs/test_t008_purse_save_test_20261227T055117Z.log; work/unreal_logs/shots/test_t008_purse_save_test_20261227T055117Z/t008_purse_save_test_results.txt
ISSUES: see ISSUES section above (storeroom seal reload; minimap overlap warnings; runtime shop-message check for QA; FACT-FINDERS line for Systems Analyst or QA)
