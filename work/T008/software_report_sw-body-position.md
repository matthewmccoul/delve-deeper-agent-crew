version: 1
task: T008
piece: whole-game (sw-body-position)
author role: development-software-engineer
status: built (build EXECUTED EXIT=0; behaviour test EXECUTED 9/9 PASS; not seen working until QA tests it)
inputs read: work/T008/briefs/T008-sw-body-position.md; work/T008/fact_finding/analyst-failure-05.1-analyst.md; DDGameStore_Play.cpp (DamageCharacter); DDGameStore_World.cpp (ApplyDeath); DDGameStore.h (OnHurt, MoveCharacter, GetCurrentGame); DDGameTypes.h (FDDCharacter, FDDBody, FDDGame.Bodies); DDDemoGameMode.h/.cpp (SaveHeroPlace); Tests/dd_moves.py; Tests/dd_traps_test.py; temp notes for T008
evidence label: STATIC (code reading), EXECUTED (build and the one behaviour test run, logs below).

## 1. The fault (STATIC)

The hero's Position is written only on arrival, leaving a level, quitting and a trip. Nothing writes it at the moment of death. `DDGameStore::ApplyDeath` (DDGameStore_World.cpp ~124-126) copies the stale Place, SpotId and Position from the character record into the new body, so the body lies at the last saved place, which is the doorway the hero came in by.

## 2. What changed (the whole piece)

Two source files in `DelveDeeperTest/Source/DelveDeeperTest/`, written once each, by small edits:

- `DDDemoGameMode.h`: new `UFUNCTION() void HandleHurt(FString CharacterId, int32 Amount);` in the private section, beside `SaveHeroPlace`.
- `DDDemoGameMode.cpp`:
  - BeginPlay: `UDDGameStore::Get(GetWorld())->OnHurt.AddUniqueDynamic(this, &ADDDemoGameMode::HandleHurt);` before the T006 arrival timer.
  - EndPlay: matching `OnHurt.RemoveDynamic(...)`.
  - `HandleHurt`: runs when a hurt is broadcast. `DamageCharacter` broadcasts OnHurt after it has set HitPoints, and before `ApplyDeath`. So on the death blow the hero is still in the level and their record has HitPoints 0 and bDead false. The handler returns unless the hurt is to the active hero, the record is alive in the store (not bDead), HitPoints is 0 or less, and there is a pawn. It then calls `MoveCharacter` with the pawn's current place, SpotId, the pawn location less 100 cm (the same foot position `SaveHeroPlace` uses), and the controller yaw. `ApplyDeath` then copies that Position into the body, and its `MarkChanged(true)` saves both at once. No AutosaveNow is called here on purpose.

Every game rule is unchanged: the death path, Wait and Switch, the body records, gold and gear staying with the body, and the death message all run as before.

## 3. Design choice and the alternatives rejected

- Chosen: a game-mode listener on the store's existing OnHurt delegate, gated on the active hero. No header change in the shared store (`DDGameStore.h` is shared and was left alone).
- Rejected: (b) a mirror in `DDCombat.cpp` `HandleHurt` (its owner and ordering were not verified, and it is a different piece); (c) a new store delegate (changes the shared header); (d) fixing the body up in OnDied (the body has already been placed in the level by then).

## 4. Evidence

- BUILD (EXECUTED): `orchestration/unreal_build.sh`, run alone, in background. Log `work/unreal_logs/build_20261227T055033Z.log`. It compiled `DDDemoGameMode.cpp` (step 1/8), linked `UnrealEditor-DelveDeeperTest.dll` (step 6/8) and printed "Result: Succeeded", EXIT=0. The log has no "error" or "warning C" lines. This was a real compile, not "Target is up to date".
- SYMBOL CHECK (STATIC): `FDDHurtSignature(FString, int32)` matches `HandleHurt`; `GetActiveCharacterId`, `GetCharacter`, `HasGame`, `MoveCharacter`, `GetCurrentGame` (BlueprintPure), `FDDCharacter.HitPoints`, `bDead` and `FDDGame.Bodies` (UPROPERTY) exist with the names the code uses.
- BEHAVIOUR TEST: `Tests/dd_body_position_test.py` (new file; warrior started by `m.start_hero`, down through the doorway, moved 400 cm, healed, killed by `DamageCharacter` 999; checks that the body's position is within 5 cm of the fall point, more than 200 cm from the doorway, and that its place reads Dungeon). Launched once with `orchestration/unreal_test.sh dd_body_position_test.py` (background, id b21hruhpk). Rows go to `Saved/Screenshots/T008/dd_body_position_test_results.txt`. RESULT: 9 of 9 rows PASS (EXECUTED) in run 055215Z and again in the accidental run 055304Z (log `work/unreal_logs/test_dd_body_position_test_20261227T055304Z.log`; the results file holds the 055304Z rows now). Start hero (warrior Brann, placed by ApplyActiveCharacter); go down to the dungeon through the doorway; hero moved 400 cm from the doorway; healed to 13 HP; DamageCharacter 999 took HP to 0; body place DUNGEON; body at x=6000 y=0, the fall point (0.0 cm off); body 400.0 cm from the arrival doorway; END PASS. Log `work/unreal_logs/test_dd_body_position_test_20261227T055215Z.log`; run copies (results, editor log, window log, one picture) in `work/unreal_logs/shots/test_dd_body_position_test_20261227T055215Z/`. Editor log for this run: three warnings, none from this change (a TSR driver warning and two existing DDEVENT minimap footprint overlap warnings at 5,2 and 6,4).

## 5. Open items

- The test result is in (section 4): 9 of 9 PASS. That shows the body placed at the fall point in this one scripted death. It is not a QA pass; QA tests it in Unreal.
- MISTAKE, NEEDS THE PRODUCER: while waiting on the first run, I invoked `orchestration/unreal_test.sh dd_body_position_test.py` three more times by accident (background ids bulgwnw8j, bhl0lzu9v and btot28ynt). Each invocation waits on the turn ticket in `work/unreal_logs/turn_tickets/`; the folder had four tickets at 05:xx UTC. Once b21hruhpk ends, each queued copy will open the editor and run the same test again, one after another, and rewrite the results file. I could not stop them: the process list needs approval, and I have no PID. The Producer or the lead should cancel the waiting copies (and close any editor they open that I did not mean to start). I did not run anything else in the editor.
- NOT BUILT OR RUN: death through the real combat path (the test kills by DamageCharacter, which is the same call the combat code uses, but a fight is not run); Wait and Switch after the body is placed; a reload of a saved body position; the body prompt and the carry home.
- Not traced (the analyst's ISSUES, unchanged): dropped piles filed under "adventurers_hall" at a stale position (`Play.cpp` ~816/831; DDLoot "this place" set); `DDLoot`, `DDMenuPack.cpp` ~554 and `DDServiceTown.cpp` HealBodies were not read; SpotId from `NodeIdAt` (`DDDemoDirector.cpp` ~679) is not set, so the body's room-level SpotId is still the hero's last spot.
- Design question for the Producer, not decided by me: the analyst read the GDD as requiring that a body lies where the hero fell. This piece does that. Whether any other place rule applies to bodies is open (Systems Designer).

## 6. Ledger and progress

- Ledger rows to look at: `agent_design/tests/run_ledger.csv`, label prefix `T008` (build of 2026-12-27 05:50 UTC; the test rows of this piece).
- Progress row: added to `work/T007/packets/unfinished.md` (see the last row, "T008 whole-game body position").

FACT-FINDERS: reader squad - trace the three places that a dropped pile or a body can take its position or filing from: `DDGameStore_Play.cpp`/`Play.cpp` ~816 and ~831 (dropped piles filed as "adventurers_hall" at a stale position), `DDLoot` "this place" set, `DDMenuPack.cpp` ~554 and `DDServiceTown.cpp` HealBodies; why: the analyst could not trace them, and they decide whether a dropped pile also lies at the wrong place.

STATUS: built
OUTPUTS: work/T008/software_report_sw-body-position.md; Source/DelveDeeperTest/DDDemoGameMode.h; Source/DelveDeeperTest/DDDemoGameMode.cpp; Tests/dd_body_position_test.py; work/unreal_logs/build_20261227T055033Z.log; work/unreal_logs/test_dd_body_position_test_20261227T055215Z.log; Saved/Screenshots/T008/dd_body_position_test_results.txt
ISSUES: (1) accidental extra launches of dd_body_position_test.py: four runs in all, and only the first (055215Z) was intended. Runs 055304Z, 055353Z and 055441Z (logs work/unreal_logs/test_dd_body_position_test_<stamp>.log, each EXIT=0, each 9 of 9 PASS) have all finished, and no shell or turn ticket is left running. I could not stop them from here (no TaskStop, no PID); they are done. owner: Producer or lead, to check that no editor window from these runs is still open; (3) dropped-pile and HealBodies trace, owner reader squad via FACT-FINDERS line above; (4) body-at-fall-point as a GDD rule, owner Systems Designer.
