version: 1
task: T008
piece: morning
author: development-software-engineer
status: built
inputs read: work/T008/briefs/T008-sw-morning-words.md; work/T008/design/decisions-words.md; temp notes t008-one-editor, t008-write-once, t008-small-jobs, t008-side-by-side, t008-trade-lines; DDWatchers.cpp, DDGameStore_Play.cpp, DDMenuShop.cpp, DDGameStore_World.cpp (ItemNameOf), DDRules.h (Word, FindItem)
evidence label: STATIC (inspection, grep) and EXECUTED (build, log below). Nothing was played or tested.

## What changed (three small edits, written straight into the game source; no copies in work/)

1. **Gift morning line** - `Source/DelveDeeperTest/DDWatchers.cpp`
   - New helper `GiftMorningLine(Config, GiftMonster)` (just above `PlaceGift`). It picks one of the three god lines by `Config.Id` (god_good, god_neutral, god_evil), with `{monsters}` replaced by the creature's lower-case name plus "s" (name from `FDDRules::Word("monsters.<id>.name")`). The item is not named.
   - `PlaceGift` now adds a morning record (`GMorning`) with Magnitude 1000000, so `MorningLines()` sorts it first. The record is added after the existing debug log, and `AssessAll` resets `GMorning` before judging (line ~1019), so the record survives to the next morning page.
2. **Kill message** - `Source/DelveDeeperTest/DDGameStore_Play.cpp`, gift loop in `ResolveMonsterKill`
   - Adds `OnMessage.Broadcast("The <monster> drops something it had no business carrying: <item>.")` with the singular lower-case creature name and the item's `FDDItem::Name` (id as fallback, as `ItemNameOf` does). No god is named. The developer `LogEvent` is kept. The pile drop code is unchanged.
3. **Quiet morning line** - `Source/DelveDeeperTest/DDMenuShop.cpp`, `AddTownTalks`
   - The empty-page line is replaced by one of the three quiet lines, chosen by `FMath::Abs(Day) % 3`. The lines are hard-coded, as the decision allows; `watcher_lines.json` was not touched.
   - The page header comment was updated to match.

## Checks run

- STATIC: `grep "Nothing you did was noticed"` across `Source/DelveDeeperTest` now finds no player-visible text. The old sentence was removed from the comments too.
- EXECUTED: `orchestration/unreal_build.sh` (one run, the only build). Result: Succeeded, exit 0. Log: `work/unreal_logs/build_20261227T092848Z.log`. Compiled DDAssets.cpp, DDGameStore_Play.cpp, DDMenuShop.cpp, DDWatchers.cpp. No warning, error, C4458 or C4456 in the log.

## Test criteria for QA (NOT RUN by me)

1. Make a god friendly, then pass nights until a gift is placed. The next morning page shows that god's gift line first, with the real creature name in plural, no `{` left, and no item named.
2. Kill that creature. The item lies in its own pile beside the usual loot. The message log shows `The <creature> drops something it had no business carrying: <item>.` with no god name.
3. After a night with no band move, the morning page shows one of the three quiet lines (rotating by day). The phrase "Nothing you did was noticed." appears nowhere.

## NOT RUN

- No game run, no `unreal_test.sh`, no screenshot. Nothing is marked tested. QA does that.
- The stand-in gift pick and the god lines were not exercised in play.
- The morning page was not seen on screen.

## Open ISSUES

- `FDDRules::Word` with a missing `monsters.<id>.name` key: the fallback text is not confirmed. All three gift monsters (mon_1..mon_3) have words.json names, so this should not arise in play.
- Quiet and gift lines are hard-coded, not in `watcher_lines.json`. Moving them to data is a later polish item (lead: polish can wait).
- Nothing was asked of the fact-finders; no line in this piece was unsure.

## Outputs

- `Source/DelveDeeperTest/DDWatchers.cpp` (edited)
- `Source/DelveDeeperTest/DDGameStore_Play.cpp` (edited)
- `Source/DelveDeeperTest/DDMenuShop.cpp` (edited)
- `work/T008/software_report_morning.md` (this file)
- `work/unreal_logs/build_20261227T092848Z.log` (build log)
