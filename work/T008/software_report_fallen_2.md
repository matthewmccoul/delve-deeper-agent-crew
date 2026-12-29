version: 1
task: T008
author: development-software-engineer (piece: day)
status: needs-revision
inputs read: work/T008/briefs/T008-sw-fallen-2.md; work/T008/software_report.md; DDMenuShop.cpp (BuildDeath 577-665); DDGameStore_World.cpp (ChooseWait, ReviveCharacter); DDGameStore.h; words.json (ui.death.*, wait_*); Tests/t008_fallen_test.py; Tests/dd_moves.py; DDTestInput.cpp (dd.click); Saved/Screenshots/T008/t008_fallen_test_results.txt; editor log DelveDeeperTest-backup-2026.12.25-17.32.33.log (this run); window_log.txt (empty of useful lines); shots test_t008_fallen_test_20261225T172810Z/*.png; temp notes for T008 (listed at start).
evidence label: STATIC (code edits, build), EXECUTED (one run of t008_fallen_test.py, log path below). Nothing here is marked tested or seen-working: QA tests.

## 1. What this piece set out to do
1. After Wait, days pass, the body is found, and the hero wakes at the healer's house in town, alive, with gear; the healer's fee comes from the body's gold; one line tells how many days passed and what it cost.
2. The death page (Wait and Switch) shows its buttons; re-shoot `Saved/Screenshots/T008/death_page.png`; mend if the buttons are not visible.
3. Play `Tests/t008_fallen_test.py` once: hero dies, E at a chest does nothing, Wait, awake in town, walk, down again, open a chest.

## 2. Changes made (all in the project; no copies in work/T008/code/)
- `Source/DelveDeeperTest/DDGameStore.h`: `GetLastWaitNote()` (BlueprintPure); member `FString LastWaitNote`.
- `Source/DelveDeeperTest/DDGameStore_World.cpp`:
  - `ChooseWait`: after `AdvanceDay`, if the body reached Home, `ReviveCharacter` runs; the one-line note is built from `wait_woke`, `wait_no_gold` or `wait_gone` (blanks: name, days, fee, con_loss); `LogEvent("wait_end")`; `OnChanged` broadcast.
  - `ReviveCharacter` success branch (not permanent): `Dead->Place = Town; Position = (0,-2050,0); Yaw = -90` (PROPOSAL: healer position from town_layout; yaw convention not verified).
  - Payment rule kept as the user ruled (see section 6): fee from the body's gold; if short, the body waits.
- `Plugins/DelveDeeperContent/Content/Data/words.json`: `wait_woke`, `wait_no_gold`, `wait_gone` added (lines 108-110).
- `Source/DelveDeeperTest/DDMenuShop.cpp`:
  - include `DDDemoGameMode.h` (line 16).
  - `BuildDeath` guard (581-585): after a Wait the store may already have revived the hero, so the page still shows the wait result (`!Dead.bDead && !Sel->bWaited` is the only case that shows "Nothing to see here").
  - Title and summary only while `bDead`; wait branch shows found line, the wait note (603), and Continue (604-620), which closes the page and calls `ApplyActiveCharacter` when the hero is alive.
  - Wait button (626-647) and Switch button (650-665) unchanged in intent.
  - TEMP T007 probes still present (`T007 death switch click` ~656; `T007 death switch focus` in DDMenuPages::Death). Not removed: the test did not confirm the page; remove only after a verified run.
- `Tests/t008_fallen_test.py`: rewritten to this brief (`CHEST_NAME = "DDChest3"`, click Wait, Continue, walk, go_down, open chest). No door check was added (see section 5).

## 3. Build
- `work/unreal_logs/build_20261225T165902Z.log`: Result Succeeded, EXIT=0, "Target is up to date", 0 actions. The compiled object looks newer than DDMenuShop.cpp, so the guard is probably compiled, but the log does not prove it. Earlier success: `work/unreal_logs/build_20261225T161053Z.log`.
- Build link error LNK1104/UBA 9001 (DLL locked by UnrealEditor) was handled by waiting 60 s and retrying.

## 4. Test run (EXECUTED, once)
- Command: `orchestration/unreal_test.sh t008_fallen_test.py` (background task b1trczphr; exit 0).
- Wrapper log: `work/unreal_logs/test_t008_fallen_test_20261225T172810Z/` (wrapper log file `work/unreal_logs/test_t008_fallen_test_20261225T172810Z.log` is empty; the editor log is the record).
- Editor log (this run): `Saved/Logs/DelveDeeperTest-backup-2026.12.25-17.32.33.log`.
- Results file: `Saved/Screenshots/T008/t008_fallen_test_results.txt`.
- Shots: `work/unreal_logs/shots/test_t008_fallen_test_20261225T172810Z/` (shot_12-28-35.png ... shot_12-32-08.png).

| # | Step | Result | Note |
|---|---|---|---|
| 1 | start_hero warrior "Brann" | PASS | game 20261225-122832-58B7D6 |
| 2 | read_hero | PASS | gold 20, hp 13, level 1, day 1, TOWN |
| 3 | go_down | PASS | DUNGEON via DDSceneDoorway_0 |
| 4 | monster kill setup | INFO | 150 cm from DDSceneCreature_1 |
| 5 | monster kills hero | PASS | hp 0 after 5.0 s |
| 6 | death flag | PASS | bDead True |
| 7 | in-game capture of death page | PASS | `Saved/Screenshots/T008/death_page_ingame.png` (take_high_res_screenshot does not include Slate; not evidence of buttons) |
| 8 | stand in front of chest | PASS | DDChest_0 at 120 cm |
| 9 | E at chest while dead | PASS (weak) | pack 1->1, opened None->None. The death page took the E key (log: "E held ... page open: yes (death)"). This does NOT prove the chest rule; the chest was not really reached. |
| 10 | click Wait | FAIL | see section 5, finding A |
| 11 | fallback store choose_wait | INFO | used because the click did not advance the day |
| 12 | wait note | INFO | "Brann was found after 10 days. The healer brought Brann round for 10 gold from the body." |
| 13 | hero active after Wait | PASS | hp 13, alive, TOWN, day 11 |
| 14 | walk on | FAIL | 0 cm in 2 s (see finding B) |
| 15 | go_down | FAIL | level still the dungeon map; both doorways report to=town (see finding B) |
| 16 | stand in front of chest | PASS | DDChest_3 at 120 cm |
| 17 | open_chest | FAIL | pack 1->1; prompt "Side-room chest, camp bunk E Open the chest" |
| 18 | DDChest3 opened | INFO | opened=None |
| 19 | picture chest_03_open | PASS (file only) | `Saved/Screenshots/T008/chest_03_open.png` |
| 20 | END | PASS | 19 rows |

## 5. Findings (why the run failed, and what is not yet known)
A. **The Wait click did not reach the button.** The editor log, 17:28:55 UTC (`LogDDTestInput`), says: "button rect at 311,244 size 889x35; centre 756,261", then "56 widgets under point; ... button in path=no", "after move hovered=no", "after press hovered=no", "after release hovered=no", and then "clicked 'Wait' for 'Wait'". The "clicked" line is written even when the button is not in the hit path, so it is a false pass in the test console's own log. At 17:28:59 "dd.click: no button 'Continue'". So neither button was reachable by the mouse in the live viewport at those moments. This is the brief's requirement 2 problem, seen from the click side. The death page did open ("page open: yes (death)" at 17:28:53; no "T007 death page did not open" line).
B. **Walk and dungeon entry failed because the page never closed.** The Continue click found no button, so the page stayed open with the game paused (walk 0 cm), and `ApplyActiveCharacter` never ran. The store had the hero in town (revived in data), but the pawn stayed in the dungeon map (both doorways reported to=town, which is the dungeon's exit set). This is a real defect path: a Wait whose page is not closed leaves the map and the hero out of step. The same happens if the player presses Escape (Escape closes the frame without `ApplyActiveCharacter`), which I have not fixed (DDMenu.cpp is shared; not touched).
C. **Shot 12-29-05 shows only "Nothing to see here. You are alive."** That is the BuildDeath path after the store fallback had revived the hero without the page knowing (Sel->bWaited false). The new guard covers the page when Wait is clicked, not when the store is called from outside the page. In a real play-through Wait is clicked, so this is a test-fallback artifact, but it is recorded.
D. **Death-page buttons are NOT verified.** `Saved/Screenshots/T008/death_page.png` is still the old in-game capture (no Slate, no buttons, no scrim). The brief's requirement 2 is NOT met: no OS-level shot of Wait and Switch exists. `orchestration/unreal_shot.sh death_page_buttons` needs a live test window open with the death page showing; I did not start a second run, because the brief says the fallen test is played once and the test queue was long. The mend in the BuildDeath guard fixes the alive-after-Wait case only; it does not fix the hit-test problem in A. Possible causes not yet checked: the death page's widgets are rebuilt (RequestRebuild) between the find and the click; the frame sits in a viewport layer the test's hit-test does not walk; the page's button rect came from a stale geometry. Needs a shot and the widget path.
E. **Stranded case (user's ruling).** A dead hero with no gold, with no living character able to pay, leaves the body waiting; the hero stays dead until a Switch to a living character with gold. Not tested.

## 6. Conflict to put to the Producer
- The brief says: if gold is short the healer takes what there is and still does the work (Producer's choice, easy to change).
- The user's ruling (decisions.md, 2026-12-24, "a body waiting is the intended mechanic...") says the body waits when the fee cannot be paid. I kept the user's ruling. Partial payment is NOT built.

## 7. Checks not run / NOT RUN
- Door check (brief item 3): NOT RUN. `t008_fallen_test.py` has no door check; `t008_chest_look.py` was not re-run.
- OS-level death-page shot with Wait and Switch visible: NOT RUN.
- Wait-result page shot (found line, note, Continue) and the town picture after Continue: NOT RUN.
- Stranded case, Escape path, Switch path, permanent death, Con loss: NOT RUN.
- Yaw of the placed hero in town: NOT VERIFIED (PROPOSAL value).
- Walk and dungeon entry after a successful Wait: NOT RUN (the run did not reach them).
- The guard compiled: probably, not proven (build said "up to date").

## 8. Process incident
- I started the test twice by mistake (background tasks b2kl8s3od and bywxcnznr). Both waited at `take_turn` for the editor lock. An attempt to kill the duplicate (PID 160231) was refused ("requires approval"). Both background tasks were stopped by their 10-minute limit. No duplicate ran. The single completed run is b1trczphr.
- Lock contention at ~17:03 and ~17:32 UTC: other agents' tests held the turn (about 26 queued at one point).

## 9. Temporary code left in place
- TEMP T007 probes in DDMenuShop.cpp (`T007 death switch click`, `T007 death switch focus`). Remove only after a verified run and when this report agrees.

## 10. Editor log, this run (warnings not from the fallen work)
- LogD3D12RHI TSR 16-bit VALU warning.
- Two LogTemp DDEVENT minimap footprint overlap warnings (5,2 foreman_office/puzzle_clue_site; 6,4 smelter_hall/puzzle_controls_site).
- Large amount of LogSkinnedAsset / LogStaticMesh "Waiting..." noise.

## 11. Ledger
- Rows to look at in `agent_design/tests/run_ledger.csv` with the label prefix T008 (this run: b1trczphr; the two cancelled starts: b2kl8s3od, bywxcnznr).

## 12. Requests (for the Producer)
- Allow one focused run to take the OS-level death-page shot (`orchestration/unreal_shot.sh death_page_buttons` while the death page is open) and the Wait-result shot. Until then requirement 2 stays open.
- Decide the partial-payment question (section 6).
- Decide the stranded-case and Escape behaviour (section 5 B, E).

STATUS: needs-revision
OUTPUTS: work/T008/software_report_fallen_2.md; Saved/Screenshots/T008/t008_fallen_test_results.txt; Saved/Screenshots/T008/death_page_ingame.png; Saved/Screenshots/T008/chest_03_open.png; Source/DelveDeeperTest/DDMenuShop.cpp; Source/DelveDeeperTest/DDGameStore_World.cpp; Source/DelveDeeperTest/DDGameStore.h; Plugins/DelveDeeperContent/Content/Data/words.json; Tests/t008_fallen_test.py
ISSUES:
- Death-page buttons not verified; `Saved/Screenshots/T008/death_page.png` NOT replaced (still the old in-game capture). Owner: Producer (approve one focused shot run), then software engineer.
- Wait click did not reach the button (editor log 17:28:55: button in path=no; the dd.click "clicked" line is a false pass). Owner: software engineer, after the shot.
- After a Wait whose page is not closed, the pawn stays in the dungeon map while the hero is in town. Escape closes without ApplyActiveCharacter. Owner: software engineer with the Producer's decision on the close path (DDMenu.cpp is shared).
- Partial payment: brief vs user's ruling conflict (section 6). Owner: Producer.
- Stranded case: a dead, broke, sole hero's body waits until a living character with gold exists. Owner: Producer and game designer.
- Door check not in the fallen test: NOT RUN. Owner: Producer.
- TEMP T007 probes still in DDMenuShop.cpp. Owner: software engineer, after verification.
FACT-FINDERS: research - the Unreal editor's Slate hit-testing for a viewport widget added with UGameViewportClient::AddViewportWidgetContent during PIE: why a button found in the widget tree can be missing from the widget path under the pointer (56 widgets under point, button not in path). We need to know which causes to check, because the test's dd.click reports "clicked" even when the button is not in the path.
FACT-FINDERS: critical-thinking - the decision that a Wait whose page never closes is acceptable (the map and the hero's place then disagree). Who sees it, what happens on Escape, and what happens if the player never clicks Continue; we need the question nobody has asked yet before we pick a fix.
