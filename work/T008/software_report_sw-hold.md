version: 1
task: T008
piece: fights (sw-hold, part 1 of work/T008/design/flee-rules.md)
author role: development-software-engineer
status: built (compiles); not tested
inputs read: work/T008/briefs/T008-sw-hold.md; work/T008/design/flee-rules.md (section 1); demo_done_list.md (rows 1 and 15); temp notes gdd-first, lead-team-decides, t008-debug-readout; game source DDDemoCharacter.h/.cpp, DDSceneCreature.h, DDCombat.cpp, DDSpell.cpp, DDTalker.cpp (read only), words.json
evidence label: STATIC (code reading), EXECUTED (build only; logs cited). No gameplay test was run.

# T008 sw-hold: software report

## What was built

Rule source: flee-rules.md section 1. Done-list rows 1 ("Holding your place in a fight") and 15 (""hit" as well as "miss" over a target").

| Change | File | What it does |
|---|---|---|
| `SendHome()`, `ReachCm()` added (public, after `StartAmbush`) | Source/DelveDeeperTest/DDSceneCreature.h (~lines 69-70) | Fail-safe can send a hunting creature home and read its melee reach. |
| `InFight()`, `UpdateFight(float)`, `bFightOn`, `NoReachSec` (private) | Source/DelveDeeperTest/DDDemoCharacter.h (lines ~84-88) | Fight state and fail-safe timer. |
| `InFight()` | DDDemoCharacter.cpp (~457-468) | True while any creature `IsHunting()`. |
| `UpdateFight()` | DDDemoCharacter.cpp (~470-523) | Starts the fight on first hunting creature, logs "A fight! You stand your ground."; ends it when none is hunting or hero is down, logs "The fight is over."; 15 s no-reach fail-safe (Dist2D within `ReachCm()`) sends every hunting creature home. |
| Tick hook | DDDemoCharacter.cpp (~700) | `UpdateFight(DeltaSeconds)` after `Super::Tick`. |
| Jump blocked in fight | DDDemoCharacter.cpp (~209) | Jump lambda does nothing while `bFightOn`. |
| Movement blocked in fight | DDDemoCharacter.cpp (~242, `Move()`) | `if (!NoPageOpen() || bFightOn) return;`. WASD does nothing. `Look()` unchanged, so mouse look works. Swing, block, spells, hotbar and flee keys are not touched. |
| "hit" over a target (melee) | DDCombat.cpp (~462-468) | Second `DDCombat::ShowText` at `Place + (0,0,30)` with "hit", kColorHit. Miss already showed "miss". |
| "hit" over a target (spell bolt) | DDSpell.cpp (~291-297) | "hit" at `At + (0,0,30)`, colour TealLight for frost else HitWhite. Spell miss already showed "miss". |
| Rest refusal text | Plugins/DelveDeeperContent/Content/Data/words.json (line 175) | `rest.hunted` text changed to "Not while you are fighting." to match the design. The existing rest check is used; logic not changed. |

Not changed: talk, negotiate, flee (part 2, sw-flee), block, spells, hotbar.

## Build evidence (EXECUTED)

- `work/unreal_logs/build_20261227T074012Z.log`: 35-action compile including DDSceneCreature.cpp and DDSpell.cpp. Result: Succeeded, 193 s. No warning or error lines.
- `work/unreal_logs/build_20261227T074326Z.log`: incremental build (DDAmbush, DDCombat, DDDemoCharacter, DDDemoHUD, DDMenu) and link of UnrealEditor-DelveDeeperTest.dll. Result: Succeeded, 45.6 s. DDDemoHUD, DDMenu and DDAmbush were not mine; they were recompiled in the same tree (another lane's edits, not reviewed by me).
- `work/unreal_logs/build_20261227T074419Z.log`, `074416Z`, `074419Z`: "Target is up to date", 0 actions, Succeeded. The DLL is current with all sources at that point.

## Static review (STATIC)

- Includes present: DDChest.h, DDSceneCreature.h, Engine/World.h, EngineUtils.h.
- `Say` and `ShowText` signatures match their calls.
- `bFrost` and `World` are in scope at the DDSpell.cpp edit.
- Fail-safe uses `Dist2D`, the same measure as DDSceneCreature's melee check (lines ~663, 699, 718).
- The fight ends when `IsHunting()` goes false, which happens when a creature goes home (`StartReturn`) or dies.

## NOT RUN

- No gameplay test of the hold: that WASD and jump are blocked, that mouse look, swing, block, spells and hotbar still work, that rest is refused with the new text, that the start and end log lines appear, and that the 15 s fail-safe sends creatures home.
- No editor run and no screenshot by me. No test script for these rules exists in Tests/ (the other lane's `t008_fights_crawler_test.py` covers fights, not these rules, and I did not run it).
- The "hit" floating text has not been seen on screen.

## Findings and open items

1. **Talk is refused during a fight (conflict with design).** DDTalker.cpp line 192 (`Me->IsHunting()` gives no prompt) and line 437-438 (`"It is already coming for you."`). flee-rules section 1 says talk and negotiate still work during a fight. Not changed: outside the brief's file list. Owner: talk/negotiate piece or the team.
2. **Calm-by-talk end rule has no code path.** DDTalker.cpp line 482 calls `Me->StopForTalk()`, which sets `bTalkStopped` (DDSceneCreature.h line ~185) but does not change `State`, so `IsHunting()` stays true and the fight does not end on a calming talk. The team should decide whether a calm talk ends the fight. Owner: team (design).
3. **Fight-start sources are assumed, not verified.** The rule assumes sight rolls, boss at hostile, hero strikes and rest ambushes all route through `Notice`. Not checked in this piece. Needs test.
4. **"hit" layout.** The text sits +30 cm above the number's place. The team may want a different layout.
5. **Log lines are literals** in DDDemoCharacter.cpp, not in words.json. Move them if the team wants text in data.
6. **Part 2 (fleeing, sw-flee)** not built here.
7. **Other lanes' edits** in DDAmbush.cpp, DDDemoHUD.cpp and DDMenu.cpp were recompiled in build 074326Z; not reviewed by me.

## Ledger

Look at `agent_design/tests/run_ledger.csv`, rows with label prefix `T008` (sw-hold builds 074012Z, 074326Z, 074419Z).

FACT-FINDERS: development-systems-analyst - Talk is refused while a creature is hunting (DDTalker.cpp:192, :437), but flee-rules section 1 says talk and negotiate work during a fight. Which is the rule, and who changes the talk gate?

FACT-FINDERS: development-systems-analyst - A calm-by-talk (liked gift, bTalkStopped) does not end the fight because IsHunting() stays true. Should a calm talk end the fight, and if so, which state should it set?

STATUS: built
OUTPUTS: work/T008/software_report_sw-hold.md; game source edits listed above under /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/ (DDSceneCreature.h, DDDemoCharacter.h, DDDemoCharacter.cpp, DDCombat.cpp, DDSpell.cpp, Plugins/DelveDeeperContent/Content/Data/words.json)
ISSUES: (1) talk refused during fight vs design - owner Producer/team, FACT-FINDERS above; (2) calm-by-talk does not end fight - owner team, FACT-FINDERS above; (3) fight-start sources unverified and no gameplay test - owner QA Tester; (4) "hit" layout and log-line placement - owner UI/UX designer; (5) other lanes' DDAmbush/DDDemoHUD/DDMenu edits unreviewed - owner Producer.
