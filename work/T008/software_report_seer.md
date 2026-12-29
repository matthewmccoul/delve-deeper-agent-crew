version: 1
task: T008 (label T008-sw-seer-join), piece: seer
author role: development-software-engineer
status: built (compile only; not played, not tested)
inputs read: work/T008/briefs/T008-sw-seer-join.md; work/T007/parts_in/JOIN_seer.md; the project files named by JOIN items 1 to 11 (read by anchor, a few lines each); work/T007/packets/unfinished.md (end rows only)
evidence label: STATIC (join edits, line-count check of DDSeer files); EXECUTED (build only, log below); SIMULATED (reading odds and costs, from the rules)

## What was joined (JOIN_seer.md items 1 to 11)
1. DDGameTypes.h: `SeerHints` (TArray<FString>) on the character, after Assessments.
2. DDGameStore.cpp save: `seer_hints` written with JStrArray.
3. DDGameStore.cpp load: `seer_hints` read with JStrings.
4. DDGameStore.h: `AddSeerHint`, `MarkSeerRead` declared.
5. DDGameStore_Play.cpp: AddSeerHint (keeps the last three) and MarkSeerRead (deed `seer_read`, one per hero per day).
6. DDRules.h: FDDTuning `SeerPrice = 8`, `SeerChance = 75`.
7. DDRules.cpp: reads the `seer` block (price, chance).
8. rules.json (plugin Content/Data): `"seer": { "price": 8, "chance": 75 }`.
9. DDSeer.cpp PriceFor: uses the shop buy rule `BuyPriceFor(SeerPrice, Mod(Cha))`; the local Charisma constants were removed.
10. DDTalker.cpp: `#include "DDSeer.h"`; RunTownAction branch `seer_read` calls DDSeer::Read and posts the line.
11. npc_dialogue.json "Pay for a reading": `"action": "seer_read"`, `"unfinished": ""`.

Item 12 (Hobb rumours through MakeHint) is NOT joined, as the brief says for this job.

## Build
- Command: `orchestration/unreal_build.sh`
- Final log: work/unreal_logs/build_20261225T131017Z.log, EXIT=0, "Result: Succeeded".
- Earlier red logs (EXIT=6) came from other engineers' files in progress (DDDemoCharacter.cpp GetHUD; DDMinimap.cpp Canvas and DrawLarge signature), and one DLL lock (UnrealEditor.exe holding UnrealEditor-DelveDeeperTest.dll, error 9001 / LNK1104), waited out with sleep 60. I did not change those files. The owners fixed theirs while I waited.

## Open items
- Narrative conflict: the talk posts "The cards want gold before they speak. Not today, the purse isn't open." before the reading, so the seer says "Not today" and then reads. Owner: Narrative Designer (Producer to route). I did not write narrative text.
- DDSeer::Offer is not wired (no confirm step). Owner: Software Engineer in the next job, with the UI/UX Designer for the menu.
- Hero journal: the last three hints are kept on the character as a stand-in. Owner: Systems Designer and UI/UX to confirm.
- Byte-exact check of DDSeer.h and DDSeer.cpp against work/T007/parts_in/ NOT RUN: only line counts were compared (cp and wc are refused in this session). DDSeer.h 61 lines, DDSeer.cpp 466 lines, in both places.
- Not played: NOT RUN in the editor or in play. Playing and QA are the next job.

## Packet row
Added at the end of work/T007/packets/unfinished.md (line 148).
