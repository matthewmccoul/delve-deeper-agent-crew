# Failure report 07, T008

Written by development-failure-analyst, run T008-analyst-failure-07, 2026-12-27 at about 09:40 UTC.
Brief: `work/T008/briefs/analyst-failure-07.md`. This report follows `failure_report_06.md`, which covered entries up to #19.

## Summary
There are three new entries, #20 to #22 (STATIC, `failures.jsonl` n20 to n22). #20 is the third timeout in a row of a run that was queued for the one shared editor, and this time it was a QA run: qa-look-2 spent about 1,900 of its 2,400 seconds in `sleep` and was killed in the middle of a 540 s wait. It had already run once, with 12 passes and 1 error, but it wrote no report. #21 is a QA run started 57 seconds before the work it was meant to test. The lane file had no `after:` line to hold it back, and the Producer stopped it at once. #22 is the **fourth** refusal for the short name `development-systems-analyst`. The run was restarted by hand within 9 seconds. Nothing here comes from the crew being stuck deciding instead of building. The losses come from runs queuing for one editor, and from small slips in the lane files.

## Groups

### G1: runs time out while queued for the one editor; now a QA run too (#20, continuing #18 and #19 from report 06; pattern, design problem)
- **Evidence, EXECUTED** (`live/T008-qa-look-2__development-qa-tester__20261227T083626Z.jsonl`):
  - Sleeps of 240, 290, 295, 295, 240 and 540 s. That is about 1,900 s of a 2,400 s limit.
  - Its own words: "the editor is busy with other lanes" (line 3624), "Three tests are in line" (line 3928), and at the end "queued behind three other editor runs" (line 5612). The kill came during the 540 s sleep.
  - The first test ran at 08:56:58 and took about 1.5 minutes. The rows were saved in `analysis/qa-look-2_rows_0358.txt`: 12 PASS, 11 INFO and 1 ERROR (`DDBodyInteractable: Internal Error - ObjectInstance is null!` in the run's own body step). So most of the waiting came before that 90-second test and after it.
  - The run's context was compacted **four** times in 40 minutes (lines 404, 986, 3449 and 4714). Reading code to write a test script cost a lot of context before the run ever reached the editor.
- **Evidence, STATIC:** `lanes/look.md` line 8 gave qa-look-2 a limit of 2400 s, the same as the first qa-look, which ran before the queue grew. Newer engineer rows now get 6000 s (`lanes/talk.md` lines 8 to 13, `lanes/fight.md` line 8), so the Producer has raised engineer limits since report 06. QA rows have not been raised.
- **What was lost:** no `qa_report_qa-look-2.md` was written. The rows file holds results the brief asked for that the lane has not used: the torch holder (D1) and door e08 passed; a noticed trap plate is **not** a focus kind under the look rules, although the brief expects it to be one (row 19); the body check is unproven because the script errored.
- **Judgement:** the same design problem as report 06's G1. One editor's turn queue serves more lanes than it can, and now it hits QA as well. Raising limits only stretches the waiting (SIMULATED). Files involved: `orchestration/unreal_test.sh` (its editor turn queue has no limit on waiting, and no report of how long the queue is when a run joins it) and the Producer's lane plan (`work/T008/lanes/*.md`).

### G2: a test run started before the thing it tests (#21; one-off, small lane-file slip)
- **Evidence, STATIC:** `lanes/talk.md` line 9 puts qa-run-a above sw-talk-box-1 (line 10), with no `after:` line, so both started at 4:26 AM Eastern. Its brief (`briefs/T008-qa-run-a.md`) asks it to test "a trade works", and the trade is what the talk box adds. The Producer stopped it 56 seconds after it started (09:26:02 to 09:26:58 UTC) and queued qa-run-a2 for after the talk boxes (line 13).
- **Judgement:** a one-off, caught fast, and it cost little. Other lane files use `after:` (for example `lanes/chests.md` lines 5 and 7). This row simply lacked one. Watch for it: qa-run-a2 also has no `after:` line (talk.md line 13). It depends on the lane running in order, not on a gate.

### G3: the short analyst name, refused a fourth time (#22, with #1, #4 and #16; pattern, small design problem)
- **Evidence:** STATIC, the entry says "agent not active: development-systems-analyst". EXECUTED, the hand restart is `live/T008-inquiry-wait-ctp__development-development-systems-analyst__20261227T093007Z.jsonl`, 9 seconds later.
- **Judgement:** the same as report 06's G2, which proposed a fix (number 4) that has not been taken up. Nothing was lost, but four refusals mean someone has to restart the run by hand each time.

### Still open from earlier reports
- Report 06's G3 still holds: the qa-look-2 and fight-talk ledger rows show `turns=None cost_usd=None` (`lanes/look.qa-look-2.out` line 1 and `lanes/talk.sw-fight-talk.out` line 1). A run that times out leaves no cost in the ledger, whatever kind of run it is.
- The question of whether a failed build can return exit code 0 (report 06, fix 2) is still unanswered in what I read.

## Proposed fixes
These are for the user to decide. I chose none of them.
1. **Give the editor queue a limit or a cap, as report 06 proposed.** Reason: this is the third lost run in under 90 minutes, and QA is now hit too. If a run joining the queue saw how many were ahead of it, it could stop and report instead of sleeping until it was killed.
2. **Have a QA run write its report as it goes, or right after its first test.** Reason: qa-look-2 had useful results at 08:58 and lost them all to the timeout. Only a rows file that someone else saved is left. If this is wanted, it belongs in the QA role file or the briefs.
3. **Have the next look job read `analysis/qa-look-2_rows_0358.txt` before running again.** Reason: it settles D1 and e08 and raises the trap plate question, so a rerun need not repeat those checks.
4. **Give every QA row an `after:` line naming the build it tests.** Reason: #21, and qa-run-a2 is still not gated.
5. **Make the analyst's name hard to get wrong** (report 06, fix 4). Reason: the fourth refusal.

## Not checked
- `orchestration/unreal_test.sh` itself: whether its turn queue can give up after a wait, or report its length. I did not read it.
- The full stream of qa-run-a. It ran 56 seconds, and the stop reason was enough.
- The answer that inquiry-wait-ctp gave.
- Whether the body-step error in the rows file comes from the test script or from the game. qa-look-2 thought it was its own script (stream line 4212), but it did not confirm that.

STATUS: built
OUTPUTS: work/T008/analysis/failure_report_07.md
ISSUES:
- The editor queue keeps killing runs, now including QA. A queue limit or a lane cap is the Producer's call, and a change to `unreal_test.sh` is the user's (owner: Producer, then user).
- qa-look-2 results are saved only in `work/T008/analysis/qa-look-2_rows_0358.txt`; the look piece still has no second QA report (owner: Producer).
- The trap plate can't be focused under the look rules, though the qa-look-2 brief expects it to be; this is a design call for the team (owner: systems-designer via Producer).
- FACT-FINDERS: Development Systems Analyst - read orchestration/unreal_test.sh and say whether its editor turn queue can tell a joining run how many runs are ahead and give up cleanly after a set wait, because three runs (sw-look-2, sw-fight-talk, qa-look-2) were killed in 90 minutes while asleep in that queue and left no reports.

## In plain words
Three more things went wrong. The biggest: a tester was shut off when its time ran out, and it spent most of that time waiting for its turn on the one copy of the game editor the whole team shares. It had already run its test, and most checks passed, but it never wrote its report before it was stopped. This is the third run in about an hour and a half lost this way.

The other two were small. One tester was started a minute before the thing it was supposed to test existed, and it was stopped right away. And a helper was turned away a fourth time because its long name was typed short. It was restarted within seconds.

You may want to decide two things. Should runs waiting for the editor be told how long the line is, so they can stop and report instead of being cut off? And should testers write down their results as soon as they have them?
