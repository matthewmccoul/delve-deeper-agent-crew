version: 1
task: T008
run: T008-sw-errands-4
piece: watchers (errand rules: ore lift, slay, bring, reward, deeds, withdrawal, migration)
author role: development-software-engineer
status: built (not seen-working; the Producer marks seen-working after review)
inputs read: work/T008/briefs/T008-sw-errands-4.md; work/T008/design/errand-rules.md (PROPOSAL); work/T008/design/decisions-errands.md; work/T008/software_report_sw-errands-2.md; work/T008/software_report_sw-errands-3.md; GDD 02 Game Mechanics (Systems; Death and Persistent World State), 03 AI Architecture, 04 Technical Strategy, Runtime AI: Daily Relationships; watchers.json; DDWatchers.cpp (caps ~645); DDGameStore_Play.cpp (AddDeed 668-690; ResolveMonsterKill 1053-1075); dungeon_layout.json; floor1_map_16.json; DDRules.cpp; DDGameStore.h/.cpp/_World.cpp/_Errand.cpp; DDTownFigure.h/.cpp; DDDemoDirector.cpp; Tests/dd_moves.py
evidence label: EXECUTED for the build and the 18-row test run (logs below); STATIC for the words, caps and Evil-god link; SIMULATED where stated.

## 1. Brief items, as they stand

| # | Brief point | State | Evidence |
|---|---|---|---|
| 1 | Director `Quest->Observe` uses `<hero>#r<round>` from round 1 | Done. `ErrandFigureKey` in DDDemoDirector.cpp returns `Store->ErrandOreLiftKey(active)`; figure prompt, action list, flow and the arrival loop `Quest->Observe(OreKey, ...)` all use it. Town figure uses `OreKeyHere()`. | EXECUTED: test row 13 `ore lift key hero#r1` PASS |
| 2 | Ten-day withdrawal at the daily update | Done. `ErrandWithdrawIdleAll()` is called in `AdvanceDay` (DDGameStore_World.cpp ~348) before `DDWatchers::AssessAll`. The grate press shows the withdraw notice once (`ErrandTakeWithdrawNotice`). | EXECUTED: rows 16, 17 PASS |
| 3 | Words are real: creature and item names from data, room name from data, never an id | Partly done. Creature names come from `FDDRules::Word("monsters.<id>.name")`; item names from `FDDRules::FindItem(...)->Name`; `{node_name}` comes from the floor-map node that dungeon_layout.json places the figure's spot in (`PlaceNameFor`, fallback "mine"). **Deviation:** dungeon_layout.json has no room-name field, so the room name is taken from the floor-map node name. Director messages still use no room name (NodeNames not wired in). | STATIC only (read of DDTownFigure.cpp). Not run. |
| 4 | Save from before today with a finished ore lift gets the next errand | Done in code. Town figure `Interact` calls `ErrandMigrateOreLift` when kind==2 and the core quest record is `completed`: kind -> 0, `ReadyDay = GetDay()-1`, so the slay is offered at once. The store-side migration is tested; the town-side trigger is not run. | EXECUTED (store side): row 18 PASS. Town trigger STATIC. |
| 5 | Deeds with points and nightly caps | Sent as they happen via `AddDeed`: errand:accepted +1 (cap 1/night), errand:done +3 (cap 2), errand:refused -1 (cap 1), errand:dropped -2 (cap 1); Evil god moves +2/-2 on done/refused per watchers.json. Caps are applied by `DDWatchers` (`Units = min(max(0, Count), MaxPerNight)`). | Deed counts EXECUTED (rows 6, 12, 16: errand:done 0->1, 1->2; errand:dropped 0->1). Caps and Evil-god move STATIC only. |
| 6 | One test script, no walking, covering the six cases; run and mend | Done. `Tests/t008_sw_errands4_test.py`. Run 18/18 PASS after two test-side fixes (below). No game code changed in this round. | EXECUTED: results file `Saved/Screenshots/T008/t008_sw_errands4_test_results.txt` |

## 2. Changes made (game project `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`)

- `Source/DelveDeeperTest/DDGameStore.h`: errand block ~245-289. Four functions made `UFUNCTION(BlueprintCallable, Category = "DD")` so the test can reach them: `ErrandTarget`, `ErrandKills`, `ErrandOreLiftKey`, `ErrandMigrateOreLift`. Property `ErrandRareChance = 0.10f`.
- `Source/DelveDeeperTest/DDGameStore_Errand.cpp` (364 lines): the errand rules (target and bring by round mod 3; AdvanceTurn 0 -> 1 -> 2 with Round+1; ErrandMayOffer; ErrandAccept; ErrandDecline; ErrandBringStatus (0 none, 1 spare in bag, 2 worn only); ErrandReport (slay needs a counted kill; bring removes one unequipped copy); ErrandFinish (turn on, deed errand:done, 10% rare roll over arm_mail/hlm_dwarf/shd_dwarf); ErrandNoteOreLift; ErrandOreLiftKey; ErrandMigrateOreLift; ErrandDropIfIdle (10 days from AcceptDay)).
- `Source/DelveDeeperTest/DDGameTypes.h`: `FDDErrandState.Kind` default 2 (0 slay, 1 bring, 2 ore lift).
- `Source/DelveDeeperTest/DDGameStore.cpp`: load default `errand_kind` = 2.
- `Source/DelveDeeperTest/DDGameStore_World.cpp`: `ErrandWithdrawIdleAll()` before `DDWatchers::AssessAll` in AdvanceDay.
- `Source/DelveDeeperTest/DDTownFigure.h/.cpp`: `OreKeyHere()`, `OfferHeardKey`; names via data; migration block in Interact.
- `Source/DelveDeeperTest/DDDemoDirector.cpp`: `ErrandFigureKey(UWorld*)` used by the figure prompt, action list, figure flow and arrival Observe.
- `Tests/t008_sw_errands4_test.py`: new, one script, no walking. Kills are made with `ResolveMonsterKill` at spots `fig_enc_mess_1_1` (mon_1) and `fig_enc_lift_1_1` (mon_3). Two test-side fixes this round:
  1. Row c setup: equipping the knife swaps the already-worn knife back into the bag, leaving a spare. The setup now removes spare `wpn_knife` copies from the bag until none remain, so "worn only" is really worn only. Without this, status 1 was correct and the cascade failed the later c rows.
  2. Row e: `m.call` does not return the out-parameter of `ErrandReport(FName&)`. The test now reads the result from a per-item bag diff of the rare items (0 -> 1 for arm_mail). The game roll was working; only the read was wrong.

No change to core (`dd::quest`) or to the plugin. No change to DDGodsAct.cpp or DDSceneLayout.cpp (other engineers' files).

## 3. Checks and evidence

- Build: `work/unreal_logs/build_20261227T091625Z.log`, line 65 `Result: Succeeded` (EXECUTED). No C++ change since that build (only Tests/ python changed), so no rebuild was needed. The wrapper exit code was not used as evidence.
- Test: `orchestration/unreal_test.sh t008_sw_errands4_test.py`, latest passing run (game 20261227-042623-0CBE06, hero Brann, warrior, id c1). Results file `Saved/Screenshots/T008/t008_sw_errands4_test_results.txt`: rows 1-18 PASS, END PASS. Session log for the last run: `work/unreal_logs/test_t008_sw_errands4_test_20261227T092557Z.log` (this file was empty when read; the results file is the record). EXECUTED.
- Editor log (`python3 -I orchestration/editor_log.py`), 7 warnings/errors after the run; none in errand code:
  - LogD3D12RHI TSR 16-bit VALU note (renderer info).
  - LogTemp `DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)` and `at 6,4 (smelter_hall, puzzle_controls_site)`: world layout, not mine.
  - LogTemp `[T008 ambush] 1: no free spot for creature 1 in entry_hall` and `no creature placed`: from another test's ambushed-rest run in the shared log.
  - LogPython `ambushed rest keeps fatigue | PASS`: another test.
  - LogCharacterMovement `Max iterations 8 hit ... DDDemoCharacter_0 Walking`: movement timestep warning.
- Screenshots: not taken. The checks are logic checks, not visual.

## 4. NOT RUN items

- Item 3 words: STATIC reading only. No run shows the text with names and the room name.
- Item 5 caps (1/night, 2/night, 1/night) and the Evil-god +2/-2 move: STATIC only. The test shows the deed counts move, not the caps or the god.
- The normal 10% reward roll (only the forced roll is checked). The forced-roll row proves the reward path.
- Town-side migration trigger (Interact with core quest `completed`): not run. The store-side migration is tested.
- Walkthrough and visual checks: out of scope per gdd-first.md.
- Director room names (NodeNames in DDDemoDirector ~291-310): not wired; director messages still have no room name.

## 5. Review findings and fixes

- Rule code (ErrandBringStatus, ErrandReport, ErrandFinish, ErrandOreLiftKey) was correct on the first run. The six FAILs of the first run were: c-row setup (test fault: spare knife from equip swap), c-row cascade (from the setup fault), and e-row parse (test fault: out-param not returned). Both fixed in the test; no game change.
- Key scheme confirmed: round 0 uses core key `hero`; round k >= 1 uses `hero#r<k>` in the store, director and town figure (row 13).

## 6. Decisions and open questions (for the team, not the lead)

The team decides these. Current choices are as in decisions-errands.md; the following stay OPEN:
- (a) Ore-lift gate for round >= 1: whether it waits for the next day (decisions-errands OPEN 3). Current code: not gated.
- (b) Withdrawn bring: whether the turn moves to the next ore lift (OPEN 4). Current code: yes, moves on.
- (c) Shared core `hero` record across characters and migration (OPEN 8). Pre-existing; not changed.
- (d) Same-day bring offer: current code gives `nothing_to_give` on the same calendar day as the last errand ended.

## STATUS / OUTPUTS / ISSUES

OUTPUTS:
- `work/T008/software_report_sw-errands-4.md` (this file)
- `Tests/t008_sw_errands4_test.py`
- `Saved/Screenshots/T008/t008_sw_errands4_test_results.txt` (18 PASS rows)
- Game source changed: `Source/DelveDeeperTest/DDGameStore.h`, `DDGameStore_Errand.cpp`, `DDGameTypes.h`, `DDGameStore.cpp`, `DDGameStore_World.cpp`, `DDTownFigure.h`, `DDTownFigure.cpp`, `DDDemoDirector.cpp`
- Build log: `work/unreal_logs/build_20261227T091625Z.log` (Result: Succeeded)

ISSUES:
- Item 3 (words): director room names not wired; run not done. Owner: software engineer (next pass) if the team wants them in director text.
- Item 4 (migration): town-side trigger not run. Owner: QA.
- Item 5 (caps and Evil-god move): STATIC only. Owner: QA.
- Room name source: dungeon_layout.json has no room-name field; the floor-map node name is used. Owner: World Designer, if a field is wanted.
- Editor-log warnings outside my code: DDEVENT minimap footprint overlaps (foreman_office/puzzle_clue_site; smelter_hall/puzzle_controls_site) -> World Designer and Producer. Ambush "no free spot for creature 1 in entry_hall" -> Software Engineer on the ambush piece. Movement "Max iterations 8 hit" -> Software Engineer on movement.
- sw-errands-3 blockers (DDGodsAct.cpp C2039, DDSceneLayout.cpp C2248): not my files. The build log now shows Result: Succeeded, so they appear resolved; the Producer should confirm with the owners.
- Ledger: the launcher writes the `T008-sw-errands-4` row at run end; I did not write one.

FACT-FINDERS: CTP - Is the ore-lift gate for round 1 and later (no next-day wait) a good design, given the errand rules say the next offer comes on a later calendar day? Why it matters: it decides whether the second ore lift can be given the same day as the first slay, and the team has left it OPEN (decisions-errands OPEN 3).
FACT-FINDERS: CTP - When a bring is withdrawn after ten idle days, should the turn move on to the next ore lift, or stay on the same bring? Why it matters: the demo must keep a next errand after a withdrawal (decisions-errands OPEN 4).
FACT-FINDERS: Development Systems Analyst - The core quest record "hero" is shared across characters; migration and round keys depend on it. Is it safe to keep it shared for the demo, or should the key carry the character id? Why it matters: a second character may see another character's ore-lift state (decisions-errands OPEN 8).

STATUS: built
