version: 0.1
task: T008
piece: seer
author role: development-software-engineer (standard work; run label T008-sw-seer-more)
status: built (game code compiled in build 215002Z; test edited, the last test edit is NOT RUN)
inputs read: work/T008/briefs/T008-sw-seer-more.md; work/T008/design/seer_hints_more.json; work/T008/reviews/systems-seer.md; the GDD parts "Watchers and Town Characters", "Assessment Consequences", "Runtime AI: Daily Relationships", "Death and Persistent World State"; DDSeer.h/.cpp; DDWatchers.h/.cpp; DDChest.h/.cpp; DDGameStore_Play.cpp; DDTalker.cpp; DDBodies.h; seer_lines.json; floor1_map_16.json; dungeon_layout.json; chests.json; Tests/t008_seer_test.py; Tests/dd_moves.py; the results file, per-run editor log and screenshot of run bwa3us3tt; build logs 215002Z and 212956Z.
evidence label: mixed, labelled per item below (STATIC, SIMULATED, EXECUTED).

# 1. Summary

The seer now gives four new reading kinds, each blurred by the same direction and distance rule: a living monster on the floor, an unopened chest, a dead hero's body where it lies, and the hero's standing with one god or with the bandits. The price, chance and blur values are unchanged (SeerPrice 8, SeerChance 75, failed vision costs Price/2, kBlurPercent 25).

The test was extended to check each new kind once, a failed vision (half price, day used), a second reading on the same day (refused, nothing charged), and each hint against where its thing really is.

The run that ran before this stretch's test edit (bwa3us3tt) passed every row it could reach (0 FAIL). Six rows were NOT RUN. Two of those are open coverage gaps; the chest truth check was fixed after that run and is not yet verified.

Two items are PROPOSAL and need the user's approval: P1 (one reading per day) and P2 (failed vision costs half price). The code already implements both. They are not approved.

# 2. What changed

## 2.1 Game code (STATIC; compiled, see section 5)

- `Plugins/DelveDeeperContent/Content/Data/seer_lines.json`
  - Added `hints.monster` (3 lines), `hints.chest` (3), `hints.body` (3), `god_standing` (5 bands x 2), `faction_standing` (5 bands x 2).
  - Removed the "spot id to confirm" note (review B2).
  - Removed `distance_words.very_far` (review B3, unused).
  - `distance_words` wording "far, very far" kept as a PROPOSAL to confirm (review B4; see section 7).
- `Source/DelveDeeperTest/DDSeer.h`
  - `FDDSeerThing` (Kind, Id, Position, bHasPlace) and `FDDHint` (bOk, Kind, Direction, Distance, BlurSteps, Text).
  - `MakeHint(World, Thing, BlurSteps, TemplateKey)`.
- `Source/DelveDeeperTest/DDSeer.cpp`
  - `kBlurPercent = 25` used in place of the bare 25 (review).
  - `Pool()` adds: monsters (each living `mon_*` figure in `Data.MonsterIds`, bandits excluded, alive check `IsMonsterDead`); chests (`UDDChestSubsystem::ListPlaces()`, unopened only, `!bOpened`); bodies (any `Game.Bodies` entry in state Lying, Waiting or Retrieving); standing (one random god from god_good, god_neutral, god_evil, plus `bandits`, through `AddStanding`).
  - `AddStanding`: default Score 45 via `FDDWatcherState` (neutral band), stage via `BandKey(BandOf(Score))`, no place, BlurSteps forced to 0.
  - `Entrance()` fallback to `from_town` (see section 4, decision D1).
  - `WalkSteps`: node positions now come from layout objects that carry a `node` field (bug fix, section 3).
  - `Read()` ok log line now carries `thing=<Id> at=<X>,<Y>` so the test can compare truth. Log-only change; no gameplay effect.
- Unchanged rules: `Read()` same-day refusal (before any charge, no log, no MarkSeerRead); `no_money` path; failed vision `AddGold(-(Price/2))` and `MarkSeerRead` always; `AddSeerHint` keeps the last 3 (T007 code, not changed).

## 2.2 Test (`Tests/t008_seer_test.py`, test-only)

- Constants: `NEW_KINDS`, `MAIN_KINDS`, `HINT_CAP = 3`, `TOL_ACTOR = 150` cm, `TOL_LAYOUT = 2` cm, `MAX_DAYS = 16`.
- `kinds_case`: one paid reading per in-game day for up to 16 days with a rest between days. A kind row is written only the first time each kind comes up (`first`), so repeats add no row. This was checked in the code (line ~369–381).
- `same_day_case`: a second paid reading on the day a read was used is refused; nothing taken, kept or logged.
- Failed vision rows: gold drop equal to half price, deed used today, no hint kept.
- `hint_added` accounts for the 3-hint cap, so a full list does not read as a missing hint.
- `truth_for`:
  - Monster: matches a `DDSceneCreature` actor by its reflected `get_spot_id`; falls back to the layout position (TOL_LAYOUT).
  - Chest (fixed after run bwa3us3tt, NOT RUN): the test previously called `get_chest_id`, which is not a UFUNCTION, so no chest could match (results row 21: "no true position for chest chest_05"). It now takes the chest's authored `pos` from `chests.json` (`chest_data_pos`), finds the nearest `DDChest` actor, and accepts it only within 2 cm. Otherwise it reports NOT RUN.
  - Body: from store bodies (TOL_ACTOR).
- `check_hint` returns NOT RUN when the log line lacks `thing=`/`at=`, so an old binary cannot pass silently. The current object file contains these strings (see section 5).
- Syntax check: `python3 -I -c` ast.parse passed after the chest edit (STATIC).

# 3. Bugs found and fixed (STATIC)

1. `Entrance()` returned ZeroVector: `town_entrance` is a graph node, not an object id in `dungeon_layout.json`. Fixed with a fallback to layout object `from_town` (kind spawn, pos 5600, 0, 0, the mine mouth). Decision D1 below.
2. `WalkSteps` always returned -1: no floor node had a position. Fixed by recording node positions from layout objects with a `node` field (`CollectPositions`, lines ~83–90). Caveat: the first layout object naming a node sets its position (traversal order), so it is approximate. A node with several positions cannot give a single true distance; the test reports distance NOT RUN for it.
3. Test chest truth lookup (section 2.2): `get_chest_id` is not reflected; fixed, unverified.
4. Test deed counting: the deed is one entry per id with `Count` and `LastDay`; the test now reads `Count` and `LastDay`, not array length.
5. Talker finding: `DDTalker` post does not set `LastSaid`/`SaidCount` for the seer reading (Read() path). The test reads the outcome from store state (gold, `seer_hints`, `seer_read` deed) and the DDEVENT log, not from `get_last_said`.
6. Cosmetic: the indentation of the `Pool()` monster, chest, standing and body blocks is off by 1–3 tabs (reindent Edit failed). Behaviour is unaffected. Left as is; can be tidied on request.

# 4. Decisions made in this piece (for the Producer to confirm)

- D1. Walk origin is `town_entrance`, else layout `from_town` (5600, 0, 0), else zero. The graph start is "town_entrance", but the layout has no such object. The origin choice affects "very near / not far / good walk / far" for every hint. Systems Analyst review requested (ISSUES).
- D2. Body kind: any dead hero's body in state Lying, Waiting or Retrieving, not only the active hero. The brief said Lying or Waiting; Retrieving was added because a body being retrieved is still where it lies. Bodies of other heroes are included because the seer finds "bodies" generally (GDD: "where monsters, items, or bodies currently are").
- D3. Standing: one random god (good, neutral or evil) plus the bandits per reading. Lines say "the gods" generically (no identity is set; the GDD leaves gods to the AI team). Default score 45 (neutral band) when the hero has no watcher state yet. Hints of this kind carry no direction blur (BlurSteps 0), because they name a stage, not a place.
- D4. Monsters: each living `mon_*` figure in the dungeon layout is its own pool entry; bandits are excluded because they are the faction (standing kind).
- D5. Chests: unopened only (`!bOpened`) from `ListPlaces()`; chests in town are also listed, which matches the brief.
- D6. Frame of the chest hint: resolved by reading code. `InitChest` calls `SetActorLocation(InPlace.Position)`, so the actor sits at the data position, the same frame as `ListPlaces`. The DDEVENT `at=5300,9965` equals chest_05's `chests.json` pos.

# 5. Build and evidence

- Build `work/unreal_logs/build_20261225T215002Z.log`: 18 actions, "Result: Succeeded" (log lines 43–45), 93.86 s. DDSeer.cpp not recompiled in this build; its object `Intermediate/.../DDSeer.cpp.obj` (16:32 local, 2 731 920 bytes) is newer than its source, so the linked editor includes the DDSeer edits. EXECUTED (build).
- Object-file check (STATIC): the object contains the UTF-16 DDEVENT `seer_read ok` line with `thing=` and `at=` (dotted patterns matched once each). An earlier "old binary" conclusion was withdrawn.
- Earlier builds, for the record (not mine to fix):
  - `build_20261225T175640Z.log`: failed in DDDemoHUD.cpp (C2248 NoPageOpen).
  - `build_20261225T212956Z.log`: failed in DDDemoDirector.cpp (C4458) and DDDemoHUD.cpp (C2248, C4456).
  - Both are gone in 215002Z (other agents fixed them).
  - "Up to date" builds 180319Z, 180323Z, 180326Z, 180329Z, 181224Z, 205151Z, 205154Z, 205158Z: no compile.
  - `build_20261225T185646Z.log`: compiled DDMenuShop.cpp only.
- Test run bwa3us3tt (EXECUTED; the run was before the chest-truth test edit). Started by `orchestration/unreal_test.sh t008_seer_test.py` in the background; EXIT=0 at about 17:04 local (22:04 UTC).
  - Logs: `work/unreal_logs/shots/test_t008_seer_test_20261225T220223Z/` (editor.log 833 615 bytes, t008_seer_test_results.txt, window_log.txt, shot_17-02-48/17-03-18/17-03-49/17-04-19.png). The 0-byte `work/unreal_logs/test_t008_seer_test_20261225T220223Z.log` is the wrapper's empty file.
  - Results file: `Saved/Screenshots/T008/t008_seer_test_results.txt` (shared; overwritten by each run; now holds bwa3us3tt's 55 lines).
  - Screenshot: `Saved/Screenshots/T008/seer_reading.png` (viewed). HUD Day 1, 33 gold, Ada Lv 1 Warrior, HP 13/13. The seer's lines show the offer and the "the cards have spoken to you once today" line, after the 10:10 AM build (scale and light normal). The monster is not in this town picture.
- Editor log (`python3 -I orchestration/editor_log.py`): one warning, LogD3D12RHI "TSR 16-bit VALU is disabled on NVIDIA ... drivers older than 610.00" (pre-existing, not from this code). No Python errors.

# 6. Test results (run bwa3us3tt, EXECUTED)

Summary row 54: too little gold ok=True; kinds seen = chest, hidden, monster; good price = 8; failed visions = 4; same-day refusal = True; rows FAIL = 0, NOT RUN = 6.

PASS:
- Rows 1–2: start hero (Ada, warrior) and read hero (gold 20, day 1, TOWN).
- Rows 3–5: too little gold, nothing taken, kept or recorded.
- Rows 6–8: talk day 0; same-day refusal (gold 33, day 1, deed (1,1), hints 1 unchanged; no DDEVENT line).
- Row 10: screenshot seer_reading.png.
- Rows 12–46: rest days 1 to 16 all succeed, and a talk each day passes.
- Failed visions on index 1, 5, 6, 8 (game days 2, 6, 7, 9): gold -4, deed used today, count increments, no hint kept (each PASS).
- Rows 50–53: failed vision at half price (good price 8, half 4) PASS.
- Monster (row 11, index 0 = game day 1): direction east matches (hint east, code east, true east, blur 0). Logged at=4950,1750 against the layout 4950,1750 (gap 0). Source was the layout, not the actor.
- Hidden (index 2–10 in DDEVENT): not in NEW_KINDS; kept and used is enough; not judged here.

NOT RUN (6 rows):
- Row 9: same-day refusal authored line not read. The talker does not post `LastSaid` for this path, and the refusal writes no log. The outcome (nothing taken, kept or recorded) is PASS (row 8).
- Row 11 distance: NOT RUN because floor node has more than one layout position (the distance rule cannot give one true distance). Direction PASS.
- Row 21, chest (index 4 = game day 5): hint "I see a chest glinting far, toward the north-east." The truth check said "no true position for chest chest_05" (test bug). Fixed in the test after the run; NOT VERIFIED. The "far" distance is consistent: chest_05 is in room_7_11, reached only through the secret door e57 from c_6_11. The walk graph counts every door type, so the path exists; the step count is more than 13. Open to the rule's owner (B4).
- Row 47, god_standing: did not come up in 16 days tried (NOT RUN, not a failure). Pool picks uniformly among entries, and standing has only 2 entries (section 7, W1).
- Row 48, faction_standing: did not come up in 16 days tried (same reason).
- Row 49, body: no dead hero's body in the world (store bodies 0). Not reached; the body kind is not yet tested.

Kind rows (first time each kind comes up): monster at index 0; chest at index 4. The last-day question is closed: the day-16 monster reading (DDEVENT `monster day 16`) is a repeat of monster, so no kind row is written by design (`first` gate). It is not a missing row.

DDEVENT readings (per-run editor.log): monster day 1 (fig_enc_mess_1_1 at 4950,1750); fail day 2; hidden day 3 (hid_19 at 3200,8800); monster day 4 (fig_enc_new_04_1 at 6950,4250); chest day 5 (chest_05 at 5300,9965, blur -1); fail days 6, 7; monster day 8; fail day 9; hidden days 10, 11 (hid_20 at 8800,4000); monster days 12, 13 (fig_enc_new_06_2 at 650,5750), 14, 15 (fig_enc_room_3_2_1 at 2300,1450), 16 (fig_enc_new_06_1 at 950,5450, blur -1). Twelve successful readings (monster 8, hidden 3, chest 1) and four failed visions.

Day labels: the test labels rows with a 0-based index n; game day = n+1. Checked against DDEVENT: index 1 = game day 2 = fail day 2. RECONCILED.

# 7. Open items and proposals

- P1 (PROPOSAL, needs the user's approval): one seer reading per day. Code implements it (Read() same-day refusal, STATIC; exercised in run bwa3us3tt, PASS). Not approved.
- P2 (PROPOSAL, needs the user's approval): a failed vision costs half price and uses the day. Code implements it (STATIC; PASS in run). Not approved.
- B4 (for the Producer): the distance words "far, very far" wording is a PROPOSAL to confirm. Seer lines use "far" for steps above 13 or unknown.
- W1 (for the Systems Designer, PROPOSAL, not changed): pool weighting. Each living monster is its own pool entry, so monsters dominate; standing (2 entries) and body (only if a body exists) come up rarely. The god_standing and faction_standing kinds did not come up in 16 days. Decide the weights, or cap per kind.
- AddSeerHint keeps only the last 3 hints (DDGameStore_Play.cpp 490–493, T007 code). The test accounts for it. The player cannot re-hear more than three readings. Producer to note.
- Monster actor-vs-layout check: in the run, the layout source was used (the actor match did not occur). Possible causes: no `DDSceneCreature` actor with that spot id in the level, or it is not in the level at all. Reason unknown; open.
- Chest truth check: fixed after the run (section 2.2); NOT VERIFIED until a run is allowed.
- Body (row 49) and standing (rows 47, 48) coverage gaps: not reached. The test is ready for them, but they need a run where the state exists (a body, or enough days for the standing draw).
- Row 9 (same-day authored line) and row 11 distance: NOT RUN for the reasons in section 6.

# 8. Process notes (for the Producer)

- Duplicate editor run (MISTAKE): I re-sent `orchestration/unreal_test.sh t008_seer_test.py` as a "wait" call while the first run (bd1enrvlg) was still going. That started a second editor run (bwvydc7ft) on the same project, sharing the results file and screenshot folder. Neither was killed (no PID access; `ps` denied). Both finished with EXIT=0. This may explain why an earlier run stopped after "rest_at_inn day 12->13" with no summary row. Please check the other agents' Unreal runs for overlap.
- `ps -eo pid,etime,args` and `orchestration/turns.sh` are denied ("requires approval"). Not worked around. Asking the Producer to allow them, or to say how to check running editors.
- Absolute-path `unreal_build.sh` was denied; the short form `orchestration/unreal_build.sh` works.
- Bash `wc`, `ls`, `stat` on `/mnt/c` are blocked; used Read/Grep/Glob or `python3 -I -c` (os.path) instead.
- Test runs: one Unreal run for this piece's test (bwa3us3tt), plus the duplicate. No further runs; the chest fix waits for one.

# 9. Status

STATUS: built (game code: compiled in build 215002Z; test: edited, the last edit NOT RUN)
OUTPUTS:
- work/T008/software_report_seer_more.md (this report)
- Game code: Source/DelveDeeperTest/DDSeer.h, DDSeer.cpp; Plugins/DelveDeeperContent/Content/Data/seer_lines.json (crew path: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/...)
- Test: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_seer_test.py
- Evidence: work/unreal_logs/build_20261225T215002Z.log; work/unreal_logs/shots/test_t008_seer_test_20261225T220223Z/
ISSUES:
- Producer: approve or deny P1 and P2 (PROPOSAL; the code already implements both). Only the user may approve.
- Producer: confirm D1 (origin `town_entrance`, else `from_town`), D2 (bodies in Lying, Waiting or Retrieving, any hero), D3 (standing: one random god plus the bandits, default score 45), D4–D6.
- Producer: a run is needed to verify the chest truth fix and to reach rows 47–49 and 9/11. Only one run allowed per your call; check no other editor run is active (the duplicate run mistake, section 8).
- Producer: B4 wording "far, very far" (PROPOSAL to confirm).
- Systems Designer: W1 pool weighting; AddSeerHint 3-hint cap note.
- Producer: `ps` and `turns.sh` denials need a decision.

FACT-FINDERS: Development Systems Analyst - review D1 (the walk origin: `town_entrance` is a graph node with no layout object, so I used layout `from_town` at the mine mouth; every distance word depends on it) and W1 (monsters dominate the seer's pool; standing and body rarely come up; is a per-kind weight or cap needed?). Why it matters: both change what the player hears from the seer, and neither is a rule I should decide alone.
