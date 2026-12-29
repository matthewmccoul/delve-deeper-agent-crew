# QA report: the morning page (T008-qa-morning)

- Version: 2 (filled in after the run; version 1 was the skeleton written before queuing)
- Task ID: T008-qa-morning (piece: morning, done-list item 14)
- Author role: development-qa-tester
- Status: done. All three cases pass.
- Inputs read: work/T008/briefs/T008-qa-morning.md; work/T008/software_report_morning.md; work/T008/design/decisions-words.md; DDWatchers.cpp (PlaceGift, GiftMorningLine, AssessAll, MorningLines); DDGameStore_Play.cpp (ResolveMonsterKill); DDMenuShop.cpp (AddTownTalks, BuildInn); Tests/t008_gods_act_2_test.py; Tests/t008_god_gift_test.py; Tests/t008_town_talks_test.py; Tests/dd_moves.py
- Evidence label: EXECUTED (one editor run, log and pictures below); code reading STATIC

## Run

- Command: `orchestration/unreal_test.sh t008_qa_morning_test.py`, exit 0, one run.
- Script (mine): `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_qa_morning_test.py`
- Wrapper log: `work/unreal_logs/test_t008_qa_morning_test_20261227T102828Z.log`
- Results rows and the editor log copy: `work/unreal_logs/shots/test_t008_qa_morning_test_20261227T102828Z/` (`t008_qa_morning_test_results.txt`, `editor.log`)
- Pictures with the menus in them (`m.shot_ui`), which I looked at myself: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/qa_morning_quiet.png`, `qa_morning_gift.png`, `qa_morning_found.png`
- No walking. The inn page was opened straight from the menu (`DDMenu.Open("inn")`, the page the innkeeper opens) and "Yes" was clicked with `dd.click`. The hero was a new warrior, Ada (seed 7004), in town, healed before each night.

## Cases and results

| case | spec_ref | expected | result | evidence |
|---|---|---|---|---|
| 1 quiet morning | decisions-words.md, quiet lines | page shows one of the three quiet lines | **pass** | EXECUTED. Day 1 to 2. No band changed that night: god_neutral went 45 to 46, everyone else stayed the same. The page reads "Day 2 - The town talks" / "A quiet morning. The shop unbolts its door, Hobb counts his coins, and the drain says nothing. Whatever was seen is being kept." / Continue. That is quiet line 2, word for word, and day 2 % 3 = 2. Picture: qa_morning_quiet.png |
| 2 gift line | decisions-words.md, gift lines; brief (2) | gift line first; names no god and no item | **pass** | EXECUTED. god_good was set to 85 with `debug_set_watcher_score`, then a rest through the inn page, day 2 to 3. Log: `DDEVENT god gift placed: god_good gives hlm_iron to mon_2 on day 3`. The page reads "Day 3 - The town talks" / "A lamp in the square is left burning past dawn, as if for someone still out. One of the ore golems below is carrying something meant for you." It is the god_good line, word for word, with the right plural. Neither Brannoc nor "Iron helm" is named. It is the only line, so it is first. Picture: qa_morning_gift.png |
| 3 found | decisions-words.md, found line; brief (3) | message log says it dropped something it had no business carrying; the item is there | **pass** | EXECUTED. The kill was `resolve_monster_kill(c1, "qa_morning_spot", mon_2, …)` in town. The store's OnMessage line I caught: "The ore golem drops something it had no business carrying: Iron helm." The same line shows in the HUD message list (qa_morning_found.png). `ground_at` shows hlm_iron x1 as its own pile (g2). Log: `DDEVENT god gift mon_2 found by Ada: hlm_iron dropped on the ground (from god_good)`. Afterwards the gift record is empty, so the gift was spent once |

## Notes (not defects)

- **Case 3 skipped the creature actor.** The brief says no walking, so the kill went through the same store call DDSceneCreature makes when a creature dies, made in town at a test spot. The part from fighting a real ore golem down to that call was not run here. `t008_god_gift_test.py` walks to a real kill.
- **Two iron helms on the ground.** The ordinary drop roll for that ore golem also gave hlm_iron (pile g1, log `DDEVENT kill … 90 XP, 0 gold, hlm_iron`), and the gift is a separate pile (g2). This is the code doing what it says ("its own pile beside the usual loot"). The gift item comes from the god's GiftItems list, not from the creature's drop table, so the two matching is chance. A player who gets both may not be able to tell which helm was the gift except from the message. That is a question for the designers, not a bug. PROPOSAL for the Systems Designer: none needed for the demo.
- I checked that "Nothing you did was noticed." does not appear on either page.

## Editor log

- `orchestration/unreal_test.sh` reported one warning: `LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00.` It comes from the driver/renderer and has nothing to do with this piece. Nothing new from the game.
- I looked at the 30-second window picture `shot_05-29-24.png`: no popups.

## Defects

None.

STATUS: built
OUTPUTS: work/T008/qa_report_qa-morning.md; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_qa_morning_test.py (test script)
ISSUES: none blocking. The two-helms note above is for the Systems Designer, if they want it, through the Producer.
