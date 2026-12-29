# Failure report 06, T008

Written by development-failure-analyst, run T008-analyst-failure-06, 2026-12-27 at about 09:05 UTC.
Brief: `work/T008/briefs/analyst-failure-06.md`. This report follows `failure_report_05.md`, which covered entries up to #15.

## Summary
There are four new entries, #16 to #19 (STATIC, `failures.jsonl` n16 to n19). Two of them are one engineer timeout after another at 3600 s (#18 sw-look-2, #19 sw-fight-talk). Both runs spent much of their hour sleeping while they waited on the one shared editor and build, and neither left a reply. This is the main pattern, and it is a design problem: there are more C++ lanes than one source tree, one compiler and one editor can serve. #16 is the **third** refusal for the same mistyped agent name. The Producer restarted it by hand within seconds. #17 is the Systems Analyst's watch run ending on its 4-hour timeout. Every watch run ends that way, and the ledger loses its cost. Nobody is stuck deciding instead of building here. The crew is building hard, and its lanes are blocking one another.

## Groups

### G1: engineer runs die at one hour while queued for the shared editor and build (#18, #19; pattern, design problem)
- **Evidence, EXECUTED:**
  - `live/T008-sw-look-2__…071248Z.jsonl` has 22 `sleep` commands.
  - `live/T008-sw-fight-talk__…075342Z.jsonl` has 15. Its last minutes were a 300 s wait for the editor, then a context compaction at 08:53:32. The launcher killed it at 08:53:54, along with its background editor test (systems_07 line 257).
- **Evidence, STATIC** (`analysis/systems_07.md`):
  - line 14: five lanes, one compiler;
  - line 19: look-2 slept 115 s at a time on a stale results file;
  - lines 184 and 271: duplicate builds, six of them overnight, two only five seconds apart;
  - lines 241 and 266: three times, a lane's build broke on another lane's half-finished edit.
- **Cost:** an hour each, with no report, and no record of what fight-talk changed in `DDTalker.cpp` and `DDTalk.cpp`. Those files hold the talk-during-a-fight rule, which the GDD requires ("Fight / Flee / Negotiate"). The live list shows more lanes in the same state now: sw-flee-3, sw-wait-floor and sw-gods-act-2 sleep on builds, and qa-look-2 is third in line for the editor (digest, "Agents right now").
- **Judgement:** a pattern, and a design problem in how lanes share one tree. More lanes past what the tree can take add waiting, timeouts and mixed builds, not throughput (SIMULATED, agreeing with systems_07 lines 203 and 263). A longer timeout would only hide the queue. Files involved:
  - `orchestration/unreal_build.sh` and `unreal_test.sh`: no build turn, and the editor turn has no limit on wait;
  - the Producer's lane plan (`work/T008/lanes/*.md`): engineer lanes started faster than one tree can serve.
- **Related, STATIC, not verified:** sw-errands-3 reports that a failed build came back as "exit code 0" (systems_07 line 272). Any run that trusts the exit code would report built for code that did not compile.

### G2: the same wrong agent name, refused a third time (#16, with #1 and #4; pattern, small design problem)
- **Evidence, STATIC:**
  - All three entries say "agent not active: development-systems-analyst".
  - `orchestration/allowlists.json` line 19 names the agent `development-development-systems-analyst`.
  - `work/T008/lanes/decide.md` line 6: "started by hand by the Producer; the lane had the short name wrong". The hand start is `live/T008-inquiry-systems-deaths__development-development-systems-analyst__20261227T065128Z.jsonl`, 12 seconds after the refusal.
  - Crew replies also use the short name in FACT-FINDERS lines (for example `lanes/fight.sw-hold.out` line 13).
- **Judgement:** a pattern, but nothing was lost this time. The doubled name is easy to get wrong, and the launcher refuses rather than mapping it. Files involved: the lane files, or the agent's name in `allowlists.json` and `invoke_agent.sh`.

### G3: the Systems Analyst's watch run ended on its 4-hour timeout (#17; expected shape, record gap)
- **Evidence, STATIC:**
  - systems_07 line 26: the ledger row for analyst-systems-06 shows exit 124 and no turns or cost. Its report, `systems_06.md`, is complete, so no findings were lost.
  - systems_07 line 48: watch runs 04, 05 and 06 all ended without closing themselves.
- **Judgement:** not a failure of the work, but every watch run is logged as one. It is a design question for the launcher or the analyst's role file: either watch runs end themselves before the limit, or a timeout on a watch run is logged as its normal end. Either way the cost of a run that was cut off should reach the ledger (systems_07, Proposal G). The night's longest run currently has no recorded cost.

### G4: earlier gaps, still open
- The three crew-wide deaths of Dec 26 still have no failure entries (report 04). The Producer has now handed the question to the team (`briefs/T008-inquiry-systems-deaths.md`). I did not read its answer.
- From report 05: the focus-picker fault, the wording for runs that never started (#14), and the dollar-worded pace hold. I found no change to any of them in the records I read.

## Proposed fixes
These are for the user to decide. I chose none of them.
1. **Give the build and the editor a turn, or cap the number of C++ lanes.** One choice is a lock on `unreal_build.sh` that answers "busy, held by X" (systems_07, Proposal R). Another is two or three engineer lanes, each owning its files, with design and narrative lanes running beside them. Reason: two hour-long runs were lost in 40 minutes, three builds broke on a neighbour's edits, and more runs are queued the same way now. The lead's "keep more than one lane going" is still met.
2. **Count a build only when the newest log ends `Result: Succeeded`.** Check whether `unreal_build.sh`, or the job layer around it, can return 0 on a failure. Reason: one run saw exit 0 on a failed build.
3. **After an engineer timeout, have the next run start by reading the tree as it is, and clear any editor ticket the killed run left.** Reason: fight-talk left unrecorded edits in the talk code, and its editor test was killed mid-run. sw-look-3 did this on its own and caught the problem.
4. **Make the analyst's name hard to get wrong.** The launcher could accept the short name, or the lane files could carry the full one. Reason: there have been three refusals for the same typo.
5. **Decide how a watch run should end, and record the cost of runs that were cut off.** Reason: every Systems Analyst watch run is logged as a failure, and its cost is missing from the ledger.

## Not checked
- `orchestration/unreal_build.sh`, `unreal_test.sh` and `invoke_agent.sh`: whether a build lock exists, how the exit code comes back, and why both timed-out runs had 3600 s when most lane rows give 4500 to 5400 s. I did not read the scripts.
- The full streams of #18 and #19. I counted their sleep commands and relied on systems_07 for the rest.
- The answer to `inquiry-systems-deaths`, and whether it says why the crew died together.
- The ledger itself; the cost gaps are from systems_07.

STATUS: built
OUTPUTS: work/T008/analysis/failure_report_06.md
ISSUES:
- Engineer lanes are timing out while queued for the one build and editor. A build turn or a lane cap is the Producer's call; a change to `unreal_build.sh` is the user's (owner: Producer, then user).
- A possible exit code 0 on a failed build (owner: user, since it touches orchestration).
- FACT-FINDERS: Development Systems Analyst - check whether orchestration/unreal_build.sh (or the background-job layer around it) can return exit code 0 for a failed Unreal build, as sw-errands-3 reported, and how many of tonight's "built" replies trusted the exit code without reading the log, because a false "built" lets uncompiled game code count as a finished GDD element.

## In plain words
Since the last report, four things went wrong. Two builders each ran out their full hour and were shut off before they could report. They spent much of that hour waiting in line, because all the builders share one copy of the game, one compiler and one editor. Too many were working at once, so they mostly waited, and sometimes one broke another's build. An hour of work on letting the hero talk during a fight was lost with no notes.

The other two matter less. A helper was turned away a third time because its long, doubled name was typed short. It was started by hand right away. The overnight analyst ran until its four-hour limit. That is how those runs always end, but it means their cost never gets written down.

You may want to decide two things. Should builders take turns on the game, or should fewer of them run at once? And should the team check whether a failed build can be reported as a success? One builder saw that happen.
