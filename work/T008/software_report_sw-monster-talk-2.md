version: 2
task: T008
author role: development-software-engineer (piece `negotiate`, the store half of sw-monster-talk, brief work/T008/briefs/T008-sw-monster-talk-2.md)
status: built (compiles); test RUN ONCE, partial (1 PASS, 5 checks not reached because of errors in my test script); needs-revision for the test script
inputs read: work/T008/briefs/T008-sw-monster-talk-2.md; work/T008/design/negotiate-rules.md (sections 3, 4, 5, 6); work/T008/software_report_sw-monster-talk.md; work/T008/fact_finding/sw-monster-talk.3-analyst.md; game DDTalk.h, DDTalk.cpp (edited lines only), DDGameStore.h (TalkTrade declaration); game Plugins/DelveDeeperContent/Content/Data/talk_rules.json (standing, day, closed_options, stage availability); game and crew monster_lines.json; orchestration/unreal_common.sh (take_turn); test results file and editor log of run 20261227T092057Z
evidence label: BUILD EXECUTED; test run EXECUTED (partial, log below); monster_lines comparison STATIC; code review STATIC

## What was done

Piece `negotiate` (store side only; DDTalker.cpp left alone, per brief).

1. Compile: the store and talk code build. Logs: `work/unreal_logs/build_20261227T085833Z.log` (Result: Succeeded, 207.11 s, no errors or warnings in DDTalk/DDGameStore) and `work/unreal_logs/build_20261227T090201Z.log` (Target is up to date, 0 actions, Result: Succeeded, EXIT=0).
2. Severe failures (rules section 3): a failed roll whose margin (Roll - Chance) is above BadMargin 25 is bad. Mild change -5 (peace, dungeon) or -10 (loot); bad change is BadMult 2 times that (-10 or -20). LineKind is `<choice>_no_bad` for bad, `<choice>_no` for mild. Option still closes until the score returns to its pre-try value.
3. `offended:bandit` deed: added on bad failures only (not on mild failures).
4. Trade (rules section 4): new `UDDGameStore::TalkTrade(CharacterId, Group, PackItem)` (declared in DDGameStore.h, BlueprintCallable). `TalkDo(..., Choice == Trade, ...)` redirects to it. Price P = `TalkOffer` OutPrice. Worth W = max(1, round(Sell x StagePay% x Taste% / 10000)); StagePay% = TradePay[stage] + InclineOf(group, "trade") (floored at 0); Taste% liked 150, disliked 50, other 100. W >= P: straight swap, no gold. W < P: hero pays P - W; if gold is short, refuse with `trade_short`, nothing changed. Score unchanged (+0). Trade XP (TradeXp 5) once per hero per group, PayOnce key "trade", shared with Buy.
5. Gold gift (DDTalk.cpp ~514): `bCounts = (Gift && bLiked) || (Gift ? Gift->Price : GiftGold) >= N.GiftBar[Stage]`. Gold is never "liked" by itself; it must reach the bar.
6. monster_lines.json: game copy compared to `work/T008/design/monster_lines.json` by reading both (206 lines, visually matching). STATIC only; no checksum possible from the sandbox.
7. Test script: `Tests/t008_trade_rules_test.py` in the game project. Its results file was written; see below.

## Test run (EXECUTED, once)

- Run: `orchestration/unreal_test.sh t008_trade_rules_test.py` (background task b8446c4h6), log `work/unreal_logs/test_t008_trade_rules_test_20261227T092057Z.log`, shots `work/unreal_logs/shots/test_t008_trade_rules_test_20261227T092057Z/`, results `Saved/Screenshots/T008/t008_trade_rules_test_results.txt` (under the DelveDeeperTest project). EXIT=0.
- It waited about 20 minutes in the editor turn queue before running (not a code problem).

| Row | Result | Detail |
|---|---|---|
| start_hero | PASS | Ada (warrior) placed |
| c4 peace mild | PASS | peace_no, score 30 -> 25 (want -5), option closed |
| c4 peace retries | INFO | closed after the first failure (see defect B) |
| c4 dungeon, loot | INFO | not_in_stage (see defect A) |
| c5 offer | INFO | talk_offer gave no item (see defect C) |
| c5 W>=P trade | NOT RUN | no offer, so never reached |
| c6 short gold | NOT RUN | no offer, so never reached |
| c1 CHA 16 vs CHA 8 | NOT RUN | needs two heroes, 1,000 tries |

Editor log for this run: one warning only, the known TSR 16-bit VALU warning on NVIDIA driver older than 610.00 (LogD3D12RHI); no errors. The earlier warnings (minimap footprint overlap, the DeprecationWarning in another test, CharacterMovement max iterations) did not appear in this run's log.

## Defects found in my test script (not in the store code)

- A. Dungeon and loot were tested at threatening (score 30). `talk_rules.json` says ask_about_dungeon is available from neutral and ask_for_loot from friendly. Fix: set the score to 50 for dungeon and 65 for loot before each try.
- B. Peace retries: each try sets the bandit score back to 30 with `debug_set_watcher_score`, but the option stayed closed. `talk_rules.json` closed_options says it reopens only when the score is back at the closing score through a gift, a deed or the nightly judging, not by a debug set. So the script must test each try on a fresh option (new hero or new group), or use a real gift/deed to reopen it. Test as written cannot do 40 tries on one option.
- C. `offer()` in the script reads the `talk_offer` return as a tuple (ok, item, price). The result was "no item", so either the binding returned a bare bool (out parameters not exposed) or the call failed. The run did not log the raw return. Fix before the next run: log `repr(v)` in `offer()`, and if out parameters are not exposed, add a small BlueprintCallable wrapper that returns the item and price (store side, small Edit; I did not make it in this run, since the brief says run once).

## NOT RUN

- Criterion 1 (CHA 16 vs CHA 8, 1,000 peace tries): needs two heroes and 1,000 tries; not in a short script.
- Criterion 4 forced-roll: no forced-roll hook; natural rolls only. Bad failures (margin above 25) have not yet been observed in this run.
- Criteria 5 and 6 (trade W >= P, trade W < P, short-gold refusal): not reached; blocked by defect C.
- Screenshot (`unreal_shot.sh`): refused earlier ("no Unreal test window is open"); not taken.
- Checksum of game data files: not possible from the sandbox.

## ISSUES

- owner: Producer / DDTalker piece. The store returns LineKind "trade" for both W >= P and W < P; GoldPaid carries the gold. Monster lines v2 use `trade_plus_gold` (with {gold_paid}) for the W < P case. DDTalker should choose `trade_plus_gold` vs `trade` from GoldPaid. Not done here (DDTalker out of scope).
- owner: Producer. `trade_short` is set as LineKind with bPossible = false; the talk box must show it.
- owner: Producer, to re-run the test. Test needs defects A, B, C fixed (above) before one more editor run; the brief says run once, so I stopped here.
- FACT-FINDERS: Systems Designer or Narrative - confirm the trade balance numbers (TradePay, Taste, incline +10 on StagePay) are playable once the talk box shows them; these are PROPOSAL values from negotiate-rules.md sections 4 and 5, not approved.
- FACT-FINDERS: Systems Analyst - the talk_offer out-parameter binding (defect C) may affect DDTalker's use of TalkOffer too; check how Python and Blueprint see the out parameters before the next piece relies on it.
- Decisions I took as implementer (consistent with brief and rules; record as team decisions in work/T008/design/decisions-*.md if the Producer agrees): worth rounded with RoundToInt, minimum 1; incline applies as +/-10 points to StagePay%; Buy and Trade share the "trade" XP key.
