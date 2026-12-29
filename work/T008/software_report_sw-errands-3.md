version: 1
task: T008
run: T008-sw-errands-3 (piece: watchers)
author: development-software-engineer
status: blocked (the editor link fails on another lane's file; the acceptance test is NOT RUN)
inputs read: work/T008/briefs/T008-sw-errands-3.md; work/T008/design/errand-rules.md; work/T008/design/decisions-errands.md; work/T008/fact_finding/sw-errands.1-analyst.md; work/T008/software_report_sw-errands-2.md; DDGameStore_Errand.cpp; DDGameStore.h (errand block); DDTownFigure.cpp; DDGodsAct.cpp (lines 50-69); Tests/t008_sw_flee_2_test.py; Tests/dd_moves.py (helper signatures); build logs build_20261227T083715Z.log and build_20261227T084057Z.log; temp notes for T008.
evidence labels: STATIC (inspection, build log UHT pass), NOT RUN (test), no EXECUTED item in this run.

## What was built this run

1. `Source/DelveDeeperTest/DDGameStore.h` (errand block, lines 251-281): added `UFUNCTION(BlueprintCallable, Category = "DD")` to ErrandPhase, ErrandRound, ErrandMayOffer, ErrandOffered, ErrandAccept, ErrandNoteOreLift, ErrandDropIfIdle, ErrandBringItem, ErrandBringStatus, ErrandTakeWithdrawNotice, ErrandReport (FName& out), ErrandFinish (FName& out). Signatures and bodies unchanged. Purpose: the Python test can drive the rules. ErrandRareChance was already a UPROPERTY (BlueprintReadWrite); the test sets it through `errand_rare_chance`.
2. `Tests/t008_sw_errands3_test.py` (new, 214 lines): covers the brief's checks: slay offered and accepted on a later day; a slay report with no kill is refused; the slay finish is a SHORTCUT (no kill simulated); the bring asks for wpn_knife; a same-day offer is refused; an equipped-only knife is NOT taken (status 2, report refused, weapon kept); a spare knife IS taken (status 1, one copy leaves the bag, the worn knife stays, phase 0); rare chance 0.0 gives nothing; a forced roll with the chance pinned at 1.0 gives a rare item (a forced low roll, not the true 10% roll); withdrawal after ten days (errand:dropped +1, phase 0, notice once). Parse check: `ast.parse` ok (STATIC, EXIT=0 in run_check).
   Results would go to `Saved/Screenshots/T008/t008_sw_errands3_test_results.txt`. NOT RUN.

## Build evidence

- Log: `work/unreal_logs/build_20261227T084057Z.log` (my build this run, newest). UHT ran and accepted the new UFUNCTION macros (no UHT errors before the compile steps). Then only 6 actions ran: DDAmbush, DDGodsAct, DDSceneLayout. DDGodsAct.cpp(58,17): error C2039 'StartsWith' is not a member of 'UE::TSharedString<TCHAR>'. `Result: Failed (OtherCompilationError)`. The build stopped there, so my changed files (DDGameStore_Errand.cpp, DDGameStore_World.cpp, DDGameStore.cpp, DDTownFigure.cpp) were NOT fully recompiled in this run.
- Earlier log `build_20261227T083715Z.log` (before the UFUNCTION edits): my files compiled with no error lines (DDGameStore_Errand.cpp [12/41], DDGameStore_World.cpp [15/41], DDGameStore.cpp [11/41], DDTownFigure.cpp [33/41]). Same single error at DDGodsAct.cpp(58,17). STATIC.
- Discrepancy recorded: the wrapper `unreal_build.sh` reported "completed (exit code 0)" for an earlier background build whose output was 0 bytes, while the log says Failed. Trust the log, not the wrapper exit code.

## Update: background job b4vk8aeg0 finished (after the report above was first written)

- The task notification says "completed (exit code 0)", but its output file is empty. The logs say otherwise.
- Newest logs, read directly: `build_20261227T085207Z.log` and `build_20261227T085532Z.log` both end `Result: Failed (OtherCompilationError)`. The 085537Z log (4 actions) also fails. Its error: `DDSceneLayout.cpp(707,39): error C2248: 'ADDDemoDirector::NodeLocation': cannot access private member`. Owner: the lane that edited DDSceneLayout.cpp / DDDemoDirector.h (not me; I did not edit either file). Fix: make NodeLocation public, or add a public accessor.
- DDGodsAct.cpp:58 (`Pair.Key.StartsWith`) is still in the source. The newest logs do not show it only because DDGodsAct.cpp was not recompiled in those runs. It will fail the next time that file compiles, unless its owner fixes it.
- My files were not recompiled in the newest runs (they are not in the adaptive build's action list), so nothing new is confirmed for them. The UHT pass for the UFUNCTION macros stands (084057Z).
- I did not start another build: another lane was building at the time, and the brief says build once.
- Test: still NOT RUN.

## Blocker (NOT mine; not edited)

`Source/DelveDeeperTest/DDGodsAct.cpp` line 58: `Pair.Key.StartsWith(TEXT("_"))`. `Pair.Key` here is a `UE::TSharedString<TCHAR>`, which has no StartsWith. A likely one-line fix is `Pair.Key.ToString().StartsWith(TEXT("_"))`. It belongs to the gods-action lane. I did not edit it. Until it is fixed the editor link fails, and no test can run.

## Review findings and what changed

- The bring hand-in takes only a spare copy in the Pack (status 1). Worn or torch-held copies are never taken (status 2 → the equipped line). Matches errand-rules §2.
- Withdrawal runs in the daily AdvanceDay hook (ErrandWithdrawIdleAll, before the assessments); the notice shows once at the next grate press. Matches §2.
- The reward roll is shared by all kinds through ErrandFinish; ErrandRareChance is the test seam (default 0.10). Matches §3.
- Not built: the rule weights (accept +1, done +3, refused -1, dropped -2) and the per-night caps (1 accept, 2 done). Deeds record one count per event. Open.

## Gap table (this task's brief)

| Requirement | Status | Evidence |
|---|---|---|
| Bring errand: spare copy taken, equipped not taken | built, NOT RUN | DDGameStore_Errand.cpp ErrandBringStatus, ErrandReport; test steps errand3_equipped_* and errand3_spare_* |
| Rare reward for all three kinds | built, NOT RUN | DDGameStore_Errand.cpp ErrandFinish; test errand3_forced_roll_gives_rare, errand3_reward_none_at_zero |
| Withdrawal after ten days | built, NOT RUN | DDGameStore_Errand.cpp ErrandDropIfIdle, ErrandWithdrawIdleAll; DDGameStore_World.cpp AdvanceDay; test errand3_withdrawn_after_ten_days |
| Three new lines in §5 | built (earlier run), STATIC | watcher_lines.json mysterious_figure: handover, withdrawn, bring_equipped_only |

## Checks

- `orchestration/unreal_build.sh` (background): FAILED at DDGodsAct.cpp:58 (log above). STATIC for my files from the 083715Z log; UHT pass from the 084057Z log.
- `orchestration/unreal_test.sh t008_sw_errands3_test.py`: NOT RUN. Reason: the editor link is blocked by DDGodsAct.cpp:58.
- Parse of the test file: STATIC, passed.

## NOT RUN

- The whole acceptance test (no editor session, no build target).
- The true 10% roll (the test forces 0.0 and 1.0 only).
- The slay kill (the slay finish is a shortcut).
- Report rounds 1 and later (ore lift again, core key `<hero>#r<round>`), the DDDemoDirector Observe key, the SetRewardConfig core call (not located), creature names and `{node_name}="mine"` (hard-coded in DDTownFigure.cpp).
- Old-save migration (Kind and bWithdrawn default to 0 and false).

## Ledger

`agent_design/tests/run_ledger.csv`: no rows with the label prefix T008-sw-errands-3 (checked by search). No ledger row written by me.

## ISSUES

- BLOCKER, owner: gods-act lane (route via Producer). `DDGodsAct.cpp:58` `Pair.Key.StartsWith` does not compile (UE::TSharedString). Suggested fix: `Pair.Key.ToString().StartsWith(TEXT("_"))`. I did not edit it. After the fix: rebuild once (`orchestration/unreal_build.sh`), confirm `Result: Succeeded` in the newest log, then run `orchestration/unreal_test.sh t008_sw_errands3_test.py`.
- Owner: Producer. The wrapper's exit code is 0 when the log says Failed; the log is the truth.
- Design question (Systems Designer, via FACT-FINDERS): should a bring be offered on the day after a same-day slay finish only (current gating via ReadyDay), or the same day? Current code: next calendar day only.
- Design question (Systems Designer, via FACT-FINDERS): deed weights (+1 accept, +3 done, -1 refused, -2 dropped) and per-night caps are not implemented; who decides the counting convention?
- Carried from sw-errands-2: Observe key in DDDemoDirector (~line 1722), report rounds ≥1, creature names hard-coded, UI labels, old-save migration.
- The forced roll is a pinned chance (1.0 and 0.0), not a forced roll of the true 10%. The Producer should confirm that this is what "a forced low roll" meant.

FACT-FINDERS: Systems Designer - whether a bring errand is offered on the same day as a slay finish, or only on a later day (current code: later day only), and how the deed weights and per-night caps (errand-rules §4) should count, since neither is built.

STATUS: blocked
OUTPUTS: work/T008/software_report_sw-errands-3.md; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_sw_errands3_test.py (new, in the game project, not in the crew folder); DDGameStore.h (UFUNCTION macros on errand block, lines 251-281); build log work/unreal_logs/build_20261227T084057Z.log
ISSUES: DDGodsAct.cpp:58 compile error blocks the link (gods-act lane, via Producer); acceptance test NOT RUN; design questions above (Systems Designer via FACT-FINDERS).
