I've finished the question. I sent no helpers and ran no web searches, because the code and the run's editor log answered it.

# What the trap_dart_01 rerun tells us

Version 1 · T008 · development-systems-analyst (inquiry `T008-inquiry-systems-sw-trap-thief-2-1`)
Inputs read: `work/T008/briefs/T008-sw-trap-thief-2.md`; the reply log `agent_design/tests/logs/T008-sw-trap-thief-2__20261227T050205Z.json`; `work/T008/fact_finding/sw-trap-thief.1-analyst.md`; `DDTraps.cpp` lines 311–498; `DDDemoGameMode.cpp` lines 262–350; `Tests/t008_disarm_test.py` lines 120–169; `Tests/dd_moves.py` lines 429–454; the rerun's `editor.log` (searched for trap events, level travel and `start_hero`).
Evidence: STATIC (code and log reading) and SIMULATED (reasoning about the order of frames). EXECUTED only means the engineer's own run, which I read and did not rerun.

## Summary
One clean run is fairly good evidence that the old trigger is gone, because that trigger was deterministic, not a matter of chance. But it cannot say *which* fix removed it, and it did not test the new plate gate at all. The engineer moved the warrior off the plate. That took away the one condition both readings need, a pawn standing on an armed plate when a new game starts, so the gate was never asked to refuse anything. The "leftover pawn from a finished game" reading is the misreading my last report pointed out: there is only one pawn. The new gate does cover the case seen in run 2. It leaves one small gap: a new active hero whose saved place is the *same* level the pawn is standing in. The best question: do we want a direct test of the gate, or is the code reading enough?

## What I noticed
- **There is no separate "leftover pawn."** Observed in code. Each plate reads `GetPlayerPawn(World,0)` (`DDTraps.cpp:328–337`). Every new game numbers its characters from `c1` again. In this log every hero is `c1` (lines 2224, 7063, 11400…). Each `go_down` opens a fresh DemoLevel world, with a new pawn and new plates, so no pawn from an earlier game can be inside it. The only "leftover" is the one pawn still standing where the last game left it, during the moments after `new_game` and before the level changes.
- **The gate covers what happened in run 2.** STATIC. A new thief's place is Town. The pawn is still in DemoLevel for about 1.7 s (log 6996 → 7063: "travelling to TownLevel", then `start_hero PASS`). Line 424 compares the hero's place with the level, finds Town ≠ Dungeon, and returns before the plate springs. So the engineer's line "only blocks a hero who is not on the level" is right, and that is exactly the run-2 case.
- **The gap that remains** (SIMULATED, not seen in any run): a hero who becomes active with place == Dungeon while the pawn is still on an armed plate in DemoLevel. Loading a dungeon save or switching to a dungeon character can do this. In the game, `ApplyActiveCharacter` moves the pawn in the same frame when the level matches (`DDDemoGameMode.cpp:301–307`), so the gap is about zero. In tests it is wide open, because `start_hero` (and any helper like it) waits 0.6 s before applying the hero (`dd_moves.py:451`).
- **Only half of PROPOSAL 1 was done.** Observed. The warrior steps off the plate (`t008_disarm_test.py:132`), but `start_hero` still waits before `apply_active`. Either half alone was enough, so this is fine. It is worth knowing, though, because the 1.7 s window still opens in every thief game; the pawn just isn't on a plate during it.
- **The run is clean.** Observed in the log. No sprung event appears between any `new_game` and the next `go_down`. The only "sprung" lines are the warrior's two deliberate ones and the springs that follow each failed disarm, 3–4 ms later (for example lines 11177 → 11229).
- **Side note, a different defect:** every sprung line, dart and pit alike, says `effect=gust puts out the equipped torch` (lines 6611, 6826, 11229, 15588…). It looks as if the effect text, or the effect itself, is the gust's on every trap. I have not checked which.

## Patterns
This is the third time on this piece that a test result came from state left behind between games, not from a trap defect. The earlier two were the 45 failed presses (`sw-trap-looks`) and the run-2 spring. My inference is that the fixes keep removing the condition rather than *watching* for it. So each clean run says "it didn't happen this time" and never "the guard held."

## Questions I asked
- **"Is one run enough?"** For a cause that happens every time, yes, as far as it goes. In run 2 the pawn was on the plate and the plate checks every frame, so the spring was certain, not a dice roll. One run without the spring is meaningful. It is not proof of the cause, because two fixes changed at once.
- **"What would change our minds?"** A refusal by the gate that we can see. The rerun has none, because the gate writes nothing to the log when it refuses.
- **"Who is harmed?"** Only a new hero, and in normal play only in the case just described, where the hero's place matches the level the pawn is in.

## Questions for the developer
- Should a trap ever fire during a level-change fade, or while a hero's place is being applied? This is still open from my last report.

## Proposals
1. **PROPOSAL (test aid; the Software Engineer owns the file; no change to constraints).** Make the gate write one log line when it refuses, for example `DDEVENT trap character=c1 trap=… result=refused_place hero_place=Town`. With it, any run shows whether the window plus a pawn on a plate happened and the gate caught it.
2. **PROPOSAL (a direct check that separates the readings; run it only if the Producer wants the gate proven; under the GDD-first note it could wait).** One short test with two cases:
   - (a) Leave the pawn on armed `trap_dart_01`, start a new game, wait the 0.6 s. Expect IsTrapSprung = False and one `refused_place` line. That proves the gate covers run 2.
   - (b) The same, but load or switch to a hero placed in the dungeon before applying. If it springs, the same-level gap is real in tests. The fix would be to call `apply_active` with no wait before it, which is the unused half of PROPOSAL 1.
   
   The alternative is to accept the code reading and do nothing. In play the risk is close to zero.
3. **PROPOSAL (routing):** the trap effect text that always reads "gust" (lines above) goes to the Software Engineer to check.

STATUS: done
OUTPUTS: none
ISSUES: (1) The gate logs nothing when it refuses, so no run can show it working: Software Engineer, routed by the Producer. (2) Same-level gap: a hero placed in the dungeon becomes active while the pawn is on an armed plate. In tests it is open because helpers wait before applying the hero; in play it is close to zero: Software Engineer. (3) Every trap's sprung line reads "gust puts out the equipped torch", the wrong effect text or effect for dart and pit: Software Engineer. (4) Rule question about traps during a level-change fade: developer, through the Producer. (5) I did not rerun anything. The trap counts come from the engineer's run log.
