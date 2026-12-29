version: sw-talk-in-3 report v1
task: T008
author role: development-software-engineer (piece: sw-talk-in)
status: built (compiles and runs once; NOT seen-working; QA tests)
inputs read: work/T008/briefs/T008-sw-talk-in-3.md; work/T008/software_report_sw-talk-in-2.md; work/T008/design/talk-rules.md (section 3, line 43); orchestration/unreal_project.conf; DDSceneCreature.h/.cpp; DDTalk.cpp; DDTalker.cpp; DDWatchers.h (BandOf); Tests/t008_sw_talk_in_test.py; Tests/dd_moves.py; temp notes for T008
evidence label: EXECUTED (build log and editor test log below); STATIC for the code reading

## 1. What was built

Rule (talk-rules.md section 3): a hostile gift works only before the first blow. A liked gift at or above the bar stops that creature for this encounter. Otherwise the gift changes the score only. After the first blow, no gifts for that encounter. Not stopped = still attacks on sight.

Code edits (small Edits only, each file written in place once per edit; no copies in work/T008/code/):

| File | Change |
|---|---|
| Source/DelveDeeperTest/DDSceneCreature.h | Public: `UFUNCTION(BlueprintPure) IsTalkStopped()`, `StopForTalk()`, `WasStruck()` (= bAlerted). Private: `bool bTalkStopped = false;` |
| Source/DelveDeeperTest/DDSceneCreature.cpp | Wandering branch: after `bSees`, `if (!bSees) bTalkStopped = false;` (PROPOSAL: encounter ends when the hero is out of sight). Boss check: `if (!bTalkStopped && BossStore && ... == 0)`. Hostile check: `if (bTalkStopped || (TalkStore && TalkStage >= 1)) bAggressive = false;` |
| Source/DelveDeeperTest/DDTalker.cpp | `#include "DDWatchers.h"`. MonsterTalk: before TalkCan, a GiveGift on a creature with `WasStruck()` posts "It is already coming for you." and returns (no gift consumed). After the `!Did.bPossible` check: if Choice is GiveGift, LineKind is `gift_liked`, and `DDWatchers::BandOf(Did.ScoreBefore) == 0`, call `Me->StopForTalk()`. |

Test added (new file, earlier tests not edited): Tests/t008_sw_talk_in2_test.py.

## 2. Correction to the prior report (sw-talk-in-2)

The prior report said the liked-gift stop was NOT built and that a liked gift does not stop the creature. That is only partly right. At the normal start score of 10, a liked gift gives +15 = 25, which is stage 1 (threatening). The existing score rule (DDSceneCreature.cpp hostile check, TalkStage >= 1) already makes that creature non-aggressive. So at the normal start score the stop already held before this run. The real gaps were: (a) a liked gift that leaves the score below 20 (still hostile), for example when CapScore limits the gain; (b) no "for this encounter" stop; (c) no "no gift after the first blow" gate. This run closes (a) and (b) in code and (c) in code. Only (c) and (a) are described as code; none of the three is separately tested (see section 5).

## 3. Build

- Command: `orchestration/unreal_build.sh` (background, timeout 4500000).
- Log: work/unreal_logs/build_20261227T054500Z.log
- Result: "Target is up to date", 0 actions, Result: Succeeded, EXIT=0. The same 0-action message as the sw-talk-in-2 build.
- Whether the compile picked up my edits: the file-search tool sorts by modification time, and it shows the DLL (Binaries/Win64/UnrealEditor-DelveDeeperTest.dll) as newer than DDSceneCreature.h, DDSceneCreature.cpp and DDTalker.cpp. So the binary is newer than my edits. A grep of the DLL for "IsTalkStopped" found nothing, but a grep of a binary file is not reliable. The stronger evidence is the test run (section 4): `is_talk_stopped` answered True, which it could only do if the loaded code has the new UFUNCTION. Conclusion: the editor ran code that includes my edits. I cannot read the DLL timestamp directly (the shell may not list outside the crew folder), so this is inferred from the test, not from the build log.
- Build warnings: none in the build log's last lines.

## 4. Test (one run)

- Command: `orchestration/unreal_test.sh t008_sw_talk_in2_test.py` (background, timeout 4500000).
- Log: work/unreal_logs/test_t008_sw_talk_in2_test_20261227T054937Z.log
- Results: work/unreal_logs/shots/test_t008_sw_talk_in2_test_20261227T054937Z/t008_sw_talk_in2_results.txt
- Screenshots: same folder (4 files); in-game picture paths listed in the results file (Saved/Screenshots/T008/t008_sw_talk_in2_stop.png and ..._control.png). Pictures not looked at in this run.

| Check | Result | Evidence |
|---|---|---|
| start_hero (thief Pip) | PASS | results file row 1 |
| go_down to dungeon | PASS | row 2 |
| talk box at hostile on mon_1 | PASS | row 3 |
| subject "Give a gift" reached | PASS | row 4 |
| liked gift press E: score 10 -> 25 | PASS | `DDEVENT talk mon_1 gift: yes roll 0 of 0, score 10 -> 25, xp 10, gold 0, item con_potion, gift_liked` (test log) |
| mon_1 after gift, 8 one-second polls: is_talk_stopped True, is_hunting False in all 8 | PASS | row 6 |
| Control: mon_2 (no gift), 10 polls: stopped False, hunting False in all 10 | INFO | row 8 |

Reading of the results, plainly:
- The stop held for 8 seconds with the hero 150 cm away. But mon_1's score was 25 after the gift, so the old score rule alone also explains "not hunting". This run does NOT distinguish the new stop from the score rule. The test's pass says the liked gift leaves the creature out of the fight, which the score rule already did at this score.
- The control did not notice the hero in 10 seconds. That is a single random sight roll and says nothing about an unstopped creature in general. It is INFO only. The code path for an unstopped creature (bAggressive stays true, sight roll per second) is unchanged in this run, which is STATIC evidence only.
- The "not stopped still attacks on sight" rule is not shown by this test. NOT RUN as a positive test.

## 5. NOT RUN (and why)

- Liked gift at hostile that leaves the score below 20 (the case the stop exists for). NOT RUN: needs a creature whose score after the gift is still under 20 (a capped gain or a lower start score). The brief asked for one run; the run used the normal start score.
- "No gift after the first blow": the WasStruck gate in MonsterTalk. NOT RUN. STATIC only: the gate runs before TalkCan, so it blocks the gift before anything is consumed.
- Encounter end (stop cleared when the hero is out of sight): NOT RUN. STATIC only.
- Boss stop (bandit_boss with bTalkStopped): NOT RUN, STATIC only.
- Walk-through and playtest: not in scope (temp note gdd-first: polish and walk-through tests come later).

## 6. Review (STATIC)

- Names: `IsTalkStopped` / `is_talk_stopped`, `StopForTalk`, `WasStruck`, `bTalkStopped` are used the same way in the header, the creature .cpp, the talker .cpp and the test.
- The `bTalkStopped ||` check sits inside the `if (bHostile)` block, so the stop only reduces aggression for a hostile creature. A non-hostile creature is unchanged.
- `BandOf(Did.ScoreBefore) == 0` matches the spec's "at hostile": the stop applies only when the score before the gift is hostile. The spec does not say whether "at hostile" means before or after the gift. This run reads it as before. PROPOSAL, flagged in ISSUES.
- Shared files (DDGameTypes.h, DDGameStore.*, DDDemoDirector.cpp, DDTalk.cpp, words.json) were not changed in this run.
- Editor log after the test (read from the test output): 3 entries. (a) LogD3D12RHI warning about TSR 16-bit VALU on NVIDIA drivers older than 610: environment, not this change. (b) LogTemp warning: DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site). (c) LogTemp warning: DDEVENT minimap footprints overlap at 6,4 (smelter_hall, puzzle_controls_site). (b) and (c) are minimap layout warnings and were not checked against this change; they are new to this report, not to the editor. Reported for the World Designer.

## 7. Open items

- Encounter end is not defined in the spec. The code clears the stop when the hero is out of sight. PROPOSAL, for the Systems Designer to confirm or replace.
- "At hostile" before or after the gift (see section 6). PROPOSAL, for the Systems Designer.
- Cap-limited liked gift: whether the bar counts the score after the cap. Open in talk-rules.md; not decided here.
- The test does not yet show the case the stop was built for (section 5). A follow-up test needs a creature whose score stays hostile after a liked gift. Owner: QA Tester, with a brief from the Producer.

FACT-FINDERS: Development Systems Analyst - Does the liked-gift stop need a separate definition from the score rule, given that at the normal start score (10 -> 25) the existing score rule already stops the creature? What counts as "at hostile" (before or after the gift), and what ends an encounter (hero out of sight, or a day change)? The answer decides whether the new code stays or is cut.

STATUS: built
OUTPUTS:
- Source/DelveDeeperTest/DDSceneCreature.h (edited, in the Unreal project)
- Source/DelveDeeperTest/DDSceneCreature.cpp (edited, in the Unreal project)
- Source/DelveDeeperTest/DDTalker.cpp (edited, in the Unreal project)
- Tests/t008_sw_talk_in2_test.py (new, in the Unreal project)
- work/T008/software_report_sw-talk-in-3.md (this file)
- work/unreal_logs/build_20261227T054500Z.log
- work/unreal_logs/test_t008_sw_talk_in2_test_20261227T054937Z.log
- work/unreal_logs/shots/test_t008_sw_talk_in2_test_20261227T054937Z/t008_sw_talk_in2_results.txt
ISSUES:
- Test does not distinguish the new stop from the existing score rule at score 25 (Producer: decide whether a follow-up test is wanted; QA Tester owns it).
- Build log says "Target is up to date" with 0 actions; the test shows the loaded code has the change, but the build log alone does not confirm the compile (Producer / Dev Theatre to note).
- Encounter end and "at hostile" timing are PROPOSALs for the Systems Designer (see section 7).
- Minimap footprint overlap warnings at 5,2 and 6,4: for the World Designer.
- FACT-FINDERS: Development Systems Analyst - whether the liked-gift stop should stay separate from the score rule, and the definitions of "at hostile" and encounter end (see section 7).
