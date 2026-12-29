version: 1
task: T008
author: development-software-engineer
piece: negotiate (sw-talk-box-3)
status: built (source compiles; both test runs NOT RUN)
inputs read: work/T008/briefs/T008-sw-talk-box-3.md; work/T008/software_report_sw-talk-box-2.md; work/T008/software_report_sw-monster-talk-3.md (section 3); talk_rules.json (Plugins/DelveDeeperContent/Content/Data); DDTalk.cpp; DDTalker.cpp/.h; DDGameStore.h; Tests/dd_moves.py; Tests/t008_trade_rules_test.py; Tests/t008_negotiate_box3_test.py; build logs build_20261227T101852Z.log and build_20261227T104812Z.log; live_status.py T008 (10:52 UTC)
evidence: STATIC (grep of symbols; build-log inspection); EXECUTED for the build only (logs below); NOT RUN for both tests.

## What the piece does
Item 3 of section 3 of the monster-talk report: when the player picks Give a gift or Offer a trade with a monster group, a short pick list appears instead of a silent choice.
- Gift list: each pack item (unique stack by id), then `Gold (N)` where N is the group's gift bar for its current stage (talk_rules.json gift_bar_gold_by_stage: hostile 5, threatening 15, neutral 30, friendly 45, allied 60), then `Back`.
- Trade list: each pack item, then `Back`.
- Purse short: choosing `Gold (N)` with less gold than N posts "You do not have that much gold." and the list stays open. Gold is not changed.
- Nothing to give: "You have nothing to give." (the Narrative string key `nothing_to_give` is wired in DDTalker.cpp near line 693).

## Files changed (this piece)
- `Source/DelveDeeperTest/DDGameStore.h` (~line 429): `UFUNCTION int32 TalkGiftBar(const FString& CharacterId, FName Group)`.
- `Source/DelveDeeperTest/DDTalk.cpp` (~403): `UDDGameStore::TalkGiftBar` returns `Numbers().GiftBar[clamp(TalkStage, 0, 4)]`. The `Out.Why = "nothing_to_give"` line at ~514 is in the gift path; I did not check whether I wrote it or it was there before (not verified).
- `Source/DelveDeeperTest/DDTalker.h`: `struct FDDPickEntry`; `MonsterTalk(int32 Index, FName PickItem = NAME_None, int32 PickGold = 0)`; private `ShowPick`, `PickDo`, `PickChoice`, `Picks`.
- `Source/DelveDeeperTest/DDTalker.cpp`: `ShowMonsterSubjects` resets the pick state (line ~177); `ShowPick` (~192); `PickDo` (~265); `Interact` routes to `PickDo` while a list is open (~357); `MonsterTalk` opens the list for Gift/Trade with no item and no gold (~746).
- `Tests/t008_negotiate_box3_test.py` (game project, new): one short run (see Checks).
- `Tests/t008_trade_rules_test.py` (game project, edited earlier): `offer()` now accepts both the 2-value and the (bool, item, price) shape of `talk_offer` and prints an "offer raw" INFO row so the shape is visible in the run.

## Review of my own edits (STATIC)
- Symbol check this session: `ShowPick`, `PickDo`, `PickChoice`, `TalkGiftBar`, `nothing_to_give` all present at the lines above. No other agent has removed them.
- Names match the header declarations (`TalkGiftBar` in .h and .cpp; `ShowPick`/`PickDo` in .h and .cpp).
- Gift gold path reuses the existing `TalkDo(..., GiftGold)` path; the talker now passes the bar instead of 0. Standing is read through `TalkStage(..., DDTalk::GroupOf(Group))`, the same call TalkScore uses, so the bar shown and the bar charged agree.
- Removed the old `FirstPackItem` block from `MonsterTalk` (it was the sloppy stand-in). `FirstPackItem` itself stays in the store, unused by the talker.
- Removed a stray E press in the test after step 1 that would have repeated a subject; simplified the failure branch of `open_pick` in the negotiate test.

## Build evidence (EXECUTED, logs)
- `work/unreal_logs/build_20261227T101852Z.log`: `[31/41] Compile DDTalk.cpp`, `[32/41] Compile DDTalker.cpp`, `Result: Succeeded`. No `error C` lines, no C4458.
- `work/unreal_logs/build_20261227T104812Z.log` (later build by another engineer, 10:48 UTC): `Result: Succeeded`; no `error C` or C4458 lines. The "Adaptive Build" line lists DDTalk.cpp and DDTalker.cpp as excluded from the unity file, so they compile as their own units. I did not start a build of my own this session.
- A build on this tree is not a test. Nothing in the game has been run with the pick list.

## Checks
Run by me: `python3 -I -c "import ast; ...parse..."` on `t008_negotiate_box3_test.py` printed "syntax ok" (no editor, no file written).

NOT RUN - editor busy (other T008 editor runs). Waited 10:10 to 10:52 UTC. At 10:52: hid-lines run in progress (started 10:51:05); qa-menu-2 queued behind it; sw-preview-2 queued; sw-ambush and sw-night-resume-2 building. I did not start my run alongside them. The brief's stop limit is one run, so I did not try again after this.

Commands for the Producer, one at a time, when no other T008 editor run is going (from the crew folder):
1. `orchestration/unreal_test.sh t008_negotiate_box3_test.py` (background, timeout 4500000). Rows: `Saved/Screenshots/T008/t008_negotiate_box3_test_results.txt`. Pictures: `t008_negotiate_subjects`, `t008_negotiate_pick_list`, `t008_negotiate_short_purse`, `t008_negotiate_gift_taken`, `t008_negotiate_trade`.
2. `orchestration/unreal_test.sh t008_trade_rules_test.py`. Read the "offer raw" INFO row first; if it shows a different shape from the one `offer()` handles, mend `offer()` and run again. Rows to check: equal-worth swap, swap plus gold, purse too short, dungeon at neutral, loot at friendly.
3. `python3 -I orchestration/editor_log.py` after each run; report new warnings or errors.

NOT RUN - editor log check for this piece (no run of mine yet).

## What the negotiate run will and will not show (when it runs)
- Will show: hero stood 200 cm from the cave crawler (group cave_crawler, model mon_1) with no walking; the crawler's words for Ask for peace (said count rises); the pick list picture; purse-short refusal (list stays open, gold unchanged); a gift taken (one pack item count drops by one); a trade row.
- Will NOT show: the purse-short text itself. The in-game message log is not the editor log, so the test cannot read the refusal text; only the picture can show it. Check the picture.
- Crawler standing: there is no existing hook that sets a monster group's talk score (`debug_set_watcher_score` reaches only the bandit faction). The run uses the crawler's starting stage; the talk_gift_bar INFO row records which bar it used.
- The script does not heal the hero. Warrior is assumed; the crawler can attack if hostile.

## Findings and open items
- Trade rows against a monster group cannot be standing-set with existing hooks; the trade-rules test uses bandit standing for setting, so trade rows for monster groups are only as good as the starting stage.
- `{gold_need}` on the refusal line needs `GoldNeed` on `FDDTalkResult`; not done (not in this piece's scope; the line is written with no blank filled).
- `bandit_trade_lines.json` is not in the game Data folder yet (Producer to copy, from the talk-box-2 report).
- Build break in DDGameStore.cpp in build 101540 (another engineer's half-edit, owner sw-hobb-rumor, stopped): not mine; not edited; build 101852 and later succeeded.
- Editor contention: no lock in `orchestration/unreal_test.sh`; the one-editor rule is convention only (Producer to schedule one run at a time).
- QA run-a2 waits on this talk box.
- Ledger: `agent_design/tests/run_ledger.csv` label prefix T008-sw-talk-box-3; this session added no run rows (none of my runs have happened).

ISSUES:
- Producer: schedule the two NOT RUN tests above (one at a time, when the editor is free).
- Producer / Systems Designer: decide whether a monster-group standing setter (debug hook) is wanted so the crawler run and the monster trade rows can be tested at a chosen stage. Not built by me (outside this piece, no approval).
- Narrative: refusal lines for "You do not have that much gold." and "You have nothing to give." are wired as literal strings in the code; confirm the wording or move them to the line tables.
- Systems Designer: Trade reopening after a crew kill (from the monster-talk report) is still open.
- Systems Designer / Narrative: gift-short refusal line (monster-talk report) — this run uses the literal string above.
- Owner sw-hobb-rumor: DDGameStore.cpp build break from 101540 (stopped; Producer to route).
- FACT-FINDERS: Development Systems Analyst - Is a monster-group standing setter (a debug hook like debug_set_watcher_score, for monster groups) in scope for T008, or should the crawler test run only at its starting stage? It decides whether the pick-list and trade rows can be tested at each standing.

STATUS: built
OUTPUTS: work/T008/software_report_sw-talk-box-3.md; Source/DelveDeeperTest/DDGameStore.h; Source/DelveDeeperTest/DDTalk.cpp; Source/DelveDeeperTest/DDTalker.h; Source/DelveDeeperTest/DDTalker.cpp; Tests/t008_negotiate_box3_test.py; Tests/t008_trade_rules_test.py (game project)
ISSUES: see the list above (runs NOT RUN: editor busy; Producer to schedule the two commands).
