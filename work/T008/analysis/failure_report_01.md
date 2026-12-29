piece: T008-analyst-failure-01

## Summary

The failure log for T008 holds one entry (#1): a launcher refusal at 11:29:17 UTC, when the Systems Analyst was started on a run labelled T008-collision-map and the launcher reported "agent not active: development-systems-analyst". Nothing else has been logged. The Dev Theatre's digest flagged 11 runs as quiet and not finished, with its stall counter at 3. I checked all 11 live streams. None is stalled. Each one wrote or made tool calls between 15:46 and 15:51 UTC, after the digest's last growth reading of 15:25 and its write time of 15:34. The quiet reading comes from the token-pace waits (about 15 minutes between steps, since the 98% mark), and the digest's check fell inside one of them. Separately, the launcher reports that the earlier map-play Unreal test ran for about 12.7 minutes and then completed with exit code 0, so long editor runs do finish. The Unreal log holds 3 warnings, which the digest already lists.

## Groups

**Group A: the quiet-run flags are pace waits, not stalls (pattern, SIMULATED judgement on EXECUTED timestamps).**
- Entries: none in the log. The flags come from the digest's "11 quiet and not finished" count and its stall counter of 3.
- Evidence (STATIC, read from the live streams, timestamps in UTC):
  - sw-sound: `timestamp` 15:50:34 onward; 47 lines stamped 15:5x.
  - sw-map-play: tool calls up to 15:50:57; 56 lines stamped 15:5x.
  - sw-fallen: tool calls up to 15:50:58; 33 lines stamped 15:5x.
  - sw-day-play: lines stamped up to 15:48 (49 lines at 15:5x).
  - sw-seer-play: lines stamped up to 15:49 (68 lines at 15:5x).
  - sw-traps: lines stamped 15:51 (13 lines at 15:5x).
  - sw-moves: `written_at` 15:51 at line 19127 (62 lines at 15:5x).
  - sw-haggle: `written_at` 15:51 at line 20492 (41 lines at 15:5x).
  - critic-talk-2: lines stamped 15:48 (10 lines at 15:5x).
  - curator-races-4: lines stamped 15:48 (53 lines at 15:5x).
  - analyst-systems-01: `written_at` 15:51 at line 14978.
- Judgement: these runs are alive and working through their steps. The digest read the streams during a pace wait and counted the silence as a stall. The digest's stall label is therefore unreliable while the crew is paced. This is a design problem in the digest's stall rule, not in any one agent.

**Group B: long Unreal and shell waits (one-off so far, STATIC).**
- Evidence: sw-map-play logged a 180-second "wait three minutes for the test run" (line 7128), and then a background editor command "Run the minimap play script in the editor again" that ran for 761,835 ms and finished with exit code 0 (line 7132). The run then went on normally.
- Judgement: a one-off. Silent runs of 10 to 15 minutes are expected when an editor script runs. They are not failures. They will keep looking like stalls to a checker that counts silence.

**Group C: the one refusal, entry #1 (one-off, STATIC).**
- Evidence: failures.jsonl entry 1; the run was for label T008-collision-map and its brief is work/T008/briefs/T008-collision-map.md. The log says the launcher refused the run because the Systems Analyst was not active.
- Judgement: probably a one-off. The Systems Analyst did run other work (work/T008/analysis/systems_01.md exists, and analyst-systems-01 is still live). Whether the refusal was a timing matter or a missing registration I cannot tell from the log alone. I did not check the launcher's active list, and I could not run a shell to do so. It is not yet a pattern: one occurrence.

**Group D: the two artifacts I could not check directly.**
- The analyst brief asked for an `ls` check that output files exist. This run has no shell tool, so I could not run it. The Write call to this report is the only check I have.

## Proposed fixes

1. **Make the stall rule ignore known pace waits** (for the user to decide). Reason: 11 runs were flagged while all of them were moving. The Dev Theatre's stall label, and its counter, would otherwise keep sending false alarms while the crew runs at the 90%+ pace. The digest should read the latest timestamp per stream and compare it with the current pace wait before it counts a stall.
2. **Show "last activity" time in the digest, next to each run's state** (for the user to decide). Reason: this would have shown these runs had moved at 15:50 without anyone opening the files by hand.
3. **Look into the Systems Analyst refusal in entry #1** (for the user to decide). Reason: one refusal that the launcher reported as "agent not active" may be a registration or timing issue. It should be checked before it repeats. The launcher's active list was not checked here.
4. **No change needed to long editor runs or to the 25-minute test limits, for now.** Reason: the one long run (about 12.7 minutes) finished cleanly, and the log has no timeout.

## Not checked

- The launcher's list of active agents, and the reason for entry #1. No shell tool was available to me, and the log did not contain the cause.
- The full contents of each live stream. I read the timestamps and the tail lines only, to judge whether each run is moving. I did not check whether each run's work is correct.
- The digest's "Agents right now" state beyond the 11 quiet runs.
- The Unreal editor log beyond the digest's own summary (3 warnings).
- Whether the file write and the `ls` check passed; this run has no shell tool, so I could not run `ls`.

STATUS: built
OUTPUTS: work/T008/analysis/failure_report_01.md
ISSUES: (1) No shell tool was available to this run, so the requested `ls` check of the output file could not be run; the Write call is the only confirmation. Owner: Producer, to rerun the check. (2) Entry #1 (Systems Analyst refused as "not active") is unexplained; owner: Producer or user, to check the launcher's active list. (3) The digest's stall rule counts pace waits as stalls; owner: user, to decide on the fix in Proposed fixes 1 and 2.

## In plain words

The log has only one problem so far. The launcher turned away one run because the Systems Analyst was not switched on at that moment. That needs a look, but it has happened once.

The Dev Theatre said eleven runs had gone quiet and might be stuck. I checked every one of them. All eleven were working, and all of them had moved in the last few minutes. The quiet came from the waits the system adds when the usage limit is near, so the check happened during a pause. The one long editor run also finished on its own.

The user needs to decide two things. First, should the status check ignore those planned pauses, so it stops raising false alarms? Second, should someone find out why the analyst was turned away? Nothing else needs a decision right now.
