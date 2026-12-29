version: 1
task: T008
job: T008-sw-errands
piece: watchers
author role: development-software-engineer
status: blocked (no code written, no build run, no test run)
inputs read: work/T008/briefs/T008-sw-errands.md; work/T008/fact_finding/inquiry-systems-homestretch-2.1-squad.md; demo_done_list.md (row 22); work/T008/design/errand-rules.md; plugin DDQuestComponent.h/.cpp; plugin Core/dd/quest.h (declarations); Core/quest.cpp (lines 480-500, 547-700 by grep); Source/DelveDeeperTest/DDTownFigure.cpp (lines 44-118); temp notes (gdd-first, lead-team-decides, t008-one-editor, t008-small-jobs, t008-write-once, t008-own-report, t008-walls, t008-debug-readout)
evidence label: STATIC (inspection only)

## What I found

1. The ore-lift errand lives entirely in the C++ core `dd::quest::Engine` (Core/quest.cpp). Its state machine is fixed to one errand: states NotOffered, Declined, Active, ObservedPresent, ObservedGone, Completed; events `arrive_ore_lift_chain_present|gone` and `report`; the transition table and the save/restore validation (quest.cpp ~487-500, ~755-762) name the ore-lift chain directly.
2. The plugin wrapper (`UDDQuestComponent`) only forwards Offer/Accept/Decline/Observe/Report and `SetRewardConfig`. It has no slay or bring logic.
3. The reward roll exists in core `report()` (quest.cpp ~641-694): one roll per completion, `itemChance` then an index into `reward_.items`. It is not called with any real items yet. Nothing calls `SetRewardConfig` with `arm_mail`, `hlm_dwarf`, `shd_dwarf` (the designer's proposal). So the reward mechanism exists but is unwired.
4. `DDTownFigure.cpp` shows the two bugs the designer flagged:
   - line 53 `++Day;` runs after every quest step, so Day counts lines shown, not calendar days;
   - lines 98, 103, 114 pass Stage `0` to Offer/Accept/Decline/Report instead of the real stage from `StageFromScore` on the Figure's watcher score.
   Fixing them needs the store's calendar-day getter and the Figure's current watcher score. I found the store files that mention those (DDGameStore.h, DDGameStore_World.cpp, DDWatchers.cpp, DDGameTypes.h) but did not read their accessors, to keep within my room.

## Why I stopped here

Slay and bring are new errand kinds with their own states, events, turn order (round k = k mod 3), save fields and validation. That is a change to the core state machine, not a thin addition on the wrapper. Doing it half-blind in one pass, with my room this small, would leave the core, the JSON and the save format out of step and the game in a state I cannot test. The brief asks for a build only when every rule works. Nothing I would write now meets that.

I made no edits to the game project, the plugin, or any JSON. No build or editor run was started.

## What is needed next (for the Producer to route)

- Team decision (lead-team-decides note): whether errand turn logic goes in the core `dd::quest` engine (new states and events, one JSON per errand kind) or in a game-side layer above it that calls Offer/Observe/Report per errand. The second keeps the working ore-lift core untouched. Recorded as the team's decision, in `work/T008/design/decisions-errands.md`.
- Designer question: the errand-rules.md "Open" items (later report rounds naming new nodes; three new lines awaiting Narrative Designer).
- Then a Haiku-sized split: (a) DDTownFigure Day and Stage fixes with the store accessors named; (b) the chosen errand layer; (c) reward wiring `SetRewardConfig(0.10, [arm_mail, hlm_dwarf, shd_dwarf])` once after LoadQuest; (d) deed sends `errand:accepted/done/refused/dropped` through the existing `AddDeed` path in DDGameStore_Play.cpp (~660, and the `kill:<MonsterId>` hook ~1060).

## Checks (NOT RUN)

- NOT RUN - no code changed, so no build (`orchestration/unreal_build.sh`) and no test (`orchestration/unreal_test.sh`) were run by me.
- Suggested test once built: `Tests/dd_moves.py` scripted: take the ore-lift errand, then ask for the slay, then the bring, then the rare reward; results to `Saved/Screenshots/T008/<script>_results.txt`.

## Open ISSUES

- Errand layer placement (core vs game-side): owner Producer to send to the Systems Analyst; the team decides.
- Day and Stage bug fixes (DDTownFigure.cpp lines 53, 98, 103, 114): owner next Software Engineer brief; needs the store's calendar-day and watcher-score accessors.
- Three new Figure lines (handover, withdrawn, bring-equipped-only): owner Narrative Designer.
- Errand-rules.md engineering-status section: not appended, because nothing was built.

FACT-FINDERS: Systems Analyst - Decide where slay/bring errand turn logic should live (in the core dd::quest state machine, or in a game-side layer above Offer/Observe/Report). The core currently hard-codes the one ore-lift errand (quest.cpp transition table ~487-500 and save validation ~755-762). The choice decides how much of the working ore-lift errand is touched. Team decision, to go in work/T008/design/decisions-errands.md.

STATUS: blocked
OUTPUTS: work/T008/software_report_sw-errands.md
ISSUES: errand layer placement (team/Systems Analyst); Day and Stage fixes need store accessors (next Software Engineer brief); three new lines need Narrative Designer; no build or test run (NOT RUN).
