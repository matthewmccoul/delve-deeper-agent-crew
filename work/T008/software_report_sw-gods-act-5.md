version 3 | task T008 | piece: watchers | author development-software-engineer | status built (one build, one run done; numbers taken from the results file)
Inputs read: work/T008/briefs/T008-sw-gods-act-5.md; work/T008/design/gods-act-rules.md; Tests/t008_gods_act_5_test.py; Source/DelveDeeperTest/DDGodsActDebug.cpp (lines 36–151); DDTalk.cpp (TalkCan 410–479); watchers.json (line 685); monsters.json (drops); the run's results file (Saved/Screenshots/T008/t008_gods_act_5_test_results.txt) and editor.log.
Evidence: EXECUTED (build and run logs below); STATIC for the code reading.

**Ten-line summary**
1. Build: EXECUTED. `orchestration/unreal_build.sh` printed "Target is up to date", Result Succeeded, EXIT=0. Log: work/unreal_logs/build_20261227T115611Z.log. That call did not compile anything. The run shows my code was in the build: the readout and drops switches printed output, the haggle chance at a check row read 50 (HaggleChancePct), and the -5 and +5 drop rates came out at 28% and 38% (DropChancePct). Whether other engineers' edits were in the same build was not checked.
2. Run: EXECUTED. `orchestration/unreal_test.sh t008_gods_act_5_test.py`, EXIT=0. Test log: work/unreal_logs/test_t008_gods_act_5_test_20261227T115739Z.log. Run folder: work/unreal_logs/shots/test_t008_gods_act_5_test_20261227T115739Z/ (editor.log, 2 screenshots, not opened). Results: Saved/Screenshots/T008/t008_gods_act_5_test_results.txt.
3. Rows: 44 rows PASS plus END PASS. 0 FAIL, 0 NOT RUN.
4. Scripted gods at 10 (LOW) and 90 (HIGH), one god at a time, 4 inn rests each: all 18 shifts (3 gods × loot, check, stat × down and up) went the right way by the rules amount (loot ±5, check ±1, stat ±1), and each was gone after the next rest. Negative values showed their minus sign (rows 9, 15, 21, 27, 33, 39).
5. Control hero c2 (all gods at 50, never active during rests) read zero shifts after every rest and hit 60 / haggle 45 throughout. The test hero, Brann (warrior, c1), moved only at its check and stat rows.
6. Drops, 2,000 rolls per kind, no bias: gold-roll and item-total counts are within 1.7σ of expected. Each kind dropped only items from its own monsters.json list. Hero gold and pack unchanged. One gold amount is high: mon_2 amount 3 at 197 of 684 rolls, about 2.3σ above the 171 expected if the four amounts are equally likely (ISSUES k).
7. Drops on mon_1 at -5 and +5: gold rolls 536 and 779 (expected 560 and 760), item totals 96 and 294 (expected 100 and 300), all within 1.2σ. Peace chance (AskForPeace) reads 0 on every readout row; the reason is not logged, so this number is NOT verified (ISSUES a).
8. Check rotation (Day / 4) is in the code at both sites (STATIC). The check names the gods' acts picked during the run were haggling, searching and negotiation (table 1); the rotation itself was not read off a separate readout.
9. Editor log: no error from our code. DLL load failures, one NVIDIA TSR driver warning, and engine UnifiedErrorTest lines (engine self-test; no reference in our Source). MapCheck 0 errors, 0 warnings.
10. Changes for this brief: DDWatchersAll.cpp Day / 4 at two sites; DDRules DropChancePct shared by RollDropsBiased and the drops switch; haggle, search and hit chances moved to shared functions; DDGodsActDebug.cpp switches; gods-act-rules.md lines 77–78 corrected.

**Table 1: each inn rest (test hero Brann, warrior, c1; control c2)**
Each row is one inn rest. Days are the calendar before and after the rest (rest 1 is day 1→2, as in the results file). "Judged" is each god's score before→after that day's judgment. The god under test was set to 10 or 90 before the rest; the other two were set to 50 before each rest.

| Rest (day) | God under test, phase | Act | Test loot / check / stat | Test hit / haggle / search1 | Control hit / haggle | Judged good / neutral / evil (before→after) |
|---|---|---|---|---|---|---|
| 1 (1→2)   | neutral LOW  | place_enemy | 0 / 0 / 0 | 60 / 45 / 6 | 60 / 45 | 50→50 / 10→11 / 50→50 |
| 2 (2→3)   | neutral LOW  | loot_bias_down L-5 | -5 / 0 / 0 | 60 / 45 / 6 | 60 / 45 | 50→50 / 10→11 / 50→50 |
| 3 (3→4)   | neutral LOW  | check_bonus_down searching -1 | 0 / searching -1 / 0 | 60 / 45 / 1 | 60 / 45 | 50→49 / 10→11 / 50→49 |
| 4 (4→5)   | neutral LOW  | stat_bonus_down int -1 | 0 / 0 / int -1 | 60 / 45 / 6 | 60 / 45 | 50→49 / 10→11 / 50→49 |
| 5 (5→6)   | neutral HIGH | give_item | 0 / 0 / 0 | 60 / 45 / 6 | 60 / 45 | 50→49 / 90→90 / 50→49 |
| 6 (6→7)   | neutral HIGH | loot_bias_up L+5 | +5 / 0 / 0 | 60 / 45 / 6 | 60 / 45 | 50→48 / 90→89 / 50→48 |
| 7 (7→8)   | neutral HIGH | check_bonus_up haggling +1 | 0 / haggling +1 / 0 | 60 / 50 / 6 | 60 / 45 | 50→48 / 90→89 / 50→48 |
| 8 (8→9)   | neutral HIGH | stat_bonus_up int +1 | 0 / 0 / int +1 | 60 / 45 / 6 | 60 / 45 | 50→48 / 90→89 / 50→48 |
| 9 (9→10)  | good LOW     | stat_bonus_down str -1 | 0 / 0 / str -1 | 56 / 45 / 6 | 60 / 45 | 10→10 / 50→48 / 50→47 |
| 10 (10→11)| good LOW     | place_enemy | 0 / 0 / 0 | 60 / 45 / 6 | 60 / 45 | 10→10 / 50→48 / 50→47 |
| 11 (11→12)| good LOW     | loot_bias_down L-5 | -5 / 0 / 0 | 60 / 45 / 6 | 60 / 45 | 10→10 / 50→48 / 50→47 |
| 12 (12→13)| good LOW     | check_bonus_down haggling -1 | 0 / haggling -1 / 0 | 60 / 40 / 6 | 60 / 45 | 10→10 / 50→48 / 50→47 |
| 13 (13→14)| good HIGH    | stat_bonus_up str +1 | 0 / 0 / str +1 | 64 / 45 / 6 | 60 / 45 | 90→87 / 50→48 / 50→47 |
| 14 (14→15)| good HIGH    | give_item | 0 / 0 / 0 | 60 / 45 / 6 | 60 / 45 | 90→87 / 50→48 / 50→47 |
| 15 (15→16)| good HIGH    | loot_bias_up L+5 | +5 / 0 / 0 | 60 / 45 / 6 | 60 / 45 | 90→87 / 50→48 / 50→47 |
| 16 (16→17)| good HIGH    | check_bonus_up negotiation +1 | 0 / negotiation +1 / 0 | 60 / 45 / 6 | 60 / 45 | 90→87 / 50→48 / 50→47 |
| 17 (17→18)| evil LOW     | loot_bias_down L-5 | -5 / 0 / 0 | 60 / 45 / 6 | 60 / 45 | 50→47 / 50→48 / 10→10 |
| 18 (18→19)| evil LOW     | check_bonus_down haggling -1 | 0 / haggling -1 / 0 | 60 / 40 / 6 | 60 / 45 | 50→47 / 50→48 / 10→10 |
| 19 (19→20)| evil LOW     | stat_bonus_down dex -1 | 0 / 0 / dex -1 | 60 / 45 / 6 | 60 / 45 | 50→47 / 50→48 / 10→10 |
| 20 (20→21)| evil LOW     | place_enemy | 0 / 0 / 0 | 60 / 45 / 6 | 60 / 45 | 50→47 / 50→48 / 10→10 |
| 21 (21→22)| evil HIGH    | loot_bias_up L+5 | +5 / 0 / 0 | 60 / 45 / 6 | 60 / 45 | 50→47 / 50→48 / 90→87 |
| 22 (22→23)| evil HIGH    | check_bonus_up negotiation +1 | 0 / negotiation +1 / 0 | 60 / 45 / 6 | 60 / 45 | 50→47 / 50→48 / 90→87 |
| 23 (23→24)| evil HIGH    | stat_bonus_up dex +1 | 0 / 0 / dex +1 | 60 / 45 / 6 | 60 / 45 | 50→47 / 50→48 / 90→87 |
| 24 (24→25)| evil HIGH    | give_item | 0 / 0 / 0 | 60 / 45 / 6 | 60 / 45 | 50→47 / 50→48 / 90→87 |

Note on Table 1: the act is the one the god chose at that rest. The "Test loot / check / stat" column shows the shift the hero read at that rest; each shift was gone at the next rest (scripted PASS rows 8, 14, 20, 26, 32, 38). "Hit" is the melee hit chance against cave crawler (mon_1). The control hero's readout was zero for loot, check and stat on every row. The peace readout was 0 on every readout row in the file (ISSUES a).

**Table 2: drops (2,000 rolls per row; one seed per row, 7001–7005; expected from monsters.json chances; σ binomial)**
Gold chance: 33% at bias 0, 28% at -5, 38% at +5. Item chance: 10% at bias 0, 5% at -5, 15% at +5. Gold amounts are 1–4 for all three kinds. Expected item counts are each item's weight share of the observed item total (weights from monsters.json); these shares were worked out for this report, the test prints only the counts.

| Kind, bias | Gold rolls (exp, σ) | Gold amounts 1/2/3/4 | Item total (exp, σ) | Items (expected share of the item total) | None |
|---|---|---|---|---|---|
| mon_1, 0  | 678 (660, 21.0) | 166/167/178/167 | 223 (200, 13.4) | con_potion 114 (112), wpn_knife 60 (67), torch_dark 49 (45) | 1777 |
| mon_2, 0  | 684 (660, 21.0) | 165/167/197/155 | 201 (200, 13.4) | wpn_hatchet 75 (80), arm_leather 54 (60), hlm_iron 72 (60) | 1799 |
| mon_3, 0  | 689 (660, 21.0) | 168/173/165/183 | 186 (200, 13.4) | con_crystal 63 (74), hlm_cap 64 (56), shd_plank 59 (56) | 1814 |
| mon_1, -5 | 536 (560, 20.1) | 131/126/137/142 | 96 (100, 9.7) | con_potion 46 (48), wpn_knife 24 (29), torch_dark 26 (19) | 1904 |
| mon_1, +5 | 779 (760, 21.7) | 187/219/182/191 | 294 (300, 16.0) | con_potion 151 (147), wpn_knife 88 (88), torch_dark 55 (59) | 1706 |

Note on Table 2: the gold-roll and item-total counts are all within 1.7σ of expected. The one exception is mon_2's gold amount 3 (197 against about 171 if the four amounts are equally likely; about 2.3σ). Each kind's item counts are from its own list only. Hero gold and pack were unchanged on all five rows.

**Checks run**
- Build: `orchestration/unreal_build.sh` (EXECUTED, Succeeded, EXIT=0; log above).
- Test: `orchestration/unreal_test.sh t008_gods_act_5_test.py` (EXECUTED, EXIT=0; log above).
- Code reading: STATIC for DDGodsActDebug.cpp 36–151 and DDTalk.cpp 410–479.

**NOT RUN / not shown**
- Peace chance: reads 0 on every readout row. TalkCan returns 0 on early exits (not_in_stage, closed, loot_taken and others); the reason is returned to the caller but not logged, so this run cannot tell which one applied.
- Haggle, search and hit numbers changed only through the check and stat shifts above; no haggle, search or fight was attempted, and no walking happened (as the brief asked).
- place_enemy and give_item acts were chosen by the gods but their effects were not checked (they are not among the three shifts).
- The check-target rotation (Day / 4) was not checked at each rest; the table shows only the check names the acts picked.
- The 2 screenshots (shot_06-58-06.png, shot_06-58-36.png) were not opened.
- git diff was not available from this sandbox (git on the /mnt/c game tree is refused); the source edits are listed from my own notes.
- No ledger row yet for `T008-sw-gods-act-5` in `agent_design/tests/run_ledger.csv` (rows exist for T008-sw-gods-act, -2, -3, -4). Not written by me; check after the run closes.

**ISSUES**
a. Peace chance not verified (owner: Producer; decide whether a rerun is wanted). The readout line should also log `Peace.Why`; a later brief can add that. One build and one run were allowed for this brief, so I did not change it.
b. The gods' searching bonus applies only to trap search. Door and secret-door searches (DDGameStore_World.cpp ~1348 `Spot->Difficulty` and ~1455 `kSecretDoorSearchDifficulty`) do not add it. The GDD says gods modify search success rates. (owner: design team; see FACT-FINDERS.)
c. `work/T008/design/gods-act-rules.md` line 82 still says place_enemy is `enabled: false`; watchers.json line 685 says `true`. Lines 77 and 78 were corrected. Line 82 not edited (design team's file). (owner: design team.)
d. Deviation from the brief's wording: the held gods were set to 50 before each rest, not once per phase. Their scores moved by up to 3 in one judgment in the run, so a single set would not keep them at 50.
e. Gods start at 45 (watchers.json start_score); the test sets them explicitly.
f. Observed, not a fault: on LOW rests the god at 10 did not move if it was good or evil, but neutral (at 10) rose by 1 each rest. This is the stand-in judge's output; design team to say whether it is intended.
g. `DebugSetWatcherScore` in DDGodsActDebug.cpp was rewritten from memory, not byte-compared with the original. The run used it and the readouts printed, so it works.
h. TalkCan is called by the readout (DebugHeroNumbers); it reads talk state, but this test never talked to anyone.
i. Editor log: DLL load failures (aqProf, VtuneApi, VtuneApi32e, WinPixGpuCapturer, Wintab32), TSR 16-bit driver warning, and engine UnifiedErrorTest lines. Environmental; none from our code.
k. mon_2 gold amount 3 is about 2.3σ high in one run (197 of 684). Probably chance; if it recurs in a later run, check the gold amount roll in RollDropsBiased.

FACT-FINDERS: research team - Should the gods' searching bonus also apply to fixed door and secret-door searches, as the GDD's "searching" check suggests, or only to trap search? It matters because the current code applies it to traps only (see ISSUES b).

STATUS: built
OUTPUTS: work/T008/software_report_sw-gods-act-5.md; Tests/t008_gods_act_5_test.py (in /mnt/c/src/a8_freeform_unreal/DelveDeeperTest); Source changes listed in the summary above; work/T008/design/gods-act-rules.md (lines 77–78)
ISSUES: (a) peace readout not shown, Producer decides on a rerun; (b) searching bonus scope, design team; (c) gods-act-rules.md line 82 stale, design team; (f) god-judge observation, design team; (i) environmental editor warnings, none ours; (k) mon_2 gold amount high in one run, watch in later runs.
