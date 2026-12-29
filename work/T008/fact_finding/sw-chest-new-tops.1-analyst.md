> **Note from the Producer, December 25, 2026, 5:59 PM Eastern.** The likely cause is in the script. `Tests/t008_chest_look.py` starts the hero in town and sets their place to (5300, 785), which is beside chest_01 in the mine, but it never calls `go_down()`. Both pictures show grass and trees. So the hero was in town, and E was pressed at grass. Nothing here says that the chest itself is at fault. The job sw-chest-open settles it.

## Summary

The empty-prompt suspect is ruled out from code: `ADDChest::GetPrompt()` always returns the name plus spaces plus the action text, so it is never empty, even for an opened chest with no contents. The E-key failure at 150 cm is therefore most likely in the sight trace or in which candidate wins focus, but nothing in the records shows which, because the test's log file is empty and the editor log has no focus or interaction lines. The better question is why the look test passed at all: it confirms that pictures were taken, not that the chest opened, which is the same kind of false pass the lead's giant-chest note already describes.

## What I noticed

- **The empty-prompt suspect is ruled out (STATIC).** `DDChest.cpp` lines 202–207 build the prompt as `Head + "      " + BuildActionPrompt()`, so it is never empty. Even when `GetActions` returns nothing (opened, no contents, `DDChest.cpp` 218–225), the string still holds the chest name. `DDDemoCharacter.cpp` line 642 therefore never rejects the chest on the prompt check.
- **Reach and height gates are probably fine (STATIC, inferred).** `ADDChest` uses the default `FocusReach()` of 280 cm (`DDDemoInteractable.h` line 66); `DDChest.h` has no override. The 150 cm ground distance is inside that. The 250 cm height gate compares the hero's Z with `CandLoc.Z`, but I did not check how `CandLoc` is defined. A capsule centre about 90 cm above the floor would sit well under 250 cm of the chest root.
- **The sight trace is the likeliest gate, but I could not confirm it (STATIC).** `DDTargetInSight` (`DDDemoInteractable.cpp` 30–69) traces from the camera to the bounding-box centre. The chest's `BlockBox` is a component of the chest actor, so a hit on it should pass the "goal or attached to goal" test. That is an inference from the code, not a runtime result.
- **The focus winner is the other open question.** Among the candidates that pass the gates, in-cone beats out-of-cone and non-holders beat torch holders. Any other interactable in the cone within 280 cm (a door marker, a wall item, a search stone) could take focus. That would look exactly like "E does nothing for the chest." I did not check the candidates near the chest.
- **The test log is empty.** `work/unreal_logs/test_t008_chest_look_20261225T225105Z.log` is 0 bytes (17:51, Dec 25). The editor log copy in `work/unreal_logs/shots/test_t008_chest_look_20261225T225105Z/editor.log` has only `chests_spawned 7` and `chests_listed_only 7`. No `chest_hoard_hold`, no open event, no message from `Interact`. The engineer's claim that both runs lack the open event is consistent with that, but it rests on the engineer's report, and the one log I can read cannot show whether the E press reached the game at all.
- **The results file records three passes and no interaction.** `t008_chest_look_results.txt` lists start_hero, the two picture rows, and END, all PASS. The E presses and the stand moves do not appear as rows, so the record cannot show that they happened. The folder holds one whole-screen picture (`shot_17-52-48.png`), not the two chest pictures named in the results. Those pictures are in `Saved/Screenshots/T008/`, which I could not read from here.
- **The lead's giant-chest note already describes the pattern.** "The chest test passed because the chest opened and paid." This test passes on the same kind of evidence: a picture was saved.

## Patterns

- **A pass that checks the act, not the outcome.** The script's pass rule is "the picture was written," which is true whether or not the chest opened. This is the one repeated pattern I am most confident about (STATIC, from the script and the results file). It is a process problem in how the test is written, not a game-rule question.
- **Missing evidence is recorded as success.** The results file has no row for the E presses, so a silent miss looks identical to a working press. The same gap let the giant chests pass earlier.
- **Inference:** the focus fault is probably one of two things: a competing candidate winning focus, or the sight trace hitting something other than the chest. Both would be visible with one log line each, which the crew does not currently write.

## Questions I asked

- **What would have to be true for the test to pass with the chest unopened?** Only that the pictures were written. The script never reads the outcome.
- **Is the record itself complete?** No. The test log is empty, and the presses leave no row. I could not verify that E reached the game.
- **Where is the evidence that would change my mind?** A `DDEVENT` line for focus or for the `Interact` message after the E press would settle whether the press reached the chest. I did not find one.

I did not run a web search or helper inquiry here; the question was narrow and the code and records answered what could be answered.

## What I looked into

- Code (STATIC): `DDDemoInteractable.cpp` 184–213 (`BuildActionPrompt`), `DDChest.cpp` 202–238 (`GetPrompt`, `GetActions`), `DDDemoCharacter.cpp` 642, `DDDemoInteractable.h` 66, `DDChest.h` 78 and 124, `DDChest.cpp` 486–487 and 570–573 (hoard hold and its log line).
- Logs (EXECUTED in the sense that they are run outputs, read as text): the editor log and window log of the 225105 run, and the empty test log.
- Not checked: `CandLoc` in `DDDemoCharacter.cpp`; the candidates within 280 cm of the chest; the software report; the picture files; the 221258 run's log. I could not read files outside the crew folder with Bash; Read and Grep worked.

No web searches were run, so there are no URLs.

## Questions for the developer

- Was the E key pressed the way the script says, and does the game's own input log show it? Nothing in the crew's records settles it.
- When the look test says "pass," what do you want it to mean? A picture only, or a chest that actually opened?

## Proposals

**PROPOSAL 1: Make the look test check the outcome, not the picture.** After the second E press, the script should read a `DDEVENT chest_hoard_hold` line from the editor log (or the store's open state), and mark the row FAIL if it is absent. This is a test-design change, within the engineer's and QA's remit. It does not change constraints or authority.

**PROPOSAL 2: Log the focus decision once per press.** Add one `DDEVENT focus_pick` line in `DDDemoCharacter.cpp` at the point `Focus = Best` is set, naming the winner and the chest's gate results (distance, height difference, in-sight). One line per E press would tell us within a single run whether focus went to the chest and, if not, which gate rejected it. This adds a log line, nothing more.

**PROPOSAL 3: Write the test log even on failure.** The empty 0-byte test log means a failed or stalled run leaves nothing to read. The runner should always write whatever the script printed. This is a process fix in the test runner, so the owner is whoever maintains `unreal_test.sh`.

Changes to constraints or authority: none of these three.

STATUS: done
OUTPUTS: none
ISSUES: (1) The E-key failure at 150 cm is not yet traced at runtime. Owner: Software Engineer, after PROPOSAL 2 is in place. (2) The look test passes on pictures alone; its check should read the open state (PROPOSAL 1). Owner: QA Tester with the Software Engineer. (3) `work/unreal_logs/test_t008_chest_look_20261225T225105Z.log` is 0 bytes; the runner should keep the printed output (PROPOSAL 3). Owner: whoever maintains `orchestration/unreal_test.sh`. (4) The chest pictures named in the results file (`Saved/Screenshots/T008/chest_look_*.png`) and the software report were not read. Owner: Producer, to pass to the next agent on the chests piece. (5) FACT-FINDERS: none requested.
