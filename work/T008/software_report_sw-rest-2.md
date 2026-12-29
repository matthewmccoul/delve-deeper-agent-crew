version: 0.1
task: T008
piece: dungeon-rest
author role: development-software-engineer (standard work)
status: blocked
inputs read: work/T008/briefs/T008-sw-rest-2.md; work/T008/software_report_sw-rest.md; temp notes for T008 (via hook); Source/DelveDeeperTest/DDGameStore_World.cpp (DungeonRest, lines ~231-261); Source/DelveDeeperTest/DDMenuShop.cpp (BuildInn pattern, lines ~498-540); Source/DelveDeeperTest/DDSceneCreature.h (EState, lines ~20-119)
evidence label: STATIC (inspection only). Nothing was built, run or tested in this run.

# Dungeon rest key and ambush: run report (sw-rest-2)

## Result
BLOCKED. This run ran out of working room before any change was made. No file under `Source/`, `Plugins/` or `Tests/` was edited, no build was run, and no test was written or run. Nothing here shows the feature works.

## What is already in place (from the earlier run, STATIC)
- `DDGameStore_World.cpp` `UDDGameStore::DungeonRest(const FString& CharacterId, bool bHunted)` exists. It refuses when the store has no game, there is no character, the character is dead, the place is not the dungeon, or `bHunted` is true. It rolls the ambush first. An ambush advances one day, logs it and gives nothing. A safe rest heals `DungeonHealBase + Con` (capped at max HP), refills mana, applies pending levels, advances one day and logs it.
- `DDGameTypes.h` has `EDDRestOutcome` (Refused, Rested, Ambushed).
- `DDGameStore.h` line ~187 declares `DungeonRest` as a `BlueprintCallable` UFUNCTION.
- `rules.json` has `dungeon_rest` (days 1, ambush_chance_pct 25, heal_base 10). These are PROPOSAL values, not approved.
- The earlier build of those pieces compiled ("Target is up to date", EXIT=0; log `work/unreal_logs/build_20261225T161113Z.log`).

## What is NOT done (from the brief)
1. **Key Z.** Not added. Z is confirmed free in `DDDemoCharacter.cpp` (key map lines ~145-162; BindAction lines ~189-211). Plan: a new `UInputAction` for rest, `MapKey(EKeys::Z)`, a `BindAction` to a handler that checks "dungeon, not dead", computes "hunted", and opens a question page.
2. **Question page.** Not built. Plan: copy the `BuildInn` pattern in `DDMenuShop.cpp` (Title, Yes and No buttons in `DDMenuStyle::Row`, `Panel` and `Column`, and a close through `UDDMenu::Get(World)->Close()`). Yes calls `DungeonRest`. The one plain sentence must say the rest can be broken.
3. **Hunted refusal.** Not built. Plan: "hunted" = any live `ADDSceneCreature` in this level whose state is `Notice`, `Chase`, `WindUp` or `Strike`. `Return`, `Dying` and `Dead` do not count (per the Producer's definition: a creature that has not noticed the hero does not count). The refusal message goes through `DDDemoDirector` (`AddMessage` / `PostTalk`) and the store does nothing.
4. **Ambush spawn.** Not built. Plan: pick one creature group of a kind that lives in the same area as the hero (`work/T008/design/floor.json`), place one awake member a few steps away on the `AddFigure` path (`DDSceneLayout.cpp` ~373, spawn sites ~568 and ~734), call `SetIdentity` and `SetFightClips`, and start the usual fight. Still needs: how a group carries its area, and the spawn spot rules.
5. **Words.** Not added. The sentences go in `Plugins/DelveDeeperContent/Content/Data/words.json`. Plain stand-in words are allowed; they must be listed here for the Narrative Designer. None are written yet.
6. **Test.** `Tests/t008_rest_test.py` is not written. Plan: use the moves in `Tests/dd_moves.py` (its function names were not read yet). Heal before each step, rest until one safe rest and one ambush, check HP, day and level after each, check a hunted hero is refused, and take one picture of the question and one of the ambush. Results go to `Saved/Screenshots/T008/t008_rest_test_results.txt`.
7. **Build, run, editor log.** Not done. Required: `orchestration/unreal_build.sh` in the background (retry on link lock with `sleep 60`, up to ten times), then `orchestration/unreal_test.sh t008_rest_test.py` in the background, look at one picture before any next test, then `python3 -I orchestration/editor_log.py`.

## Words for the Narrative Designer
None written yet. Needed lines: the rest question (one sentence: the rest can be broken, with Yes and No), the Yes and No labels, the ambush line, and the hunted refusal line.

## Out of scope (do not do here)
- Deed area (`FDDDeed.Area`) and monster suppression: the next job.
- Killing many of a kind so fewer come back: the next job.
- Fatigue: no number yet; left out.
- `InnRest` and `DungeonRest` both call `AdvanceDay` and `ApplyPendingLevels`: the brief says that is fine; left as is.

## Open items
- ISSUES (owner: Producer): the run budget ended before the key, page, ambush, words, test, build and run. Needs a fresh run for items 1-7 above, ideally split: one piece for the key and page (DDDemoCharacter, a new page), one for the ambush spawn (DDSceneLayout), one for words and the test. Shared files (`DDGameTypes.h`, `DDGameStore.cpp/.h`, `DDDemoDirector.cpp`, `DDTalker.cpp`, `words.json`) need small Edits only, per the T008 temp note.
- ISSUES (owner: Systems Designer): the ambush and hunted rules are PROPOSAL values; the ambush chance (25%) and the "few steps away" distance need approval. Fatigue is TBD.
- ISSUES (owner: Producer): "nearby" is taken as the same area in `floor.json`; confirm before the ambush spawn is written.

## Ledger
`agent_design/tests/run_ledger.csv`, label prefix T008 (rows for the earlier sw-rest run).

## Output check
Run `ls` on this report after writing (see below).

STATUS: blocked
OUTPUTS: work/T008/software_report_sw-rest-2.md
ISSUES: see Open items above. Owner for the next run: Producer.
