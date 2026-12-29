Run folder: C:/src/Rep-One/fact_finders/reader_squad/runs/2026-12-27_02-37-AM_ET
4 readers assigned, 4 reader runs, $0.0670, 218 seconds
Biggest step, in tokens: Manager 42927, reader run 1 12901, reader run 2 30028, reader run 3 30346, reader run 4 7140

# Mysterious Figure errands in Delve Deeper: given, tracked, rewarded?

## Bottom line

- **Given: yes, in code.** The Figure offers, accepts and declines the ore-lift errand in town, in `DDTownFigure.cpp`. A copy of the same flow sits in `DDDemoDirector.cpp`, but no Figure is spawned in the dungeon, so that copy is dormant.
- **Tracked: yes, in code.** The state lives in a quest component. It is saved and restored between town and dungeon, and the dungeon records when the hero reaches map nodes.
- **Rewarded: not found.** No code that was read pays anything for this errand. The data file gives the reward as "none" by default, with a rare item marked TBD. The quest component, where any payout would be, was not in the file list.
- **In play: not proven.** The quest data is marked "PROPOSAL (not approved by user)". The DDWatchers and DDMenu headers say "written, NOT built, NOT tested".
- The earlier "No" (mission 6b) does not hold for giving or tracking. For rewards it is still unproven either way.

## Known (read in code or data)

Lines marked (checked) were opened by the Manager. Others come from reader reports, which agreed where they overlapped.

**Giving the errand**
- `DDTownFigure.cpp` 1-3 (checked): the file holds the Director's Figure logic "moved here unchanged", with the same quest component and node ("sewer_grate"). "No Figure interactable is spawned in the dungeon any more, so this is the only press-E spot."
- `DDTownFigure.cpp` 9-13 (checked for 9-12): the constructor creates `UDDQuestComponent` and sets `Kind = EDDDemoKind::Figure`. Line 13 sets DisplayName "Mysterious Figure".
- Offer: 93-99, first press in `not_offered` calls `Quest->Offer(Hero, 0, Day)`.
- Accept/decline: 101-104, choices built in `GetActions` 56-71.
- `DDDemoDirector.cpp` 1397-1408 has the same offer and accept/decline branch.
- `DDDemoDirector.cpp` 444 (checked): "the Mysterious Figure lives in town now; no press-E spot stays at sewer_grate." The dungeon spawn list (417-505) has no Figure.

**Tracking the errand**
- State is read as `Quest->GetRecord(Hero).State`. Values seen in code: `not_offered`, `declined`, `active`, `observed*`.
- The record also has `Chain` (`DDDemoDirector.cpp` 1572-1577, debug display).
- Day counter: `++Day` in `AddQuestStep` (`DDTownFigure.cpp` 53; `DDDemoDirector.cpp` 892).
- Passive tracking in the dungeon: `DDDemoDirector.cpp` 1707-1728 calls `Quest->Observe(Hero, Id, "", Day)` when the hero is near a map node.
- Carry between scenes: `DDSceneCarry.cpp` 50-72 and 118-137 save state with `SaveStateText`; 74-116 and 139-173 restore it with `RestoreStateText`. Town stash finds `ADDTownFigure` by class (121-125).

**Reporting**
- `DDTownFigure.cpp` 105-115: in `active` or `observed*`, Use calls `Quest->Report(Hero, "sewer_grate", 0, Day, ...)` (114). `DDDemoDirector.cpp` 1409-1412 is the same.
- Quest lines are shown as messages with speakers Figure, Log or narration (`DDTownFigure.cpp` 30-54).

**The talk line**
- `DDTownFigure.cpp` 118-128: `DDTalk::FindNpc("mysterious_figure")` cycles `Subjects[0].Lines`.
- `npc_dialogue.json` 189-205: the Figure's entry, label "Talk to the figure", four ambient lines (197-200). No offer, report or reward lines.

**The errand definition (data only)**
- `figure_ore_lift_quest.json` 4: `"status": "PROPOSAL (not approved by user)"`.
- Line 5: `quest_figure_ore_lift`. Line 6: giver node `sewer_grate`, NPC `mysterious_figure`. Line 7: destination `ore_lift`.
- Lines 10-17: discovery by arrival. Line 15: `chain_state`, default "present".
- Lines 19-28: states not_offered, declined, active, observed_present, observed_gone, completed.
- Line 29: complete by arriving at ore_lift while active, then reporting to the Figure at sewer_grate.
- Lines 47-51: reward default "none" (48); rare item chance "TBD" (49).
- Line 42: hostile stage refuses offers (PROPOSAL). Line 52: relationship hook (PROPOSAL).
- Lines 53-60: `fig_*` and `log_*` string IDs.

**Other gains and costs (not errand rewards)**
- Puzzle XP, once: `DDDemoDirector.cpp` 1273-1281.
- Purse gold and bandit toll: `DDDemoDirector.cpp` 1285-1292, 1323-1334.
- Hobb's coin costs the hero 1 gold: `DDWatchers.cpp` 1334.
- God gifts: `DDWatchers.cpp` 888-892 (checked). A `give_item` action at a friendly or allied band calls `PlaceGift`. Gift lists are in `watchers.json` 149-177 (PROPOSAL). The gods are good, neutral and evil (424-426, checked). No line read ties a gift to the Figure.
- `DDWatchers.cpp` 423 (checked): `mysterious_figure` maps to a morning-after line. This is watcher score and band data, not a quest effect.

## Likely (not proven in these files)

- The town Figure is placed in the town level, because the town stash code finds it by class. The map file that places it was not read.
- Observed states come from dungeon arrival tracking, are carried back to town, and enable the report. This fits the JSON completion condition.
- `Chain` holds the JSON's chain_state (present or gone).
- The dungeon Director's Figure code is dormant, per the header and the spawn list.

## Could not find out (from these files)

- **The quest component, `DDQuestComponent`, is not in the file list.** It defines Offer, Accept, Decline, Report, Observe, GetRecord, LoadQuest, and the save and restore calls. Any payout, any conditions and the `completed` state would be there. No code read sets `completed` or pays out.
- Whether any code reads `figure_ore_lift_quest.json`. Readers saw only `LoadQuest` (`DDDemoDirector.cpp` 283-285, 386-389) and did not see the file name.
- Where the `fig_*` text comes from. `npc_dialogue.json` has no `fig_*` IDs, and no code read names them.
- Whether `watchers.json` lets the Figure receive a `give_item` action. The judge output and config were not read.
- Whether the Report to "sewer_grate" works from town. The dungeon comment (444) says no press-E spot remains there. The town figure uses it as a label.
- Which copy of the carried quest text is authoritative. The Director (`DDSceneCarry.cpp` 64-67) and the town figure (132) both save to the same store field.
- Whether the code compiles and runs. The DDTownFigure and DDDemoDirector headers read do not say.
- Gap in the reports: nobody reported the body of `PlaceGift` or `ResolveMonsterKill` in `DDWatchers.cpp` (from about line 789 on). These are the god-gift channel and do not look tied to the Figure. I did not re-task a reader for this, so it stays open.

## Suggested next reads

1. `DDQuestComponent` (header and source): payouts, conditions, `completed`, and any JSON loading.
2. `watchers.json`, and `PlaceGift` and `ResolveMonsterKill` in `DDWatchers.cpp` from line 789 on.
3. The town and dungeon map files: Figure placement and the ore_lift and sewer_grate nodes.
4. The build setup: whether `DDTownFigure.cpp` is compiled.
