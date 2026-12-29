version: 0.3 (final for this brief; the one EXECUTED run is in)
task: T008
piece: classes (leveling test for two classes)
author role: development-software-engineer
status: built (test compiles and runs; 3 checks FAIL, all from one game defect; see Findings)
inputs read: work/T008/briefs/T008-sw-xp-button-2.md; work/T008/analysis (not re-read this stretch); Tests/dd_second_class.py; Tests/dd_moves.py; Source/DelveDeeperTest/DDGameStore_Play.cpp; DDGameStore_World.cpp (InnRest, lines 474-502); DDRules.cpp; DDMenuPack.cpp:211-221; DDGameTypes.h; DDGameStore.h; rules.json; spells.json; GDD 02 (Systems, Resources, Progression; Character Creation and Advancement) and 04 (Saving and loading, Constraints); temp notes for T008.
evidence label: EXECUTED for the run (log and results below); STATIC for the computed values, formulas and the InnRest cause; the picture review is EXECUTED (Read of the PNGs).

## What was written
- Test: `Tests/dd_leveling_two_class.py` in the game project (`DelveDeeperTest/Tests/`). Written once, no copy in work/T008/code/. 331 lines, over the 250-line-per-Write limit of the T008 rules. It was written in one piece and not split; see ISSUES.
- Route: new game (seed 7004) as Pip, human female, neutral, warrior (Str 12, Dex 12, Con 9, Int 9, Wis 9, Cha 9). Take Thief by the Character page button. Refuse Mage (Int 12 needed) and a second Warrior. Then four rounds: W1 (warrior to L2), T1 (thief to L2), W2 (warrior to L3), W3 (warrior to L4). Each round: SetSelectedClass; the DEV button pressed once (XP to the earning class, the click route); a second press before the rest, which must add nothing; inn rest (`m.rest_at_inn`); checks.
- Results file: `Saved/Screenshots/T008/dd_leveling_two_class_results.txt` (51 rows plus END). Each row gives each class's XP and level, combined XP, selected class, game HP and mana against the highest computed max, computed melee and spell bonus, computed may-wear lists, spells against expected, skill points.

## Build
- Build run 1: `orchestration/unreal_build.sh` (ID bq52el9x5), log `work/unreal_logs/build_20261227T091318Z.log`. 23/23 steps, Result: Succeeded, EXIT=0.
- Build run 2: a second `unreal_build.sh` (ID bnpi81igh) was started while run 1 was still going. That was my error: the rule is one editor command at a time. Log `work/unreal_logs/build_20261227T091523Z.log` reports "Target is up to date", Succeeded, EXIT=0. No harm to the build, but the rule was broken.
- DLL present: `Binaries/Win64/UnrealEditor-DelveDeeperTest.dll` (Glob).

## Test run (EXECUTED, one run only)
- Command: `orchestration/unreal_test.sh dd_leveling_two_class.py`. Log: `work/unreal_logs/test_dd_leveling_two_class_20261227T092225Z.log`. Results: `Saved/Screenshots/T008/dd_leveling_two_class_results.txt`.
- Route for the DEV button: click. The click changed XP on the first press in all three rounds; the store fallback was not used.
- Pictures: `Saved/Screenshots/T008/t008_leveling_page_open.png` and `t008_leveling_two_class_final.png`. The run folder `work/unreal_logs/shots/test_dd_leveling_two_class_20261227T092225Z/` holds one PNG by Glob (shot_04-22-52.png); an earlier note of 4 files was wrong.

### Table (key steps; full rows in the results file)
Warrior = W, Thief = T. "HP/Mana" = game value after the step / highest computed max. "SP" = skill points.

| Row | Step | W level, XP | T level, XP | Combined | HP game / highest | Mana game / highest | SP | Result |
|---|---|---|---|---|---|---|---|---|
| 2 | start, warrior only | L1, 0 | - | 0 | 13 / 13 | 4 / 4 | 0 | PASS |
| 5-6 | Take Thief (click) | L1, 0 | L1, 0 | 0 | 13 / 13 | 4 / 4 | 0 | PASS |
| 7 | refuse Mage (Int 12) | - | - | - | - | - | - | PASS (AddClass False) |
| 8 | refuse second Warrior | - | - | - | - | - | - | PASS (classes 2 -> 2) |
| 11-13 | W1 XP press; second press | L1, 0 -> 499 (stays 499) | L1, 0 | 499 | 13 / 13 | 4 / 4 | 0 | PASS (cap 499; level unchanged before rest) |
| 14-16 | W1 rest | L2, 499 | L1, 0 | 499 | 13 / 19 | 4 / 5 | 1 | level PASS, SP PASS |
| 17 | W1 HP and mana highest | | | | 13 / 19 | 4 / 5 | | **FAIL** |
| 21-23 | T1 XP press; second press | L2, 499 | L1, 0 -> 499 (stays 499) | 998 | 13 / 19 | 4 / 5 | 1 | PASS |
| 24-26 | T1 rest | L2, 499 | L2, 499 | 998 | 19 / 19 | 5 / 5 | 2 | level PASS, SP PASS |
| 27 | T1 HP and mana highest | | | | 19 / 19 | 5 / 5 | | PASS |
| 31-33 | W2 XP press; second press | L2, 499 -> 1099 (stays 1099) | L2, 499 | 1598 | 19 / 19 | 5 / 5 | 2 | PASS |
| 34-36 | W2 rest | L3, 1099 | L2, 499 | 1598 | 19 / 25 | 5 / 6 | 3 | level PASS, SP PASS (melee highest 1 at W L3) |
| 37 | W2 HP and mana highest | | | | 19 / 25 | 5 / 6 | | **FAIL** |
| 41-43 | W3 XP press; second press | L3, 1099 -> 1999 (stays 1999) | L2, 499 | 2498 | 19 / 25 | 5 / 6 | 3 | PASS |
| 44-46 | W3 rest | L4, 1999 | L2, 499 | 2498 | 25 / 31 | 6 / 7 | 4 | level PASS, SP PASS |
| 47 | W3 HP and mana highest | | | | 25 / 31 | 6 / 7 | | **FAIL** |
| 49 | end state | L4, 1999 | L2, 499 | 2498 | 25 / 31 | 6 / 7 | 4 | PASS |

Other rows (all PASS): spells held as expected at every step (warrior: spell_mend; after Thief: spell_mend and spell_unlock; no spell changes at these levels). Only the chosen class moved at each rest. No level moved before a rest. The second press never added XP.

### What passed
- XP stops at one point below the second level's threshold: W1 499 (cap for L2), T1 499, W2 1099 (cap for L3), W3 1999 (cap for L4). A second press at the cap added nothing.
- Level comes only after the inn rest, and only to the chosen class. Each rest moved exactly one class.
- Skill points: one per level gained; the total after the four rests is 4, which equals the levels gained (W L4 = 3 gained, T L2 = 1 gained).
- Each class keeps its own XP; combined XP is the sum of the two (end: 1999 + 499 = 2498).
- Refusals: Mage refused for Int 9; second Warrior refused.
- Melee bonus appears at warrior L3 (rules.json melee_bonus), as the table predicts.
- The game's HP and mana after each rest are below the sum of the two classes' maxima (W1: 13 vs 28; W2: 19 vs 38; W3: 25 vs 44; T1: 19 vs 32). So the "not the sum" half holds in all cases.

### What failed (FAIL rows 17, 37, 47)
- After each warrior level-up rest, the game's HP and mana are the maximum from BEFORE the level-up, not the new highest maximum. W1: HP 13 (new max 19), mana 4 (new max 5). W2: HP 19 (new max 25), mana 5 (new max 6). W3: HP 25 (new max 31), mana 6 (new max 7). The next rest corrects it, so HP is always one level-step behind.
- Cause (STATIC): `DDGameStore_World.cpp:489-492` (InnRest) sets HitPoints = MaxHpOf and Mana = MaxManaOf, then calls ApplyPendingLevels. The heal uses the old maximum. The comment at line 488 says "full hit points and mana (inn.heal "full")", so the code's own intent is a full heal, which this order does not deliver.
- Visible in the final picture: the HUD reads "HP 25 / 31" and "Mana 6 / 7" right after the rest, i.e., the player is short of max with no damage taken.
- GDD wording: a successful rest "restores fatigue and 10 + Constitution HP, up to maximum HP; grants pending levels". The GDD does not say "full" heal; the code comment does. The GDD's "10 + Con" rule differs from the code's "full". Which rule is meant is not decided here (see ISSUES).
- My test check expects the highest maximum after the rest. That follows the code comment's "full" intent. If the rule is changed to "10 + Con", the expected value in rows 17, 37, 47 changes and the test must be updated.

### Pictures (EXECUTED, Read)
- `t008_leveling_page_open.png`: the Character page at the start (Pip, Warrior 1, Level 1, XP 0/150, Skill points 0, the DEV button, Take Thief, Take Mage greyed). HUD: HP 13/13, Mana 4/4, Day 1, 20 gold. Matches rows 2-6. Size is readable.
- `t008_leveling_two_class_final.png`: NOT the end state. The Character panel still shows the start state (Warrior 1, Level 1, XP 0/150, "Take Thief" still offered, XP all classes 0). The HUD in the same picture shows "Lv 4 Warrior", HP 25/31, Mana 6/7, Day 5, 20 gold, which matches row 48. So the page's panel did not refresh before the picture, or the picture was taken from an earlier page state. I do not know which; the panel does not show the thief or level 4. Not counted as evidence of the thief or level 4 on the page. Owner: UI/test. Possible game defect (the page does not rebuild after a store change) or a test capture issue: to check in a later brief, not fixed here.
- The test's pass/fail rests on the store values (EXECUTED rows), not on the picture.

## Not run / not tested (NOT RUN)
- Watcher stat bonus (DDWatchers::StatBonusFor, in StatModOf): NOT read or checked. My earlier stub said it "is noted when nonzero"; that was wrong, the test does not note it. No assessment runs in this test, so the bonus should be zero; unverified.
- Proficiency highest-vs-sum: not testable with these two classes. The thief's lists are a subset of the warrior's, so the union equals the warrior's list whenever the warrior is held.
- Spell bonus highest-vs-sum: not testable. Spell bonus is 0 for warrior and thief at every level. A mage (Int 12) would be needed.
- Mage spell learning at level 2+ (spell_mend, spell_unlock learned by class): not exercised; no mage.
- No UFUNCTION exposes max HP, max mana, melee bonus, spell bonus or proficiency. Those values are COMPUTED in the test from rules.json with the game's formulas (STATIC), not read from the game. Only the game's HP and mana (after the inn rest) are read.
- DDGameStore::ProficientInAnyClass is C++ only; wear lists are computed, not read.
- The two-press check at the cap confirms the cap by the DEV button only; XP from fights, negotiation, search and traps were not tested.
- The game's HP and mana after a level-up are checked only after the inn rest; a partial heal (10 + Con) is not tested.
- No playthrough; no QA. This is not a QA verification.

## Editor log
- The test run printed the log warnings: only the environmental D3D12 line ("TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00"). Not from this code. I did not run `editor_log.py` again separately.

## Findings for the Producer (game side, not fixed here)
1. InnRest heals to the pre-level-up maximum (see above). Owner: development team (Software Engineer or the Systems Designer for the rule). Two decisions are needed: (a) heal to the new maximum (the code's own "full" intent) or (b) "10 + Con" as the GDD text says. Then fix the order. I did not change game code (brief: test only).
2. The Character page did not show the end state in the final picture. Owner: UI/test.

## ISSUES (open items and owners)
1. Inn rest heals before the level-up, so HP and mana sit one level behind after each level-up (rows 17, 37, 47). Owner: development team (Software Engineer; the Systems Designer for which heal rule). Needs a decision: "full" (the code comment) or "10 + Con" (GDD text). Not fixed here.
2. The final Character-page picture shows the start state while the HUD shows level 4. Owner: UI/test. Needs a check in a later brief (the page may not refresh, or the capture was early).
3. `Tests/dd_leveling_two_class.py` is 331 lines, over the 250-line limit for one Write. It was written in one piece; it should be split (e.g., helpers into a second module) in a later pass. Owner: development (me, in a later brief, if the Producer wants it).
4. The second `unreal_build.sh` was started while the first was still running (my error). Disclosed above.
5. Proficiency max-vs-sum and spell-bonus max-vs-sum are untestable with warrior and thief; a mage or a UFUNCTION exposing max HP, max mana, bonuses and proficiency is needed. Owner: Producer to decide the next test.
6. The watcher stat bonus is not checked (the earlier stub was wrong to say it was noted).

FACT-FINDERS: Systems Analyst - The inn rest heals HP and mana to the maximum from before a level-up (InnRest in DDGameStore_World.cpp, lines 489-492, applies pending levels after the heal). The code comment says "full", the GDD says "10 + Constitution HP up to maximum HP". Which rule is intended decides the fix, and the test's expected values depend on it. Please advise on the rule and the order.
