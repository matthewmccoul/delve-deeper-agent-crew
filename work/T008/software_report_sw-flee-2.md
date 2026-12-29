# T008 software report: sw-flee-2 (fights: hold, flee key, flee rules, HUD)

Version: 1
Task: T008 (label T008-sw-flee-2)
Author role: development-software-engineer (piece: fights)
Status: blocked (build failed on a file outside this piece; no test run)
Inputs read: work/T008/briefs/T008-sw-flee-2.md; work/T008/design/flee-rules.md; work/T008/software_report_sw-flee.md; DDRules.h/.cpp; rules.json (flee, fight blocks); DDDemoCharacter.h/.cpp; DDDemoHUD.cpp; Tests/dd_moves.py (helper names and signatures only); Tests/dd_body_position_test.py
Evidence label: EXECUTED for the build failure (log below). Everything else is STATIC only.

## What this run changed

| File | Change |
|---|---|
| `DDRules.h` | FDDTuning: `FleeIgnoreSeconds = 10`, `bFleeFreeAttackBlockable = false`, `NoReachFailsafeSeconds = 15`. |
| `DDRules.cpp` | Reads `flee.ignore_after_s`, `flee.free_attack_blockable` and `fight.no_reach_failsafe_s` from rules.json (design/flee-rules.md part 2). Block is placed before the `suppression` block. Indentation is uneven (cosmetic). |
| `rules.json` | New `flee` block (`key` X, `ignore_after_s` 10, `free_attack_blockable` false) and `fight` block (`no_reach_failsafe_s` 15), both marked PROPOSAL. `xp_events.flee` = 5 unchanged. |
| `DDDemoCharacter.h` | Public `bool FightOn() const`, for the HUD. |
| `DDDemoCharacter.cpp` | UpdateFight reads the no-reach limit from rules. FleeKey reads the ignore window and blockable flag from rules, and uses the HeroCombat local for the blocking check. |
| `DDDemoHUD.cpp` | Draws "X: Flee" at the bottom centre while a fight is on and no page is open. Not compiled, not seen on screen. |
| `Tests/t008_sw_flee_2_test.py` | New test script (see below). Not run. |

## Build evidence

- Command: `orchestration/unreal_build.sh` (once, background).
- Log: `work/unreal_logs/build_20261227T082521Z.log`. Result: `Failed (OtherCompilationError)`, EXIT=6.
- Errors (both in `DDTownFigure.cpp`, not in this piece):
  - line 136: `error C4458: declaration of 'Id' hides class member` (`ADDDemoInteractable::Id`, DDDemoInteractable.h:150);
  - line 283: same error in `ADDTownFigure::PressErrand`.
- Because the build stopped at the first failing action, none of this piece's files were proven to compile. The DLL was not updated.
- No second build was started (the brief says one build). Nothing was edited in DDTownFigure.cpp, since it belongs to another lane.

## Test run

NOT RUN. The test was not run, because the editor would load the old DLL and the result would not show this piece's code. The script is written and ready: `Tests/t008_sw_flee_2_test.py`, results to `Saved/Screenshots/T008/t008_sw_flee_2_test_results.txt`. It checks, in order:
1. heal before the fight (hp > 0);
2. the hero is placed 120 cm from the nearest DDSceneCreature and faces it (yaw within 20 degrees of the creature);
3. the creature starts hunting;
4. W held for 1 s moves the hero at most 5 cm (held);
5. four swings produce a DDEVENT "hits" or "swings at" line for the hero;
6. X produces "You flee! 1 free attack" and exactly one monster attack line on the hero;
7. "The fight is over." is logged;
8. class XP rises by exactly 5;
9. after 3 s the creature is no longer hunting and has moved at least 20 cm;
10. W after the flee moves the hero at least 50 cm.

Limits of the script: it assumes one hunting creature. If more than one hunts, check 6 fails and the row shows the attack count.

## Not verified

- The HUD "X: Flee" block: not compiled, not seen on a screenshot. Labelled NOT RUN.
- The rules.json to FDDTuning wiring: not compiled.
- The flee and fight code: compiled by an earlier build (`build_20261227T075901Z.log`, from the earlier engineer), but that was before the edits in this run.

## Open ISSUES

- **Build blocker (owner: whichever lane is editing DDTownFigure.cpp / DDDemoInteractable.h):** `Id` declared in `ADDTownFigure` hides `ADDDemoInteractable::Id` (C4458, treated as error). Needs a rename of the local or parameter. Once it builds, run ONE build and then the test.
- **Talk during a fight (owner: sw-fight-talk):** DDTalker.cpp carries T008 edits (around :190, :439, :481, :488) that reverse the earlier refusal to talk while a creature is hunting. This conflicts with flee-rules.md part 1, which has talk belonging to sw-fight-talk. Left as is.
- **Free-attack reach (team decision, not mine):** flee-rules.md leaves open whether a free attack needs the creature within reach (1.5 times its reach) or any distance. The code currently follows the flee rules as written in part 2. The team should decide.

FACT-FINDERS: CTP - Is the free-attack reach in flee-rules.md "any distance" or "within 1.5 times reach"? The answer decides which hunters get a free attack when the hero flees from further away. It matters because the test expects exactly one attack. (Team decision under the lead's standing authorization in t008 notes.)

## Ledger

Rows with label prefix `T008-sw-flee-2` in `agent_design/tests/run_ledger.csv` (the Producer records them).

STATUS: blocked
OUTPUTS: work/T008/software_report_sw-flee-2.md; Tests/t008_sw_flee_2_test.py (game project, under DelveDeeperTest/Tests); work/unreal_logs/build_20261227T082521Z.log
ISSUES: build blocked by DDTownFigure.cpp C4458 (owner: the lane editing that file); talk-during-fight conflict in DDTalker.cpp (owner: sw-fight-talk); free-attack reach is a team decision (see FACT-FINDERS line above).
