version: 1
task: T008
author role: development-development-systems-analyst
piece: the-plan
inputs read: work/T008/briefs/T008-collision-map.md; work/T008/briefs/T008-sw-chests.md; T008-sw-chests-2.md; T008-sw-hands.md; T008-sw-hobb.md; T008-sw-minimap.md; T008-sw-seer.md; T008-sw-switch.md; T008-sw-rest.md; T008-sys-day.md; T008-sys-talk.md; T008-world-floor.md; T008-ai-watchers.md; T008-ui-screens.md; work/T007/parts_in/JOIN_chests.md, JOIN_minimap.md, JOIN_hobb.md, JOIN_seer.md (named shared files, via Grep); project file names and line counts in /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/ (via Grep; Bash ls/wc refused outside the crew folder); temp_notes/t008-*.md
evidence label: STATIC (read of briefs and join files; no build, no editor run, no test run)

## Summary

Most T008 pieces are design-only or write to parts_in, so the real danger is in a small core of project files: `DDGameTypes.h` (the save struct), `DDGameStore.cpp` and `DDGameStore.h` (save, load and public methods), `DDGameStore_World.cpp` (`AdvanceDay`, the day spine), and `DDDemoDirector.cpp/.h`. Four code pieces (chests, Hobb, minimap, seer) each add fields to the same save struct and the same save/load block, so two of them joined at once will collide on the same lines even when their logic is separate. The safest order runs the day spine first, then the save-struct joins one at a time, with the design-only briefs running in parallel from the start. The question I would put to the developer is whether one engineer should own the save struct and store files for the rest of T008.

## What I noticed

- **Shared save path (STATIC).** `JOIN_hobb.md` edits `DDGameTypes.h`, `DDGameStore.h` (includes and public block), `DDGameStore.cpp` (save around lines 518-531, load around 566-579) and `DDGameStore_World.cpp` (`AdvanceDay` 140-189). `JOIN_seer.md` edits `DDGameTypes.h` (after `FDDCharacter`, about line 387), `DDGameStore.cpp` (save after about line 533, load after about line 578), `DDGameStore.h` (after `AddGold`, about line 129) and `DDGameStore_Play.cpp`. `JOIN_minimap.md` adds `MapFog` to `DDGameTypes.h` and fog save/load to `DDGameStore.cpp`. `JOIN_chests.md` adds a save-struct field and a `DDGameStore.cpp` change-and-autosave path. Four pieces, one save struct, one save/load pair.
- **The day spine (STATIC).** `AdvanceDay` in `DDGameStore_World.cpp` is where rest, Wait after death, the Hobb assessment, encounter-rate changes and the rest rules all hang. `T008-sw-hobb.md` and `T008-sw-rest.md` both change it. `T008-sys-day.md` writes design files only, so the engineers build from it, but the day rules are not yet joined.
- **Shared dialogue and menu code (STATIC).** `DDTalker.cpp` is named by the Hobb join (`ADDTalker::Interact`), the seer join (`RunTownAction`, about lines 280-309) and the talk and switch briefs. `DDRules.h/.cpp` is named by the seer join (FDDTuning after line 68; charisma parsing around 419; shop rules around 1545) and by the negotiation and dungeon-rest briefs.
- **Data files (STATIC).** `words.json` is named by the chests, minimap, rest and switch briefs; `rules.json`-style data by the rest and talk briefs. Every piece that adds a visible line edits it. Two JSON edits at once can corrupt the file or silently drop one piece's words.
- **Low-risk pairs (STATIC).** Hands (`DDViewArms.cpp`, `DDBodies.cpp` around line 89, `DDDemoCharacter.cpp` lines 314-378, the plugin's `ddfloor_torches.cpp`) touch almost nothing the save path uses. The design-only briefs (`sys-day`, `sys-talk`, `world-floor`, `ai-watchers`, `ui-screens`) write only into `work/T008/design/` and `parts_in/`, so they can run beside any engineer.
- **Hot-file counts (STATIC).** Grep of the T008 briefs: `DDGameTypes.h`, `DDGameStore*`, `DDDemoDirector`, `DDDemoHUD.cpp`, `DDDemoCharacter`, `DDRules`, `DDTalker.cpp`, `DDViewArms.cpp`, `DDBodies.cpp`, `DDDemoGameMode.cpp`, `DDSceneCarry.cpp`, `DDMenu.cpp`, `words.json` and `DDChest.*` appear across six briefs (about ten mentions).
- **Live evidence (STATIC, not yet read in full).** A Grep for overlap wording in `work/T008/live/` returned live streams from `sw-chests-2`, `sw-hands`, `sw-hobb`, `sw-minimap`, `collision-map`, the analyst's `systems-01` and `qa-firstplay`, and the checker reports `20261225T112917Z` and `20261225T113954Z`. I did not open these, so I have not confirmed whether they show a real clash. The T008 records do not yet show a file collision that happened.
- **Earlier history (STATIC).** The T003 record `work/T003/analysis/systems_40.md` shows a QA run overwriting a shared result file, `Tests/doors_checks_result.txt`. That is the same kind of hazard in the test folder.

## Patterns

The collisions are on the save struct, not in the features. Each piece is separate in logic, but each one has to add a field and a save line in the same few places. This is inferred from the join files, which all name the same four lines. The same goes for words and rules data: every piece adds lines to one JSON file. I infer that the main risk is two engineers both editing the "same" block at once, and that the Unreal build lock (one editor, `t008-one-editor.md`) turns that into waits and retries rather than silent merges. That inference has not been tested.

## Map: which pieces touch which files

| File | Pieces that touch it | Risk |
|---|---|---|
| `DDGameTypes.h` | hobb, seer, minimap, chests | HIGH: one struct, four additions |
| `DDGameStore.cpp` (save/load) | hobb, seer, minimap, chests | HIGH |
| `DDGameStore.h` (includes, public) | hobb, seer, chests | MEDIUM |
| `DDGameStore_World.cpp` (`AdvanceDay`) | hobb, rest, chests (PickBonus wrapper) | HIGH: the day spine |
| `DDDemoDirector.cpp/.h` | chests (SafeLocation, AddMessage), minimap (floor load, fog), rest | MEDIUM |
| `DDTalker.cpp/.h` | hobb, seer, switch, talk | MEDIUM |
| `DDRules.h/.cpp` | seer, rest, talk | MEDIUM |
| `DDDemoHUD.cpp` | minimap, screens, hands | MEDIUM |
| `DDDemoCharacter.cpp/.h` | minimap (M key), hands (torch), switch (Escape) | MEDIUM |
| `words.json`, rules data | all code pieces | HIGH for corruption, LOW for logic |
| `DDViewArms.cpp`, `DDBodies.cpp` | hands only | LOW |
| `DDChest.cpp`, `DDDemoGameMode.cpp`, `DDSceneCarry.cpp` | chests | LOW (one piece) |

## Pairs that can safely go side by side (STATIC, from the briefs)

- Hands with chests (different files; the chest test is a copy of `t007_chest_test.py`, so it is a new file).
- Any design-only brief (`sys-day`, `sys-talk`, `world-floor`, `ai-watchers`, `ui-screens`) with any engineer, because these write only design or `parts_in` files.
- Seer's logic files (`DDSeer.h/.cpp`, new) with minimap's new files (`DDMinimap.h/.cpp`), until their joins begin.

## Pairs that must not run together

- Hobb join with seer join: both change `DDGameTypes.h`, `DDGameStore.cpp` and `DDTalker.cpp`.
- Minimap join with chests join: both change the save struct and `DDGameStore.cpp` save/load, and both touch `DDDemoDirector`.
- Rest (`AdvanceDay`) with Hobb: both change the day function.
- Any two joins that edit `words.json` at once.

## A good order (PROPOSAL)

1. `sys-day` (design files only; this sets the day rules that `AdvanceDay` depends on).
2. Hobb join, alone on the save struct and `AdvanceDay`.
3. Rest, after Hobb has landed, because it changes the same function.
4. Seer join, then minimap join, one at a time on the save struct.
5. Chests join (its second brief) after minimap, so the save struct has settled.
6. Hands, and the switch and screens work, in parallel with any of the above, since they touch little of the save path.
7. Design-only briefs (`world-floor`, `sys-talk`, `ai-watchers`, `ui-screens`) at any point; their output goes to the engineers when it is ready.

## The two files most likely to break, and what would make them safer (PROPOSAL)

1. **`DDGameTypes.h` and the save/load block in `DDGameStore.cpp`.** Mitigation: one owner for the save struct at a time, with the join done as one batch per piece, merged in the order above. A join must not start until the previous join has built and its save/load test has passed. Each join adds its fields in its own named block (for example, a comment marking the start and end of its section), so that a diff of two joins stays readable.
2. **`DDGameStore_World.cpp` (`AdvanceDay`).** Mitigation: Hobb and rest are sequenced, not parallel; whoever joins second reads the function fresh and does not reuse a stale copy from its brief.

A third hazard, lower but real, is the shared `words.json` and rules data. Mitigation: each piece adds its words in a separate, named section, and the test checks that the file still parses after each join.

## What I would do if it were mine to arrange (PROPOSAL)

I would give the save struct and the save/load code to one software engineer for the rest of T008, and let every other piece request a field there through a short join brief, not edit the file directly. I would run the design briefs now, since they are cheap and have no file contention. I would keep one editor at a time, as the one-editor note says, and I would have the QA tester run the save/load round-trip after each join, so a broken save is caught on the join that broke it. I would not add more pieces to the day function until the Hobb join and its test have passed.

**This changes ownership, so it needs the developer's approval.** The alternative is to keep the current structure and accept more waits on the one-editor lock.

## Questions for the developer

- Do you want one engineer to own the save struct and the store files for the rest of T008, with other pieces asking through join briefs?
- Are the Hobb, seer, minimap and chests joins already in progress in parallel, and has any of them touched `DDGameTypes.h` yet? The records I read do not say.

## ISSUES

- Bash `ls` and `wc` on `/mnt/c/src/a8_freeform_unreal/...` were refused (outside the allowed folders). Line counts come from Grep, not `wc`. Output path listing is done with `ls` inside the crew folder.
- Live streams in `work/T008/live/` that mention overlap were not opened in full; a real clash is not yet confirmed.
- No build, editor run or test was done. All evidence here is STATIC.
- Owner for the save-struct ownership question: the developer (approval) and the Producer (routing).
- FACT-FINDERS: CTP - Is there evidence in T008 live streams (`sw-hobb`, `sw-chests-2`, `sw-minimap`, `sw-hands`) of two engineers editing the same file or save block, and did it cause a rebuild or a lost change? This decides whether the save-struct owner proposal is needed now.
