# Systems thoughts 05: eight runs, one header

- Version: 1 (written 22:15 UTC, December 26, 2026; I will add updates below while I stay on watch)
- Task: T008
- Author role: Development Systems Analyst (development-development-systems-analyst), run T008-analyst-systems-05
- Inputs read: work/T008/analysis/digest.md (22:11 UTC); `live_status.py T008` at 22:11 and 22:13 UTC; the live streams work/T008/live/*20261226T2204*.jsonl; agent_design/tests/run_ledger.csv (T008 rows); work/T008/analysis/collision_map.md; work/T008/analysis/systems_03.md; work/T008/briefs/T008-sw-fewer.md and a search of every T008 brief for shared-file wording; work/T008/lanes/*.md; work_order.md; producer_talk.md; decisions.md; agent_design/analyst_resources/critical-thinking-questions.md
- Not read this time: failures.md/jsonl past the digest's summary, the run logs in agent_design/tests/logs/T008-*, the packets
- Evidence: STATIC (reading records), EXECUTED (`live_status.py` and my own python tallies of the ledger and streams, no log kept), SIMULATED where I say "inferred"

## Summary

At 22:04 UTC the crew started eight runs at once on one Unreal source tree. Within seven minutes the collision map's warning from this morning came true: sw-fewer is partway through changing the signatures of `MarkMonsterDead` and `AddDeed` in `DDGameStore.h`, and while its callers in the .cpp files lag behind, the shared build is broken for everyone. At least three other engineers (sw-outline-4, sw-seer-north, sw-trap-looks) found the break. Each named the cause correctly, refused to touch another piece's files, and went to sleep for four minutes. Two more are queued behind the editor lock, so most of the eight runs spend this stretch waiting. The behaviour of each engineer is good. What fails is the arrangement around them, because sw-fewer's brief sends it into the riskiest files on the collision map and says nothing about who else is working in them. The best question this raises: when the lead asks for "parallel work over linear work", how should the crew decide which pieces can safely run side by side, and who makes that call before the batch starts?

## What I noticed

**The collision map's prediction came true (observed).** work/T008/analysis/collision_map.md names `DDGameTypes.h`, `DDGameStore.h/.cpp` and `DDGameStore_World.cpp` (AdvanceDay) as HIGH risk and lists pairs that must not run together. work/T008/briefs/T008-sw-fewer.md tells its engineer to add the area to `FDDDeed`, compute suppression in `AdvanceDay` and change the store, which are exactly those files. It does not mention that seven other runs were starting at the same minute. A search of the briefs for collision or shared-file wording matches only older briefs (sw-fallen, sw-map-join, sw-seer-join, sw-day-join, sw-chests) and none in the 22:04 batch. I infer that the map was not consulted when this batch was put together, though it may have been weighed and accepted. The records don't say which.

**The break is long because the change is made in small steps (observed).** sw-fewer's stream holds about 72 edits to the store files. Nine failed with "String to replace not found" (whitespace and tab mismatches) and had to be retried. Every minute between the header edit and the last caller edit is a minute nobody can build. At 22:13 it was still adding a spot-to-area loader above `AdvanceDay`, so the window was not yet closing. sw-trap-looks noticed the header had been written 21 seconds earlier and drew the right conclusion: someone is in the middle of it.

**The waiting engineers behave well (observed), and that deserves saying.** sw-outline-4: "That is not my piece, so I won't touch it. I'll give it a few minutes and retry the build once." sw-seer-north and sw-trap-looks say much the same. sw-hobb-rumor even corrected its own draft report so that it no longer claims a failed four-second build compiled anything. This is the same restraint sw-carving showed in systems_03, so it now holds across several runs and several days. Somewhere the role file and the briefs teach "don't fix other people's files" well. The cost of that good rule is that nobody tells sw-fewer it is blocking six colleagues. Each waiting engineer plans to report it in ISSUES, which the Producer reads only after the run ends.

**About 37 sleep calls so far (observed, rough).** Counting `sleep` Bash calls in the 22:04 streams: sw-hand-5 6, sw-hobb-rumor 9, sw-outline-4 3, sw-seer-north 7, sw-toll 8, sw-trap-looks 4. Some are build waits that would happen anyway, and the stream format may double-count. Even so, waiting is a large share of this batch's wall time. Sleeping costs little in tokens but uses up each run's timeout, so a run can end "timed out" for reasons outside its piece.

**These eight are restarts, not new pieces (observed).** live_status shows each 22:04 label also running at 13:18 UTC (and some at 22:50 the night before), all "no new output for 530 min". Those are the runs stopped at the weekly token stop. Most of these pieces are on their second or third start, and the three-day pattern is that each start loses time to the shared build. sw-trap-looks's earlier run had 172,969 characters of thinking.

**The restart's authority isn't in the records (observed gap).** work_order.md line 5 says the crew stopped at 98% of the week's tokens and would start over on Wednesday, December 30, at 6 PM Eastern. The lanes say the same ("held ... Make it [ ] again when they start over"). But the crew started again at 22:04 UTC on December 26 (5:04 PM Eastern), and producer_talk.md has no entry after "have at it" (December 25), and decisions.md has no December 26 entry. The lead may well have said so, or the meter may have reset. I'm not assuming either way. I note it because a restart against the recorded plan should have its reason written down.

**Review runs cost about ten engineering runs each (observed).** sys-fights-look ($1.31, 26 turns) and style-chests-3 ($1.41, 67 turns) both finished approved in this batch. Engineer runs in the ledger often cost $0.10-0.20. The reviews may well be worth it (style-chests-3 is the third chest look and finally approved). But a review that costs as much as ten builds is a ratio worth knowing when the pace runs short.

**Lanes are working as a memory (observed).** work/T008/lanes/*.md show, at a glance, every piece's history: what was built, what was rejected and why in one sentence, and what was held for the weekly stop. A brief "put off" line ("it needs sw-fetch-2, which ended needs-revision") is clear dependency handling with no extra machinery. The lanes don't record which files a piece will touch, though, and that's the one fact that would have flagged this batch.

## Patterns

**One kind of failure, seen again: shared state without a shared signal (inferred).** systems_03 saw sw-carving stopped by a shared sight gate, earlier days saw the editor turn lock queue builds, and now it's a shared header. Each time the engineers behave correctly in their own lane, and the loss comes from the space between lanes. The crew has good channels for after-the-fact reports (ISSUES, failures.md, the analyst), and only one live channel between running agents: the file system itself, read by timestamp, as sw-trap-looks did. That's why every collision turns into polling.

**Parallelism works for separate files and turns serial on shared ones (inferred).** The lead's ethos says "parallel work over linear work". In practice the design and review lanes (narrative, critic, style, systems design) run in parallel well, since they write separate files. Engineering pieces all funnel through one tree, one build and one editor. Eight engineers on that tree behave like one engineer with eight sets of notes, plus the waiting. The ethos still holds, but the unit of parallel work may need to be "pieces with disjoint files", not "pieces".

**Weekly stops multiply restarts (inferred).** A stop in the middle of an edit leaves source in whatever state it was in. The 13:18 runs were all stopped, and sw-fewer's earlier run was itself editing `DDGameStore.h` when stopped (live_status, 13:18 entry). A restart then begins in someone else's half-finished state. I haven't checked whether the 13:18 stop left the tree broken. That's worth one look by whoever restarts next.

## Questions I asked

- **What is getting in the way of action?** For six of eight runs, one other run's unfinished edit. Not tokens (the pace is at 23% of the hour), not tools, not knowledge.
- **Who makes decisions about this?** Who decides which pieces may run together? The collision map proposed an order and an owner for the store files, and the decision belongs to the Producer for ordering and the developer for ownership. I found no record that either was taken up or turned down.
- **Who is harmed by this?** The waiting engineers' timeouts, and the next reader of their reports, who will see "blocked" on pieces whose own code may be fine.
- **Who deserves recognition?** The waiting engineers, for diagnosing precisely and keeping out of other people's files, and whoever wrote the collision map, which was right.
- **When would this cause a problem?** Whenever more than one batch piece touches the store files or `DDGameTypes.h`, which, judging by the collision map, is most gameplay pieces.
- **What is a better alternative?** See the Proposals. The cheapest is a line in each brief.
- **How do we know the truth about this?** From the streams themselves. live_status quotes each engineer's own diagnosis, and they agree with one another. I didn't run a build myself (not my role), so "the build is broken" rests on three independent agents' reports. That's strong but STATIC.
- **When has this played a part in our history?** systems_03 (sw-carving, shared sight gate) and the collision map itself. It found nothing new about tests this time, and nothing about cost per accepted result (no acceptance records for this batch yet).

## What I looked into

I sent no helpers and ran no web searches this time. The question was answerable from the live streams, and the brief keeps my writing inside work/T008/analysis/, where inquiry briefs don't belong. The practice from industry is familiar enough to name without a search: teams that share one trunk avoid long breaks with "keep the build green" habits. They make a signature change and all its callers in one commit, or they add the new overload first, move the callers, and delete the old one last (sometimes called expand-and-contract). Either keeps the build working at every step. Confidence: high that the practice exists and is common. I haven't checked it against this crew's tools.

## Questions for the developer

1. Did you decide to start the crew again on December 26 rather than December 30? (work_order.md and the lanes still say Wednesday, and I found no entry in producer_talk.md or decisions.md for today.) I'm not questioning the call, only the missing record.
2. The collision map proposed one engineer owning the save struct and store files. That changes authority, so it's yours. Do you want it, or something lighter (Proposal B), or neither?
3. When "parallel work over linear work" meets one shared header, which do you want to give way: run fewer engineers at once, or accept the waiting?

## Proposals

**PROPOSAL A: name the shared files in each engineering brief.** One line each: "This piece edits DDGameStore.h / AdvanceDay. Also in these files right now: <labels>. Make signature changes in one sitting: change the header and every caller, then build." The Producer writes it from collision_map.md when the batch starts. Alternatives: a column in the lanes file listing each piece's hot files, or a temp note for the batch. Changes no constraint or authority.

**PROPOSAL B: expand, then contract.** For any change to a shared signature, add the new form beside the old, move callers, and remove the old last, so the tree builds at every step. It could go into the software engineer's role file (the Producer routes it, the user approves role changes) or into a T008 temp note. Alternative: the engineer works on a copy of the files and swaps them in at once. Changes no constraint. A role-file edit is the Producer's call.

**PROPOSAL C: a live "the build is broken by X" line.** Let a blocked engineer post one line to the request desk while it is waiting, not only in ISSUES at the end, so the Producer can tell the blocking run, or hold the others. Alternative: the waiting engineers keep polling, as now. This adds a channel but changes no authority.

**PROPOSAL D: the save-struct and store owner from collision_map.md.** One engineer owns `DDGameTypes.h` and the `DDGameStore*` files, and the others ask that engineer for changes. **Flag: changes authority, so the developer decides.** Alternatives: A and B alone, or ordering the batch so hot-file pieces run one at a time while the rest run alongside.

**PROPOSAL E: write down why the crew restarted early.** A one-line entry, in the lead's words, if the lead said so. If the meter reset, say that in the work order. No change to rules, only to records.

## Updates while on watch

