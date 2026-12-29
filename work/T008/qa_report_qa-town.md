version: 0.2 (v0.1 written before the editor run; this is the fill-in after it)
task: T008-qa-town (piece: watchers)
author role: development-qa-tester
status: done
inputs read: work/T008/briefs/T008-qa-town.md; demo_done_list.md (rows 12, 13, 17); work/T008/software_report_sw-shop-key.md; work/T008/software_report_sw-hobb-rumor.md; work/T008/software_report_sw-hobb-rumor-2.md; work/T008/briefs/T008-nar-hid-lines.md; Source/DelveDeeperTest/DDGameStore_World.cpp (ShopSell, SearchHidden, TakeHidden); DDWatchers.cpp (HobbRumour, GRumourToday); DDRules.cpp; DDGameTypes.h; Plugins/DelveDeeperContent/Content/Data/hidden.json, watchers.json; Tests/dd_moves.py, Tests/t008_day_play_test.py
evidence label: EXECUTED for 12 and 13 (run log below); STATIC for 17 (the brief asks "from the data")

# QA: in town, the watchers (done-list items 12, 13, 17)

Build: `work/unreal_logs/build_20261227T094106Z.log` (exit 0; compiled DDGameStore_World.cpp).
Test: `orchestration/unreal_test.sh t008_qa_town_test.py`, exit 0. Log `work/unreal_logs/test_t008_qa_town_test_20261227T095322Z.log`. Results and editor log: `work/unreal_logs/shots/test_t008_qa_town_test_20261227T095322Z/` (`t008_qa_town_test_results.txt`, `editor.log`). Script: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_qa_town_test.py` (QA's own).
Pictures: `C:/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/` (qa_town_shopkeeper, qa_town_hobb_rumor_1, qa_town_hobb_rumor_2, qa_town_hobb_last_day). I read them: no popups, the HUD and day counter are right, and the message log on screen matches the result rows.

## Verdicts (one line each)
- **12 The shopkeeper notices goods sold low: DONE.** Results row 8: `sold:low recorded | PASS | sold con_potion; sold:low 0->1`. Row 10: `score 45->47; last_day 2; reason 'STAND-IN: sold:low x1 +2; move +2.'`. The deed reached his judgment at the next rest.
- **13 Hobb, one rumor a day: DONE.** Row 17: on day 2, asks 1 and 2 got the same line ("They say Brannoc hasn't said a word about you..."). Row 27: days 3, 4 and 5 each got a different line. Two of those lines were about a god's view of the hero (Brannoc, Vauthe). The picture `qa_town_hobb_last_day.png` shows all five lines in the message log.
- **17 Written lines for the last four hidden places: DONE for the data.** hidden.json hid_17 to hid_20 each have a written `found_line` and no placeholder (STATIC). Defect D1 stays open: the game never shows any `found_line`.

## Cases (CSV)
```
case_id,spec_ref,preconditions,steps,expected,method
QT-01,done-list 12; watchers.json shopkeeper sold:low +2; GDD Watchers (shopkeeper favour rises when the hero sells low),new warrior in town day 1 with 1 con_potion,stand at shopkeeper; sell_item(0) without haggling; read deeds,deeds hold sold:low +1,EXECUTED
QT-02,done-list 12; GDD Runtime AI (assessment when the day advances),QT-01 done,rest_at_inn; read shopkeeper watcher,score changes and last_reason names sold:low,EXECUTED
QT-03,done-list 13; team decision on Hobb's one rumor a day,day 2 in town,stand at Hobb; Ask for a rumor twice,both lines identical,EXECUTED
QT-04,done-list 13,QT-03 done,rest then ask; repeat for days 3-5,at least one later day gives a different line,EXECUTED
QT-05,done-list 17; brief T008-nar-hid-lines,none,read hidden.json hid_17..hid_20 found_line,written text and no placeholder,STATIC
QT-06,done-list 17 (the line in the game),none,grep Source for FoundLine use,found_line is shown when the place is found,STATIC
```

## Results (CSV)
```
case_id,build,result,label,log path,defect_id
QT-01,build_20261227T094106Z,pass,EXECUTED,work/unreal_logs/shots/test_t008_qa_town_test_20261227T095322Z/t008_qa_town_test_results.txt row 8,
QT-02,build_20261227T094106Z,pass,EXECUTED,same file rows 10-11,
QT-03,build_20261227T094106Z,pass,EXECUTED,same file row 17; qa_town_hobb_rumor_2.png,
QT-04,build_20261227T094106Z,pass,EXECUTED,same file rows 20-27; qa_town_hobb_last_day.png,
QT-05,n/a (data),pass,STATIC,Plugins/DelveDeeperContent/Content/Data/hidden.json hid_17..hid_20,
QT-06,build_20261227T094106Z,fail,STATIC,Source grep: FoundLine only in DDGameTypes.h:253 and DDRules.cpp:1144,D1
```

## Defects (all routed through the Producer)
- **D1. The found_line text is never shown.** Class: bug (the data is written and the code drops it); if it was meant to be unused, it is a design finding. Owner: Software Engineer, with the design question to the Narrative Designer.
  - Repro (STATIC): grep `FoundLine` in Source/. It is set by the loader (DDRules.cpp:1144) and read nowhere. SearchHidden says `hidden_<kind>`. TakeHidden says `found_something` ("You find {item} tucked away...").
  - Expected: finding hid_17 shows "A loose stone. Coins someone meant to come back for." (hidden.json).
  - Actual: the generic line shows. No placeholder shows, so item 17's check passes, but the writing is never seen.
  - Rechecked against the current Source after the run: still unused.

## Notes, not defects
- The night judgment in this run came from the stand-in (`reason 'STAND-IN: ...'`), not a live LLM call. That is enough for item 12 ("the deed reaches his judgment"). A live-model check needs the runtime keys and the user.
- Hobb's same-day line is held in memory only (DDWatchers.cpp GRumourToday). After a save and reload on the same day, he may give a different line. Not run.
- A new day draws at random, so a later day can repeat an earlier line by chance. That fits the done-list wording "at random".
- Hobb's other stages (friendly, allied) were not run. Only neutral (45) was.
- The rests in this run went through `inn_rest` directly, and the on-screen message log shows no rest line between the days. I did not judge this: it may be the test path. Flagged for the UI or Software lane if the menu path also shows none (GDD Player Feedback: the message log records rests).
- Editor log: 1 warning, `LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA...`. It comes from the driver, not from the game.
