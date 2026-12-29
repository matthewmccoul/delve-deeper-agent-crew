version: 1
task: T008
piece: hobb
author: development-software-engineer
status: built (build only; not tested)
inputs read: work/T008/briefs/T008-sw-hobb-rumor.md; work/T008/design/decisions-rules.md (decision 2); Source/DelveDeeperTest/DDWatchers.cpp and DDWatchers.h; Plugins/DelveDeeperContent/Content/Data/watcher_lines.json, watchers.json, seer_lines.json; Source/DelveDeeperTest/DDSeer.cpp (FillRumour, standing pool)
evidence label: STATIC (code read) and build-only (see Build). Nothing was played or tested in the editor.

# Hobb: one rumour per hero per day (decision 2)

## What changed
Files written in `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/`:

1. `DDWatchers.h`: `HobbRumour` now takes `int32 Day`. Its comment states decision 2.
2. `DDWatchers.cpp`:
   - Removed the turn cursor `GRumourTurn` (each ask used to advance it, so asks on one day gave different lines).
   - Added `FHobbRumourToday { int32 Day; FString Text; }` and `GRumourToday` (per character id). It holds the rumour given on a day.
   - `HobbRumour(World, CharacterId, State, Day)`:
     - If the hero already has a rumour for this `Day` with text, that text is returned (same day, same words).
     - Otherwise it builds the pool as before (tier by band; "useful" lines filled by `DDSeer::FillRumour`).
     - New: for threatening, neutral, friendly and allied, `AddStandingRumours(BandKey(Band), Pool)` adds god-standing lines from `seer_lines.json` (`hints.god_standing.<stage>`). Lines that mention "cards" are skipped, because Hobb is not the seer. Hostile adds nothing.
     - The line is picked at random (`FRandomStream`, `GenerateNewSeed`), then stored with the day.
   - `UDDGameStore::HobbStep`, Rumour branch: now calls `HobbRumour(..., Day)`. `Day` is `GetDay()`, which only moves on a rest attempt or a Wait, so the new rumour comes after the next day advance.

No shared file was edited (`DDGameTypes.h`, `DDGameStore.cpp/.h`, `DDDemoDirector.cpp`, `DDTalker.cpp`, `words.json`): the rumour call already goes through `HobbStep` and an empty result already keeps the subject's lines (DDTalker.cpp ~257–266).

## Lines are found (checked)
- Hobb's band lines are read from `watcher_lines.json` → `hobb_teague` → `hobb_bands.<band>` (`ReadHobbLines`, DDWatchers.cpp ~185–239). That path matches the file.
- Morning-after lines use `hobb_teague.hobb_bands.<band>.morning_after` (`MorningPath`, ~420). That matches the file.
- Standing lines use `seer_lines.json` → `hints` → `god_standing` → `<stage>` (`AddStandingRumours`). That matches the file.
- Mismatch, not fixed: `watchers.json` Hobb `line_keys` (`band_up: "hobb.morning_after.up"`, `band_down: "hobb.morning_after.down"`, `rumour_by_band: "hobb_teague.rumours_by_stage"`, `greeting_by_band: "hobb.greeting_by_stage"`, `gift_thanks: "hobb.gave_coin"`) do not match the real paths. Code reads `line_keys.band_up/band_down` only as the valid LineKey tokens an assessment may return (DDWatchersAll.cpp ~221–224, 358–359, 412–415). Nothing looks text up by these paths. `rumours_by_stage` in `watcher_lines.json` (~line 232) is not read by code. The text that players see is correct. I did not edit `watchers.json`; the data owner should align the names if the assessment is to emit them.

## Decisions I made (rough, for the team to confirm)
- The "cards" wording: seer god-standing lines that mention "cards" are not used for Hobb (3 lines: neutral, friendly, allied). Narrative should write Hobb-specific standing lines.
- Hostile keeps its "none" tier: no rumour. See ISSUES: this differs from decision 2's wording ("one new rumour per day"). Not changed here.
- Rumour stays in memory. A reload forgets it, which gives one extra rumour in a day (harmless, as the design note says).
- The day's rumour may repeat yesterday's line (pick is random each day, not a no-repeat rule).

## Build
- Build 1 (the intended one): `orchestration/unreal_build.sh`. Log `work/unreal_logs/build_20261227T074012Z.log`. Result: Succeeded, exit 0. DDWatchers.cpp was compiled [31/35] and the DLL linked after my edits.
- Build 2 (by mistake): I started `unreal_build.sh` a second time while build 1 was running. Log `work/unreal_logs/build_20261227T074326Z.log`. Result: Succeeded, exit 0. It recompiled 5 other files (DDAmbush, DDCombat, DDDemoCharacter, DDDemoHUD, DDMenu) that another agent had changed, so it was not "up to date" and was not a repeat of mine. No harm seen; noted here so the build count is right.
- Not checked: DLL timestamp (the source tree is on the Windows side and `ls` was refused for it). The build log is the evidence instead.

## Editor log
`python3 -I orchestration/editor_log.py` gave 4 warnings: a D3D12 TSR driver note, two DDEVENT minimap footprint overlaps (foreman_office/puzzle_clue_site at 5,2; smelter_hall/puzzle_controls_site at 6,4), and a DeprecationWarning in `Tests/t008_look_e08_test.py:136`. These are from earlier runs in the shared log, not from this build. I ran no editor test, so I cannot say they are new. The minimap overlaps are not part of this piece; the owner should look at them.

## NOT RUN
- No editor test of the rumour (same-day repeat, next-day change, Hostile gives none, standing lines appear for threatening and up). Logic is STATIC only. QA should test: ask Hobb twice on one day (same text); rest or Wait, ask again (new pick possible); repeat across several days at each band.
- No check that a new day actually changes the text in play.
- No check that the random pick works at each band (pool sizes unknown in play).

## Open ISSUES
- Hostile: decision 2 says "each hero gets one new rumour per in-game day", but hostile has only "none" in the team data and code keeps that. Owner: team (Systems Designer / Narrative) to decide whether hostile gets a rumour.
- "cards" lines: Narrative to write Hobb-specific god-standing lines (the seer's lines are skipped for him). Owner: Narrative Designer.
- `watchers.json` Hobb `line_keys` names do not match `watcher_lines.json`. Owner: data owner / AI Integration Engineer, if the assessment will emit them.
- QA to test the rumour rule (see NOT RUN).
- Editor-log items above (minimap overlaps) belong to another piece.

FACT-FINDERS: research - Does the GDD or the team's decisions say whether Hobb should give a rumour to a hostile hero (decision 2 says every hero gets one a day; the GDD says the beggar gives rumours but hostility is not defined for them), and which god-standing lines fit Hobb (not the seer)? Needed so the Narrative and Systems owners can decide the hostile case and the wording before QA tests it.

## Ledger
Not checked (agent_design/tests/run_ledger.csv was not part of this brief).
