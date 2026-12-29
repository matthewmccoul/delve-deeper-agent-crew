version: 1
task: T008
piece: whole-game (label T008-sw-walk-faults)
author: development-software-engineer
status: partial (one fix built; test NOT RUN; four of five faults not reached)
inputs read: work/T008/briefs/T008-sw-walk-faults.md; work/T008/qa_report_qa-wholegame-3.md; DDSceneCreature.cpp (Tick, TickWander, TurnToward, StartReady); DDGameStore_World.cpp 105-134 (ApplyDeath); DDGameStore_Play.cpp 19-21, 208-210, 260-267; DDDemoGameMode.cpp 385-403; DDSceneCarry.cpp 45; dungeon_layout.json 665-682 (boss yaw 0)
evidence label: STATIC for the code reading; the build is EXECUTED (log below); nothing was played.

## 1. What I changed
- Fault 2, bandit boss facing (WG3-4). File: `Source/DelveDeeperTest/DDSceneCreature.cpp`, in `Tick`, just before the `if (bReady) return;` guard. A creature with `!bWander` (the boss and the toll bandit, which only play Flavor) now turns with `TurnToward(ToPlayer, DeltaSeconds)` while the hero is within 2500 cm on the ground plane. Placed before the Ready return so the boss turns while he stands Ready as well. Cause: the boss is a layout figure with `yaw: 0` (dungeon_layout.json:674, front = +Y), speed 0, `bWander` false (DDSceneLayout.cpp:352). A stationary creature never turned, because TickWander's stationary branch only plays Flavor, and the Ready path returns before TickWander. Chosen over changing the layout yaw, because the hero can stand beside him as well as in the doorway.
- Build: `orchestration/unreal_build.sh`, background, output `/tmp/claude-1000/-home-matth-ELVTR-AI-Dev-Course-crew-a8-freeform/367eff9e-d9cc-45b0-bba4-173e4b64fffd/tasks/b8yucb112.output`: `Result: Succeeded`, no error lines. EXECUTED (build only).

## 2. Findings for the other faults (STATIC)
- Fault 5, death recorded at adventurers_hall (WG3-7): ROOT CAUSE FOUND, NOT FIXED. `Character.SpotId` is set to `adventurers_hall` only at creation (DDGameStore_Play.cpp:208). The move helpers keep the old value: `DDDemoGameMode.cpp:401` and `DDSceneCarry.cpp:45` both call `Store->MoveCharacter(Id, Place, Hero.SpotId, ...)` with the stored SpotId, so entering the mine never changes it. `ApplyDeath` (DDGameStore_World.cpp:125, 133) copies that stale SpotId into the body and the `death` log. Fix needed: the room's spot id must be passed when the hero changes room or enters the dungeon. That touches the room/carry code, so it needs a design check by the Software Engineer on the next run. It is not a one-line change.
- Fault 1, no loot pile after a won fight (WG3-1): NOT FIXED, not yet confirmed as a code fault. Kill logs show `DDEVENT kill mon_1 ... 0 gold` with no drop line. The crawler's authored chances are gold 33% and item 10%, so about 60% of crawler kills drop nothing by design. `ResolveMonsterKill` takes the creature's own spot (not the hero's stale spot), so the stale-spot fault above does not explain it. The drop-rate question belongs to the Systems Designer.
- Fault 3, town figure silent (WG3-5): NOT REACHED. No code read.
- Fault 4, clerk page stays open after Back (WG3-6): NOT REACHED. No code read.

## 3. NOT RUN
- No test run of the boss fix (no test script written, to keep within my room). Next step: run a test in `Tests/` that places the hero in the boss room doorway and beside the boss, then checks the boss yaw toward the hero with `unreal_shot.sh`. Expected: boss yaw moves to the bearing of the hero within a few seconds.
- Faults 1, 3, 4 and 5: not fixed.

## 4. Design questions (not mine; for the Producer)
- Toll price, gold income and which road is the way (WG3-2, Systems and World Designers).
- Ore-lift wraiths e10/e11 against a level-1 warrior, and the e63 detour (WG3-3, World Designer).
- Crawler drop chances (gold 33%, item 10%): is "no pile after a kill" acceptable by design? (Systems Designer)

## 5. ISSUES
- Software Engineer (next run): fault 5 root cause above; fix the room/spot id passed on MoveCharacter. Owner: development-software-engineer.
- Software Engineer (next run): faults 1 (confirm with a run), 3 and 4 not reached.
- Test: boss-facing test not yet written or run. Owner: QA Tester or next Software Engineer run.
- Systems Designer: crawler drop rates; toll price; gold income.
- World Designer: ore-lift wraiths and e63 detour.

FACT-FINDERS: research - what the Unreal Engine Blueprint/C++ idiom is for keeping a character's current room id up to date on room change (to fix the stale spot in the death record), and whether the room spot id is already known in DDSceneLayout at the time of the door crossing.

STATUS: partial
OUTPUTS: work/T008/software_report_sw-walk-faults.md; Source/DelveDeeperTest/DDSceneCreature.cpp (edited, boss turn only)
ISSUES: see section 5 above.
