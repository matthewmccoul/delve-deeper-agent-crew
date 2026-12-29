version: 1
task: T008
author: development-software-engineer (job T008-sw-shop-key, piece watchers)
status: blocked (build failed in a file outside this piece)
inputs read: work/T008/briefs/T008-sw-shop-key.md; demo_done_list.md item 12; watchers.json shopkeeper block; DDGameStore_World.cpp ShopBuy/ShopSell; DDRules.h; DDWatchers.cpp line 145; DDWatchersAll.cpp/.h lines 215 and 20
evidence: STATIC for the edits; the build ran and failed (log: /tmp/claude-1000/-home-matth-ELVTR-AI-Dev-Course-crew-a8-freeform/346c046b-cb67-4599-abad-0091cde7e826/tasks/b0mgpn7ef.output, EXIT=6)

## What changed (STATIC)
1. Done-list item 12, "sold:low" deed now reaches the judgment. `DDGameStore_World.cpp` `ShopSell`, after the `sold:rare` line: `if (Price < Rules.BuyPrice(ItemId)) { AddDeed(*Character, TEXT("sold:low"), 1); }`. The price is the final price after haggling, so a won haggle that lifts a sale to base value or above does not count. Rule text in watchers.json already says "less than its base value"; no change there.
2. `max_per_night` default aligned to 1: `DDWatchersAll.cpp` line 215 (was 0) and `DDWatchersAll.h` `MaxPerNight` (was 0). `DDWatchers.cpp` line 145 already defaulted to 1. All six shopkeeper deeds set `max_per_night` explicitly, so no current count changes.
3. Decision record: `work/T008/design/decisions-sold-low.md` (labelled PROPOSAL, recorded as the team's decision).

## Build (EXECUTED, failed)
`orchestration/unreal_build.sh` ran once, in background. Result: `Failed (OtherCompilationError)`, EXIT=6. The only errors are in `DDTownFigure.cpp` lines 136 and 283 (C4458, "declaration of 'Id' hides class member"). That file is not in this piece and I did not touch it. No error names any file I edited. The build stopped at that file, so my files may not have been compiled in full. The DLL is therefore stale: the editor test was NOT RUN.

## Tests
- Editor test of the new sold:low deed: NOT RUN (build failed; no stale-DLL test made).
- Live judge path: DDWatchers.cpp is the live loader (line 145). DDWatchersAll is the stand-in with the same JSON. Which of the two calls the nightly judgment was not traced fully.

## Open items
- ISSUES (owner: Producer, to route to whoever owns `DDTownFigure.cpp`): the C4458 errors on `Id` in `DDTownFigure.cpp` lines 136 and 283 block the build. The fix belongs to that piece's owner (rename the local or the member). I have not edited it.
- After that fix: rebuild once, then run one test that sells an item and checks the `sold:low` count.

FACT-FINDERS: none requested.
