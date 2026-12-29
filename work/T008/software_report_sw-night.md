version: 1
task: T008
author role: development-software-engineer (piece: watchers, run T008-sw-night)
status: needs-revision (page built and working in the editor; the done-means "fitting words" is NOT met for either night; robbery NOT RUN)
inputs read: work/T008/briefs/T008-sw-night.md; work/T008/design/screens.md (lines 98-152); work/T008/design/watcher_lines.json (by grep and count); work/T008/design/watchers.json (meta.score, deed lists); Source/DelveDeeperTest/DDWatchers.h and DDWatchers.cpp (morning block); DDMenuShop.cpp (BuildShop greeting, AddTownTalks, MorningKey, BuildInn, BuildRest); DDSceneCreature.cpp (attacked:bandit hook); editor log of run 2; results file of run 2; the four window shots and the two game-side pictures of run 2.
evidence label: EXECUTED for the page path (run 2, log work/unreal_logs/test_t008_town_talks_test_20261225T230312Z.log; results and pictures in work/unreal_logs/shots/test_t008_town_talks_test_20261225T230312Z/). STATIC for the code paths not run (rumour, greeting, ambush, Wait, robbery). Not tested: QA tests.

## 1. What was built (code, in Source/DelveDeeperTest/, written once)

- `DDWatchers.h/.cpp`: morning helper block. `NoteMorning` runs in AssessOne and JudgeOne for each watcher whose band changed. It picks the deed that moved the score most on the matching side (up or down), counts only deeds with the right sign and the deed's `Per`/`MaxPerNight` limits, and takes a line from `watcher_lines.json` under `morning_after`, with `{deed}` filled from the phrase table (`deed_phrases`) and capitalised at sentence start. A line with `{deed}` is used only when a deed exists on that side; otherwise a line without `{deed}` is used, or nothing. `MorningLines()` returns up to three lines, largest move first. `ShopkeeperGreeting(Hero)` picks the greeting by the shopkeeper's stage (`shopkeeper.greeting_by_stage`) and fills `{hero}`; any other placeholder left over gives no greeting. `GMorning` is cleared at the start of each AssessAll. It is a transient global, not saved (see ISSUES).
- Hobb: `ReadHobbLines` now reads `watcher_lines.json` → `hobb_teague.hobb_bands` (the set the game already reads; `hobb_lines.json` is no longer read). Neutral rumours stay vague (the existing code keeps Neutral to the vague tier). `hobb_teague.rumours_by_stage` is left alone.
- `DDMenuShop.cpp` (shared file, small Edits only): include; shopkeeper greeting in BuildShop; `AddTownTalks(Box, Day)` (title `Day %d - The town talks`; the lines, or "Nothing you did was noticed." when there are none); `MorningKey` (E, Enter or Escape closes the page via `UDDMenu::Get(World)->Close()`); BuildInn shows the page after a successful rest (the Yes button stays on the page and the Continue button closes it); BuildRest shows it after a successful rest, with the Key hook on DDMenuPages::Rest.
- Build: `orchestration/unreal_build.sh` run 2 (build_20261225T215628Z.log): EXIT=0, "Target is up to date", 0 actions. Note: build 1 (build_20261225T215423Z.log) failed in DDChest files owned by another agent; build 2 is the one that passed. Because it was "up to date", the log does not show a fresh compile of my own edits. The DLL was newer than my last game-code edit. (STATIC.)

## 2. Test run (EXECUTED)

Script: `DelveDeeperTest/Tests/t008_town_talks_test.py` (written by me outside the brief's named paths; see ISSUES). Run 2: wrapper EXIT=0, editor closed normally. Results file: work/unreal_logs/shots/test_t008_town_talks_test_20261225T230312Z/t008_town_talks_test_results.txt (23 rows, all PASS except the robbery INFO row).

Night 1, after Hobb's coin (rest in town):
- row 5 coin given: gold 20 -> 19 PASS
- row 7 inn page open PASS; row 8 rested day 1 -> 2 PASS; row 9 still open at 35 s PASS; row 11 closes on E PASS
- picture: window shot shot_18-04-07.png shows "Day 2 - The town talks / Nothing you did was noticed. / [Continue]". Game-side picture Saved/Screenshots/T008/town_talks_coin.png shows no page (the game-side capture does not draw Slate; see ISSUES).
- Judge log (LogDDJudge, 23:03:45): hobb 45 -> 49, mood still neutral, "gave:coin x1 +3, greeted:hobb x1 +1"; god_good 45 -> 47; no band change for any watcher, so no line.

Night 2, after the first blow on a bandit (rest in town):
- row 13 down to the dungeon PASS; row 14 bandit found PASS; row 15 first blow PASS: "Ada hits bandit for 2" (DDEVENT hit, hp 13)
- row 16/17 back in town PASS; row 18 inn page PASS; row 20 rested day 2 -> 3 PASS; row 21 still open at 35 s PASS; row 23 closes on E PASS
- picture: window shot shot_18-05-08.png shows "Day 3 - The town talks / Nothing you did was noticed. / [Continue]".
- Judge log (23:04:45): "bandits 30 -> 24 (STAND-IN: attacked:bandit x1 -6; move -6)", mood cool, still threatening; no band change, no line.
- The attack deed is recorded (the reason text shows attacked:bandit). The hook is DDSceneCreature.cpp:112-118, which fires once per bandit on the first blow.

Pictures in the run folder: shot_18-04-07.png (night 1 page, viewed) and shot_18-05-08.png (night 2 page, viewed) are the two I checked by eye. shot_18-03-37.png and shot_18-04-38.png are in the folder but I have NOT viewed them, so I make no claim about what they show. Also editor.log and the results file.

## 3. Done-means check (brief, section "What counts as done")

| Item | Result | Evidence |
|---|---|---|
| Rest once after giving Hobb coins: page comes up | PASS | row 8; shot_18-04-07.png |
| ...with fitting words | NOT MET: the fallback "Nothing you did was noticed." shows, because neither deed moved a watcher's band | judge log 23:03:45 and 23:04:45 |
| Rest once after robbing one of the crew | NOT RUN: no robbed:bandit hook in the code. Only attacked:bandit exists (DDSceneCreature.cpp). No robbery mechanic was invented. | row 12 INFO |
| Page closes with E, Enter or Esc | PASS for E (rows 11, 23); Enter and Esc NOT RUN | rows 11, 23 |
| One picture of each | PARTLY: window shots of both pages (shot_18-04-07, shot_18-05-08). The game-side pictures do not show the page. | shots folder |
| Builds, EXIT=0 | PASS (build 2, up to date) | build_20261225T215628Z.log |

## 4. Not run (listed, not claimed)

- Robbery of a crew member (no hook exists).
- Enter and Esc closing the page (only E was tested).
- Shopkeeper greeting by stage (the shop page was not opened in the test). Code STATIC only.
- Hobb's rumour by stage from hobb_bands (the rumour page was not opened). Code STATIC only.
- Gods' lines (no god line ever passed the band gate in these runs).
- Ambushed rest: the page is NOT shown after an ambush (BuildRest's Yes path closes the menu and calls DDAmbush::Begin). Not built; see ISSUES.
- Wait-after-death page: not built; see ISSUES.
- A night with several deeds, the three-line cap, and the bandit boss standing source (OPEN in watchers.json).

## 5. The open question: why both nights show "Nothing you did was noticed."

The page shows a watcher's line only when its band changes. That follows screens.md 2.3 ("Show only watchers whose demeanor changed"). With the stand-in judge, a single coin moves Hobb 45 -> 49 (still neutral). A single attack moves the bandits 30 -> 24 (still threatening). So with the current rules neither first deed reaches a band, and the page says nothing about it.

The brief reads "If nobody changed" more loosely, and the done-means asks for fitting words after a coin and after a robbery. These two readings conflict. I did not change the gate: it is a design rule. Options for the Producer and the Systems Designer:
(a) keep the band gate and accept the fallback for small deeds (then the test has to use bigger deeds or more nights);
(b) show a line for any watcher whose score moved (the screens text would change);
(c) keep the gate, and change the deed points or band edges so a single deed crosses a band (a balance change, for the Systems Designer).
The Systems Designer owns the choice between these; the user decides scope.

## 6. Review

No second reviewer read this code in this run. The brief asked for a look "by everyone who needs to look"; the review is limited to my own reading and the editor run. FACT-FINDERS requested below for the band-gate question.

## 7. Files

- Code: Source/DelveDeeperTest/DDWatchers.h, DDWatchers.cpp, DDMenuShop.cpp (project; no copy in work/T008/code/, as the temp note asks).
- Test: DelveDeeperTest/Tests/t008_town_talks_test.py (project; outside the brief's named paths).
- Data: `watcher_lines.json` copy in the project's Data folder (checked by line count 660 and `{deed}` count 40 against the crew copy; NOT byte-verified, see ISSUES).
- Pictures: work/unreal_logs/shots/test_t008_town_talks_test_20261225T230312Z/shot_18-04-07.png and shot_18-05-08.png; game side: DelveDeeperTest/Saved/Screenshots/T008/town_talks_coin.png and town_talks_bandit.png.
- Logs: work/unreal_logs/test_t008_town_talks_test_20261225T230312Z.log; editor log copy in the shots folder; build_20261225T215628Z.log.
- Ledger: agent_design/tests/run_ledger.csv, label prefix T008 (187 rows; not checked row by row in this report).

## 8. ISSUES

- Producer and Systems Designer: the band gate question in section 5 (blocks the "fitting words" done-means).
- Producer: the robbery mechanic has no code path (only attacked:bandit). Robbery cannot be tested until a designed mechanic and a hook exist. Owner: Systems Designer and Producer.
- Hobb: neutral "useful" rumour line names direction and distance; the brief says neutral is vague only. Enforced by code (Neutral stays vague tier); the line in the data is unchanged. Owner: Narrative Designer, to fix the line or confirm.
- Hobb: watchers.json `line_keys.rumour_by_band` points to `hobb_teague.rumours_by_stage`; the brief says use hobb_bands. Brief followed; the meta entry is stale. Owner: Systems Designer.
- Neutral-band open rule: meta note says "A band move that lands on neutral has no line of its own", the brief says "if a change ends on a stage with no line, say nothing". Code says nothing. Owner: Systems Designer.
- Source change: ReadHobbLines previously read hobb_lines.json; now reads watcher_lines.json (hobb_teague.hobb_bands). The T007 file is no longer read.
- Byte copy of watcher_lines.json to the project Data folder NOT verified byte for byte: bash cannot reach /mnt/c outside the crew folder. Checked by line count and `{deed}` count only. Owner: Producer or the user (a permitted copy with a checksum).
- Ambushed-rest page: not shown (BuildRest Yes path closes and calls DDAmbush::Begin). Owner: Software Engineer (next job) with the AI Integration or the rest owner.
- Wait-after-death page: not built. Owner: Software Engineer (next job).
- Transient morning record: GMorning is a global, not saved and not per character; a reload loses it. Owner: Software Engineer (saving).
- Game-side captures do not draw Slate menus; the page is seen only in the window shots. Owner: QA / test tooling.
- Enter and Esc closing not tested. Owner: QA.
- Bandit boss standing source OPEN in watchers.json. Owner: Systems Designer.
- Reward rarity TBD. Owner: Systems Designer.
- Hurting townsfolk deed is not in the code. Owner: Systems Designer.
- Allied shopkeeper greeting uses {item} and {price}; skipped by the code (line not used). Owner: Narrative Designer.
- Friendly rumour direction and distance wait on the seer (TryUsefulRumour stub returns false). Owner: Software Engineer (seer).
- DDWatchersAll.cpp exists in the project and was not read by me (excluded from the unity build). Owner: whoever owns it.
- ui.inn.wake and rest.wake words are no longer shown by these pages (still in words.json). Owner: UI/UX.
- DDMenuShop.cpp edits were refused several times with "modified since read" (shared file, possibly another agent). Re-read before each Edit, one at a time. Cosmetic: indentation of comments near :587 is inconsistent.
- Build 1 failed in DDChest files owned by another agent; build 2 passed. DDChest.h is another agent's file; not edited by me.
- Stray screenshot manual_town_talks_check_17-00-30.png sits in another agent's run folder (test_storeroom_puzzle_test_20261225T215917Z); saved by my unreal_shot call, refused "editor window is not open" (EXIT=3). Owner: whoever owns that run; I did not delete it.
- Test script `Tests/t008_town_talks_test.py` written by me outside the brief's named paths. Owner: Producer to accept or move.
- The editor queue is shared: run 2 waited about 12 minutes behind other agents' tests. Not a defect; noted for pacing.
- Run 1 night-2 hero died in the bandit fight (replaced by the first-blow strike in run 2). Run 2 hero survived (hp 13).

FACT-FINDERS: Systems Analyst - The town-talks page shows "Nothing you did was noticed." after a single coin (Hobb 45 -> 49, neutral) and after a single bandit attack (30 -> 24, threatening), because the page shows lines only when a watcher's band changes (screens.md 2.3). The brief's done-means asks for fitting words after those deeds. Please say whether the band gate is right, or whether a score move should show a line, and what the points or band edges should be. Judge log: work/unreal_logs/shots/test_t008_town_talks_test_20261225T230312Z/editor.log lines 2436 and 7395.

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-night.md; Source/DelveDeeperTest/DDWatchers.h; Source/DelveDeeperTest/DDWatchers.cpp; Source/DelveDeeperTest/DDMenuShop.cpp; DelveDeeperTest/Tests/t008_town_talks_test.py; work/unreal_logs/test_t008_town_talks_test_20261225T230312Z.log; work/unreal_logs/shots/test_t008_town_talks_test_20261225T230312Z/ (results, editor.log, shot_18-04-07.png, shot_18-05-08.png)
ISSUES: see section 8 (owners named per item). Top items: band-gate decision (Producer and Systems Designer); robbery has no mechanic or hook (Systems Designer and Producer); ambush and Wait pages not built (Software Engineer, next job); byte copy not verified (Producer).
FACT-FINDERS: Systems Analyst - The town-talks page shows "Nothing you did was noticed." after a single coin (Hobb 45 -> 49, neutral) and after a single bandit attack (30 -> 24, threatening), because the page shows lines only when a watcher's band changes (screens.md 2.3). The brief's done-means asks for fitting words after those deeds. Please say whether the band gate is right, or whether any score move should show a line, and what the points or band edges should be. Evidence: work/unreal_logs/shots/test_t008_town_talks_test_20261225T230312Z/editor.log lines 2436 and 7395.
