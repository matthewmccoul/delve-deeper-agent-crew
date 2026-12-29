version: 1
task: T008
author role: development-software-engineer (piece: fights; run label T008-sw-flee)
status: built (compile and link only; not run in the editor)
inputs read: work/T008/briefs/T008-sw-flee.md; work/T008/design/flee-rules.md (part 2); demo_done_list.md (row 2, Fleeing); DDDemoCharacter.h/.cpp; DDSceneCreature.h/.cpp; DDGameStore_Play.cpp; temp notes for T008 (gdd-first, lead-team-decides, t008-one-editor, t008-write-once, t008-side-by-side, t008-small-jobs, t008-test-scripts, t008-debug-readout)
evidence label: STATIC (code inspection, Grep) and EXECUTED build only (compile and link logs below). No editor run. Nothing here is tested.

# What was built (flee-rules part 2)

Code is in the project, `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/`, as the temp note t008-write-once requires.

- **X key.** `DDDemoCharacter.h/.cpp`: `FleeAction` (MakeAction, Boolean), mapped to `EKeys::X`, bound with `ETriggerEvent::Started` to `ADDDemoCharacter::FleeKey`. X was free before.
- **`FleeKey()`** (DDDemoCharacter.cpp, about line 614). X does nothing unless a page is not open and a fight is on (`bFightOn`). Rules as written in flee-rules section 2:
  - If `CanAct()` is false (hero down; stun and paralysis are not built yet), log "You cannot move to flee!" and return. No free attacks, no XP, the fight goes on.
  - Otherwise each hunting creature (`IsHunting()`) makes one attack through `UDDGameStore::ResolveMonsterAttack(CharId, MonsterId, Damage, false)`. Blocking does not apply (flee.free_attack_blockable = false). Attacks run until the hero is down.
  - If the blows kill the hero, the death flow runs (through `ResolveMonsterAttack`) and nothing else happens: no XP, no summary, no ignore.
  - Otherwise every valid hunter gets `FleeHome(10 s)`: the fight ends at once, and each creature goes to Return ignoring the hero for 10 s (flee.ignore_after_s). Then `AwardEvent(CharId, "flee")` (rules.json xp_events.flee = 5, capped by AddXp), once per successful flee. Then the summary line "You flee! N free attack(s): H hit(s), D damage." and "The fight is over."
- **`CanAct()`** (DDDemoCharacter.cpp, about line 700): `!HeroDown()`.
- **Ignore window** (DDSceneCreature.h/.cpp): `FleeHome(float)` sets `bAlerted = false`, `IgnoreLeft`, and calls `StartReturn()`. In Tick, `IgnoreLeft` counts down. While it is above 0, the wandering branch's sight roll is off (`SeesPlayer(...) && IgnoreLeft <= 0`). `TakeBlow` clears `IgnoreLeft`, so a blow on one of them restarts the fight at once.

# Build evidence (logs in work/unreal_logs/)

- `build_20261227T075525Z.log` (bm1ipfzhf, my build): FAILED, EXIT=6. One error, `DDDemoCharacter.cpp(496,56): C2248 'UDDGameStore::ActiveCharacter': cannot access private member`. That line is in the fatigue lane's block (UpdateFight, `// T008 fatigue`), not mine. The fatigue lane has since changed it to `UDDGameStore::Get(...)` and `AddActiveFatigue`. I did not edit that line.
- `build_20261227T075901Z.log` (bbkxntd4h, my second build, see the mistake below): Result: Succeeded, EXIT=0. 25 actions. Compiled DDDemoCharacter.cpp (contains the flee code) and linked UnrealEditor-DelveDeeperTest.dll. No error lines. This is the evidence that the flee code compiles and links. It is a build, not a run.
- `build_20261227T080116Z.log` (another lane's build, not started by me): Result: Succeeded, 203.81 s. No error lines. Started after my edits were in place.

# Mistake (must be read)

I started a second `orchestration/unreal_build.sh` (bbkxntd4h, labelled "Placeholder check (should not run)") while the first (bm1ipfzhf) was still running. That broke the build-once rule. My attempt to stop it was denied for approval, so both ran to the end. Both logs are above. No second build has been started by me since.

# NOT RUN

- No editor test (`orchestration/unreal_test.sh`). Reason: `Tests/dd_moves.py` does not exercise fleeing, a flee test script would be new work outside this brief, and I did not want to open a second editor while another lane's build was running (t008-one-editor). Nothing has been run in the game.
- No in-game check of X during a fight, of the free-attack damage, of the 10 s ignore, or of the XP award. These are STATIC only.
- No HUD "X: Flee" (not in the brief).
- Stun and paralysis cannot be tested: no affliction exists in DDGameStore_World.cpp. The `CanAct()` check is in place.

# Open items and design questions (PROPOSAL, for the team)

- Flee constants (10 s, key X) are local to the code with a comment that they mirror flee-rules part 2. `rules.json` has `xp_events.flee = 5` but no `flee` object (ignore_after_s, free_attack_blockable). The DDRules parser was not read or changed. Owner: Systems Designer and the Software Engineer (rules wiring).
- Log strings are hardcoded, not in words.json. Owner: Narrative Designer, if the wording is to be kept.
- Free-attack reach: the current build uses any distance (no reach check), which is the literal GDD reading. The alternative is 1.5 x reach. Team decision open (lead-team-decides note).
- A calm talk (`StopForTalk`, bTalkStopped) does not end the fight (carried from the hold report, part 1).
- Talk is refused while a creature is hunting (DDTalker.cpp:192, :437). That conflicts with flee-rules section 1 (hold) and needs a team decision.

# ISSUES

- Owner: the team (Systems Designer, with the Software Engineer) for free-attack reach, rules.json flee keys, and the talk refusal conflict above.
- Owner: the Producer, to record the duplicate-build mistake in the run ledger.
- The fatigue lane's line 496 compile error was theirs. It is fixed by that lane; nothing for me to do.

FACT-FINDERS: research - Does the GDD or any approved spec say whether a free attack on a fleeing adventurer is limited by reach (for example 1.5 x weapon or monster reach), or applies at any distance? It matters because the current build uses any distance, and the answer changes whether monsters that are far away still strike on a flee.
FACT-FINDERS: Critical Thinking Pipeline - Should a calm talk (StopForTalk) end a fight, and should talk be refused while a creature is hunting (DDTalker.cpp:192, :437)? These conflict with flee-rules section 1 and change how the fight, flee and talk systems fit together.

STATUS: built
OUTPUTS: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDDemoCharacter.h; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDDemoCharacter.cpp; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDSceneCreature.h; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDSceneCreature.cpp; /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/software_report_sw-flee.md; logs: work/unreal_logs/build_20261227T075901Z.log (compile and link, EXECUTED build), work/unreal_logs/build_20261227T075525Z.log (failed, fatigue lane's line)
ISSUES: rules.json flee keys not wired (Systems Designer / Software Engineer); HUD "X: Flee" not built (team); free-attack reach is a team decision; calm talk does not end a fight and talk is refused while hunting (team, DDTalker.cpp:192, :437); no editor run (NOT RUN); duplicate build started by me (reported above, Producer to record)
