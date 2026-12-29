version: 1.0
task: T008
piece: day (fallen hero)
author role: development-software-engineer (Process B, Haiku 5.5)
status: blocked (requirement 3 and the chest picture not reached; requirement 1 verified in the run)
inputs read: work/T008/briefs/T008-sw-fallen.md; work/T008/sw_switch_report.md; Source/DelveDeeperTest/DDGameStore_World.cpp (AdvanceDay ~165-195, ChooseWait 231-247, ChooseSwitch 249-270, BringBodyHome 272-290, ReviveCharacter 292-370); DDBodies.cpp 180-200; Saved/Screenshots/T008/t008_fallen_test_results.txt; Saved/Screenshots/T008/death_page.png (viewed); editor log (python3 -I orchestration/editor_log.py)
evidence label: STATIC (code reads), EXECUTED (one editor run, log and results below)

## What changed (code, all in the project Source folder, written once each)
- `DDGameStore.h` (shared): `bool ActiveHeroIsDown() const;` (T008 day). Kept.
- `DDGameStore_Play.cpp` (shared): `ActiveHeroIsDown()` returns true when the active character has `bDead`. Kept.
- `DDDemoCharacter.h`: `bool HeroDown() const;`.
- `DDDemoCharacter.cpp`:
  - Jump bound through a lambda that checks `HeroDown()`.
  - `NoPageOpen()` returns false first when the active hero is down, which blocks Move, Look, Swing, Block, Search, Pack and play keys.
  - `Interact()`, `CycleAction()`, `AltInteract()`, `MagicInteract()` return early when down.
  - Tick focus loop does not run for a down hero, so no prompt shows.
- No change to DDMenuShop.cpp, DDChest.cpp, DDTraps.cpp, DDTalker.cpp or words.json. The T007 probe at DDMenuShop.cpp ~598 is left in place.

## Build
- Attempt 1: EXIT=6, errors in other engineers' files (DDChest.cpp, DDTraps.cpp). Log: work/unreal_logs/build_20261225T140051Z.log. Not mine.
- Attempt 2: Result Succeeded, EXIT=0. Log: work/unreal_logs/build_20261225T141035Z.log. My changes compile (EXECUTED build log). Nothing edited since.

## Test run (EXECUTED)
Script: Tests/t008_fallen_test.py, run by orchestration/unreal_test.sh (background task bn2k8nfd4, exit 0). Results: Saved/Screenshots/T008/t008_fallen_test_results.txt (11 rows, ended at the first FAIL).
- start_hero PASS (Brann, warrior); read_hero PASS (hp 13, day 1, TOWN, 20 gold); go_down PASS (DUNGEON).
- Monster kills hero PASS: hp=0 after 5.0 s, bDead=True. So requirement "a monster kills the hero" holds; monsters stop attacking a dead hero (STATIC: DDSceneCreature.cpp ActiveHeroIsDead).
- Death page picture PASS (taken): Saved/Screenshots/T008/death_page.png. Viewed. See findings below.
- E at chest while dead PASS: chest DDChest_0 pack 1 -> 1. The opened flag did not read (None), so this check rests on the pack count only.
- Click "Wait" PASS: day 1 -> 11 (Wait advanced the day; the Content Browser cover did not block this click in this run).
- "Hero active after Wait" FAIL: hp=0, bDead=True, place=DUNGEON, day=11. Script stopped here. Walk-on, go_down, chest_03 open and the look-down picture were NOT run.

## Findings
1. Death page picture (death_page.png, taken 2.6 s after death): the screen is almost black. Only the HUD and a small crosshair show. The text "The dark takes you. Choose: wait for someone to find you, or take up another character." is visible. The Wait, Switch, Continue and New character buttons are NOT visible in the picture. So the page's buttons are not drawn in this shot, even though the Wait click later advanced the day. Not resolved: could be the fade timing, a widget not yet shown, or the picture being taken before the page's buttons appear. Needs a second picture at a later time and a look at the widget.
2. Requirement 3 cannot pass as the brief reads it, and this is a rules question, not a code bug I can fix alone:
   - ChooseWait keeps the dead hero as the active character (bDead stays true). The body is brought home on its ReturnDay (AdvanceDay, DDGameStore_World.cpp 176-183; here day 11). BringBodyHome only moves the body to the healer in town; it does not revive the hero.
   - Revival is ReviveCharacter (DDGameStore_World.cpp 292-370): the body must be at the healer (Home), the fee is paid (ReviveFeeGold), and only then bDead is set to false. The GDD says the same: "The same healer revives a returned body for gold."
   - So after Wait the hero is still dead and in the dungeon, with no way to walk to town. With HeroDown in place, the player is stuck unless Switch is chosen. Whether that is the intended design (the GDD says the healer revives) or whether Wait should also bring the hero home is not stated in the GDD. I have not changed the rule.
   - The brief expects "after Wait or Switch, everything works again for the hero then in play" and "heal the hero before each step". Healing does not clear bDead (heal_character sets hit points only), so the test cannot reach the chest step with the current rule.
3. Chest opened flag: the Python property names "opened" and "b_opened" did not resolve (read None). The E-at-chest check is pack-only. Need the real name (DDChest.h bOpened, line 44) before the open-chest check counts.
4. Editor log (this run): 3 items, none from my code: LogD3D12RHI warning (TSR 16-bit VALU; NVIDIA driver older than 610.00); two LogTemp DDEVENT "minimap footprints overlap" warnings at 5,2 (foreman_office, puzzle_clue_site) and 6,4 (smelter_hall, puzzle_controls_site). These may be new in this run; not mine.
5. The 1/8th walls are a test setting only. The hero is inside the dungeon, so the walls are treated as full height for rules and no view over them is judged.

## NOT RUN
- Walk-on after Wait (blocked by finding 2).
- go_down after Wait; chest_03 open with the hero healed before each step.
- Picture of the open chest from two metres, looking down (chest_03_open.png).
- Second death page picture with buttons visible.
- Requirement 2 timing: the death page is set to open at 2.1 s (DDBodies.cpp, DeathMenuSeconds, STATIC); the test measured no open time.
- Any check of Switch after death (sw-switch is a separate blocked report).

## Open ISSUES
- Producer and the human lead (rule owner): after Wait, should the dead hero (a) stay dead in the dungeon until the body is paid for at the healer, which the current code does and which leaves the player stuck, (b) be brought home and revived at once or on the body's return, or (c) something else? This changes game rules; it is the lead's call.
- Death page buttons are not visible in death_page.png (finding 1): owner Software Engineer, after the rule call.
- chest bOpened Python name: owner Software Engineer (own work, next run).
- Content Browser cover on mouse clicks: still open from sw-switch (owner Software Engineer / lead, test setting).
- Minimap footprint overlap warnings (two DDEVENT warnings): owner World Designer.

FACT-FINDERS: Systems Analyst - After a hero dies and Wait is chosen, the code keeps the hero dead in the dungeon until the body is brought to the healer and paid for (GDD: "the same healer revives a returned body for gold"). The brief asks that everything work for the hero after Wait. Which is right, and does the GDD settle where a Waited hero goes? Needed before the walk-on and chest steps can run.

FACT-FINDERS: Critical Thinking Pipeline - Check the Wait path for a stuck player: a dead hero in the dungeon with no walking, and the death page's buttons missing from a picture taken at 2.6 s. Which questions have we not asked (for example, what happens to a hero who never reaches the healer)?

## Ledger rows to look at
agent_design/tests/run_ledger.csv, prefix T008 (the sw-fallen run).

STATUS: blocked
OUTPUTS: work/T008/software_report.md; Saved/Screenshots/T008/death_page.png; Saved/Screenshots/T008/t008_fallen_test_results.txt; Tests/t008_fallen_test.py; Source/DelveDeeperTest/DDDemoCharacter.cpp and .h; DDGameStore.h and DDGameStore_Play.cpp (shared, small edits)
ISSUES: see Open ISSUES above (rule call from the lead; death-page buttons; chest flag name; Content Browser cover; minimap warnings). Two FACT-FINDERS lines are in this report.
