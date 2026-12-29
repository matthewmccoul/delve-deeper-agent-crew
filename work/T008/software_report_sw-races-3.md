version: 1.1 (complete report, replaces the 17:55 Dec 25 partial)
task: T008
piece: races (Job 2 of 3, label T008-sw-races-3)
author role: development-software-engineer
status: needs-revision (the four creation-page pictures are not valid yet; see Open items)
inputs read: work/T008/briefs/T008-sw-races-3.md; work/T008/software_report_sw-races.md; work/T008/software_report_sw-races-2.md; work/T008/packets/stopped_jobs_dec25.md; project Source/DelveDeeperTest (DDRules.h/.cpp, DDGameStore_Play.cpp, DDGameStore.cpp, DDMenuCreate.cpp, DDCreatePreview.cpp, DDBodies.cpp); Plugins/DelveDeeperContent/Content/Data/rules.json, looks.json; Tests/t008_races_hero_test.py; test results and window screenshot of run 2; temporary notes for T008.
evidence labels: STATIC (code and data inspection), EXECUTED (build and two editor test runs, logs below). Nothing here is QA-tested.

## 1. Goal and what this job covers
Brief goal: a new hero can be any of the four races (Human, Elf, Dwarf, Yeti).
- DDRules reads the race table (starting-number range and the most each stat can reach). STATIC: `FDDRace` (DDRules.h ~118), `FindRace` (1225), `Race` (1237; unknown id falls back to human numbers and classes), `RaceTakesClass` (1253), `PointBuyLegal(Stats, RaceId, Spent)` (1259-1274).
- looks.json and the creation preview use the chosen race's body. STATIC: `DDCreatePreview.cpp` (55-58, 154, 187) and `DDBodies.cpp` (35-40) route through `FDDRules::BodyFolder`. Race bodies: body_dwarf `/Game/T008/dwarf`, body_elf `/Game/T008/elf`, body_yeti `/Game/T008/yeti`.
- New-hero page (`DDMenuCreate.cpp`): Elf, Dwarf and Yeti are unlocked. STATIC: race row Fixed buttons Human/Elf/Dwarf/Yeti (440-453), `SetRace` (409-437) sets the body, `FitStatsToRace`, `FitLooks`, classes filtered by `RaceTakesClass` (579-596), one "good at" line via `Rules().Race(F->Race).GoodAt`. No "Not finished yet" text remains in Source.
- Race kept through save and load. STATIC: save writes `race` (DDGameStore.cpp ~494), load reads it (~550). EXECUTED in run 2 (see section 4).
- One hero of each race, save, load, check. EXECUTED (section 4).
- One picture of the creation page per race. NOT DONE VALIDLY (section 5).
- Build EXIT=0. EXECUTED (section 4).

## 2. Changes made in this job
1. Data only: `Plugins/DelveDeeperContent/Content/Data/looks.json`. The race body entries (own ids body_dwarf, body_elf, body_yeti) had `files` keys named `dwarf`, `elf`, `yeti`. `FDDRules::LookFits(LookId, Body)` (DDRules.cpp 1305-1309) checks `Look->FileBodies.Contains(Body)` with the body id, so every face, hair, beard and clothes part was refused on a race body. Effect: `NewCharacter` returned None for Elf, Dwarf and Yeti (run 1). Fix: three Edits with replace_all: `"dwarf": "dwarf/` to `"body_dwarf": "dwarf/`; `"elf": "elf/` to `"body_elf": "elf/`; `"yeti": "yeti/` to `"body_yeti": "yeti/`. Verified by Grep: no bare race keys remain; the face, hair, beard and clothes entries (lines ~44-159) now use the body ids.
   ROOT CAUSE, must be carried forward: the importer `work/T008/assets/races/build_races.py` (Curator's script, not edited by me) writes the bare race keys. A re-run reverts this fix. See ISSUES (a).
2. No source (.h/.cpp) file was changed in this job. The last source edits are from earlier jobs and were covered by the build below.
3. The test `Tests/t008_races_hero_test.py` was NOT changed in this job. Its picture step is open (section 5).

## 3. Review (STATIC)
- rules.json `stats.races` (PROPOSAL values from talk_rules.json lines 211-217; the brief's pointer to talk-rules.md section 9 is wrong): human 6/15/18, classes warrior/thief/mage; elf 5/14/18, thief/mage; dwarf 7/15/18, warrior/thief; yeti 8/16/18, warrior/thief. Each has a good_at line. Resistances (elf sleep and charm, dwarf trap damage -25%, yeti cold damage -25%) are PROPOSAL and inert in code.
- Test heroes and point-buy: human 14/9/9/9/9/9 (23 points spent), elf 8/14/8/8/8/8 (24), dwarf 14/9/9/9/9/9 (17), yeti 14/9/9/9/9/9 (11). All within StartMin..StartMax and at or under CreationPoints 27 by the PointBuyLegal formula.
- `NewCharacter` (DDGameStore_Play.cpp 144-193) takes race as its seventh parameter (header DDGameStore.h ~104); line 186 falls back to human for an unknown race.
- Older tests `Tests/t007_*.py` and some t008 tests call `new_character` with six arguments (no race). They are refused now and need a race argument. Not fixed here (ISSUES (g)).

## 4. Build and EXECUTED runs
| Step | Command | Result | Log |
|---|---|---|---|
| Build | orchestration/unreal_build.sh (background) | Target up to date, 0 actions, Result: Succeeded, EXIT=0 | work/unreal_logs/build_20261226T115427Z.log |
| Test run 1 | orchestration/unreal_test.sh t008_races_hero_test.py | EXIT=0. Human hero made; elf, dwarf, yeti new_character returned None (cause: section 2) | work/unreal_logs/test_t008_races_hero_test_20261226T115925Z.log |
| Test run 2 | orchestration/unreal_test.sh t008_races_hero_test.py (after the looks.json fix) | EXIT=0. new_character PASS x4 (Ayla c1 warrior human; Fen c2 thief elf; Brokk c3 warrior dwarf; Ushi c4 warrior yeti; game 20261226-070823-5CAC52). race_made PASS x4. save_game 1 PASS (debug_save True). load_game 1 PASS (Loaded debug_1). race_loaded PASS x4. END PASS, 26 rows. | work/unreal_logs/test_t008_races_hero_test_20261226T120737Z.log; results work/unreal_logs/shots/test_t008_races_hero_test_20261226T120737Z/t008_races_hero_test_results.txt |

Build note: the DLL `Binaries/Win64/UnrealEditor-DelveDeeperTest.dll` exists (Glob confirmed). No source changed in this job, so the build from 11:54 AM still covers the source.
Editor log (run 2): one warning, not ours: `LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00.` It was also in run 1.
Bounds warning (cosmetic, not fixed): `rigged bounds n/a ('SkeletalMesh' object has no attribute 'get_bounding_box')`.

## 5. Creation-page pictures: NOT VALID YET
- The test's `open_page` reported PASS but `UDDMenu.open` returned None, and the per-race pictures (`Saved/Screenshots/T008/creation_human|elf|dwarf|yeti.png`, plus creation_page_filled.png) show the town, not the creation page. I Read creation_elf.png: town buildings, mountains, lamp post, "Day 1 0 gold". creation_dwarf.png and creation_yeti.png were not viewed this session. Treat all four as invalid until re-taken.
- The window screenshot `work/unreal_logs/shots/test_t008_races_hero_test_20261226T120737Z/shot_07-08-10.png` DOES show the creation page: "Create a character", Name, Race row with Human greyed and Elf, Dwarf, Yeti, the good-at line (truncated on screen: "No special gift. Warrior, Thief or..."), Gender, Face "1 of 3", Hair "1 of 4", Clothes, Class list with Needs lines, Points left 27, STR to CHA at 6 each. Human was the selected race in that frame. This is the only valid creation-page picture so far, and it covers the human race only.
- Likely cause (not confirmed): the page is not open, or it closed, when `take_picture` ran. `open_page` waits 1.2 s; the screenshot path was not checked against the open page. Mend to try: wait longer after open and after each click, and check the page is open before each picture; or take the picture with the window shot tool (`orchestration/unreal_shot.sh`) while the run is open. This is a test-script mend (mine), not yet done, and not yet re-run.
- Not verified: that the elf, dwarf and yeti bodies appear on the creation page (the preview) and that the classes offered change per race. The code path is STATIC only.

## 6. Results table (against the brief)
| Requirement | Evidence | Status |
|---|---|---|
| DDRules reads race table | STATIC + run 2 | built |
| looks.json and preview use race body | STATIC; looks.json fixed; run 2 heroes made | built (preview picture not valid) |
| Elf, Dwarf, Yeti unlocked on creation page | STATIC; window shot shows the buttons | built; race change not verified on a picture |
| Race changes body, range, classes, good-at line | STATIC | built; not verified on pictures |
| Race kept through save and load | EXECUTED run 2 (race_loaded PASS x4) | built |
| One hero of each race, save, load, check | EXECUTED run 2 | built |
| One picture of creation page per race | NOT VALID (section 5) | open |
| Build EXIT=0 | EXECUTED build log | built |

## 7. NOT RUN
- A new editor run after the picture step is mended (not done; the one-editor rule and the budget left no room in this run).
- Viewing creation_dwarf.png and creation_yeti.png.
- Checking the elf, dwarf and yeti bodies on the creation page at the right size.
- Older t007 and t008 tests with six-argument `new_character` calls.
- Any play or QA test. Nothing here is tested; QA tests.

## 8. Ledger
Rows to look at in `agent_design/tests/run_ledger.csv` with label prefix T008-sw-races-3: the two EXECUTED test runs and the build. I did not write ledger rows in this report.

## 9. ISSUES (owner)
(a) Curator: `work/T008/assets/races/build_races.py` writes bare race keys (dwarf, elf, yeti) into looks.json `files`. It must write body ids (body_dwarf, body_elf, body_yeti), or a re-run reverts the fix in section 2.
(b) Producer or Curator, decision needed: the Elf coat `clothes_2.glb` source is MISSING. The project keeps the old Elf coat at /Game/T008/elf/clothes_2/.
(c) Systems Designer or Curator, PROPOSAL needed: race eye heights have no source.
(d) Systems Designer: race resistances and good-at lines are PROPOSAL, not approved; resistances are inert in code.
(e) Software Engineer (later job): every race part has its own skeleton; none share the body skeleton (0 of 30). Question for the Producer whether that matters.
(f) Software Engineer: bounds `get_bounding_box` warning, cosmetic.
(g) Software Engineer or Producer: six-argument `new_character` calls in older `Tests/t007_*.py` and t008 tests now need a race argument.
(h) Producer: the Job 0 brief pointer to `talk-rules.md` section 9 is wrong; the source is `talk_rules.json` lines 211-217.
(i) Not ours: TSR 16-bit VALU driver warning in the editor log.
(j) Software Engineer (next run): the creation-page picture step (section 5). Mend and re-run, then view all four pictures.
(k) Producer: the new_character test requires DDGameStore.cpp lines 461-480 (default body by gender, not race-aware). Not changed; believed to be a default path, not the creation path; unverified.

FACT-FINDERS: Systems Analyst - why did UDDMenu.open report None and the per-race pictures show the town while the window shot shows the creation page? Needed to fix the picture step without another blind run.
FACT-FINDERS: Curator (research team for eye heights) - a source for race eye heights, and the Elf coat decision (b), are needed before the races can be called complete.

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-races-3.md; Plugins/DelveDeeperContent/Content/Data/looks.json (data fix); Tests/t008_races_hero_test.py (unchanged, picture step open); work/unreal_logs/build_20261226T115427Z.log; work/unreal_logs/test_t008_races_hero_test_20261226T115925Z.log; work/unreal_logs/test_t008_races_hero_test_20261226T120737Z.log; work/unreal_logs/shots/test_t008_races_hero_test_20261226T120737Z/t008_races_hero_test_results.txt; work/unreal_logs/shots/test_t008_races_hero_test_20261226T120737Z/shot_07-08-10.png; Saved/Screenshots/T008/creation_{human,elf,dwarf,yeti}.png (invalid: town, not the creation page)
ISSUES: items (a) to (k) above; picture step (j) is open with the Software Engineer for the next run.
