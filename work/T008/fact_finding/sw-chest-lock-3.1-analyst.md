v1 · Task T008-inquiry-systems-sw-chest-lock-3-1 · Author: Development Systems Analyst · Inputs read: the inquiry brief; the sw-chest-lock-3 brief and its run log (054125Z); software reports sw-chest-lock, -2 and -3; the earlier analyst notes (sw-chest-lock.1, sw-chest-lock-2.1); `Tests/t008_locks_test.py`; `Tests/dd_moves.py`; the results files and editor.log of runs 051558Z and 054823Z; `DDDemoDirector.cpp`; `DDGameStore_World.cpp`; `DDRules.cpp`; `rules.json`; `words.json`. Evidence: STATIC, plus one SIMULATED probability. Nothing was run.

## Summary
I found the answers to both questions, though only part of the first one. **The game store vanished because the PIE session itself ended in the middle of the test, in both runs.** Nothing in the test or the game code calls for that ending, so the cause is still unknown. **The e13 door probably never took a blow.** If all 12 presses had rolled, the odds that every roll failed are about 1 in 500 to 1 in 5,000, so the likelier story is that E never reached the door. The test can't prove which, because a failed roll writes nothing to the editor log. One correction to the question: the 12-blow failure happened in the first run, sw-chest-lock (051558Z), and that run used an old binary. sw-chest-lock-2 ran no test at all. The best question this raises is what ends PIE partway through a script. Until someone answers it, the 30-second wait added in sw-chest-lock-3 (`_wait_for_floor`) won't fix anything.

## What I noticed

**1. The store loss: PIE tore down mid-test (observed, STATIC).**
- **Run 054823Z (sw-chest-lock-3):**
  - DemoLevel loaded at 05:48:49.887, and the spawn was placed and autosaved at 05:48:55.69.
  - At 05:48:55.826 the log shows "BeginTearingDown UEDPIE_0_DemoLevel", "bSessionEnded=true" and "Shutting down PIE online subsystems" (editor.log, about lines 6415–6427).
  - Rows 1, 3a and 4 ran at 05:48:59, when no game world existed any more. They reported "door tag not found", and then "no DDGameStore after 20 s".
  - `DDGameStore` is a GameInstance subsystem, so it dies with PIE. **The lookups did not happen too early. There was nothing left to look up.**
- **Run 051558Z (sw-chest-lock):**
  - PIE stayed alive through rows 1, 3a and 4 and the thief's trip to town and back (go_down PASS at 05:18:11).
  - It then tore down at 05:20:17.443 (editor.log 12939–12944), during the thief's row 2.
  - After that came "no world for command dd.key E", row 2 FAIL "tries=12 failed_tries=0" and "DDFloorDoor: Internal Error - ObjectInstance is null!" (12951–12955).
- **Who ends PIE (observed by search, STATIC):**
  - The only end-play call in the Tests folder is `finish()` → `editor_request_end_play` (`dd_moves.py:350`), and the teardown happens before the script gets there.
  - The game source has no RequestEndPlay, EndPlayMap or quit console command. DDMenu's QuitGame hook is "left unbound" (`DDMenu.cpp:189, 774`).
  - So the trigger is outside the script and the game code. The line just before the 051558Z teardown is "LogSlate: Updating window title bar state: overlay mode…". That points at an editor window or focus event, but only as a hint (inferred).
- **The new fix (STATIC):** sw-chest-lock-3's fix, the `_wait_for_floor` 30-second poll, is aimed at a cause the log rules out. Against a dead PIE it will just time out.

**2. e13: why 12 presses didn't break it (partly observed, partly inferred).**
- **What the code does (STATIC):**
  - E on the StuckDoor interactable calls `BreakTarget` → `AttemptDoor(…,"break")`. Break is the only action offered, both on the floor door and on the StuckDoor kind (`DDDemoDirector.cpp` 1002–1004, 1064–1070, 1368–1374). **So the earlier idea that R was needed to choose an action no longer holds.**
  - A success sends "The stuck door breaks open." to the log through `BreakStuckDoor` → `AddMessage` → UE_LOG (846–858, 1477–1493). The test's needle "stuck door breaks" does match it.
  - A failure sets Word = `door_held` and goes out through the store's `Say()`. That only broadcasts OnMessage, which only the HUD and DDTalker listen to. **A failed roll leaves nothing in editor.log.** So row 4's 12 silent presses (05:16:44 to 05:18:00, lines 6653–7805) can't tell "no blow landed" from "12 blows, all held".
- **The odds (SIMULATED):**
  - Break chance is `clamp(30 + 10 × StrMod, 5, 95)` (`DDRules.cpp:1516`, `rules.json:391–395`).
  - A warrior with a Str mod of +1 to +2 has 40–50% per blow. Twelve straight failures then come out at about 0.0002 to 0.002. Even a mod of 0 gives only about 0.014.
  - I couldn't find the test warrior's actual Str.
  - So a real roll that failed 12 times is unlikely, and "the blow never reached the door" is the leading explanation.
- **Why the blow might not have reached (inferred, not yet told apart):**
  - **(a) Old binary.** 051558Z's build failed (EXIT=6, C4458 in DDTalker.cpp), so it ran the old binary. That binary may predate the sw-locks-2 fix that moves the interactable onto floor door e13 (`DDDemoDirector.cpp` 514–529). The log's [DemoPlace] line shows the e13 interactable at X=6000 Y=4000 Z=120, which is the midpoint spawn point (StuckMid), but that line is printed at spawn, possibly before the move.
  - **(b) Focus failed.** `stand_in_front(door, 200)` may have put the hero on a side where the sight trace misses.
  - Row 3a in the same run did reach e45 ("You have not been trained to pick locks."), so focus and E work in general.
- **The thief's row 2 also logged no pick message** during about 2 live minutes. That is the same blind spot: failed pick results aren't logged either.

**What's working:** the harness's step logs plus the editor.log made the teardown easy to date to the millisecond. Row 3a, the thief's town round trip and go_down all passed on real PIE.

## Patterns
- **The same outward symptom has had different causes, and each run has guessed at it.** Report -3 called it "lookups too early". The real event is a PIE teardown that nobody asked for. In 051558Z it hit late (thief row 2), and in 054823Z it hit within 6 seconds of the level load. Inferred: something external and time-dependent, such as another crew run or tool using the same editor, or a window or focus change, ends the session. The engine itself is less likely, because nothing in the log shows it deciding to end.
- **The test only logs successes.** Failures of the rules (held door, failed pick) go only to the HUD. So every "nothing happened" result has two readings, and each run spends its budget on the wrong one. This is a handoff problem between game code and test, not a game-rule problem.

## Questions I asked
- *What is the evidence for this?* Report -3's "too early" diagnosis had none. The editor.log timestamps contradict it.
- *What would change our mind?* One logged `door_held` line would settle the e13 question. The row4_stuck_before/after screenshots in `Saved/Screenshots/T008/` (not viewed) might show whether a prompt was on screen.
- *Who else uses this?* Is the editor shared by other T008 runs at the same times? I couldn't check that from here. It's the leading lead for the teardown.

## What I looked into
- Only my own static reading, listed above. I sent no helpers and did no web searches.
- Not checked: `window_log.txt` for 054823Z, other runs' ledger times overlapping 05:20:17 and 05:48:55, and the row-4 screenshots.

## Questions for the developer
- Was anything else touching the Unreal editor at about 05:20 and 05:48 UTC (00:20 and 00:48 Eastern) on Dec 27, such as another agent run, a screenshot tool or a window click?

## Proposals
- **PROPOSAL 1: find what ends PIE before the next locks run.** Compare the teardown times with the ledger and live streams of every other T008 run, and read `window_log.txt`. Alternative: run the locks test alone, with nothing else on the editor, and see if the teardown still happens. No change to constraints.
- **PROPOSAL 2: make the test notice a dead world.** Before each row, check `world()` and `store()`. If either is gone, print "PIE ended at T" and stop, rather than failing every remaining row as "not found". No change to constraints.
- **PROPOSAL 3: log every door roll.** Have `AttemptDoor` UE_LOG one line per attempt (door id, method, chance, result), and have the test log what has focus on each E press. This is one small line and fits "sloppy" as the gdd-first note means it: the strength roll still rolls. Then row 4 tells "no blow" from "bad luck" on its own. No change to constraints.
- **PROPOSAL 4:** Run the thief part as its own script, so one teardown can't take both halves down. No change to constraints.

STATUS: done
OUTPUTS: none
ISSUES:
- Software Engineer (next sw-chest-lock brief): `_wait_for_floor` doesn't address the cause. Don't spend another locks run until the PIE teardown is explained (Proposal 1), and add the door-roll log line (Proposal 3) so e13's result can be read.
- Producer: check whether other runs shared the editor at 05:20:17 and 05:48:55 UTC on Dec 27.
- FACT-FINDERS: reader squad - read the ledger, the live streams of every T008 run, and `window_log.txt` for 2026-12-27 05:15–05:50 UTC, and report anything that touched the Unreal editor at 05:20:17 or 05:48:55 UTC. Both sw-chest-lock test runs died at those times because the PIE session ended mid-script, and neither the test nor the game code calls for that.
- FACT-FINDERS: research team - what makes Unreal 5.x end a Play-In-Editor session by itself ("BeginTearingDown", "bSessionEnded=true") while a Python script is driving it, for example a window focus change or a second editor command. The Software Engineer's locks tests can't finish until that's known.
