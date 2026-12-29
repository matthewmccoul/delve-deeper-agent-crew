Version 1 · Task T008 · Author: development-software-engineer · piece: dungeon-rest (key) · Status: needs-revision (compile not confirmed)
Inputs read: work/T008/briefs/T008-sw-rest-key.md; work/T008/software_report_sw-rest-2.md; the DDDemoCharacter, DDMenu, DDMenuShop, DDGameStore_World and DDSceneCreature sources; words.json; temp notes for T008.
Evidence label: STATIC (code written and read back by edit tool only). No build has compiled these changes. No test has been run.

## What was changed (STATIC)
- Key Z: `DDDemoCharacter.h` declares `RestKey()` and `UInputAction* RestAction`. `DDDemoCharacter.cpp` makes `RestAction`, maps `EKeys::Z` and binds `ETriggerEvent::Started` to `RestKey`. Includes `DDSceneCreature.h`.
- Hunted check: `DDSceneCreature.h` adds `IsHunting()` (not dead, and state Notice, Chase, WindUp or Strike). `RestKey()` returns early if a page is open or in town. It refuses with `rest.hunted` if any `ADDSceneCreature` in the world is hunting, and does not call the store. Otherwise it opens the `rest` page.
- Question page: `DDMenu.h` declares `DDMenuPages::Rest`. `DDMenu.cpp` lists `rest` as a full page and dispatches it. `DDMenuShop.cpp` adds `FRestSelection`, `BuildRest` and `DDMenuPages::Rest`, copied from the inn page. Yes calls `UDDGameStore::DungeonRest(CharId, false)`. Rested shows the day and the wake line with Continue. Ambushed closes the page, says `rest.ambush` and calls `DDAmbush::Begin`. No closes the page.
- Words: `words.json` gets `rest.ask`, `rest.wake`, `rest.ambush`, `rest.hunted`, `rest.failed`. These are stand-in lines for the Narrative Designer.
- Ambush stub: `DDAmbush.h` and `DDAmbush.cpp`, with an empty `DDAmbush::Begin(UWorld*)`.

## Build (EXECUTED, but it did not compile these changes)
- `work/unreal_logs/build_20261225T165846Z.log`: exit 0, "Target is up to date", 0 actions. No compile lines.
- `work/unreal_logs/build_20261225T165905Z.log`: the same. My touch commands on files outside the crew folder were refused for approval, so I could not force a rebuild that way.
- Result: the build is NOT confirmed. No compile error is known, and none has been seen, because nothing compiled.

## Not done
- `Tests/t008_rest_test.py`: not written, not run. No screenshots.
- `python3 -I orchestration/editor_log.py`: not run.
- Ledger row in `agent_design/tests/run_ledger.csv`: not written.

## Issues
- The build does not pick up source changes (see logs above). Owner: Producer and Systems Analyst (FACT-FINDERS: development systems analyst; ask why UnrealBuildTool reports "Target is up to date" with 0 actions after source edits in the WSL-mounted project, and how to force a rebuild without touching files outside the crew folder).
- `DDMenuShop.cpp` changed on disk after my edit, by another engineer. I did not revert it. Owner: Producer, to confirm both sets of changes are kept.
- Systems Designer: the 25% ambush chance and the "nearby" distance are PROPOSAL values from `rules.json`. Z does nothing in town (the inn is the town rest); confirm this is intended.
- Narrative Designer: the five `rest.*` lines are stand-ins.
- The `DDAmbush::Begin` body is empty by design. The ambush fight is the next job.
