version: 1.0
task: T008
piece: classes (sw-xp-button-3: rest order, miss chance by best class, Character page refresh, second hero)
author role: development-software-engineer
status: built (not QA-tested; QA marks testing)
inputs read: work/T008/briefs/T008-sw-xp-button-3.md; work/T008/software_report_sw-xp-button-2.md; producer_talk.md ("Entry: a leveling test for the second class", Dec 27 03:53; the inn rule "a simple working inn mechanic that restores you fully"); temp notes for T008 (gdd-first, lead-team-decides, t008-debug-readout); DDGameStore_World.cpp; DDGameStore_Play.cpp; DDGameStore.h; DDMenu.h/.cpp; DDMenuPack.cpp; Tests/dd_moves.py; Tests/dd_leveling_two_class.py; Tests/dd_second_hero_two_class.py; rules.json; words.json.
evidence labels: rest order EXECUTED; second hero EXECUTED; Character page refresh cause and fix STATIC, with EXECUTED picture evidence; miss chance STATIC only; build EXECUTED (compile).

## Summary
All four parts of the brief are done in the project `DelveDeeperTest`. The build succeeds. Both tests were run in the real editor window and their result files report all rows PASS. The Character page now refreshes while it is open, and it shows the best held class for the miss chance. Nothing in this report is QA testing.

## 1. Rest order (EXECUTED)
Code (STATIC, compiled), `Source/DelveDeeperTest/DDGameStore_World.cpp`:
- `UDDGameStore::InnRest` (~488-493): `ApplyPendingLevels` runs first, then HitPoints and Mana are set to the new maximums (full, the lead's rule, unchanged). Fatigue is cleared as before.
- `UDDGameStore::DungeonRest`, safe branch only (~525-530): `ApplyPendingLevels` first, then HitPoints = min(new max, HP + 10 + Con), Mana = new max. The ambush branch is unchanged (no levels, no heal).

Run: `dd_leveling_two_class.py`, wrapper `work/unreal_logs/test_dd_leveling_two_class_20261227T095101Z.log` (EXIT=0), shots `work/unreal_logs/shots/test_dd_leveling_two_class_20261227T095101Z/`, results `Saved/Screenshots/T008/dd_leveling_two_class_results.txt` (52 rows, 51 PASS rows, END PASS).
- The three rows that failed in sw-xp-button-2 (warrior rests at L1 to L2, L2 to L3, L3 to L4) now pass: HP 19 / mana 5, HP 25 / mana 6, HP 31 / mana 7, each equal to the new maximum.
- XP caps held: 499, 1099, 1999. A second XP press at the cap stayed put.
- Only the chosen class gained XP.
- HP and mana are the highest class value, not a sum.
- End state: warrior L4 at 1999 XP, thief L2 at 499 XP, combined 2498.

## 2. Second hero: warrior and mage (EXECUTED)
Test: `Tests/dd_second_hero_two_class.py` (my new test, ~290 lines). Character "Mira", human, Str 12 and Int 12 (others 9). Run `bi43wuhp6`, wrapper `work/unreal_logs/test_dd_second_hero_two_class_20261227T095208Z.log` (EXIT=0), shots `work/unreal_logs/shots/test_dd_second_hero_two_class_20261227T095208Z/` (5 files, including editor.log), results `Saved/Screenshots/T008/dd_second_hero_two_class_results.txt` (67 rows, all PASS, END PASS).

Key values:
- Start warrior L1: HP 13, mana 4. Warrior W1 rest at the cap (499 XP): warrior L2, HP 19, mana 5.
- Take the mage (L1: HP 9, mana 13 computed). After mage M1 (mage L2), the GDD example reads HP 19 = warrior's 19 (mage 12) and mana 17 = mage's 17 (warrior 5). This is row 23, PASS.
- M2: mage L3, HP 19, mana 21.
- M3: mage L4, HP 19, mana 25. The mage's HP is 18 here, below the warrior's 19, so the warrior's HP counts.
- M4: mage L5, HP 21, mana 29. The mage now has more HP than the warrior (19), and the game shows 21 (row 48, PASS).
- M5: mage L6, HP 24, mana 33.
- M6: mage L7, HP 27, mana 37. Mage XP 6999 at the cap 6999, held.
- End: warrior L2 at 499 XP, mage L7 at 6999 XP, combined 7498. HP 27 and mana 37 come from the mage, not summed.
- The warrior stayed at L2 throughout. Every cap press held.

Earlier mistake in my test (fixed before the run): the mage L7 expected values were the L8 values. Corrected against rules.json (mage L7 HP 28 / mana 36; with -1 Con and +1 Int modifiers the game gives HP 27 / mana 37). Corrected in the docstring, the end label and the end-state check.

## 3. Character page refresh (cause STATIC, fix STATIC, picture EXECUTED)
Cause: the Character page is a snapshot built in `UDDMenu::Open()` and rebuilt only by the menu's own handlers. `UDDMenu` never bound the store's `OnChanged`, so a level or XP change left the page stale (it showed Warrior 1, XP 0, while the HUD said Lv 4).

Fix (STATIC, compiled):
- `DDMenu.h`: forward declaration `class UDDGameStore;`; private `BindStoreChanged(UWorld*)`, `UnbindStoreChanged()`, `UFUNCTION() HandleStoreChanged()`; member `TWeakObjectPtr<UDDGameStore> BoundStore`.
- `DDMenu.cpp`: `Open()` binds after `MenuWorld = World;`; `Close()` unbinds before the pause restore. `HandleStoreChanged()` calls `Rebuild()` only when the menu is open and on the character page.
- The Pack and Spells pages are not rebuilt on store change (deliberate; known limit).

Evidence (EXECUTED): the page was opened at level 1 and kept open for the whole second-hero run. `t008_second_hero_page_open.png` shows "Warrior 1, XP 0 / 150, XP all classes 0, HP 13/13, Mana 4/4". `t008_second_hero_two_class_final.png` shows the same open page updated: "Mira, Human, female, Neutral, Mage 7; Level 7; XP 6999 / 7000; XP all classes 7498; Warrior, level 2, 499 XP; Mage, level 7, 6999 XP", with HUD "Mira Lv 7 Mage, HP 27/27, Mana 37/37, Day 8". The leveling picture `t008_leveling_two_class_final.png` shows the same: "Pip ... Warrior 4; XP 1999/2000; XP all classes 2498; Warrior, level 4, 1999 XP; Thief, level 2, 499 XP", HUD "Pip Lv 4 Warrior HP 31/31, Mana 7/7".

## 4. Miss chance uses the best held class (STATIC, compiled)
- `DDGameStore_Play.cpp`: a new `BestMeleeHitPct(Character, TargetDexMod, TargetArmour, OutAttackMod)` holds the fight's best-class loop: the maximum over held classes, each at its own level and attack stat (`MeleeStatR2`, else weapon stat); with no class held it uses the weapon stat at level 1. `ResolvePlayerSwing` now calls it; the old inline loop is removed.
- `DDGameStore.h`: `int32 MeleeMissPctOf(const FDDCharacter&) const` (public), which calls `BestMeleeHitPct` with no DEX bonus and no armour (a fixed reference target).
- `DDMenuPack.cpp` (~283): the Character page uses `XpStore->MeleeMissPctOf(Ch)` instead of the selected class only.
- NOT RUN: no picture or log shows the miss number on screen. The miss row was not in the frame of the pictures I read, so this is STATIC only. The reference target (no DEX, no armour) may differ from the number the page showed before; the Producer should decide whether the page should show a fixed reference or the current target.

## 5. Build (EXECUTED: compile)
- Build `beyt5benm` (earlier, after my edits): exit 6, caused by another agent's `DDGameStore.cpp(951)` (`MorningSnapshot` not a member of `DDWatchers`). Not my file. Per the shared-build rule I waited and rebuilt.
- Build `bul721dm7` via `orchestration/unreal_build.sh`: EXIT=0, "Result: Succeeded", "Target is up to date". Log `work/unreal_logs/build_20261227T100634Z.log`. "Up to date" means the binary matches the current sources, including my edits (last C++ edit was before build 093505Z, which also succeeded).

## 6. Editor log (EXECUTED; read)
- Warning, not mine: `LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00`.
- NEW, not mine (found during review), a real game bug: `LogTemp: Warning: DDRules: missing word 'spell_frost.name' shown as 'Name'` and the same for `spell_unlock.name`.
  - Cause: `DDGameStore_Play.cpp:724` builds the key `"<spell id>.name"` without the `spells.` section. `words.json` stores spell entries under the top-level `"spells"` section (lines 25-30). `DDDemoHUD.cpp:145-149` uses the section prefix correctly.
  - Player-facing effect: the message reads "You have learned Name. The words came to you as if you always knew them." (seen in `t008_second_hero_*` picture background).
  - Not fixed by me (outside this brief, shared file). The fix is a one-line key prefix at line 724 (or a words.json layout change). Owner to be routed by the Producer.

## Final gap table (this piece)
| Item | Status | Evidence |
|---|---|---|
| Inn: full HP and mana at new maximums (levels first) | built | EXECUTED (leveling run, 51 rows PASS) |
| Safe dungeon rest: 10 + Con HP up to new max, full mana | built | EXECUTED (leveling run, rows PASS) |
| Ambush rest: unchanged | built | STATIC only (no ambush row in this run) |
| XP caps per class (499, 1099, 1999) | built | EXECUTED |
| Warrior and mage second hero (Str 12, Int 12) | built | EXECUTED (second-hero run, 67 rows PASS) |
| GDD example: warrior HP, mage mana, then mage past warrior | built | EXECUTED (rows 23, 48 PASS) |
| Character page refresh while open | built | EXECUTED (two pictures, same open page) |
| Character page miss chance uses best class | built | STATIC (compiled); number not seen on screen |

## NOT RUN
- The miss-chance number on screen (no picture or row).
- Ambush-rest path after the rest-order change (not in either run).
- QA-level play check of the whole flow. `dd_second_hero_two_class.py` is my own test and is not QA-marked.
- Ledger row: none yet for label `T008-sw-xp-button-3` in `agent_design/tests/run_ledger.csv` (only `T008-sw-xp-button` and `-2` exist). Look for it under the T008 prefix after the wrapper writes it.

## Known limits
- Pack and Spells pages are not rebuilt on store change (deliberate; they rebuild from the menu's own buttons).
- After a store-driven rebuild, keyboard focus goes to the nav tab, because `Choice()` in `DDMenuPack.cpp` (~106-113) draws its buttons directly and bypasses `UDDMenu::Btn` (no ReturnFocusKey). Keyboard focus only.
- The red "Diagnostics" toolbar button on the Character page in the leveling picture was not examined in detail (probably the same editor warnings).

## Files
- Code (edited): `DDGameStore_World.cpp`, `DDGameStore_Play.cpp`, `DDGameStore.h`, `DDMenu.h`, `DDMenu.cpp`, `DDMenuPack.cpp` (all in `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/`).
- Test (new): `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/dd_second_hero_two_class.py`.
- Results: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/dd_leveling_two_class_results.txt`, `.../dd_second_hero_two_class_results.txt`.
- Pictures: `.../Saved/Screenshots/T008/t008_second_hero_page_open.png`, `t008_second_hero_two_class_final.png`, `t008_leveling_two_class_final.png`.
- Logs: `work/unreal_logs/build_20261227T100634Z.log`, `work/unreal_logs/test_dd_leveling_two_class_20261227T095101Z.log`, `work/unreal_logs/test_dd_second_hero_two_class_20261227T095208Z.log`, shots under `work/unreal_logs/shots/test_dd_leveling_two_class_20261227T095101Z/` and `.../test_dd_second_hero_two_class_20261227T095208Z/`, editor log copies in those folders.

## Open ISSUES (owners)
- `DDGameStore_Play.cpp:724` spell words key missing the `spells.` prefix; player sees "You have learned Name." Owner: Producer to route to the Software Engineer for a one-line fix (outside this brief).
- Miss-chance reference target (fixed no-DEX, no-armour target vs. the current monster): a design question. Owner: Producer and the team (`work/T008/design/`).
- Pack and Spells pages not refreshed on store change; keyboard focus after rebuild goes to the nav tab. Owner: Producer to decide whether these become a job.
- Red Diagnostics indicator on the Character page: not examined. Owner: Software Engineer, next pass.
