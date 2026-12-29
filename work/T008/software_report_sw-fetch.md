version: 1
task: T008
job: T008-sw-fetch
piece: day
author: development-software-engineer
status: blocked (build fails outside this piece; test not run)
inputs read: work/T008/briefs/T008-sw-fetch.md; work/T008/reviews/systems-day.md; the sendback-6 inquiry brief; DDBodies.cpp/.h; DDGameStore_World.cpp; DDGameStore.h; DDGameTypes.h; DDMenuShop.cpp; DDSeer.cpp; DDTalker.cpp; DDServiceTown.cpp; words.json; npc_dialogue.json; Tests/dd_moves.py; Tests/t008_death_page_test.py; temp_notes t008-*.md
evidence label: STATIC for every edit below; EXECUTED for the one build run (failed); nothing tested

## Summary
Switch now sends a second hero to the body, and no timed return was built. Six brief items were worked:
1. Test written (`Tests/t008_fetch_test.py`), NOT RUN: the build it needs fails.
2. Body reach/visibility: not changed, because no test has shown a problem.
3. Switch line says where the body lies: done, STATIC.
4. Seer lists a body being fetched: done, STATIC.
5. Two T007 probe lines removed from DDMenuShop.cpp: done, STATIC.
6. Body already at the healer: the page says the hero waits there for the fee, and nobody is sent: done, STATIC.

## Edits (all STATIC, uncompiled)
- `Source/DelveDeeperTest/DDGameStore_World.cpp`: ChooseSwitch says `switch_where_town` or `switch_where_dungeon` with the body's name. BringBodyHome, ReviveCharacter and AdvanceDay were read and not changed.
- `Source/DelveDeeperTest/DDMenuShop.cpp`: item 5 probes removed (SwitchNow/bByKeys and the two UE_LOG "T007 death switch" lines). Item 6: early return when the body is not Lying (hides Switch, the list and New character); Continue after Wait closes the Switch list; a click on a living hero calls ChooseSwitch and switches only when it returns true. Leftover comments "// T007 mend-4" remain (harmless).
- `Source/DelveDeeperTest/DDSeer.cpp` (~line 540): body list includes Lying, Waiting and Retrieving.
- `Plugins/DelveDeeperContent/Content/Data/words.json`: `body_found`, `switch_where_town`, `switch_where_dungeon`, `revive_waits_for_gold`, `ui.death.at_healer`, updated `ui.help.death`. The Hobb name is not checked in these lines.
- `Tests/t008_fetch_test.py`: new. It reads body fields in snake_case (character_id, state, place, return_day, retriever_id) and calls GetPromptText on the body actor. Both are UNVERIFIED in the editor. It takes one picture, `body_on_floor`.

No change to DDBodies.h/.cpp, DDTalker.cpp or DDServiceTown.cpp was needed.

## Build (EXECUTED, failed)
`orchestration/unreal_build.sh`, log `work/unreal_logs/build_20261225T190256Z.log`, EXIT=6 (Result: Failed, OtherCompilationError).
Error: `DDViewArms.cpp(314,47): error C2248: 'ADDDemoGameMode::IsTownWorld': cannot access private member`. The call is in the T008 hand-tint code (sw-hand-cold-3, DDViewArms.cpp lines 310-316); `IsTownWorld` is declared private at DDDemoGameMode.h line 33.
I did not edit DDViewArms.cpp or DDDemoGameMode.h: neither is in my brief, and the hand-tint owner may still be editing them. The build stopped at 1 of 4 actions, so my edited files were not confirmed compiled.
Fix options for the owner: make `IsTownWorld` public in DDDemoGameMode.h, or have DDViewArms read the town state another way. Then rebuild.

## Test (NOT RUN)
`Tests/t008_fetch_test.py` was not run because the build is not linked. Planned: hero dies in the mine; Switch to a second hero; second hero goes down; stands at the body; E; body Home in Town; healer revives the dead hero for 10 gold. Body state is checked after each step.
Results would land in `Saved/Screenshots/T008/t008_fetch_test_results.txt`. Picture `body_on_floor.png` is not taken.

## Gap table (this piece)
| Item | State | Evidence |
|---|---|---|
| 1 test | written, NOT RUN | Tests/t008_fetch_test.py |
| 2 reach/visibility | not tested, not changed | none |
| 3 where line | done, STATIC | DDGameStore_World.cpp ChooseSwitch; words.json switch_where_* |
| 4 seer list | done, STATIC | DDSeer.cpp ~540 |
| 5 probes removed | done, STATIC | DDMenuShop.cpp |
| 6 at healer | done, STATIC | DDMenuShop.cpp death page; ui.death.at_healer |

## ISSUES
- Build blocked by DDViewArms.cpp line 314 (private IsTownWorld). Owner: T008 hand-tint piece (sw-hand-cold-3). Producer to route.
- Design conflict, not mine to resolve: with the body at the healer and no gold, the page hides Switch and "New character", so a dead hero with no gold has no action. The old route was another living hero paying through the Switch list. Producer/user to decide who may pay.
- Open design question: may a Switch fetch take time or carry risk? The GDD leaves this open, and I built it with no time or risk (walk down and press E). Producer/developer to decide; not a rule I may set.
- Systems Designer's review (systems-day.md item 1.1) says the body "can never be revived"; that is wrong per the Analyst (CarryHome works). Systems Designer to correct.
- Unverified in the editor: body field names in Python, GetPromptText on the body actor, whether the page can be closed and what a death tick does on reopen.
- Unfinished-packets row added: work/T007/packets/unfinished.md (last row, sw-fetch).
- Not run: permanent-death branch, Hobb naming in these lines, the switch line's text in Python, the healer's revive message.
- FACT-FINDERS: none requested.

## Files
- work/T008/software_report_sw-fetch.md (this file)
- Tests/t008_fetch_test.py (project)
- work/T007/packets/unfinished.md (row added)
